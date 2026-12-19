// Candlestick: turning speed set by the front knob, plus a stock mode that follows a live share price.
// XIAO ESP32-C3 + ULN2003 board + 28BYJ-48 (5 V) + 10k potentiometer.
//   ULN2003  IN1 -> D3   IN2 -> D4   IN3 -> D5   IN4 -> D10   + -> 5V   - -> GND
//   Knob     outer leg -> 3V3   middle leg -> D1   other outer leg -> D2
//            (D2 is held at 0 V as the knob's ground, so no wires share a pad. GND works too.)
// Knob fully down = stopped.
//
// Stock mode: hold the knob at zero for 5 seconds. The board answers with a signal:
//   1 twitch (a jerk forward), 1 sweep (one light runs across and back)   price is live: stock mode starts, slowly
//   1 shake (a jerk forward and back), 1 blink                            no Wi-Fi: stays stopped
//   2 shakes, 2 blinks                                                    Wi-Fi but no live price (market shut): stays stopped
// In stock mode the candle turns clockwise (seen from above, the same way as knob mode) while the price is
// above its last-minute average and anticlockwise while it is below, faster for bigger moves. Every new trade also gives a short push:
// with the trend it speeds up for a couple of seconds, against the trend it slows. Turning the knob up takes over at once.
// To ask again, turn the knob up, then hold it at zero for 5 seconds.
// Wi-Fi names and passwords go in secrets.h (copy secrets.example.h).
//
// Lights: the four LEDs on the driver board are wired to the motor coils, so they always
// show the coil pulses. The effects work around that:
//   turning        the coil pulses are too fast to see, so a slow wave of coil power runs on top:
//                  a bright spot travels across the four lights, faster as the speed goes up,
//                  and the other way when the candle turns the other way
//   knob touched   a short, soft flare (in stock mode: each time the price changes)
//   stopped        all four fade softly in and out together (no chase), too weak to move the motor

#include "driver/gpio.h"
#include "esp_timer.h"
#include <Preferences.h>
#include <WiFi.h>
#include <WiFiMulti.h>
#include <WiFiClientSecure.h>
#include <HTTPClient.h>
#include <time.h>
#if __has_include("secrets.h")
#include "secrets.h"
#endif
#ifndef WIFI1_NAME
#define WIFI1_NAME ""
#define WIFI1_PASS ""
#endif
#ifndef WIFI2_NAME
#define WIFI2_NAME ""
#define WIFI2_PASS ""
#endif

// ---- Adjust these ----
const float MIN_RPM = 1.0;
const float MAX_RPM = 8.0;       // 8 runs without stalling (Dec 20). With the candle on, 10 rpm stalled after a few seconds (Dec 17)
const bool  REVERSE = false;     // false = clockwise seen from above in knob mode, and for a rising price
const float DIM_LOW = 0.78;      // lowest coil power at MIN_RPM, 0..1. 0.40 stalled; 0.92 is proven
const float DIM_HIGH = 0.92;     // and from half knob up. Raise these if the motor stalls; 1.0 = no chase
const float RAMP = 3.0;          // speed change, rpm per second. Lower = gentler, less likely to slip
const float FILL = 0.30;         // moving glow in the resting coils at MIN_RPM, makes the slow chase visible; gone from half knob up
const float CHASE_MIN = 0.3;     // bright-spot laps per second at MIN_RPM
const float CHASE_MAX = 5.0;     // and at MAX_RPM; stays slow at the low end, then climbs
const float IDLE_GLOW = 0.04;    // stopped-glow brightness. Keep at 0.05 or less; 0 = dark when stopped

const char* STOCK = "GROWW";     // NSE ticker, as written on groww.in
const float STOCK_RPM = 2.0;     // speed while the price is flat
const float MOVE_FULL = 0.15;    // price move against its last-minute average, in %, that gives MAX_RPM. Lower = livelier
const float MOVE_DEAD = 0.01;    // moves smaller than this keep the direction
const float TICK_FULL = 0.05;    // a jump between two prices, in %, that gives a full-size push. Lower = livelier
const float PUSH_FADE = 2.0;     // seconds for a push to fade
const uint32_t HOLD_MS = 5000;   // knob at zero this long asks for stock mode
const uint32_t POLL_MS = 3000;   // new price this often
const uint32_t STALE_S = 180;    // a last trade older than this means the market is shut
const uint32_t LOST_MS = 30000;  // in stock mode, no live price for this long = stop
const int   TWITCH = 113;        // signal twitch in half steps, about 10 degrees
const float SIGNAL_GLOW = 0.35;  // signal light brightness. All four coils are on together, so keep it under 0.5
const bool  TEST_PRICES = false; // true = made-up prices and no Wi-Fi needed, to try stock mode with the market shut
// ----------------------

