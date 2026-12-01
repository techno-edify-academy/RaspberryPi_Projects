# Files included: capture_images.py, train_recognizer.py, recognize_and_log.py

### capture_images.py ###

import cv2
import os

cam = cv2.VideoCapture(0)
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

name = input('Enter student name (no spaces): ')
save_dir = f'dataset/{name}'
os.makedirs(save_dir, exist_ok=True)
count = 0

print('Press "q" to quit early.')

while True:
    ret, frame = cam.read()
    if not ret:
        break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    for (x,y,w,h) in faces:
        count += 1
        face_img = gray[y:y+h, x:x+w]
        face_img = cv2.resize(face_img, (200, 200))
        cv2.imwrite(f"{save_dir}/{name}_{count}.jpg", face_img)
        cv2.rectangle(frame, (x,y), (x+w,y+h), (255,0,0), 2)
    cv2.imshow('Capture', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    if count >= 50:
        break

cam.release()
cv2.destroyAllWindows()
print(f'Captured {count} images for {name}')


### train_recognizer.py ###

import cv2
import numpy as np
import os
from PIL import Image

dataset_path = 'dataset'
recognizer = cv2.face.LBPHFaceRecognizer_create()
faces = []
labels = []
label_map = {}
current_label = 0

for person in os.listdir(dataset_path):
    person_dir = os.path.join(dataset_path, person)
    if not os.path.isdir(person_dir):
        continue
    label_map[current_label] = person
    for img_name in os.listdir(person_dir):
        img_path = os.path.join(person_dir, img_name)
        img = Image.open(img_path).convert('L')
        img_np = np.array(img, 'uint8')
        faces.append(img_np)
        labels.append(current_label)
    current_label += 1

recognizer.train(faces, np.array(labels))
recognizer.save('trainer.yml')

# save label map
import json
with open('labels.json', 'w') as f:
    json.dump(label_map, f)

print('Training complete. Saved trainer.yml and labels.json')


### recognize_and_log.py ###

import cv2
import json
import csv
import datetime

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read('trainer.yml')

with open('labels.json', 'r') as f:
    label_map = json.load(f)

face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
cam = cv2.VideoCapture(0)

def mark_attendance(name):
    with open('attendance.csv', 'a', newline='') as f:
        writer = csv.writer(f)
        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        writer.writerow([name, now])

recognized = set()

while True:
    ret, frame = cam.read()
    if not ret:
        break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, 1.3, 5)
    for (x,y,w,h) in faces:
        face = gray[y:y+h, x:x+w]
        face = cv2.resize(face, (200,200))
        label, confidence = recognizer.predict(face)
        if confidence < 70:
            name = label_map[str(label)] if isinstance(label_map.get(str(label)), str) else label_map.get(label, 'Unknown')
            cv2.putText(frame, f"{name} ({int(confidence)})", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
            if name not in recognized:
                mark_attendance(name)
                recognized.add(name)
        else:
            cv2.putText(frame, "Unknown", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)
        cv2.rectangle(frame, (x,y), (x+w,y+h), (255,0,0), 2)
    cv2.imshow('Recognition', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cam.release()
cv2.destroyAllWindows()

