import cv2

print("Scanning for the correct video stream index...")

working_index = None

# Scan the first 10 possible indices
for index in range(10):
    print(f"Testing index {index}...")
    
    # Try to open the camera using the integer index
    cap = cv2.VideoCapture(index, cv2.CAP_V4L2)
    
    if cap.isOpened():
        # It opened! But is it actual video, or just metadata? Let's try to grab a frame.
        ret, frame = cap.read()
        
        if ret:
            print(f"\nSUCCESS! Found a valid video feed at index: {index}")
            working_index = index
            cap.release()
            break
        else:
            print(f"Index {index} opened, but could not read video data (likely a metadata stream).")
    else:
        print(f"Index {index} failed to open.")
        
    cap.release()

if working_index is not None:
    print(f"\n---> UPDATE APP.PY: Set cv2.VideoCapture({working_index}, cv2.CAP_V4L2) <---")
else:
    print("\nCRITICAL: Scanned 0-9 and found no working video feeds.")
