from flask import Flask, render_template, request, jsonify, Response
from flask_socketio import SocketIO, emit
import serial
import random
import time
import cv2
from ultralytics import YOLO
import mediapipe as mp

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# --- SERIAL CONFIGURATION ---
SERIAL_PORT = '/dev/ttyACM0'
BAUD_RATE = 115200

# Store the last time a command was sent
last_command_time = 0
THROTTLE_TIME = 0.08

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    print(f"Successfully connected to STM32 on {SERIAL_PORT}")
except Exception as e:
    print(f"Error opening serial port: {e}")
    ser = None

# --- CAMERA CONFIGURATION ---
# 0 is usually the default USB webcam (/dev/video0)
camera = cv2.VideoCapture(0, cv2.CAP_V4L2)

# Reduce resolution to keep the stream fast over Ngrok
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

model = YOLO('./yolov8s_ncnn_model')

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1,model_complexity=0, min_detection_confidence=0.5,min_tracking_confidence=0.5)
mp_draw = mp.solutions.drawing_utils

analysis_mode = False
edge_mode = False

game_mode = False
last_play_time = 0
game_status_text = "Show Hand to Play!"


def generate_frames():
    global game_mode, last_play_time, game_status_text
    target_classes = [0, 46,47,74]
    frame_count = 0
    skip_frames = 2
    while True:
        success, frame = camera.read()
        if not success:
            print("Dropping a frame, retrying....")
            time.sleep(0.1)
            break
        else:
            frame_count += 1
            if analysis_mode and frame_count % (skip_frames + 1) == 0:
                results = model.predict(frame, verbose=False,classes=target_classes, conf=0.9,iou=0.15,imgsz=320,agnostic_nms=True,max_det=5)
                frame = results[0].plot()
            elif edge_mode:
                edges = cv2.Canny(frame, 50, 150)
                frame = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
            elif game_mode and frame_count % (skip_frames + 1) == 0:
                # Convert color for MediaPipe
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result = hands.process(rgb_frame)
                
                if result.multi_hand_landmarks:
                    for hand_landmarks in result.multi_hand_landmarks:
                        # Draw the cool cyber-skeleton on your hand
                        mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)
                        
                        # --- COUNT FINGERS ---
                        # We check if the tip of the finger is higher than the joint below it
                        fingers_up = 0
                        tips = [8, 12, 16, 20] # Index, Middle, Ring, Pinky
                        dips = [6, 10, 14, 18]
                        
                        for tip, dip in zip(tips, dips):
                            if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[dip].y:
                                fingers_up += 1
                                
                        # Determine Player's Move
                        player_move = None
                        if fingers_up == 0: player_move = "Rock"
                        elif fingers_up <= 2: player_move = "Scissors"
                        elif fingers_up >= 3: player_move = "Paper"
                        
                        # --- PLAY THE GAME (With a 4-second cooldown between rounds) ---
                        if player_move and (time.time() - last_play_time > 4.0):
                            bot_move = random.choice(["Rock", "Paper", "Scissors"])
                            
                            if player_move == bot_move:
                                game_status_text = f"Tie! Both chose {bot_move}"
                                
                            elif (player_move == 'Rock' and bot_move == 'Scissors') or \
                                (player_move == 'Paper' and bot_move == 'Rock') or \
                                (player_move == 'Scissors' and bot_move == 'Paper'):
                                
                                game_status_text = f"YOU WIN! Bot chose {bot_move}"
                                
                                # BOT LOSES: Move backward in shock
                                if ser:
                                    ser.write(b'B')
                                    time.sleep(0.5)
                                    ser.write(b'S')
                            else:
                                game_status_text = f"BOT WINS with {bot_move}!"
                                
                                # BOT WINS: Happy Wiggle Dance
                                if ser:
                                    ser.write(b'L')
                                    time.sleep(0.2)
                                    ser.write(b'R')
                                    time.sleep(0.2)
                                    ser.write(b'L')
                                    time.sleep(0.2)
                                    ser.write(b'S')
                                    
                            last_play_time = time.time() # Reset cooldown timer

                # Draw the game text directly onto the FPV video feed!
                cv2.putText(frame, game_status_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

            # Encode the frame in JPEG format
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()

            # Yield the frame in the specific format required for an MJPEG stream
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        time.sleep(0.05)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/set_speed/<int:left>/<int:right>', methods=['POST'])
def set_speed(left, right):
    if ser is not None and ser.is_open:
        try:
            # Clamp values between 0 and 255 to prevent byte overflow
            left = max(0, min(255, left))
            right = max(0, min(255, right))
            
            # Send 'V' followed by the two raw bytes
            ser.write(b'V')
            ser.write(bytes([left]))
            ser.write(bytes([right]))
            
            return jsonify({"status": "success", "left": left, "right": right}), 200
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)}), 500
    return jsonify({"status": "error", "message": "Serial not connected"}), 500


@app.route('/video_feed')
def video_feed():
    # Return the response generated along with the specific media type
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/command/<cmd>', methods=['POST'])
def send_command(cmd):
    if ser is not None and ser.is_open:
        valid_commands = ['F', 'B', 'L', 'R', 'S']
        cmd = cmd.upper()
        
        if cmd in valid_commands:
            try:
                ser.write(cmd.encode('utf-8'))
                return jsonify({"status": "success", "command": cmd}), 200
            except Exception as e:
                return jsonify({"status": "error", "message": str(e)}), 500
        else:
            return jsonify({"status": "error", "message": "Invalid command"}), 400
    else:
        return jsonify({"status": "error", "message": "Serial port not connected"}), 500


@app.route('/toggle_ai', methods=['POST'])
def toggle_ai():
    global analysis_mode,game_mode,edge_mode
    analysis_mode = not analysis_mode # Flip True to False, or False to True
    if analysis_mode:
        game_mode = False
        edge_mode = False
    return jsonify({"status": "success", "mode": analysis_mode}), 200

@app.route('/toggle_edge', methods=['POST'])
def toggle_edge():
    global edge_mode, analysis_mode
    edge_mode = not edge_mode
    if edge_mode: 
        analysis_mode = False # Turn off AI if Edge is on to save CPU
        game_mode = False
    return jsonify({"status": "success", "mode": edge_mode}), 200

@app.route('/toggle_game', methods=['POST'])
def toggle_game():
    global game_mode,edge_mode, analysis_mode
    game_mode = not game_mode
    if game_mode:
        analysis_mode = False
        edge_mode = False
    return jsonify({"status": "success", "mode": game_mode}), 200


@socketio.on('robot_command')
def handle_socket_cmd(data):
    global last_command_time
    current_time = time.time()
    
    # Only send if enough time has passed OR if it's a STOP command (S)
    cmd = data.get('cmd')
    valid_commands = ['F', 'B', 'L', 'R', 'S']
    if cmd in valid_commands:
        if cmd == 'S' or (current_time - last_command_time) > THROTTLE_TIME:
            if ser and ser.is_open:
                ser.write(cmd.encode('utf-8'))
                last_command_time = current_time

@socketio.on('set_speed')
def handle_socket_speed(data):
    global last_command_time
    current_time = time.time()
    
    if (current_time - last_command_time) > THROTTLE_TIME:
        l, r = data.get('left'), data.get('right')
        if ser and ser.is_open:
            ser.write(f"V{l},{r}\n".encode('utf-8')) 
            last_command_time = current_time


if __name__ == '__main__':
    socketio.run(app,host='0.0.0.0', port=5000, debug=False)
