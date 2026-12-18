// Candlestick: continuous one-way turning, speed set by the front knob.
// XIAO ESP32-C3 + ULN2003 board + 28BYJ-48 (5 V) + 10k potentiometer.
//   ULN2003  IN1 -> D3   IN2 -> D4   IN3 -> D5   IN4 -> D10   + -> 5V   - -> GND
//   Knob     outer leg -> 3V3   middle leg -> D1   other outer leg -> D2
//            (D2 is held at 0 V as the knob's ground, so no wires share a pad. GND works too.)
// Knob fully down = stopped.
//
// Lights: the four LEDs on the driver board are wired to the motor coils, so they always
// show the coil pulses. The effects work around that:
//   turning        the coil pulses are too fast to see, so a slow wave of coil power runs on top:
//                  a bright spot travels across the four lights, faster as the knob goes up
//   knob touched   a short, soft flare
//   stopped        all four fade softly in and out together (no chase), too weak to move the motor

#include "driver/gpio.h"
#include <Preferences.h>

// ---- Adjust these ----
const float MIN_RPM = 1.0;
const float MAX_RPM = 7.0;       // with the candle on, 10 rpm stalled after a few seconds (Dec 17)
const bool  REVERSE = false;     // turn the other way
const float DIM_LOW = 0.78;      // lowest coil power at MIN_RPM, 0..1. 0.40 stalled; 0.92 is proven
const float DIM_HIGH = 0.92;     // and from half knob up. Raise these if the motor stalls; 1.0 = no chase
const float RAMP = 3.0;          // speed change, rpm per second. Lower = gentler, less likely to slip
const float FILL = 0.30;         // moving glow in the resting coils at MIN_RPM, makes the slow chase visible; gone from half knob up
const float CHASE_MIN = 0.3;     // bright-spot laps per second at MIN_RPM
const float CHASE_MAX = 5.0;     // and at MAX_RPM; stays slow at the low end, then climbs
const float IDLE_GLOW = 0.04;    // stopped-glow brightness. Keep at 0.05 or less; 0 = dark when stopped
// ----------------------

const int COIL[4] = {D3, D4, D5, D10};
const int KNOB = D1;
const int KNOB_GND = D2;             // the 10k knob only draws about 0.3 mA
const float STEPS_PER_REV = 4075.8;   // half steps, real 63.68:1 gearbox
const uint8_t SEQ[8] = {0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001};

const int PWM_HZ = 20000, PWM_BITS = 10, FULL = 1023;

float knob = 0, target = 0, rpm = 0, flare = 0, settled = 0;
float level[4] = {0, 0, 0, 0}, rest[4] = {0, 0, 0, 0}, chase = 0;   // per-coil power when on and when resting, bright-spot position 0..1
int phase = 0;
uint32_t lastStep = 0, lastRead = 0, lastPrint = 0;

void coils(uint8_t m) {
  for (int i = 0; i < 4; i++) ledcWrite(COIL[i], ((m >> i) & 1) ? (uint32_t)(FULL * level[i]) : (uint32_t)(FULL * rest[i]));
}

void updateChase() {             // 100 times a second
  float s = constrain((rpm - MIN_RPM) / (MAX_RPM - MIN_RPM), 0.0f, 1.0f);
  chase += (CHASE_MIN + (CHASE_MAX - CHASE_MIN) * s * s) * 0.01f;
  if (chase >= 1) chase -= 1;
  float low = max(0.0f, 1 - 4 * s * s);      // 1 at MIN_RPM, 0 from half knob up
  float dim = DIM_HIGH + (DIM_LOW - DIM_HIGH) * low;
  for (int i = 0; i < 4; i++) {
    float w = 0.5f + 0.5f * cosf(6.2832f * (chase - i * 0.25f));
    level[i] = dim + (1.0f - dim) * max(w * w, 0.4f * flare);
    rest[i] = FILL * low * w * w;
  }
}

// The knob pulls its pin firmly to one value. If the middle wire is loose, the pin instead follows
// the chip's own weak pull-down and pull-up, so the two readings come out far apart.
int pullLow = 0, pullHigh = 0;
bool loose = false;
Preferences mem;                     // remembers the knob position through a power cut
float saved = 0, still = 0;
uint32_t stillSince = 0;
bool knobLoose() {
  gpio_num_t p = (gpio_num_t)digitalPinToGPIONumber(KNOB);
  gpio_set_pull_mode(p, GPIO_PULLDOWN_ONLY); delayMicroseconds(60); pullLow = analogRead(KNOB);
  gpio_set_pull_mode(p, GPIO_PULLUP_ONLY);   delayMicroseconds(60); pullHigh = analogRead(KNOB);
  gpio_set_pull_mode(p, GPIO_FLOATING);      delayMicroseconds(60);
  return pullHigh - pullLow > 1500;
}

void idleGlow(uint32_t ms) {
  for (int i = 0; i < 4; i++) {
    float w = 0.5f + 0.5f * sinf(ms * 0.0022f);
    ledcWrite(COIL[i], (uint32_t)(FULL * IDLE_GLOW * w * w * w));
  }
}

void setup() {
  for (int i = 0; i < 4; i++) ledcAttach(COIL[i], PWM_HZ, PWM_BITS);
  coils(0);
  pinMode(KNOB_GND, OUTPUT);
  digitalWrite(KNOB_GND, LOW);
  delay(5);
  Serial.begin(115200);
  Serial.setTxTimeoutMs(0);      // never wait for a laptop that isn't there
  analogReadResolution(12);
  analogRead(KNOB);
  loose = knobLoose();
  mem.begin("candle");
  saved = mem.getFloat("knob", 0);
  knob = settled = still = loose ? saved : analogRead(KNOB);      // no contact at power-up: use the last position
}

void loop() {
  uint32_t ms = millis();
  if (ms - lastRead >= 10) {     // 100 times a second: read the knob, ease the speed
    lastRead = ms;
    loose = knobLoose();
    if (!loose) knob += (analogRead(KNOB) - knob) * 0.08f;   // loose wire: keep the last speed
    if (fabsf(knob - still) > 60) { still = knob; stillSince = ms; }
    if (!loose && ms - stillSince > 5000 && fabsf(knob - saved) > 100) { saved = knob; mem.putFloat("knob", saved); }
    float k = constrain(knob / 4000.0f, 0.0f, 1.0f);
    target = k < 0.04f ? 0 : MIN_RPM + (MAX_RPM - MIN_RPM) * (k - 0.04f) / 0.96f;
    rpm += constrain(target - rpm, -RAMP * 0.01f, RAMP * 0.01f);
    if (fabsf(knob - settled) > 200) { settled = knob; flare = 1.0f; }   // the knob really moved
    flare *= 0.96f;                                                     // gone in about a second
    updateChase();
    if (target == 0 && rpm < MIN_RPM) { rpm = 0; idleGlow(ms); }
  }
  if (rpm > 0.05f) {
    uint32_t gap = (uint32_t)(60.0e6f / (rpm * STEPS_PER_REV)), now = micros();
    if (now - lastStep >= gap) {
      lastStep = now;
      phase = (phase + (REVERSE ? 7 : 1)) & 7;
      coils(SEQ[phase]);
    }
  }
  if (ms - lastPrint >= 1000) { lastPrint = ms; Serial.printf("knob %4d  speed %.1f rpm  pulls %4d %4d%s\n", (int)knob, rpm, pullLow, pullHigh, loose ? "  NO KNOB CONTACT, holding" : ""); }
}
