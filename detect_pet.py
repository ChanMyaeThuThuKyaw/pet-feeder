import cv2
import numpy as np
import tensorflow as tf
import keras
import serial
import time
import requests

# Configuration
USER_KEY = "YOUR_USER_KEY" # this is from push over website
API_TOKEN = "YOUR_API_TOKEN" # this is from push over website too


def send_notification(message):
    url = "https://api.pushover.net/1/messages.json"
    data = {"token": API_TOKEN, "user": USER_KEY, "message": message, "title": "Pet Feeder Alert 🐾"}
    try:
        requests.post(url, data=data)
    except:
        print("Notification Error")


class FixedDepthwiseConv2D(keras.layers.DepthwiseConv2D):
    def __init__(self, **kwargs):
        if 'groups' in kwargs: kwargs.pop('groups')
        super().__init__(**kwargs)


# --- Connections ---
try:
    arduino = serial.Serial('/dev/cu.usbserial-130', 9600, timeout=1)
    print("Arduino Connected.")
except:
    arduino = None

model = keras.models.load_model('keras_model.h5', custom_objects={'DepthwiseConv2D': FixedDepthwiseConv2D},
                                compile=False)
labels = [line.strip() for line in open('labels.txt', 'r').readlines()]

cap = cv2.VideoCapture(0)

# Variables for logic
last_feed_time = 0
cooldown = 20
detection_start_time = 0
is_detecting = False
is_waiting_to_notify = False
pending_label = ""

print("System Running... Waiting for 3 seconds of 99% confidence.")

while True:
    ret, frame = cap.read()
    if not ret: continue

    img = cv2.resize(frame, (224, 224))
    img = np.asarray(img, dtype=np.float32).reshape(1, 224, 224, 3)
    img = (img / 127.5) - 1

    prediction = model.predict(img, verbose=0)
    class_index = np.argmax(prediction)
    confidence = prediction[0][class_index]
    label = labels[class_index]

    current_time = time.time()

    if ("Dog" in label or "Cat" in label) and confidence >= 0.99:
        if not is_detecting:
            detection_start_time = current_time
            is_detecting = True

        elapsed = current_time - detection_start_time
        remaining = max(0, 3 - int(elapsed))

        cv2.putText(frame, f"Verifying {label}: {remaining}s...", (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

        if elapsed >= 3 and (current_time - last_feed_time > cooldown):
            print(f"Action: 3s threshold met. Feeding {label}!")
            cmd = "dog\n" if "Dog" in label else "cat\n"
            if arduino: arduino.write(cmd.encode())

            last_feed_time = current_time
            is_waiting_to_notify = True
            pending_label = label
            is_detecting = False  # Reset detecting state after feed
    else:
        is_detecting = False
        cv2.putText(frame, "Scanning...", (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 1)

    if is_waiting_to_notify and (current_time - last_feed_time >= 8):
        clean_name = pending_label.split()[-1]
        send_notification(f"Your {clean_name} has been fed successfully! 🐕🐈")
        is_waiting_to_notify = False

    cv2.imshow("High-Speed Pet Feeder", frame)
    if cv2.waitKey(1) == 27: break

if arduino: arduino.close()
cap.release()
cv2.destroyAllWindows()