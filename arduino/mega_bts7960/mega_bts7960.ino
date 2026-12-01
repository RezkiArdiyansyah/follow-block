// Pin BTS7960: motor kiri 5/6 dan motor kanan 8/9
const int LEFT_RPWM = 5, LEFT_LPWM = 6;
const int RIGHT_RPWM = 8, RIGHT_LPWM = 9;

// Hentikan motor jika tidak menerima perintah selama 500 ms
const unsigned long TIMEOUT_MS = 500;
unsigned long lastCommandTime = 0;

// Atur arah motor: nilai positif maju, negatif mundur, nol berhenti
void setMotor(int speed, int rpwm, int lpwm) {
  speed = constrain(speed, -255, 255);
  analogWrite(rpwm, speed > 0 ? speed : 0);
  analogWrite(lpwm, speed < 0 ? -speed : 0);
}

// Siapkan pin motor dan komunikasi serial
void setup() {
  pinMode(LEFT_RPWM, OUTPUT);
  pinMode(LEFT_LPWM, OUTPUT);
  pinMode(RIGHT_RPWM, OUTPUT);
  pinMode(RIGHT_LPWM, OUTPUT);
  Serial.begin(115200);
  Serial.setTimeout(50);
  setMotor(0, LEFT_RPWM, LEFT_LPWM);
  setMotor(0, RIGHT_RPWM, RIGHT_LPWM);
}

// Baca perintah "kiri,kanan" dan kendalikan motor
void loop() {
  if (Serial.available()) {
    String command = Serial.readStringUntil('\n');
    int separator = command.indexOf(',');

    if (separator > 0) {
      int left = command.substring(0, separator).toInt();
      int right = command.substring(separator + 1).toInt();
      setMotor(left, LEFT_RPWM, LEFT_LPWM);
      setMotor(right, RIGHT_RPWM, RIGHT_LPWM);
      lastCommandTime = millis();
    }
  }

  // Berhenti jika komunikasi serial terputus
  if (millis() - lastCommandTime > TIMEOUT_MS) {
    setMotor(0, LEFT_RPWM, LEFT_LPWM);
    setMotor(0, RIGHT_RPWM, RIGHT_LPWM);
  }
}
