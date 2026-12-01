
"""
Gesture-Controlled Robot (MediaPipe + RPi GPIO)

Files:
- gesture_robot.py

Requirements:
- Python 3
- opencv-python
- mediapipe
- numpy
- RPi.GPIO (on Raspberry Pi) or gpiozero

Hardware:
- 2 DC motors via motor driver (L298N)
- Motor driver IN1, IN2 connected to GPIO pins for motor A
- Motor driver IN3, IN4 for motor B
- Enable pins or PWM optional for speed control

Notes:
- This script uses MediaPipe to detect hand landmarks and maps simple gestures:
    - Open palm -> move forward
    - Fist -> stop
    - Swipe left/right (based on wrist x-velocity) -> turn left/right
- On non-RPi systems, GPIO calls are wrapped in try/except so the visual demo still runs.
"""

import cv2
import mediapipe as mp
import numpy as np
import time

# GPIO setup (wrapped for non-RPi environments)
try:
    import RPi.GPIO as GPIO
    GPIO.setmode(GPIO.BCM)
    MOTOR_A_IN1 = 17
    MOTOR_A_IN2 = 18
    MOTOR_B_IN1 = 22
    MOTOR_B_IN2 = 23
    for pin in [MOTOR_A_IN1, MOTOR_A_IN2, MOTOR_B_IN1, MOTOR_B_IN2]:
        GPIO.setup(pin, GPIO.OUT)
    def stop_motors():
        GPIO.output(MOTOR_A_IN1, False)
        GPIO.output(MOTOR_A_IN2, False)
        GPIO.output(MOTOR_B_IN1, False)
        GPIO.output(MOTOR_B_IN2, False)
    def forward():
        GPIO.output(MOTOR_A_IN1, True)
        GPIO.output(MOTOR_A_IN2, False)
        GPIO.output(MOTOR_B_IN1, True)
        GPIO.output(MOTOR_B_IN2, False)
    def left_turn():
        GPIO.output(MOTOR_A_IN1, False)
        GPIO.output(MOTOR_A_IN2, True)
        GPIO.output(MOTOR_B_IN1, True)
        GPIO.output(MOTOR_B_IN2, False)
    def right_turn():
        GPIO.output(MOTOR_A_IN1, True)
        GPIO.output(MOTOR_A_IN2, False)
        GPIO.output(MOTOR_B_IN1, False)
        GPIO.output(MOTOR_B_IN2, True)
except Exception as e:
    print("GPIO not available; running in demo mode (no motor control).", e)
    def stop_motors(): pass
    def forward(): pass
    def left_turn(): pass
    def right_turn(): pass

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)
prev_wrist_x = None
prev_time = time.time()
gesture = "None"
with mp_hands.Hands(min_detection_confidence=0.6, min_tracking_confidence=0.5, max_num_hands=1) as hands:
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame = cv2.flip(frame, 1)  # Mirror image
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)
        h, w, _ = frame.shape

        if results.multi_hand_landmarks:
            hand = results.multi_hand_landmarks[0]
            # Draw landmarks
            mp_drawing.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)

            # Extract wrist and finger tip landmarks
            lm = [(int(p.x * w), int(p.y * h)) for p in hand.landmark]
            wrist_x, wrist_y = lm[0]
            thumb_tip = lm[4]
            index_tip = lm[8]
            middle_tip = lm[12]
            ring_tip = lm[16]
            pinky_tip = lm[20]

            # Simple open-palm vs fist heuristic:
            # compute average distance from wrist to finger tips
            dists = [np.hypot(wrist_x - x, wrist_y - y) for (x,y) in [thumb_tip, index_tip, middle_tip, ring_tip, pinky_tip]]
            avg_dist = np.mean(dists)

            # determine gesture
            if avg_dist > 120:
                gesture = "Open Palm"
                forward()
            else:
                gesture = "Fist/Closed"
                stop_motors()

            # wrist x-velocity for swipe detection
            cur_time = time.time()
            dt = cur_time - prev_time if prev_time else 0.001
            if prev_wrist_x is not None:
                vx = (wrist_x - prev_wrist_x) / dt
            else:
                vx = 0
            prev_wrist_x = wrist_x
            prev_time = cur_time

            # if fast left/right movement detected, turn
            if vx < -1000:
                gesture = "Swipe Left"
                left_turn()
            elif vx > 1000:
                gesture = "Swipe Right"
                right_turn()

            # overlay gesture
            cv2.putText(frame, f"Gesture: {gesture}", (10,30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
        else:
            gesture = "No Hand"
            stop_motors()

        cv2.imshow("Gesture Robot", frame)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break

cap.release()
cv2.destroyAllWindows()
try:
    GPIO.cleanup()
except:
    pass
