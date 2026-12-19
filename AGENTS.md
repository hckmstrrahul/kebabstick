# Kebabstick: project context for AI agents and new contributors

Read this file first. It says what the project is, where everything lives, how each file is produced, and what has and has not been tested. `README.md` is the human introduction; the full illustrated story is at https://kebabstick.vercel.app.

## 1. What it is

A 190 mm desk sculpture of one candlestick from a stock chart: 49 printed beads on a 3 mm brass rod, turned by a small stepper motor in a ribbed base. A knob on the front sets the speed. Hold the knob at zero for 5 seconds and the candle follows a live share price over Wi-Fi ("stock mode").

- By [hckmstrrahul](https://github.com/hckmstrrahul) × [shreyarao123](https://x.com/shreyarao123), Nov–Dec 2026. Always credit it this way, as one pair of names.
- It grew out of this [interactive candlestick](https://candlestick-art-1.vercel.app/option-4.html).
- Licence: [CC BY-NC 4.0](LICENSE). Copy, print, build, change and share with credit; no commercial use and no selling of files, prints or built units without written permission. `docs/vendor/` (three.js, MIT) and `tools/x2d_template/` (Bambu Studio settings) keep their own terms.

## 2. Where things are

| You want | Go to |
|----------|-------|
| The firmware | `firmware/candlestick_stepper/candlestick_stepper.ino` (one file, settings at the top) |
| Wi-Fi template | `firmware/candlestick_stepper/secrets.example.h` (copy to `secrets.h`, which git ignores) |
| Print-ready files | `print/*.3mf` (Bambu Studio projects, Bambu Lab X2D profiles) |
| Plain meshes of every part | `models/source/*_parts.3mf` (one named object per part) |
| The script that builds the case, lid, knobs, jacket and legend base | `tools/case_wave6.py` |
| Plate layouts, filaments and slicer settings | `tools/specs/*.json`, consumed by `tools/pack3.py` |
| The website | `docs/` (static files, served as they are by Vercel) |
| The article's source | `tools/article/article.tpl` + `tools/article/build.py` → `docs/index.html` |
| Old versions | `firmware/old/`, `tools/old/`, `docs/old/` |

File names keep the older `Candlestick_` prefix. The project name is Kebabstick.

## 3. Hardware

| Part | Details |
|------|---------|
| Controller | Seeed Studio XIAO ESP32-C3 |
| Motor | 28BYJ-48, 5 V, with a ULN2003 driver board. Real gearbox ratio 63.68:1, so 4075.8 half-steps a turn |
| Knob | 10k potentiometer, 5.5 mm split shaft, 15 mm long |
| Rod | 3 mm brass, cut to 110 mm |
| Power | 5 V over the XIAO's USB-C port |

Wiring:

| From | XIAO pad |
|------|----------|
| Driver IN1, IN2, IN3, IN4 | D3, D4, D5, D10 |
| Driver + and − | 5V and GND |
| Knob, middle leg | D1 |
| Knob, outer legs | 3V3 and D2 (the firmware holds D2 low as the knob's ground) |

The four LEDs on the driver board are wired to the motor coils. They cannot be driven separately from the motor; every light effect is done by varying coil power.

Free pads: D0, D6, D7, D8, D9. D8 and D9 are also boot-strapping pins.

## 4. Firmware

Build and upload:

```sh
arduino-cli core install esp32:esp32          # tested with core 4.0.0
arduino-cli compile --upload -b esp32:esp32:XIAO_ESP32C3 -p <port> firmware/candlestick_stepper
```

It compiles without `secrets.h`; stock mode then reports "no Wi-Fi". With Wi-Fi included the sketch fills about 92% of the default app partition.

### Structure

| Piece | What it does |
|-------|--------------|
| `stepTick()` | An `esp_timer` callback. The only code that writes the coil pins. It takes steps from the signed `rpm`, runs signal twitches from `burst`, and writes per-coil power from `level[]` and `rest[]` |
| `loop()` | 100 times a second: reads the knob, runs the mode logic, ramps the speed, sets the light values. Prints one status line a second on serial (115200) |
| `netTask()` | A FreeRTOS task: joins Wi-Fi (`WiFiMulti`, up to two networks), sets the clock by NTP (IST), fetches prices |
| `knobLoose()` | Detects a knob wire that has lost contact, using the pin's pull-up and pull-down. The last speed is then held |
| `Preferences` | Remembers the knob position through a power cut |

### Modes

| Mode | Enters when | Behaviour |
|------|-------------|-----------|
| `BY_KNOB` | Power-up, or the knob is turned above zero at any time | Bottom 4% of the knob is stopped; the rest is 1 to 8 rpm, clockwise seen from above |
| `ASKING` | Knob at zero for 5 s (`HOLD_MS`) | Lights pulse while one price is fetched |
| `SIGNAL` | After asking, or when stock mode loses its price | Plays one of the signals below |
| `BY_STOCK` | A live price was found | Follows the price until the knob is turned up or the price is lost for 30 s |

To ask again, the knob must go above zero and then back to zero for 5 s.

### Signals

| Motor | Lights | Meaning |
|-------|--------|---------|
| 1 twitch (one jerk forward, about 10 degrees) | 1 sweep (one light runs across the four and back) | Price is live; stock mode starts at 2 rpm |
| 1 shake (a jerk forward and straight back) | 1 blink of all four | No Wi-Fi; stays stopped |
| 2 shakes | 2 blinks | Wi-Fi works but there is no live price, usually because the market is shut; stays stopped |

### Stock mode

- Source: `https://groww.in/v1/api/stocks_data/v1/accord_points/exchange/NSE/segment/CASH/latest_prices_ohlc/<TICKER>`. This is the address Groww's own website uses. It needs no login, is not an official API and can change or stop. The TLS certificate is not checked. Only the ticker is sent.
- `GROWW` is only the sample ticker. Change `STOCK` to any NSE ticker as written on groww.in.
- The sketch reads `ltp` (last traded price) and `lastTradeTime` (epoch seconds) from the JSON. A price is "live" if the last trade is under 180 s old (`STALE_S`).
- Every 3 s (`POLL_MS`) the price is compared with a running average of about the last minute. Above the average the candle turns clockwise, below it anticlockwise. Speed runs from 2 rpm (`STOCK_RPM`) when flat to 8 rpm at a 0.15% gap (`MOVE_FULL`).
- Each new trade also adds a push that fades in 2 s (`TICK_FULL`, `PUSH_FADE`): with the trend it speeds up, against it slows.
- `TEST_PRICES = true` replaces the fetch with made-up prices and needs no Wi-Fi. Use it to demonstrate stock mode when the market is shut (NSE trades Monday to Friday, 09:15 to 15:30 IST).

### Settings worth knowing

| Setting | Value | Note |
|---------|-------|------|
| `MAX_RPM` | 8 | 10 rpm stalled within seconds with the candle on |
| `DIM_LOW`, `DIM_HIGH` | 0.78, 0.92 | Lowest coil power at slow and fast speeds. 0.40 stalled the motor |
| `RAMP` | 3 rpm/s | Speed changes, including reversing, go through this ramp |
| `SIGNAL_GLOW` | 0.35 | All four coils are on together during blinks; keep under 0.5 |
| `REVERSE` | false | false = clockwise seen from above |

## 5. Printed parts

Printer: Bambu Lab X2D Combo, 0.4 mm nozzle. Every plate prints without supports. Each plate is one colour, except the nameplate lettering option and the legend base.

| File | Plates |
|------|--------|
| `print/Candlestick_120mm_beads_X2D.3mf` | 1 to 6: beads by colour (Bronze, Orange, Red, Blue, Yellow, Metallic Green, the last with the pedestal). 7: two gold cover rings for the pedestal |
| `print/Candlestick_stepper_case_X2D.3mf` | 1: case and lid. 2: knobs (5.5 mm, and a 6 mm spare with one dimple on the back) and six motor screws. 3: marker dots. 4: light bar (clear PETG). 5: optional jacket. 6: optional knob styles. 7: optional legend base |
| `print/Candlestick_nameplate_X2D.3mf` | One plate |

Key dimensions (revision 2 of the case):

- Case 69.2 × 70.2 × 65 mm plus a 5 mm lid; ribs all round, flat only round the knob and the light bar. Knob centre 40 mm up.
- Bead holes 3.25 mm, pedestal 3.20 mm, for a 3 mm rod.
- The lid clicks shut with a spring tab on each side; pull straight up to open.
- Two 1 mm pads inside the front wall set the potentiometer depth so 8 mm of shaft comes out.
- The motor hangs under the lid on two printed screws through its 4 mm ear holes (35 mm between centres).
- Plate 6: three knob styles (wide flutes, fine flutes, ten-sided), each for 5.5 and 6 mm shafts. Dimples on the back: 2, 3 and 4; the 6 mm ones have one more on the opposite side.
- Plate 7: the legend base, a tray with a rim that follows the ribs and a raised two-colour cheat sheet on its floor. Two versions: ribbed front (current case) and flat front (the first case, which had no front ribs).

## 6. How each file is made

Python needs `numpy`, `trimesh`, `shapely`, `manifold3d` and `matplotlib`. The legend text uses the macOS font DIN Condensed Bold. Run everything from the repository root unless noted.

| Output | Command |
|--------|---------|
| Case part meshes | `python tools/case_wave6.py OUT.3mf`, then copy to `models/source/Candlestick_wave_case_parts.3mf` |
| Case print file | `python3 tools/pack3.py tools/specs/case_stepper_spec.json` |
| Bead holes | `tools/rebore.py` (run from `tools/`), then `python3 tools/pack3.py tools/specs/beads_120mm_spec.json` |
| Fit check | `python tools/check6.py CASE_PARTS.3mf BEAD_PARTS.3mf` |
| `docs/model.glb`, `docs/parts.json` | `python tools/make_web_model7.py` |
| `docs/jacket.glb` | `python tools/make_jacket_web.py models/source/Candlestick_wave_case_parts.3mf docs/jacket.glb` |
| `docs/index.html` | `python3 tools/article/build.py`. Never edit `docs/index.html` by hand; edit `tools/article/article.tpl` |
| Article renders | `node tools/article/render.mjs OUT` (needs the `ws` package and Chrome), then `tools/article/figures.py`, then `build.py` |
| Slice test | `BambuStudio --slice 0 --outputdir <dir> --export-3mf o.3mf <file>` and read `Metadata/slice_info.config` |

Things that will trip you up:

- `tools/pack3.py` needs `tools/x2d_template/` and the profiles inside an installed Bambu Studio. The paths are in each spec.
- Do not run `tools/make_specs5.py`: it would put an older case back in the spec.
- `make_web_model5.py`, `make_web_model6.py` and `check5.py` expect a build folder that no longer exists. Use the `7` and `6` versions.
- The beads were modelled in SolidCraft (`models/Candlestick_120mm_beads.sc`, generated by `tools/cs_gen5.py`). The `.sc` model still has 3.10 mm holes; the shipped meshes were re-bored to 3.25 mm.
- On plate 7 the two trays have fixed positions and the prime tower is set in the spec (`raw`), because the X2D's second nozzle cannot reach the left 20 mm of the bed.

## 7. Website

Static site in `docs/`, deployed to Vercel (`vercel.json` serves `docs/` with clean URLs). Pushing to GitHub does not deploy; the owner deploys with the Vercel CLI.

| Page | File |
|------|------|
| Article | `docs/index.html` (generated) |
| 3D build guide | `docs/guide.html` |
| Wiring diagram and knob simulator | `docs/wiring.html` |
| Colour builder | `docs/builder.html` |
| Jacket preview | `docs/jacket.html` |
| Nameplate options | `docs/nameplate.html` |
| Early design options (historical) | `docs/colours.html` |

The firmware is pasted into the article by `build.py`, so rebuild the article after changing the sketch. The wiring page's simulator copies the knob-mode speed and light rules by hand; keep it in step.

Preview locally: `python3 -m http.server 8420 --directory docs`.

## 8. What is and is not tested

| Item | State |
|------|-------|
| First print of the case and beads | Built and running (the cover photo) |
| Knob mode, light effects, loose-knob detection | Tested on the built candle |
| 8 rpm top speed | Runs without stalling on the built candle |
| Stock mode trigger, signals, Wi-Fi join, price fetch | Tested on the built candle with the market shut |
| Stock mode following prices | Tested with `TEST_PRICES` only; not yet watched through a live trading day |
| Revision 2 case (taller, front ribs, lid tabs, pot pads, 3.25 mm holes) | Checked by boolean fit tests and slicing; not printed |
| Optional jacket for revision 2, knob styles, legend base | Sliced; not printed |

Known weak points:

- The knob's wiper contact drops out now and then on the built unit. The firmware holds the last speed when that happens.
- The Groww price address is unofficial.
- `docs/colours.html` shows early designs, not the built one.

## 9. Conventions

- Each printed part is one colour, with no filament changes inside a part.
- No fit gauges or test strips.
- Plain language in all docs; the article is written in the first person.
- Attribution lines always read `hckmstrrahul × shreyarao123`, with both names linked. Do not split them into "idea by" and "built by".
- Never commit `secrets.h` or any Wi-Fi details.
