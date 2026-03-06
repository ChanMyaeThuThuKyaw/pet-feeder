import cv2
import numpy as np
import tensorflow.keras as keras
import serial
import time

# connect Arduino
arduino = serial.Serial('COM3',9600)

# load model
model = keras.models.load_model('keras_model.h5')

# load labels
labels = open('labels.txt','r').read().splitlines()

# ESP32 camera stream
camera_url = "http://192.168.1.100:81/stream"

cap = cv2.VideoCapture(camera_url)

last_feed = 0
cooldown = 30

while True:

    ret, frame = cap.read()

    if not ret:
        continue

    img = cv2.resize(frame,(224,224))
    img = img.astype(np.float32)/255
    img = np.expand_dims(img,axis=0)

    prediction = model.predict(img)

    class_index = np.argmax(prediction)
    label = labels[class_index]

    print(label)

    current = time.time()

    if current-last_feed > cooldown:

        if "Dog" in label:
            print("Dog detected")
            arduino.write(b'dog\n')
            last_feed = current

        elif "Cat" in label:
            print("Cat detected")
            arduino.write(b'cat\n')
            last_feed = current

    cv2.imshow("Pet Detection",frame)

    if cv2.waitKey(1)==27:
        break