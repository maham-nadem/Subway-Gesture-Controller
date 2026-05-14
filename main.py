import cv2
import numpy as np
import keyboard
import time
from cvzone.HandTrackingModule import HandDetector

detector = HandDetector(detectionCon=0.8, maxHands=1)

# Gesture detection
THRESHOLD = 50
COOLDOWN = 0.8

last_time = 0
prev_x = None
prev_y = None

def detect_gesture(lmList):
    global prev_x, prev_y, last_time

    if not lmList:
        prev_x = None
        prev_y = None
        return None

    # Wrist position
    curr_x = lmList[0][0]
    curr_y = lmList[0][1]

    if prev_x is None:
        prev_x = curr_x
        prev_y = curr_y
        return None

    diff_x = curr_x - prev_x
    diff_y = curr_y - prev_y

    prev_x = curr_x
    prev_y = curr_y

    now = time.time()
    if now - last_time < COOLDOWN:
        return None

    # Left/Right/Up/Down detect
    if abs(diff_x) > abs(diff_y):
        if diff_x > THRESHOLD:
            last_time = now
            return "right"
        elif diff_x < -THRESHOLD:
            last_time = now
            return "left"
    else:
        if diff_y < -THRESHOLD:
            last_time = now
            return "up"
        elif diff_y > THRESHOLD:
            last_time = now
            return "down"

    return None

def control_game(gesture):
    if gesture == "left":
        keyboard.press_and_release("left")
        print("⬅️ Left")
    elif gesture == "right":
        keyboard.press_and_release("right")
        print("➡️ Right")
    elif gesture == "up":
        keyboard.press_and_release("up")
        print("⬆️ Jump")
    elif gesture == "down":
        keyboard.press_and_release("down")
        print("⬇️ Roll")

cap = cv2.VideoCapture(0)
print("🎮 Subway Surfers Gesture Control!")
print("Left jhatka = Left | Right jhatka = Right")
print("Up jhatka = Jump | Down jhatka = Roll")
print("Q dabao band karne ke liye")

while True:
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    hands, frame = detector.findHands(frame, draw=True)

    gesture = None
    if hands:
        lmList = hands[0]["lmList"]
        gesture = detect_gesture(lmList)
        if gesture:
            control_game(gesture)

    # UI
    h, w = frame.shape[:2]
    cv2.rectangle(frame, (0, 0), (w, 50), (0,0,0), -1)
    cv2.putText(frame, "LEFT | RIGHT | UP(jump) | DOWN(roll)",
                (10, 32), cv2.FONT_HERSHEY_SIMPLEX,
                0.65, (0,255,0), 2)

    if gesture:
        cv2.putText(frame, gesture.upper(),
                    (w//2-80, h//2),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    3, (0,255,255), 5)

    cv2.imshow("Subway Surfers Controller", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()