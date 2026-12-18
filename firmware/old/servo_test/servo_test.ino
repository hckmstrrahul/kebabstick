// SG90 test for the XIAO ESP32-C3: is it a 180-degree or a continuous servo?
// Servo: red -> 5V, brown -> GND, orange -> D10.
// Nothing moves until a command arrives over USB serial (115200 baud):
//   a number 1000..2000  hold that pulse width in microseconds
//   t                    run the test: 1500 for 3 s, 1700 for 8 s, 1500 for 3 s, 1300 for 8 s, off
//   x                    signal off
// 180-degree servo: moves a little at each step, then holds still.
// Continuous servo: keeps turning for the whole 8 s, then reverses.

const int SERVO_PIN = D10;
const int PWM_HZ = 50;
const int PWM_BITS = 14;

void pulse(int us) {
  ledcWrite(SERVO_PIN, (uint32_t)((uint64_t)us * PWM_HZ * (1 << PWM_BITS) / 1000000));
  Serial.printf("pulse %d us\n", us);
}

void off() {
  ledcWrite(SERVO_PIN, 0);
  Serial.println("signal off");
}

void runTest() {
  Serial.println("test start");
  pulse(1500); delay(3000);
  pulse(1700); delay(8000);
  pulse(1500); delay(3000);
  pulse(1300); delay(8000);
  off();
  Serial.println("test done");
}

void setup() {
  Serial.begin(115200);
  Serial.setTimeout(50);
  if (!ledcAttach(SERVO_PIN, PWM_HZ, PWM_BITS)) Serial.println("PWM attach failed");
  ledcWrite(SERVO_PIN, 0);
}

void loop() {
  if (!Serial.available()) return;
  String cmd = Serial.readStringUntil('\n');
  cmd.trim();
  if (cmd == "t") runTest();
  else if (cmd == "x") off();
  else if (cmd.length()) {
    int us = cmd.toInt();
    if (us >= 1000 && us <= 2000) pulse(us);
    else Serial.println("send 1000..2000, t or x");
  }
}
