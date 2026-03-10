#include <Servo.h>

Servo dogServo;
Servo catServo;

const int dogServoPin = 9;
const int catServoPin = 10;

String inputString = "";
bool stringComplete = false;

void setup() {
  Serial.begin(9600);

  dogServo.attach(dogServoPin);
  catServo.attach(catServoPin);

  dogServo.write(0);
  catServo.write(0);

  inputString.reserve(200);
  Serial.println("Dual Pet Feeder Ready. Waiting for AI commands...");
}

void loop() {
  if (stringComplete) {
    inputString.trim();

    if (inputString == "dog") {
      Serial.println("Action: Feeding Dog...");
      feedPet(dogServo);
    }
    else if (inputString == "cat") {
      Serial.println("Action: Feeding Cat...");
      feedPet(catServo);
    }

    inputString = "";
    stringComplete = false;
  }
}

void feedPet(Servo &specificServo) {
  specificServo.write(90);
  delay(1000);
  specificServo.write(0);
  delay(500);
}

void serialEvent() {
  while (Serial.available()) {
    char inChar = (char)Serial.read();
    inputString += inChar;
    if (inChar == '\n') {
      stringComplete = true;
    }
  }
}