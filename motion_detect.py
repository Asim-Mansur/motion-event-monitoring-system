EVENT_COOLDOWN_SECONDS = 2
# ---- Person detector (HOG + SVM) ----

import requests
import time
import cv2
from datetime import datetime
hog = cv2.HOGDescriptor()
hog.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())

CAMERA_INDEX = 0
MOTION_THRESHOLD = 5000
BLUR_KERNEL = (21, 21)
LOG_FILE = "motion_log.txt"
def log_event(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_FILE, "a") as f:
        f.write(f"{timestamp} - {message}\n")
def send_event_to_server(pixels):
    try:
        requests.post(
            "http://127.0.0.1:8000/event",
            params={"pixels": pixels},
            timeout=0.2
        )
    except requests.exceptions.RequestException:
        pass  # server might be down; don't crash camera

def person_present(frame):
    # Resize for faster inference
    resized = cv2.resize(frame, (320, 240))
    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)

    boxes, _ = hog.detectMultiScale(
        gray,
        winStride=(8, 8),
        padding=(8, 8),
        scale=1.05
    )

    return len(boxes) > 0

def setup_camera():
    cap = cv2.VideoCapture(CAMERA_INDEX)
    if not cap.isOpened():
        log_event("ERROR: Camera could not be opened")
        raise RuntimeError("Camera not available")
    return cap
cap = setup_camera()

ret, prev_frame = cap.read()
if not ret:
    log_event("ERROR: Initial frame read failed")
    cap.release()
    exit()

prev_gray = cv2.cvtColor(prev_frame, cv2.COLOR_BGR2GRAY)
prev_gray = cv2.GaussianBlur(prev_gray, BLUR_KERNEL, 0)
prev_time = time.time()
frame_count = 0
last_event_time = 0
while True:
    ret, frame = cap.read()
    if not ret:
        log_event("ERROR: Frame read failed")
        break
    frame_count += 1
    if frame_count % 2 != 0:
        prev_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        prev_gray = cv2.GaussianBlur(prev_gray, BLUR_KERNEL, 0)
        continue

    
    

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, BLUR_KERNEL, 0)

    diff = cv2.absdiff(prev_gray, gray)
    _, thresh = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)

    motion_pixels = cv2.countNonZero(thresh)
    current_time = time.time()
    if motion_pixels > MOTION_THRESHOLD:
        if current_time - last_event_time >= EVENT_COOLDOWN_SECONDS:
            if person_present(frame):
                log_event(f"Person detected (pixels={motion_pixels})")
                send_event_to_server(motion_pixels)
                last_event_time = current_time

    curr_time = time.time()
    time_diff = curr_time - prev_time

    fps = 1 / time_diff if time_diff > 0 else 0

    prev_time = curr_time

    cv2.putText(
        frame,
        f"FPS: {int(fps)}",
        (10, 30),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    cv2.imshow("Camera", frame)
    cv2.imshow("Motion Mask", thresh)

    prev_gray = gray

    if cv2.waitKey(1) & 0xFF == ord('q'):
        log_event("System stopped by user")
        break

cap.release()
cv2.destroyAllWindows()
