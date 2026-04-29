Here is the updated and expanded README. I have seamlessly integrated the new concepts (Low Latency Mode and DietPi), added a section for the skills you developed, and included a clean documentation section for your PDF links.

***

# 🤖 FPV AI-Rover: Full-Stack Robotics & HRI Platform

An advanced, teleoperated robotics system that bridges embedded hardware with web technologies. This project features a custom-built rover controlled via a low-latency web dashboard, complete with live First-Person View (FPV) video streaming, real-time edge AI object detection, and an interactive Human-Robot Interaction (HRI) game mode.

### 🎥 Video Demonstration
**Watch the robot in action:** [Project Demo on YouTube](https://youtu.be/cIqmYXrjW_c)

---

## 🌟 Key Features
* **Live FPV Dashboard:** Drive the robot from any web browser using on-screen controls or a physical computer keyboard (WASD).
* **Low-Latency Mode:** A custom toggle that optimizes network traffic and bypasses heavy background processing to deliver near-zero lag, ensuring highly responsive control during high-speed driving.
* **YOLO Object Detection:** Toggle AI vision to instantly draw bounding boxes and identify objects in the robot's path.
* **Edge Vision Mode:** Switches the camera feed to a high-contrast contour map, mimicking how early autonomous vehicles viewed the world.
* **Interactive AI Game (Rock-Paper-Scissors):** The robot tracks your hand using its camera, counts your fingers to read your move, and physically reacts (doing a happy dance if it wins, or jumping back in shock if it loses).

---

## 🧠 Core Concepts & Why I Used Them

### 1. Dual-Brain Architecture (Raspberry Pi + STM32)
* **What it is:** The robot uses two different computers. A Raspberry Pi acts as the "brain," and an STM32 microcontroller acts as the "spinal cord/muscles."
* **Why I used it:** Raspberry Pis are great for hosting websites and running AI, but they are bad at precise, real-time motor control. The STM32 excels at sending exact electrical pulses to the motors. Splitting the work makes the robot fast, stable, and highly responsive.

### 2. DietPi Operating System (RAM Optimization)
* **What it is:** A highly optimized, lightweight version of Linux designed specifically for single-board computers.
* **Why I used it:** The standard Raspberry Pi OS includes a heavy desktop interface and background apps that eat up critical RAM. By running DietPi headlessly (without a monitor), I freed up maximum memory and CPU power. This was strictly necessary to prevent the Pi from crashing when running heavy AI models and streaming video simultaneously.

### 3. Serial Communication (UART)
* **What it is:** A direct wired communication protocol that allows the Raspberry Pi and STM32 to talk to each other.
* **Why I used it:** It provides a reliable, uninterrupted pipeline. When you press 'W' on the web dashboard, the Pi instantly sends a forward command via UART to the STM32, which immediately moves the wheels.

### 4. Lightweight Computer Vision (OpenCV & MediaPipe)
* **What it is:** Software libraries used to process the live camera feed and understand what is happening in the video.
* **Why I used it:** I used **OpenCV** to stream video to the web browser. For the Rock-Paper-Scissors game, I used Google's **MediaPipe** because it is incredibly efficient at mapping hand skeletons in real-time without overheating the Raspberry Pi.

### 5. Edge AI (NCNN Format)
* **What it is:** Running Artificial Intelligence models directly on the robot itself, rather than sending data to a cloud server. 
* **Why I used it:** Standard desktop AI models crash lightweight processors. By converting the YOLOv8 object detection model into a highly optimized "NCNN" format, the Raspberry Pi can identify objects on the fly without needing an internet connection.

### 6. Asynchronous Web Server (Flask)
* **What it is:** A Python-based framework used to build the robot's control website. 
* **Why I used it:** By using a "threaded" server, the system can smoothly stream the heavy live video feed in the background while instantly reacting to your driving commands at the exact same time.

---

## ⚙️ System Flow 
1. **User Input:** You press a button on the web dashboard (HTML/CSS/JS).
2. **Network Layer:** The command is sent instantly over Wi-Fi to the Raspberry Pi.
3. **Gateway Layer:** The Python Flask server reads the command and sends a raw byte code over a USB-Serial cable.
4. **Hardware Layer:** The STM32 microcontroller reads the byte code, calculates the motor speeds, and drives the wheels. Data and video flow back up the exact same chain!

---

## 🛠️ Skills Acquired
Building this project from scratch required integrating multiple different disciplines:
* **Embedded C Programming:** Writing hardware abstraction layer (HAL) code for the STM32 to handle UART interrupts and PWM motor control.
* **Linux System Administration:** Managing user hardware permissions (V4L2 camera access), installing dependencies, and optimizing a DietPi OS environment.
* **Computer Vision & AI:** Deploying and tuning object detection (YOLO) and gesture tracking (MediaPipe) on edge hardware constraints.
* **Full-Stack Web Development:** Building an asynchronous Python Flask backend and a responsive HTML/CSS/JavaScript frontend dashboard.
* **Network Communication:** Handling multipart HTTP video streaming and REST API endpoints.

---

## 📄 Technical Documentation & Logs
For a deep dive into the code implementation and how I solved complex hardware/software bugs during development, please refer to my project documents:

* 📖 **[Project API & Documentation Reference](https://github.com/NagaVenkataSaiM/HomeRover/blob/main/project%20info%20files/project_api_reference.pdf)** *(STM32 HAL logic, Flask routing, and AI math breakdown)*
* 🐛 **[Technical Troubleshooting Log](https://github.com/NagaVenkataSaiM/HomeRover/blob/main/project%20info%20files/project_troubleshooting_log-v2.pdf)** *(Resolving "Illegal Instruction" crashes, OS camera permissions, and thread-blocking issues)*
