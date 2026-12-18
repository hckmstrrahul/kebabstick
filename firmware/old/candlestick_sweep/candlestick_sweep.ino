// Candlestick: slow back-and-forth sweep with a standard 180-degree SG90.
// XIAO ESP32-C3. Servo: red -> 5V, brown -> GND, orange -> D10.
// Starts by itself on power-up.

// ---- Adjust these ----
const float SECONDS_EACH_WAY = 9.2;   // larger = slower
const int   MIN_US = 700;             // one end of the sweep
const int   MAX_US = 2300;            // other end; narrow both if the servo buzzes at an end
// ----------------------

const int SERVO_PIN = D10;
const int PWM_HZ = 50;
const int PWM_BITS = 14;

void pulse(float us) {
  ledcWrite(SERVO_PIN, (uint32_t)lroundf(us * PWM_HZ * (1 << PWM_BITS) / 1000000.0f));
}

uint32_t startMs;
int lastLeg = -1;

void setup() {
  Serial.begin(115200);
  Serial.setTxTimeoutMs(0);  // never wait for a laptop that isn't there
  ledcAttach(SERVO_PIN, PWM_HZ, PWM_BITS);
  pulse((MIN_US + MAX_US) / 2.0f);  // go to the middle first
  delay(1500);
  startMs = millis();
}

void loop() {
  const uint32_t legMs = (uint32_t)(SECONDS_EACH_WAY * 1000);
  // Begin half a leg in, so the sweep starts from the middle without a jump.
  uint32_t t = (millis() - startMs + legMs / 2) % (2 * legMs);
  // Cosine easing: slows down gently before each change of direction.
  float s = 0.5f - 0.5f * cosf(PI * t / legMs);
  pulse(MIN_US + (MAX_US - MIN_US) * s);

  int leg = t / legMs;
  if (leg != lastLeg) {
    Serial.println(leg == 0 ? "sweeping up" : "sweeping back");
    lastLeg = leg;
  }
  delay(20);
}
