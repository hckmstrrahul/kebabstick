<div align="center">

# Kebabstick

A trading-chart candle, rebuilt as 49 printed beads on a brass rod and turned slowly by a small motor.

[![Read the build article](https://img.shields.io/badge/Read-the_build_article-10231b?style=for-the-badge)](https://kebabstick.vercel.app)
[![Stars](https://img.shields.io/github/stars/hckmstrrahul/kebabstick?style=for-the-badge)](https://github.com/hckmstrrahul/kebabstick/stargazers)

<img src="docs/media/kebabstick-photo.jpg" width="420" alt="The finished Kebabstick held in a hand: a stack of red, green, orange, blue, yellow and bronze beads above a dark green ribbed box with a gold band, a silver knob and a bronze nameplate">

</div>

## What is this?

Kebabstick is a 190 mm desk sculpture of one candlestick from a stock chart. Each bead stands for part of the chart: the body, the wicks, buy and sell volume, and indicators such as moving averages. A stepper motor in the base turns the candle at 1 to 7 rpm, and a knob on the front sets the speed.

It was [Shreya](https://x.com/shreyarao123)'s idea. It began as an [interactive 3D candlestick](https://candlestick-art-1.vercel.app/option-4.html) on screen ([watch a recording](docs/media/original.mp4)). I built it as a working object in November and December 2026.

<a href="https://candlestick-art-1.vercel.app/option-4.html"><img src="docs/media/original.jpg" width="640" alt="The original interactive candlestick: a spinning 3D stack of shapes labelled with one day of a stock's prices"></a>

<img src="docs/media/kebabstick-turn.gif" width="300" alt="3D recording of the Kebabstick model turning">

The full story, with diagrams, the parts list and the code, is at **[kebabstick.vercel.app](https://kebabstick.vercel.app)**.

## Quick Start

You need a 3D printer, a Seeed XIAO ESP32-C3, a 28BYJ-48 stepper with its ULN2003 driver board, a 10k potentiometer and a 3 mm brass rod.

1. **Print.** Open the three projects in `print/` in Bambu Studio. Each plate is one colour and nothing needs supports. The files are set to the colours in the photo: Galaxy Green case, Metallic Gold jacket, Silver knob, and beads in Metallic Green, Bronze, red, orange, blue and yellow. Together they take about 6½ hours and 102 g of filament, or about 8 hours and 113 g with the optional jacket. The current case file is revision 2 (the photo shows the first print): 10 mm taller, ribs on the front as well, a lid that clicks shut, pads that set the potentiometer depth, and 3.25 mm bead holes that slide onto the rod by hand. The gold jacket (case plate 5) is optional.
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

4. **Assemble.** The [3D build guide](https://kebabstick.vercel.app/guide) shows each step.

To preview the website on your own computer:

```sh
python3 -m http.server 8420 --directory docs
```

## Project Structure

```
docs/                 the website: article, 3D build guide, wiring, colour builder
  media/              recordings of the device and of the original
firmware/
  candlestick_stepper/  motor, knob and light code for the XIAO ESP32-C3
models/
  source/             printable parts as plain 3MF meshes
  Candlestick_120mm_beads.sc   SolidCraft model of the beads
print/                print-ready Bambu Studio projects (X2D profiles)
tools/                Python scripts that generate the case, jacket, rings and nameplate
  article/            template and build script for the article
  specs/              plate layouts and filaments for each print file
README.md
vercel.json
```

## Documentation

| Resource | Description |
|----------|-------------|
| [Build article](https://kebabstick.vercel.app) | How it was designed, printed, wired and coded, and what went wrong |
| [3D build guide](https://kebabstick.vercel.app/guide) | Step-by-step assembly on a model you can turn |
| [Wiring diagram](https://kebabstick.vercel.app/wiring) | Every wire, clickable |
| [Colour builder](https://kebabstick.vercel.app/builder) | Try filament colours on the model |
| [Motor code](firmware/candlestick_stepper/candlestick_stepper.ino) | One Arduino sketch, with the settings at the top |
| [Original artwork](https://candlestick-art-1.vercel.app/option-4.html) | The interactive candlestick by [Shreya](https://x.com/shreyarao123) |

## Credits

Idea by [Shreya (@shreyarao123)](https://x.com/shreyarao123). Designed and built by [@hckmstrrahul](https://github.com/hckmstrrahul). Base style inspired by Abstractia Design.
