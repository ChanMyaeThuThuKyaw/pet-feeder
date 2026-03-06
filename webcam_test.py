import cv2

cap = cv2.VideoCapture(0)

# new

print("System Started.")
print("Press 's' to simulate scanning.")
print("Press 'q' to quit.")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    cv2.imshow('Camera', frame)

    key = cv2.waitKey(0) & 0xFF

    if key == ord('s'):
        print("Action: Scanning object detected!")

    elif key == ord('q'):
        print("Action: System Quitting.")
        break
    elif key == 27:
        break

cap.release()
cv2.destroyAllWindows()