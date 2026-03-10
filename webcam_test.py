import cv2
import numpy as np
import tensorflow as tf

# ၁။ Error တွေကို ကျော်ဖို့ Custom Layer ကို Legacy ပုံစံ ပြန်ပြင်မယ်
from tensorflow.keras.layers import DepthwiseConv2D

class FixedDepthwiseConv2D(DepthwiseConv2D):
    def __init__(self, **kwargs):
        if 'groups' in kwargs:
            kwargs.pop('groups')
        super().__init__(**kwargs)

# ၂။ Model Load လုပ်တဲ့နေရာမှာ argument တွေကို ပိုစစ်ဆေးမယ်
model = tf.keras.models.load_model(
    "keras_model.h5",
    custom_objects={'DepthwiseConv2D': FixedDepthwiseConv2D},
    compile=False
)
class_names = open("labels.txt", "r").readlines()

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret: break

    # ၃။ Image processing (Teachable Machine standard)
    img = cv2.resize(frame, (224, 224), interpolation=cv2.INTER_AREA)
    img = np.asarray(img, dtype=np.float32).reshape(1, 224, 224, 3)
    img = (img / 127.5) - 1

    # ၄။ Prediction
    prediction = model.predict(img, verbose=0)
    index = np.argmax(prediction)
    label = class_names[index].strip()
    conf = prediction[0][index]

    # Screen ပေါ်မှာ ပြမယ်
    display_text = f"{label}: {int(conf*100)}%"
    cv2.putText(frame, display_text, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow('Pet Detector', frame)

    if cv2.waitKey(1) & 0xFF == ord('q'): break

cap.release()
cv2.destroyAllWindows()