const int COIL[4] = {D3, D4, D5, D10};
const int KNOB = D1;
const int KNOB_GND = D2;             // the 10k knob only draws about 0.3 mA
const float STEPS_PER_REV = 4075.8;   // half steps, real 63.68:1 gearbox
const uint8_t SEQ[8] = {0b0001, 0b0011, 0b0010, 0b0110, 0b0100, 0b1100, 0b1000, 0b1001};

const int PWM_HZ = 20000, PWM_BITS = 10, FULL = 1023;

float knob = 0, target = 0, flare = 0, settled = 0, chase = 0;   // chase = bright-spot position 0..1
volatile float rpm = 0;                                          // signed: below zero turns the other way
volatile float level[4] = {0, 0, 0, 0}, rest[4] = {0, 0, 0, 0};  // per-coil power when on and when resting
volatile int burst = 0;                                          // signal twitch: half steps still to do, signed
uint32_t lastRead = 0, lastPrint = 0;

// ---- Motor steps. A timer does these, so fetching a price never makes the candle stutter. ----
// Nothing else writes to the coil pins: the rest of the code only sets rpm, burst, level and rest.
esp_timer_handle_t stepTimer;
void stepTick(void*) {
  static int phase = 0;
  static int64_t due = 0;
  static uint32_t last[4] = {9999, 9999, 9999, 9999};
  float r = rpm;
  int d = 0;
  uint32_t gap = 5000;                                   // stopped: only the lights are refreshed
  bool twitch = burst != 0;
  if (twitch) { d = burst > 0 ? 1 : -1; burst -= d; gap = 2900; }            // about 5 rpm
  else if (fabsf(r) > 0.05f) { d = r > 0 ? 1 : -1; gap = min(50000.0f, 60.0e6f / (fabsf(r) * STEPS_PER_REV)); }
  uint8_t m = 0;
  if (d) { phase = (phase + (REVERSE ? -d : d)) & 7; m = SEQ[phase]; }
  for (int i = 0; i < 4; i++) {
    uint32_t v = (uint32_t)(FULL * (((m >> i) & 1) ? (twitch ? 1.0f : level[i]) : rest[i]));
    if (v != last[i]) { last[i] = v; ledcWrite(COIL[i], v); }
  }
  int64_t now = esp_timer_get_time();
  due = max(due + gap, now + 100);
  esp_timer_start_once(stepTimer, due - now);
}

void updateChase() {             // 100 times a second
  float a = fabsf(rpm), s = constrain((a - MIN_RPM) / (MAX_RPM - MIN_RPM), 0.0f, 1.0f);
  chase += (rpm < 0 ? -1 : 1) * (CHASE_MIN + (CHASE_MAX - CHASE_MIN) * s * s) * 0.01f;
  chase -= floorf(chase);
  float low = max(0.0f, 1 - 4 * s * s);      // 1 at MIN_RPM, 0 from half knob up
  float dim = DIM_HIGH + (DIM_LOW - DIM_HIGH) * low;
  for (int i = 0; i < 4; i++) {
    float w = 0.5f + 0.5f * cosf(6.2832f * (chase - i * 0.25f));
    level[i] = dim + (1.0f - dim) * max(w * w, 0.4f * flare);
    rest[i] = FILL * low * w * w;
  }
}
void allLights(float v) { for (int i = 0; i < 4; i++) rest[i] = v; }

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

// ---- Wi-Fi and prices. This runs as its own task, beside the knob and the motor. ----
WiFiMulti nets;
volatile bool fetchNow = false, polling = false, gotOk = false;
volatile float gotPrice = 0;
volatile uint32_t gotTrade = 0, gotCount = 0;      // gotCount goes up once for every answer, good or bad

bool online() { return TEST_PRICES || WiFi.status() == WL_CONNECTED; }
bool live() {                                      // a real price, traded in the last few minutes
  time_t now = time(nullptr);
  return gotOk && now > 1700000000 && (uint32_t)now - gotTrade < STALE_S;
}

