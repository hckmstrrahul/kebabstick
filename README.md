<div align="center">

# Kebabstick

A trading-chart candle, rebuilt as 49 printed beads on a brass rod and turned slowly by a small motor.

[![Read the build article](https://img.shields.io/badge/Read-the_build_article-10231b?style=for-the-badge)](https://kebabstick.vercel.app)
[![Stars](https://img.shields.io/github/stars/hckmstrrahul/kebabstick?style=for-the-badge)](https://github.com/hckmstrrahul/kebabstick/stargazers)

<img src="docs/media/kebabstick-photo.jpg" width="420" alt="The finished Kebabstick held in a hand: a stack of red, green, orange, blue, yellow and bronze beads above a dark green ribbed box with a gold band, a silver knob and a bronze nameplate">

</div>

## What is this?

Kebabstick is a 190 mm desk sculpture of one candlestick from a stock chart. Each bead stands for part of the chart: the body, the wicks, buy and sell volume, and indicators such as moving averages. A stepper motor in the base turns the candle at 1 to 8 rpm, and a knob on the front sets the speed. Hold the knob at zero for 5 seconds and it follows a live share price over Wi-Fi instead ([stock mode](#stock-mode)).

It was [Shreya](https://x.com/shreyarao123)'s idea. It began as an [interactive 3D candlestick](https://candlestick-art-1.vercel.app/option-4.html) on screen ([watch a recording](docs/media/original.mp4)). I built it as a working object in November and December 2026.

<a href="https://candlestick-art-1.vercel.app/option-4.html"><img src="docs/media/original.jpg" width="640" alt="The original interactive candlestick: a spinning 3D stack of shapes labelled with one day of a stock's prices"></a>

<img src="docs/media/kebabstick-turn.gif" width="300" alt="3D recording of the Kebabstick model turning">

The full story, with diagrams, the parts list and the code, is at **[kebabstick.vercel.app](https://kebabstick.vercel.app)**.

## Quick Start

You need a 3D printer, a Seeed XIAO ESP32-C3, a 28BYJ-48 stepper with its ULN2003 driver board, a 10k potentiometer and a 3 mm brass rod.

1. **Print.** Open the three projects in `print/` in Bambu Studio. Each plate is one colour and nothing needs supports. The files are set to the colours in the photo: Galaxy Green case, Metallic Gold jacket, Silver knob, and beads in Metallic Green, Bronze, red, orange, blue and yellow. Together they take about 6½ hours and 102 g of filament, or about 8 hours and 113 g with the optional jacket. The current case file is revision 2 (the photo shows the first print): 10 mm taller, ribs on the front as well, a lid that clicks shut, pads that set the potentiometer depth, and 3.25 mm bead holes that slide onto the rod by hand. The gold jacket (case plate 5) is optional. Case plate 6 has three optional knob styles (wide flutes, fine flutes, ten-sided) with a plain face, each for a 5.5 mm and a 6 mm shaft; dimples on the back tell them apart. Case plate 7 is an optional [legend base](#legend-base).
2. **Wire.** Follow the [wiring diagram](https://kebabstick.vercel.app/wiring).

   | From | XIAO pad |
   |------|----------|
   | Driver IN1 to IN4 | D3, D4, D5, D10 |
   | Driver + and − | 5V and GND |
   | Knob, middle leg | D1 |
   | Knob, outer legs | 3V3 and D2 |

3. **Upload the code.**

   ```sh
   arduino-cli core install esp32:esp32
   arduino-cli compile --upload -b esp32:esp32:XIAO_ESP32C3 -p <port> firmware/candlestick_stepper
   ```

   For stock mode, first copy `firmware/candlestick_stepper/secrets.example.h` to `secrets.h` and fill in up to two 2.4 GHz Wi-Fi networks. `secrets.h` is ignored by git.

4. **Assemble.** The [3D build guide](https://kebabstick.vercel.app/guide) shows each step.

To preview the website on your own computer:

```sh
python3 -m http.server 8420 --directory docs
```

## Stock Mode

Hold the knob at zero for 5 seconds. The board fetches the live price of one share and answers with a signal. The sample share is `GROWW`, the listed stock of the trading app Groww, which is also where the price comes from. Any NSE share works: change `STOCK` at the top of the sketch.

It is tested on the real candle with made-up prices, and the trigger and signals with the market shut, but not yet through a live trading day.

### Set up your own Wi-Fi and share

The Wi-Fi name and password are not in this repository. They live in `secrets.h`, which git ignores.

1. In `firmware/candlestick_stepper`, copy `secrets.example.h` to `secrets.h`.
2. Put your network name and password inside the quotes of `WIFI1_NAME` and `WIFI1_PASS`. A second network, such as a phone hotspot, goes in `WIFI2_NAME` and `WIFI2_PASS`, or leave both empty. The board joins whichever it finds.
3. The network must be 2.4 GHz. On an iPhone hotspot, turn on Maximise Compatibility.
4. To follow another share, change `STOCK = "GROWW"` to any NSE ticker as written on groww.in, such as `RELIANCE`.
5. Upload the sketch again. Without `secrets.h`, everything except stock mode still works.

To see stock mode when the market is shut, set `TEST_PRICES` to `true`: the board then uses made-up prices and needs no Wi-Fi.

### How to read the candle

| What you see | What it means |
|--------------|---------------|
| Steady turning, a bright spot travelling across the lights | Knob mode. The knob sets the speed, 1 to 8 rpm. |
| Stopped, all four lights fading in and out together | The knob is at zero. |
| Stopped, lights pulsing quickly | The knob has been at zero for 5 seconds and the board is fetching a price. |
| 1 twitch and 1 sweep (one jerk forward, then one light runs across the four and back), then slow turning | Stock mode has started. |
| Turning clockwise, seen from above (the same way as knob mode) | Stock mode: the price is above its average of the last minute. |
| Turning anticlockwise, light spot running backwards | Stock mode: the price is below that average. |
| Turning faster | Stock mode: the price is further from the average. A 0.15% gap gives full speed (`MOVE_FULL`). |
| A short burst of speed, or a short slow-down | Stock mode: a trade just moved the price with the trend (burst) or against it (slow-down). Set by `TICK_FULL` and `PUSH_FADE`. |
| A soft flare of all the lights | The knob was moved or, in stock mode, the price changed. |
| The candle stops, then 1 shake and 1 blink (one jerk forward and straight back, then all four lights blink once) | Wi-Fi is missing, or was lost for 30 seconds. |
| The candle stops, then 2 shakes and 2 blinks | No live price for 30 seconds. The market has usually just shut. |

Turning the knob up takes over at once, in any mode. To ask for stock mode again, turn the knob up, then hold it at zero for 5 seconds.

### Where the price comes from

Groww's website loads its prices from a web address that needs no login. Every 3 seconds the board sends an HTTPS request to the same address, with the ticker at the end:

```
https://groww.in/v1/api/stocks_data/v1/accord_points/exchange/NSE/segment/CASH/latest_prices_ohlc/GROWW
```

From the JSON answer the sketch reads `ltp` (last traded price) and `lastTradeTime`. The board sets its clock from an internet time server. If the last trade is more than 3 minutes old, the price counts as not live, which covers nights, weekends and holidays. The fetch runs in its own task and the motor steps come from a timer, so the candle does not pause while a price loads. Prices are only fetched after the 5-second hold and while stock mode is running.

This address is not an official Groww service. It can change or stop without notice, and the sketch does not check the site's certificate. Only the ticker is sent.

### Legend base

Plate 7 of the case file is an optional tray that sits under the case. A low rim follows the ribs so the case drops into place, and the floor carries a raised cheat sheet for the knob, the signals and stock mode. Lift the Kebabstick off to read it. The letters are a separate part, set to Silver on a Galaxy Green tray. The plate holds two versions: one for the current case with ribs on the front, and one with a flat front for the first case. Delete the one you do not need. Each takes about 40 minutes and 11 g. Neither is printed yet.

## Project Structure

```
docs/                 the website: article, 3D build guide, wiring, colour builder
  media/              recordings of the device and of the original
firmware/
  candlestick_stepper/  motor, knob, light and stock-mode code for the XIAO ESP32-C3
    secrets.example.h   template for your Wi-Fi details (copy to secrets.h, which git ignores)
models/
  source/             printable parts as plain 3MF meshes
  Candlestick_120mm_beads.sc   SolidCraft model of the beads
print/                print-ready Bambu Studio projects (X2D profiles)
tools/                Python scripts that generate the case, jacket, rings and nameplate
  article/            template and build script for the article
  specs/              plate layouts and filaments for each print file
AGENTS.md             project context for AI agents and contributors
LICENSE               CC BY-NC 4.0: credit required, no commercial use
README.md
vercel.json
```

## For AI Agents and Contributors

[`AGENTS.md`](AGENTS.md) holds the full project context in one place: where the firmware and every file live, the wiring, how stock mode works, how each print file and web page is generated, and what is and is not tested. Point your coding agent at it first.

## Documentation

| Resource | Description |
|----------|-------------|
| [Build article](https://kebabstick.vercel.app) | How it was designed, printed, wired and coded, and what went wrong |
| [3D build guide](https://kebabstick.vercel.app/guide) | Step-by-step assembly on a model you can turn |
| [Wiring diagram](https://kebabstick.vercel.app/wiring) | Every wire, clickable |
| [Colour builder](https://kebabstick.vercel.app/builder) | Try filament colours on the model |
| [Project context](AGENTS.md) | Everything an agent or new contributor needs: files, firmware, pipelines, test status |
| [Motor code](firmware/candlestick_stepper/candlestick_stepper.ino) | One Arduino sketch, with the settings at the top |
| [Original artwork](https://candlestick-art-1.vercel.app/option-4.html) | The interactive candlestick by [Shreya](https://x.com/shreyarao123) |

## Upgrade Ideas

The XIAO ESP32-C3 has Wi-Fi and Bluetooth Low Energy. So far the firmware uses Wi-Fi for one thing, [stock mode](#stock-mode). None of these is built. All of them need only new firmware: the case stays shut and the wiring stays the same.

### The knob controls other things

| Idea | How it would work |
|------|------|
| Volume or media dial | The board pairs with a laptop or phone as a Bluetooth keyboard. Turning the knob changes the volume or moves through a video, and the candle speed follows as it does now. |
| Scroll wheel or brush-size dial | The same pairing, sending scroll steps or shortcut keys instead. |
| Smart light dimmer | Over Wi-Fi, the knob sets the brightness of a smart bulb or an LED strip, through WLED, Home Assistant or MQTT. |
| A second gadget that follows it | Another ESP32 board (about $5) listens over ESP-NOW, a direct radio link between two boards. It could be a second Kebabstick turning in step, a desk fan, or a lamp that brightens as the candle speeds up. |

### Other things control the Kebabstick

| Idea | How it would work |
|------|------|
| Price alert | The candle stays still until a price crosses a level I set, then spins at full speed. |
| Phone remote | A small web page served by the board, or a Bluetooth app, sets speed, direction and light effects. |
| Schedule | The board gets the time from the internet and turns only during market hours, or stops at night. |
| Focus timer | The candle turns for 25 minutes of work and stops for a 5-minute break. This needs no network at all. |
| Notifications | It spins up briefly for a calendar event, a finished print or a new message. |
| Smart home device | It appears in Home Assistant, so voice assistants and automations can start and stop it. |

### Worth adding first

| Idea | How it would work |
|------|------|
| Wireless code updates | New firmware uploads over Wi-Fi, so the USB port is only needed for power. |
| Settings page | Wi-Fi name, top speed and light effects are changed from a web page and saved on the board, with no upload. |

### Limits to know

| Limit | What it means |
|------|------|
| Bluetooth type | The board has Bluetooth Low Energy only. It can act as a keyboard, a dial or a remote, but not as a speaker or headphones. |
| Wi-Fi type | 2.4 GHz networks only. The Wi-Fi name and password have to be stored on the board. |
| The knob only turns | It has no push button and it stops at both ends. Changing modes needs a trick. Stock mode uses one: hold it at zero for 5 seconds. As a volume dial it sends up and down steps, so it can drift from the real volume. |
| The lights follow the motor | The four LEDs are wired to the motor coils. They cannot show anything on their own. |
| Speed | The candle stalled at 10 rpm, so every idea has to work inside 1 to 8 rpm. |
| Step timing | The motor steps come from a timer, so Wi-Fi does not disturb them. With stock mode running, the candle turned smoothly. |
| Code space | With Wi-Fi included, the firmware fills 92% of the board's flash. Wireless updates need room for a second copy, so they would need a different partition layout. |
| One radio | Wi-Fi and Bluetooth share one antenna and a small memory. One at a time is safe. Both together may be tight. |
| Free pins | Five pins are free (D0, D6, D7, D8, D9) for a button or a small screen. D8 and D9 also have a job at start-up, so they need care. |

## License

[CC BY-NC 4.0](LICENSE). You may copy, print, build, change and share Kebabstick, as long as you give credit and do not use it commercially. Selling the files, prints or built units is not allowed without written permission.

Credit it as: "Kebabstick by [hckmstrrahul](https://github.com/hckmstrrahul/kebabstick), from an idea by [Shreya](https://x.com/shreyarao123). CC BY-NC 4.0."

The three.js files in `docs/vendor/` (MIT) and the Bambu Studio settings in `tools/x2d_template/` keep their own terms.

## Credits

Idea by [Shreya (@shreyarao123)](https://x.com/shreyarao123). Designed and built by [@hckmstrrahul](https://github.com/hckmstrrahul). Base style inspired by Abstractia Design.
