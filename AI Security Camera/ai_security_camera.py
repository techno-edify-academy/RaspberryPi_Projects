
"""
AI Security Camera – Human Detection + Email Alert
Files:
- ai_security_camera.py
Requirements:
- Python 3
- opencv-python
- tflite-runtime
- smtplib (built-in)
Before Running:
- Enable "Less secure apps" OR create an app password for Gmail.
- Fill in your email + password inside the script.
"""

import cv2
import smtplib
import ssl
from email.message import EmailMessage
import numpy as np
from tflite_runtime.interpreter import Interpreter
import time

# Email setup
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASS = "your_password_or_app_password"
RECEIVER_EMAIL = "receiver@gmail.com"

def send_email(image_path):
    msg = EmailMessage()
    msg['Subject'] = "Security Alert – Human Detected!"
    msg['From'] = SENDER_EMAIL
    msg['To'] = RECEIVER_EMAIL
    msg.set_content("A person was detected by your Raspberry Pi Security Camera.")

    # attach image
    with open(image_path, "rb") as f:
        img_data = f.read()
    msg.add_attachment(img_data, maintype='image', subtype='jpeg', filename="alert.jpg")

    context = ssl.create_default_context()
    with smtplib.SMTP_SSL("smtp.gmail.com", 465, context=context) as smtp:
        smtp.login(SENDER_EMAIL, SENDER_PASS)
        smtp.send_message(msg)
    print("Email Sent!")

# Load model
interpreter = Interpreter(model_path="human_detect.tflite")
interpreter.allocate_tensors()
input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

def detect_human(frame):
    img = cv2.resize(frame, (300,300))
    img = np.expand_dims(img, axis=0)
    interpreter.set_tensor(input_details[0]['index'], img)
    interpreter.invoke()

    boxes = interpreter.get_tensor(output_details[0]['index'])[0]
    classes = interpreter.get_tensor(output_details[1]['index'])[0]
    scores = interpreter.get_tensor(output_details[2]['index'])[0]
    return boxes, classes, scores

cap = cv2.VideoCapture(0)
last_alert_time = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break

    boxes, classes, scores = detect_human(frame)
    human_detected = False

    for i, score in enumerate(scores):
        if score > 0.6 and int(classes[i]) == 0:  # class 0 = person
            human_detected = True
            h, w, _ = frame.shape
            y1, x1, y2, x2 = boxes[i]
            cv2.rectangle(frame,
                          (int(x1*w), int(y1*h)),
                          (int(x2*w), int(y2*h)),
                          (0,255,0), 2)
            cv2.putText(frame, "Human", (int(x1*w), int(y1*h)-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)

    if human_detected and time.time() - last_alert_time > 20:
        alert_image = "alert.jpg"
        cv2.imwrite(alert_image, frame)
        send_email(alert_image)
        last_alert_time = time.time()

    cv2.imshow("AI Security Camera", frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