void fetchPrice() {
  static WiFiClientSecure web;
  static HTTPClient http;
  bool ok = false;
  float price = 0;
  uint32_t trade = 0;
  if (TEST_PRICES) {                               // a slow swing of 0.2% with small jumps on top
    float t = millis() / 1000.0f;
    static float walk = 0;
    walk = constrain(walk + random(-8, 9) * 0.01f, -0.4f, 0.4f);                    // jumps of up to 0.03%, like real trades
    price = roundf((240.0f * (1 + 0.0015f * sinf(t / 25.0f)) + walk) * 100) / 100;
    trade = time(nullptr); ok = true;
  } else {
    web.setInsecure();                             // the price is public; the site's certificate is not checked
    http.setReuse(true);
    http.setConnectTimeout(4000);
    http.setTimeout(4000);
    http.setUserAgent("Mozilla/5.0");
    if (http.begin(web, String("https://groww.in/v1/api/stocks_data/v1/accord_points/exchange/NSE/segment/CASH/latest_prices_ohlc/") + STOCK)) {
      if (http.GET() == 200) {
        String s = http.getString();
        int a = s.indexOf("\"ltp\":"), b = s.indexOf("\"lastTradeTime\":");
        if (a >= 0 && b >= 0) {
          price = s.substring(a + 6).toFloat();
          trade = strtoul(s.c_str() + b + 16, nullptr, 10);
          ok = price > 0;
        }
      }
      http.end();
    }
  }
  gotPrice = price; gotTrade = trade; gotOk = ok;
  gotCount = gotCount + 1;
}

void netTask(void*) {
  uint32_t lastJoin = 0, lastFetch = 0;
  bool clock = false;
  if (TEST_PRICES) { struct timeval tv = {1800000000, 0}; settimeofday(&tv, nullptr); }
  else {
    WiFi.mode(WIFI_STA);
    if (strlen(WIFI1_NAME)) nets.addAP(WIFI1_NAME, WIFI1_PASS);
    if (strlen(WIFI2_NAME)) nets.addAP(WIFI2_NAME, WIFI2_PASS);
  }
  for (;;) {
    uint32_t ms = millis();
    if (!online() && (lastJoin == 0 || ms - lastJoin > 15000)) { nets.run(6000); lastJoin = millis(); }
    if (online() && !clock && !TEST_PRICES) { configTime(19800, 0, "pool.ntp.org", "time.google.com"); clock = true; }
    if (online() && (fetchNow || (polling && millis() - lastFetch >= POLL_MS))) {
      fetchNow = false;
      lastFetch = millis();
      fetchPrice();
    }
    vTaskDelay(pdMS_TO_TICKS(50));
  }
}

// ---- Modes ----
enum Mode { BY_KNOB, ASKING, SIGNAL, BY_STOCK };
enum Sig { S_START, S_NO_WIFI, S_NO_PRICE };
Mode mode = BY_KNOB;
Sig sig = S_START;
bool armed = true, sigRunning = false;
int sigStage = 0;
uint32_t zeroSince = 0, modeAt = 0, sigAt = 0, lastGood = 0, seen = 0;
float avg = 0, movePct = 0, lastPrice = 0, push = 0, stockDir = 1;

void startSignal(int s) { sig = (Sig)s; mode = SIGNAL; polling = false; sigRunning = false; sigStage = 0; }

// Twitches first, 450 ms apart, then the lights. Returns true when it is over.
bool runSignal(uint32_t t) {
  int n = sig == S_START ? 1 : sig == S_NO_WIFI ? 2 : 4;
  if (sigStage < n && t >= (uint32_t)sigStage * 450) { burst = (sigStage & 1) ? -TWITCH : TWITCH; sigStage++; }
  if (t < (uint32_t)n * 450) { allLights(0); return false; }
  uint32_t l = t - n * 450;
  if (sig != S_START) {                                                        // one blink for no Wi-Fi, two for no price
    uint32_t end = sig == S_NO_WIFI ? 800 : 1600;
    allLights((l / 400) % 2 == 0 && l < end ? SIGNAL_GLOW : 0);
    return l >= end;
  }
  int i = l / 120, on = i < 4 ? i : 7 - i;                                     // start: one light runs across and back
  for (int k = 0; k < 4; k++) rest[k] = (i < 8 && k == on) ? SIGNAL_GLOW : 0;
  return i >= 8;
}

void newPrice() {                // stock mode, once for every answer
  if (!live()) return;
  float p = gotPrice;
  lastGood = millis();
  if (avg <= 0) avg = lastPrice = p;
  avg += (p - avg) * (POLL_MS / 60000.0f);               // average of about the last minute
  movePct = (p - avg) / avg * 100;
  if (p != lastPrice) {                                  // a new trade: flare, and a push that fades
    flare = 0.6f;
    push = constrain(push + (p - lastPrice) / lastPrice * 100 / TICK_FULL, -1.0f, 1.0f);
    lastPrice = p;
  }
  if (fabsf(movePct) >= MOVE_DEAD) stockDir = movePct > 0 ? 1 : -1;
}
float stockSpeed() {             // 100 times a second. Direction from the trend; speed from the trend plus the latest pushes
  push *= 1 - 0.01f / PUSH_FADE;
  float a = min(1.0f, fabsf(movePct) / MOVE_FULL) + stockDir * push;      // a tick with the trend speeds it up, one against slows it
  return stockDir * max(MIN_RPM, STOCK_RPM + (MAX_RPM - STOCK_RPM) * min(1.0f, a));
}

