
import cv2
import numpy as np
from tflite_runtime.interpreter import Interpreter

# Load TFLite model
interpreter = Interpreter(model_path="detect.tflite")
interpreter.allocate_tensors()

input_details = interpreter.get_input_details()
output_details = interpreter.get_output_details()

# Load camera
cap = cv2.VideoCapture(0)

def detect_objects(frame):
    img = cv2.resize(frame, (300, 300))
    input_data = np.expand_dims(img, axis=0)
    interpreter.set_tensor(input_details[0]['index'], input_data)
    interpreter.invoke()

    boxes = interpreter.get_tensor(output_details[0]['index'])[0]
    classes = interpreter.get_tensor(output_details[1]['index'])[0]
    scores = interpreter.get_tensor(output_details[2]['index'])[0]

    return boxes, classes, scores

while True:
    ret, frame = cap.read()
    if not ret:
        break

    boxes, classes, scores = detect_objects(frame)

    for i in range(len(scores)):
        if scores[i] > 0.5:
            y1, x1, y2, x2 = boxes[i]
            h, w, _ = frame.shape
            cv2.rectangle(frame,
                          (int(x1 * w), int(y1 * h)),
                          (int(x2 * w), int(y2 * h)),
                          (255, 0, 0), 2)
            cv2.putText(frame, f"Obj {int(classes[i])}",
                        (int(x1 * w), int(y1 * h) - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 2)

    cv2.imshow("Object Detection", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