void setup() {
  for (int i = 0; i < 4; i++) { ledcAttach(COIL[i], PWM_HZ, PWM_BITS); ledcWrite(COIL[i], 0); }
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
  esp_timer_create_args_t a = {};
  a.callback = stepTick;
  a.name = "step";
  esp_timer_create(&a, &stepTimer);
  esp_timer_start_once(stepTimer, 5000);
  if (TEST_PRICES || strlen(WIFI1_NAME) || strlen(WIFI2_NAME)) xTaskCreate(netTask, "net", 12288, nullptr, 1, nullptr);
}

void loop() {
  uint32_t ms = millis();
  if (ms - lastRead >= 10) {     // 100 times a second: read the knob, pick the speed, ease towards it
    lastRead = ms;
    loose = knobLoose();
    if (!loose) knob += (analogRead(KNOB) - knob) * 0.08f;   // loose wire: keep the last speed
    if (fabsf(knob - still) > 60) { still = knob; stillSince = ms; }
    if (!loose && ms - stillSince > 5000 && fabsf(knob - saved) > 100) { saved = knob; mem.putFloat("knob", saved); }
    float k = constrain(knob / 4000.0f, 0.0f, 1.0f);
    bool up = k >= (mode == BY_KNOB ? 0.04f : 0.06f);
    if (up) {                    // the knob always wins
      if (mode != BY_KNOB) { mode = BY_KNOB; polling = false; burst = 0; }
      armed = true;
      zeroSince = ms;
    }
    float r = rpm;
    switch (mode) {
      case BY_KNOB:
        target = k < 0.04f ? 0 : MIN_RPM + (MAX_RPM - MIN_RPM) * (k - 0.04f) / 0.96f;
        if (!up && armed && r == 0 && ms - zeroSince >= HOLD_MS) {   // also with a loose knob wire, as long as it last read zero
          armed = false; mode = ASKING; modeAt = ms; seen = gotCount;
          if (online()) fetchNow = true;
        }
        break;
      case ASKING:               // waiting for one fresh answer
        target = 0;
        if (!online()) startSignal(S_NO_WIFI);
        else if (gotCount != seen) startSignal(live() ? S_START : S_NO_PRICE);
        else if (ms - modeAt > 9000) startSignal(S_NO_PRICE);
        break;
      case SIGNAL:
        target = 0;
        break;
      case BY_STOCK:
        if (gotCount != seen) { seen = gotCount; newPrice(); }
        target = stockSpeed();
        if (ms - lastGood > LOST_MS) startSignal(online() ? S_NO_PRICE : S_NO_WIFI);
        break;
    }
    r += constrain(target - r, -RAMP * 0.01f, RAMP * 0.01f);
    if (target == 0 && fabsf(r) < MIN_RPM) r = 0;
    rpm = r;
    if (fabsf(knob - settled) > 200) { settled = knob; flare = 1.0f; }   // the knob really moved
    flare *= 0.96f;                                                     // gone in about a second
    if (r != 0) updateChase();   // (never both: the step timer could show the chase for an instant in between)
    else {                       // stopped: the lights are free
      float w = 0.5f + 0.5f * sinf(ms * 0.0022f);
      if (mode == ASKING) { w = 0.5f + 0.5f * sinf(ms * 0.02f); allLights(0.12f * w); }      // quick pulse: thinking
      else if (mode == SIGNAL) {
        if (!sigRunning) { sigRunning = true; sigAt = ms; }
        if (runSignal(ms - sigAt)) {
          if (sig == S_START) { mode = BY_STOCK; polling = true; avg = lastPrice = gotPrice; movePct = 0; push = 0; stockDir = 1; lastGood = ms; seen = gotCount; }
          else mode = BY_KNOB;   // stays stopped until the knob is turned
        }
      }
      else allLights(IDLE_GLOW * w * w * w);
    }
  }
  if (ms - lastPrint >= 1000) {
    lastPrint = ms;
    const char* names[] = {"knob", "asking", "signal", "stock"};
    Serial.printf("knob %4d  speed %+.1f rpm  pulls %4d %4d  mode %s  wifi %s  price %.2f  move %+.3f%%%s\n", (int)knob, (float)rpm, pullLow, pullHigh,
                  names[mode], online() ? "yes" : "no", (float)gotPrice, movePct, loose ? "  NO KNOB CONTACT, holding" : "");
  }
}
