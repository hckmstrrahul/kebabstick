<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%23a9d8c0'/%3E%3Cpath d='M16 4c3 4 5 6 5 8h-10c0-2 2-4 5-8z' fill='%23de4343'/%3E%3Crect x='8' y='13' width='16' height='4' rx='2' fill='%230078bf'/%3E%3Crect x='10' y='18' width='12' height='4' rx='2' fill='%23f47a20'/%3E%3Crect x='6' y='23' width='20' height='5' rx='2.5' fill='%23d9a83a'/%3E%3C/svg%3E"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Kebabstick</title>
<meta name="description" content="A trading-chart candle rebuilt as 49 printed beads on a brass rod, turned slowly by a small motor. How it was designed, printed, wired and coded.">
<meta property="og:title" content="Kebabstick"><meta property="og:description" content="A trading-chart candle rebuilt as 49 printed beads on a brass rod, turned slowly by a small motor."><meta property="og:image" content="https://kebabstick.vercel.app/media/kebabstick-turn.jpg"><meta property="og:type" content="article"><meta name="theme-color" content="#a9d8c0">
<style>
:root{--bg:#f3f6f5;--ink:#17201f;--muted:#51605c;--line:#cbd6d2;--hero:#a9d8c0;--heroink:#10231b;--card:#fff;--mark:#0078bf;--link:#00609a;--serif:Baskerville,"Libre Baskerville","Times New Roman",serif;font-family:"Avenir Next",Avenir,"Segoe UI",system-ui,sans-serif}
@media(prefers-color-scheme:dark){:root{--bg:#141a19;--ink:#e8eeec;--muted:#9fb0ab;--line:#33403c;--card:#1c2423;--mark:#4ba6e6;--link:#7cc0f0;color-scheme:dark}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-size:17px;line-height:1.6;overflow-wrap:break-word}a{color:var(--link)}
header{background:var(--hero);color:var(--heroink)}.h{max-width:1080px;margin:0 auto;padding:18px 24px 0;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,400px);gap:40px;align-items:center}.h>img{display:block;width:100%;height:auto;aspect-ratio:4/5;object-fit:cover;border-radius:22px;margin:8px 0 52px;background:#bfe3d0;box-shadow:0 24px 50px -28px #10231b88}
h1,h2{font-family:var(--serif);font-weight:700;text-wrap:balance}h1{font-size:clamp(46px,8vw,92px);line-height:1;margin:0 0 22px;letter-spacing:-.02em}.by{font-size:16px;margin:0 0 30px;line-height:1.5}.lead{font-size:20px;line-height:1.5;margin:0 0 18px;max-width:30em}
dl{display:grid;grid-template-columns:repeat(2,max-content);gap:14px 44px;margin:0}dt{font-size:14px;opacity:.8}dd{margin:0;font:700 25px/1.25 var(--serif)}
main{max-width:1080px;margin:0 auto;padding:20px 24px 90px}main>*{max-width:680px;margin-left:auto;margin-right:auto}h2{font-size:36px;line-height:1.15;margin-top:68px;margin-bottom:14px;padding-top:30px;border-top:1px solid var(--line);scroll-margin-top:12px}h3{font-size:19px;font-weight:600;margin:38px auto 6px;line-height:1.3}p{margin-top:0;margin-bottom:16px}
figure{margin-top:30px;margin-bottom:34px}main>figure.w{max-width:100%}main>figure.m{max-width:820px}.sq text{font-size:16px}td:last-child{padding-right:0}.nw{white-space:nowrap}figure svg,figure img{display:block;width:100%;height:auto}main>.pt{max-width:860px}@media(min-width:761px){.pt td:nth-child(3),.pt th{white-space:nowrap}}@media(max-width:760px){.pt,.pr{font-size:13.5px}.pt td,.pt th,.pr td,.pr th{padding-right:8px}.pr{font-size:12.5px}.pr td,.pr th{padding-right:5px}.pr th{font-size:12.5px}.pt td:nth-child(3),.pr td{white-space:nowrap}}.n{color:var(--muted);font-size:15px}.f i{display:inline-block;width:22px;height:22px;border-radius:50%;border:1px solid color-mix(in srgb,var(--ink) 25%,transparent);margin-right:11px;vertical-align:-5px}.f td:first-child{white-space:nowrap}.code{border-radius:6px;overflow:hidden;background:color-mix(in srgb,var(--ink) 6%,transparent);margin-top:20px}main>.code{max-width:900px}.code>div{display:flex;justify-content:space-between;align-items:center;padding:10px 12px 10px 20px;border-bottom:1px solid var(--line)}.code button{font:500 14px inherit;font-family:inherit;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:5px;padding:6px 12px;cursor:pointer}.code pre{background:none;margin:0;max-height:560px;overflow:auto;border-radius:0}.code pre code{font-size:13px}figcaption{color:var(--muted);font-size:15px;line-height:1.5;margin:14px auto 0;max-width:680px}.sc{overflow-x:auto}
svg text{fill:currentColor;font-size:20px;font-family:inherit}svg.big text{font-size:34px}svg.big text.m{font-size:27px;fill:var(--muted)}
table{border-collapse:collapse;width:100%;font-size:16px;margin-top:20px;margin-bottom:24px}td,th{text-align:left;vertical-align:top;padding:9px 16px 9px 0;border-top:1px solid var(--line)}th{font-weight:600}thead th{border-top:0;color:var(--muted);font-weight:500;font-size:14.5px}
ol{padding-left:26px}li{margin-bottom:9px;padding-left:5px}li::marker{font-family:var(--serif);font-weight:700}code,pre{font-family:ui-monospace,Menlo,monospace;font-size:.86em}pre{background:color-mix(in srgb,var(--ink) 6%,transparent);padding:18px 20px;border-radius:6px;overflow-x:auto;line-height:1.55;font-size:13.5px}
#wire{--stage:var(--bg)}#wire text{fill:#fff;font-size:14px}#wire .cap{fill:var(--ink);font-size:17px;font-weight:600}#wire .note{fill:var(--muted);font-size:13.5px}#wire .halo{fill:none;stroke:var(--bg);stroke-width:11}#wire .w{fill:none;stroke-width:5;stroke-linejoin:round;stroke-linecap:round}#wire .w.edge{stroke-width:7.5}#wire .pad{fill:#e2b64c;stroke:#8a6a1e}
.ch{position:relative}.ch svg{overflow:visible}.ch text{font-size:15px;fill:var(--muted)}.ch text.k{fill:var(--ink);font-size:16px}.tip{position:absolute;pointer-events:none;background:var(--ink);color:var(--bg);font-size:14px;line-height:1.35;padding:6px 10px;border-radius:5px;transform:translate(-50%,-130%);white-space:nowrap;display:none}
.two{display:grid;grid-template-columns:1fr 1fr;gap:48px}main>.two{max-width:900px}.two figure{margin:0}.two h3{margin-top:26px}
@media(max-width:760px){.h{grid-template-columns:1fr;gap:34px;padding-top:30px}.h>img{max-width:330px;margin:0 auto 40px}.top nav a.x{display:none}.dl{grid-template-columns:1fr}.two{grid-template-columns:1fr}.sc svg{min-width:660px}.sq .sc svg{min-width:0}.sq text{font-size:20px}.ch text,.ch text.k{font-size:25px}figure:not(.sq)>.sc::before{content:'Swipe sideways to see it all';position:sticky;left:0;display:block;color:var(--muted);font-size:14px;margin-bottom:8px}h2{font-size:31px;margin-top:50px;padding-top:24px}body{font-size:16px}}
.top{max-width:1080px;margin:0 auto;padding:18px 24px 0;display:flex;justify-content:space-between;align-items:baseline;gap:20px;font-size:15px}.top a{color:inherit;text-decoration:none}.top a:hover{text-decoration:underline}.top b{font:700 21px var(--serif)}.top nav{display:flex;gap:22px}
.btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:32px}.btn{display:inline-block;font-weight:600;font-size:16px;text-decoration:none;padding:11px 20px;border-radius:999px;border:1.5px solid var(--heroink);color:var(--heroink)}.btn.p{background:var(--heroink);color:#eafaf1}.btn:hover{transform:translateY(-1px)}main .btn{border-color:var(--ink);color:var(--ink);font-size:15px;padding:9px 18px}
.toc{display:flex;flex-wrap:wrap;gap:8px;margin-top:34px}main>.toc{max-width:900px}.toc a{font-size:14.5px;text-decoration:none;color:var(--ink);padding:6px 14px;border:1px solid var(--line);border-radius:999px;background:var(--card)}.toc a:hover{border-color:var(--ink)}
main>.two.o{max-width:980px;grid-template-columns:minmax(0,5fr) minmax(0,7fr);align-items:start;margin-top:8px}.o video{display:block;width:100%;height:auto;aspect-ratio:16/9;border-radius:14px;background:#141414}
ol.st{list-style:none;padding:0;counter-reset:s;margin-top:22px}ol.st li{counter-increment:s;display:grid;grid-template-columns:54px 1fr;align-items:baseline;padding:13px 0;margin:0;border-top:1px solid var(--line)}ol.st li::before{content:counter(s);font:700 27px/1 var(--serif);color:var(--mark)}
.dl{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:22px;margin-bottom:26px}main>.dl{max-width:900px}.dl a{display:block;text-decoration:none;color:var(--ink);background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px 18px}.dl a:hover{border-color:var(--ink)}.dl b{display:block;font-size:17px}.dl span{display:block;color:var(--muted);font-size:14.5px;margin-top:3px}.dl code{font-size:12.5px;color:var(--muted)}
footer{border-top:1px solid var(--line);color:var(--muted);font-size:15px}footer div{max-width:1080px;margin:0 auto;padding:26px 24px 44px;display:flex;flex-wrap:wrap;gap:8px 28px;justify-content:space-between}footer a{color:inherit}
@media(prefers-reduced-motion:reduce){.btn:hover{transform:none}}
@media(max-width:760px){main>.two.o{grid-template-columns:minmax(0,1fr);gap:22px}main>.dl,.dl{grid-template-columns:minmax(0,1fr)}.dl code{overflow-wrap:anywhere}}
:focus-visible{outline:2px solid var(--mark);outline-offset:3px}
@media(max-width:760px){.st thead{display:none}.st tr{display:block;border-top:1px solid var(--line);padding:11px 0 13px}.st th,.st td{display:block;border:0;padding:0}.st th{margin-bottom:3px}}
</style></head><body>
<header><div class="top"><a href="./"><b>Kebabstick</b></a><nav><a href="guide.html">3D build guide</a><a class="x" href="wiring.html">Wiring</a><a class="x" href="builder.html">Colours</a><a href="https://github.com/hckmstrrahul/kebabstick">GitHub</a></nav></div>
<div class="h"><div><h1>Kebabstick</h1><p class="lead">A trading-chart candle, rebuilt as 49 printed beads threaded on a brass rod and turned slowly by a motor. This is how it was made.</p>
<p class="by"><a href="https://x.com/shreyarao123">Shreya</a>’s idea. I designed and built it.<br>November to December 2026.</p>
<dl><div><dt>Height</dt><dd>190 mm</dd></div><div><dt>Beads</dt><dd>49</dd></div><div><dt>Speed</dt><dd>1 to 8 rpm</dd></div><div><dt>Power</dt><dd>5 V USB</dd></div></dl>
<div class="btns"><a class="btn p" href="#files">Get the files</a><a class="btn" href="https://candlestick-art-1.vercel.app/option-4.html">See the original</a><a class="btn" href="https://github.com/hckmstrrahul/kebabstick">GitHub</a></div></div>
<img src="media/kebabstick-photo.jpg" width="1200" height="1500" alt="The finished Kebabstick held in a hand: a stack of red, green, orange, blue, yellow and bronze beads on a green pedestal, above a dark green ribbed box with a gold band, a silver knob and a bronze nameplate."></div></header>
<main>
<nav class="toc" aria-label="On this page"><a href="#origin">The idea</a><a href="#chart">The chart</a><a href="#parts">Parts list</a><a href="#mechanism">Mechanism</a><a href="#printed">Printed parts</a><a href="#printer">Printer</a><a href="#colours">Filament colours</a><a href="#wiring">Wiring</a><a href="#speed">Speed and lights</a><a href="#code">Code</a><a href="#assembly">Assembly</a><a href="#lessons">What went wrong</a><a href="#files">Files</a><a href="#next">Upgrade ideas</a><a href="#licence">Licence</a></nav>

<h2 id="origin">Where it came from</h2>
<div class="two o"><div><p>Kebabstick was <a href="https://x.com/shreyarao123">Shreya</a>’s idea. It started on screen, as an interactive candlestick. Slide it from 2D to 3D and a flat chart candle becomes a spinning sculpture, labelled with one day of a stock’s prices, volume and indicators. The more the price swings that day, the faster it spins.</p>
<p>I built her whole idea in working 3D form and called it Kebabstick. On the desk, a knob sets the speed.</p>
<p><a class="btn" href="https://candlestick-art-1.vercel.app/option-4.html">Open the original</a></p></div>
<figure><video src="media/original.mp4" poster="media/original.jpg" width="1280" height="720" autoplay muted loop playsinline controls aria-label="Screen recording of the original interactive candlestick: a flat red candle turns into a spinning 3D stack of shapes with price labels."></video><figcaption>Screen recording of the original, sliding from 2D to 3D.</figcaption></figure></div>

<h2 id="chart">The candle is a chart</h2>
<p>On a trading chart, a candlestick sums up one stretch of time. The thick body runs from the opening price to the closing price, and thin wicks reach out to the high and the low. Here, each part of that chart became a bead.</p>
<figure class="m"><div class="sc">%candle%</div><figcaption>The red and green discs show how much was sold and bought at each price: the wider the disc, the higher the volume. The flowers, bars, pearls and yellow rings stand for common indicators, such as moving averages.</figcaption></figure>

<h2 id="parts">Parts list</h2>
<table><thead><tr><th>Part</th><th>Details</th><th>Link</th></tr></thead><tbody>
<tr><th>Controller</th><td>Seeed Studio XIAO ESP32-C3</td><td><a href="https://www.seeedstudio.com/Seeed-XIAO-ESP32C3-p-5431.html">Seeed Studio</a></td></tr>
<tr><th>Motor and driver</th><td>28BYJ-48 stepper, 5 V, with a ULN2003 driver board</td><td><a href="https://robocraze.com/products/stepper-motor28ybj-48-with-uln2003-driver-board">Robocraze</a>, or Robu.in: <a href="https://robu.in/product/28byj-48-stepper-motor-dc-5v">motor</a>, <a href="https://robu.in/product/uln2003-driver-module-stepper-motor-driver-board">driver</a></td></tr>
<tr><th>Potentiometer</th><td>10k, with a 5.5 mm ribbed shaft, 15 mm long, and a 1.6 mm slot</td><td><a href="https://www.digikey.in/en/products/detail/bourns-inc/PDB181-E415K-103B/6153337">Similar: Bourns PDB181</a></td></tr>
<tr><th>Brass rod</th><td>3 mm solid, cut to 110 mm</td><td><a href="https://www.cart2india.com/rods/meccanixity-brass-rodbrass-solid-round-rod-3mm18inch-diameter-400mm-length-lathe-bar-stock-for-rc-model-airplane-helicopter-diy-craft-pack-of-4/00000000004389831843">cart2india</a></td></tr>
<tr><th>Power</th><td>USB-C cable and a 5 V charger rated for 1 A or more</td><td></td></tr>
<tr><th>Supplies</th><td>Thin wire, solder, foam tape, glue, white paper</td><td></td></tr>
<tr><th>Tools</th><td>Soldering iron, small saw and file for the rod, small flat screwdriver, flush cutters, fine sandpaper</td><td></td></tr></tbody></table>
<p class="n">The links show matching parts, not always the exact ones used here. The potentiometer needs the most care: the Bourns one has a 6 mm shaft and a narrower 1 mm slot, so the printed knob would have to be adjusted to fit it.</p>

<figure style="max-width:400px;margin-top:44px"><video style="display:block;width:100%;height:auto;border-radius:18px" src="media/kebabstick-turn.mp4?v=2" poster="media/kebabstick-turn.jpg?v=2" width="720" height="900" autoplay muted loop playsinline controls aria-label="3D recording of the model: the stack of beads turns on its pedestal above the green ribbed box."></video><figcaption>The 3D model of the current files, turning at 6 rpm.</figcaption></figure>

<h2 id="mechanism">How the mechanism works</h2>
<p>Turning the knob changes a voltage. The controller turns that into timed pulses, and the driver board passes them to the motor with enough power to move it. Gears inside the motor slow it down about 64 times, which gives a small motor the strength to turn the candle.</p>
<figure class="w"><div class="sc">%flow%</div><figcaption>From your hand to the candle. At full speed the motor’s inner rotor spins at about 446 rpm, while the candle turns at 7.</figcaption></figure>
<p>The motor hangs under the lid, held by two printed screws. Its shaft has two flat sides that lock into the pedestal, and the rod pushes 10 mm into the pedestal’s top. The beads slide onto the rod and rest on each other, so the whole stack turns together. Only the tip is glued.</p>
<figure class="w"><div class="sc">%section%</div><figcaption>A slice through the middle of the base, seen from the side. The front is on the left.</figcaption></figure>
<p>The lights are the four LEDs already on the driver board. The board lies flat with its LEDs just behind a hollow, clear bar, and white paper inside the bar bounces the light forward.</p>
<figure class="w"><div class="sc">%exploded%</div><figcaption>The same parts pulled apart. Turn it around yourself in the <a href="guide.html">3D build guide</a>.</figcaption></figure>

<h2 id="printed">The 3D-printed parts</h2>
<p>The beads were modelled in SolidCraft. The case, jacket, rings and nameplate were generated with Python scripts. Sizes below are in millimetres.</p>
<table class="pt"><thead><tr><th>Part</th><th>Qty</th><th>Size</th><th>Job</th></tr></thead><tbody>
<tr><th>Beads</th><td>49</td><td>6.8 to 34 wide</td><td>The candle: 8 body, 16 volume halves, 8 indicators, 10 spacers, 7 wick shapes</td></tr>
<tr><th>Pedestal</th><td>1</td><td>40 × 19.4</td><td>Joins the motor shaft to the rod</td></tr>
<tr><th>Cover rings</th><td>2</td><td>39.4 and 34.7 wide</td><td>Hide the pedestal’s rough steps</td></tr>
<tr><th>Case</th><td>1</td><td>69.2 × 70.2 × 65</td><td>Holds the electronics; wavy ribs all round, flat only at the knob and light bar</td></tr>
<tr><th>Lid</th><td>1</td><td>69.2 × 70.2 × 5</td><td>Carries the motor; a spring tab on each side clicks into the case</td></tr>
<tr><th>Knob styles (optional)</th><td>6</td><td>24 across, 10.5 to 14 tall</td><td>Wide flutes, fine flutes or ten-sided, each for a 5.5 or 6 mm shaft, all with a plain face</td></tr>
<tr><th>Jacket (optional)</th><td>2</td><td>72.4 wide, 42.4 tall</td><td>Two halves that hook round the case and frame the knob</td></tr>
<tr><th>Knob</th><td>1</td><td>24 × 10.5</td><td>An inner bar drops into the shaft’s slot, so it can’t slip</td></tr>
<tr><th>Marker dot</th><td>1</td><td>3.2 × 1</td><td>Shows where the knob points</td></tr>
<tr><th>Motor screws</th><td>2</td><td>5.6 × 6.8</td><td>Fix the motor to threads printed in the lid</td></tr>
<tr><th>Light bar</th><td>1</td><td>29.7 × 10.4 × 10.4</td><td>Hollow, clear, with a 0.8 mm front</td></tr>
<tr><th>Nameplate</th><td>1</td><td>32 × 20.4 × 1.2</td><td>Goes on the left side</td></tr>
<tr><th>Legend base (optional)</th><td>2 versions</td><td>74.7 × 75.7 × 3</td><td>A tray under the case, with a cheat sheet on its floor</td></tr></tbody></table>
<p>Three fits matter most: 3.25 mm holes for the 3 mm rod, 0.15 mm of clearance on the motor shaft, and 0.7 mm of space around the knob.</p>
<figure style="max-width:440px"><img src="img/nameplate.svg" alt="The nameplate: KEBABSTICK on a wavy ribbon, with NOV–DEC 2026 above and our two names below."><figcaption>The nameplate, with lettering raised 0.4 mm.</figcaption></figure>
<h3 id="legend">The legend base</h3>
<p>This optional tray sits under the case. A low rim follows the ribs, so the case drops into one place, and the whole thing stands 2 mm taller. The floor of the tray carries a short guide to the knob, the signals and stock mode, in bold, widely spaced letters 3.1 mm tall and raised 0.5 mm. On the tray, a twitch is one short jerk forward, a shake is a jerk forward and straight back, and a sweep is one light running across the four and back. The letters are a separate part, set to print in Silver on the Galaxy Green tray. The case covers it. Lift the Kebabstick off to read it.</p>
<p>The plate holds two versions. One fits the current case, with ribs on the front. The other has a flat front, for the first case in the photo. Print only the one you need: delete the other first. I have not printed either yet.</p>
<figure class="m"><img src="img/legend.webp?v=6" width="1090" height="530" loading="lazy" alt="Top view of the two legend bases, one with a ribbed front edge and one with a flat front edge. Raised text in three groups. Knob: turn = speed; hold at 0 for 5 s = stock mode. Signal: 1 twitch, 1 sweep = stock on; 1 shake, 1 blink = no Wi-Fi; 2 shakes, 2 blinks = market shut. Stock price: up = motor clockwise; down = motor anticlockwise; big move = faster."><figcaption>Drawing of both versions from above: ribbed front on the left, flat front on the right.</figcaption></figure>

<h2 id="printer">Printer and settings</h2>
<p>Everything was designed for a <a href="https://us.store.bambulab.com/products/x2d">Bambu Lab X2D Combo</a> with a 0.4 mm nozzle and the textured plate. No part needs supports. All three files together take about 6½ hours and 102 g of filament, going by Bambu Studio’s estimates. The optional jacket adds about 1½ hours and 10 g.</p>
<table class="pr"><thead><tr><th>File</th><th>Plates</th><th>Layers</th><th>Infill</th><th>Time</th><th>Filament</th></tr></thead><tbody>
<tr><th>Beads</th><td>7</td><td>0.12 mm</td><td>20%</td><td>3 h 8 min</td><td>28 g</td></tr>
<tr><th>Case</th><td>4</td><td>0.20 mm</td><td>15%</td><td>3 h 15 min</td><td>73 g</td></tr>
<tr><th>Jacket (optional)</th><td>1</td><td>0.20 mm</td><td>15%</td><td>1 h 29 min</td><td>10 g</td></tr>
<tr><th>Knob styles (optional)</th><td>1</td><td>0.24 mm</td><td>10%</td><td>43 min</td><td>15 g</td></tr>
<tr><th>Legend base (optional, one tray)</th><td>1</td><td>0.12 mm</td><td>15%</td><td>40 min</td><td>11 g</td></tr>
<tr><th>Nameplate</th><td>1</td><td>0.08 mm</td><td>100%</td><td>16 min</td><td>1.5 g</td></tr></tbody></table>

<h2 id="colours">Filament colours</h2>
<p>Each plate is one colour, so there are no filament changes. These are the colours of the finished piece, and the print files are set up the same way.</p>
<table class="f"><thead><tr><th>Colour</th><th>Filament</th><th>Used for</th></tr></thead><tbody>%fil%</tbody></table>
<p>To try other colours first, use the <a href="builder.html">colour builder</a>.</p>

<h2 id="wiring">Wire it</h2>
<p>There are nine wires, plus the motor’s own plug. Unplug USB before you start. Feed the knob from 3V3, never 5V, which could damage the controller.</p>
<figure class="w"><div class="sc">%wire%</div><figcaption>The knob’s second outer leg goes to D2, which the code holds at 0 V. That way no two wires have to share the ground pad. Follow each wire in the <a href="wiring.html">interactive diagram</a>.</figcaption></figure>

<h2 id="speed">Make it turn</h2>
<p>The motor moves in tiny half-steps, about 4,076 for each turn of the candle. The code reads the knob 100 times a second and sets the time between steps. The bottom 4% of the knob is off, and the rest is spread evenly from 1 to 8 rpm.</p>
<figure class="m"><div class="ch" id="c1"></div><figcaption>At full knob, one turn takes 7.5 seconds. Just above the stop, it takes a minute.</figcaption></figure>
<p>The LEDs are wired to the motor’s coils, so they can’t be controlled separately. To make a spot of light seem to travel, the code varies the power to each coil. Below half knob, it also adds a faint glow to the resting ones.</p>
<figure class="sq"><div class="sc">%seq%</div><figcaption>One cycle of eight half-steps. Each LED is lit whenever its coil is on.</figcaption></figure>

<h3 id="stock">Stock mode</h3>
<p>The board also has Wi-Fi. Hold the knob at zero for 5 seconds and it fetches the live price of one share, then answers with a signal. The sample share is <code>GROWW</code>, the listed stock of the trading app <a href="https://groww.in">Groww</a>, which is also where the price comes from. Any share on India’s NSE works: change one line. I have tested it on the real candle with made-up prices, and the trigger and signals with the market shut, but not yet through a live trading day.</p>
<table class="st"><thead><tr><th>Signal</th><th>Meaning</th></tr></thead><tbody>
<tr><th>1 twitch, 1 sweep: one jerk forward, then one light runs across the four and back</th><td>The price is live. Stock mode starts at 2 rpm.</td></tr>
<tr><th>1 shake, 1 blink: one jerk forward and straight back, then all four lights blink once</th><td>No Wi-Fi. The candle stays stopped.</td></tr>
<tr><th>2 shakes, 2 blinks: forward and back twice, then two blinks</th><td>Wi-Fi works but there is no live price, usually because the market is shut. The candle stays stopped.</td></tr></tbody></table>
<p>In stock mode, a new price arrives every 3 seconds and is compared with the average of the last minute. Above the average, the candle turns clockwise, seen from above. That is also the way it turns in knob mode. Below the average, it turns anticlockwise. A flat price gives 2 rpm, and a move of 0.15% gives the full 8 rpm.</p>
<p>Every new trade also gives a short push, so the speed feels live. A tick with the trend speeds the candle up for a couple of seconds, and a tick against it slows it down. The lights flare each time the price changes.</p>
<p>Turning the knob up takes over at once, in any mode. To ask again, turn the knob up, then hold it at zero for 5 seconds.</p>

<h3 id="read">How to read the candle</h3>
<table class="st"><thead><tr><th>What you see</th><th>What it means</th></tr></thead><tbody>
<tr><th>Steady turning, a bright spot travelling across the lights</th><td>Knob mode. The knob sets the speed, 1 to 8 rpm.</td></tr>
<tr><th>Stopped, all four lights fading in and out together</th><td>The knob is at zero.</td></tr>
<tr><th>Stopped, lights pulsing quickly</th><td>The knob has been at zero for 5 seconds and the board is fetching a price.</td></tr>
<tr><th>1 twitch and 1 sweep, then slow turning</th><td>Stock mode has started.</td></tr>
<tr><th>Turning clockwise, seen from above</th><td>Stock mode: the price is above its average of the last minute.</td></tr>
<tr><th>Turning anticlockwise, with the light spot running backwards</th><td>Stock mode: the price is below that average.</td></tr>
<tr><th>Turning faster</th><td>Stock mode: the price is further from the average. A 0.15% gap gives full speed.</td></tr>
<tr><th>A short burst of speed, or a short slow-down</th><td>Stock mode: a trade just moved the price with the trend (burst) or against it (slow-down).</td></tr>
<tr><th>A soft flare of all the lights</th><td>The knob was moved or, in stock mode, the price changed.</td></tr>
<tr><th>The candle stops, then 1 shake and 1 blink</th><td>Wi-Fi is missing, or was lost for 30 seconds.</td></tr>
<tr><th>The candle stops, then 2 shakes and 2 blinks</th><td>No live price for 30 seconds. The market has usually just shut.</td></tr></tbody></table>

<h3 id="fetch">Where the price comes from</h3>
<p>Groww’s website loads its prices from a web address that needs no login. The board asks the same address over Wi-Fi every 3 seconds, with the share’s ticker at the end:</p>
<div class="code"><pre tabindex="0"><code>https://groww.in/v1/api/stocks_data/v1/accord_points/exchange/NSE/segment/CASH/latest_prices_ohlc/GROWW</code></pre></div>
<p>The answer is a short piece of text. The code reads two numbers from it: <code>ltp</code>, the last traded price, and <code>lastTradeTime</code>, when that trade happened. The board gets the real time from an internet clock. If the last trade is more than 3 minutes old, the price counts as not live. That one test covers nights, weekends and holidays.</p>
<p>The fetch runs as its own task on the board, and the motor steps come from a timer, so the candle does not pause while a price loads. Prices are only fetched after the 5-second hold and while stock mode is running.</p>
<p>This address is not an official Groww service. It can change or stop without notice, and the code does not check the website’s security certificate. Nothing private is sent: only the ticker.</p>

<h2 id="code">The code</h2>
<p>To upload it, install the <a href="https://www.arduino.cc/en/software">Arduino IDE</a> and the <a href="https://github.com/espressif/arduino-esp32">ESP32 boards package</a>, choose <b>XIAO_ESP32C3</b> and press Upload. The speeds, the light effects and the share for stock mode are at the top, ready to adjust.</p>
<h3 id="wifi">Set up your own Wi-Fi and share</h3>
<p>The Wi-Fi name and password are not in the published code. They live in a file called <code>secrets.h</code>, which stays on your computer and is never uploaded to GitHub.</p>
<table class="st"><thead><tr><th>Step</th><th>What to do</th></tr></thead><tbody>
<tr><th>1. Make the file</th><td>In <code>firmware/candlestick_stepper</code>, copy <code>secrets.example.h</code> and name the copy <code>secrets.h</code>.</td></tr>
<tr><th>2. Fill it in</th><td>Put your network name and password inside the quotes of <code>WIFI1_NAME</code> and <code>WIFI1_PASS</code>. A second network, such as a phone hotspot, goes in <code>WIFI2_NAME</code> and <code>WIFI2_PASS</code>, or leave both empty. The board joins whichever it finds.</td></tr>
<tr><th>3. Check the network</th><td>It must be 2.4 GHz. On an iPhone hotspot, turn on Maximise Compatibility.</td></tr>
<tr><th>4. Pick a share</th><td>Change <code>STOCK = "GROWW"</code> near the top of the code to any NSE ticker, written as it appears on groww.in, such as <code>RELIANCE</code>.</td></tr>
<tr><th>5. Upload</th><td>Upload the code again. Without <code>secrets.h</code>, everything except stock mode still works.</td></tr></tbody></table>
<p>To see stock mode when the market is shut, set <code>TEST_PRICES</code> to <code>true</code> and upload. The board then uses made-up prices and needs no Wi-Fi.</p>
<div class="code"><div><code>candlestick_stepper.ino</code><button id="cp">Copy code</button></div><pre tabindex="0"><code id="src">%code%</code></pre></div>

<h2 id="assembly">Put it together</h2>
<ol class="st"><li>Solder wires to the knob part, push it through the front wall until it rests on the two pads, and tighten its nut.</li>
<li>Slide the driver board into its slot, with the LEDs at the front.</li>
<li>Tape white paper inside the light bar and push the bar into the window.</li>
<li>Stick the controller on its platform, with USB-C facing the back.</li>
<li>Fix the motor under the lid with two printed screws, just until snug.</li>
<li>Connect the wires, upload the code and test everything before closing.</li>
<li>Press the lid down until both sides click, and push on the knob. Stick on its marker dot last, so it lines up.</li>
<li>Glue the cover rings to the pedestal, press it onto the motor shaft and add the rod.</li>
<li>Thread the beads from the bottom up, then glue on the tip.</li></ol>
<p>The <a href="guide.html">3D build guide</a> shows every step, with each part moving into place.</p>

<h2 id="lessons">What went wrong</h2>
<h3>The motor stalled</h3>
<p>With the candle on, 10 rpm stalled within seconds. The moving light made things worse: dimming a coil to 40% also took away the strength needed to turn. The fix was a 7 rpm limit and never less than 78% power. Later I moved the motor steps onto a timer and raised the limit to 8 rpm, which also runs without stalling.</p>
<h3>It slowed down by itself</h3>
<p>At full knob, the candle ran well and then crept. It looked like a weak motor, but a recording showed the board itself asking for less speed.</p>
<figure class="m"><div class="ch" id="c2"></div><figcaption>Recorded from the board, with the knob at full. After about 50 seconds the knob lost contact, and its drifting signal read as a lower setting.</figcaption></figure>
<p>Now the code checks the contact 100 times a second. It pulls the pin gently down, then up. A connected knob barely moves, but a loose one swings all the way. If it is loose, the motor keeps its last speed.</p>
<p>This check is <code>knobLoose()</code> in the code above.</p>
<h3>Fixes after the first build</h3>
<p>The photo at the top is the first print. Putting it together showed four problems. The files now have the fixes, but I have not printed this version yet.</p>
<table><thead><tr><th>Problem</th><th>Fix</th></tr></thead><tbody>
<tr><th>Beads needed a hard push onto the rod</th><td>Holes widened from 3.10 to 3.25 mm</td></tr>
<tr><th>The knob’s thread stuck out of the front</th><td>Two small pads inside the wall hold the knob part 7 mm back, so only 8 mm of shaft comes out</td></tr>
<tr><th>The lid only pushed in</th><td>A spring tab on each side clicks into the case wall; pull up firmly to open</td></tr>
<tr><th>The inside was cramped</th><td>Case made 10 mm taller</td></tr></tbody></table>
<p>The ribs now run across the front as well, and the speed scale round the knob is gone. The gold jacket in the photo became an <a href="jacket.html">optional extra</a>.</p>
<div class="two"><div><h3>Rough steps on the pedestal</h3><p>It prints upside down, so two flat steps (red) came out rough. Two glued rings (blue) with flat bottoms hide them.</p><figure>%rings%</figure></div>
<div><h3>A part that kept falling over</h3><p>The optional jacket’s front half stands on a strip only 1 to 3 mm wide. Seven thin peel-off pads (blue) now hold it to the bed.</p><figure>%ears%</figure></div></div>

<h2 id="files">The files</h2>
<p>You are free to copy, print, build and change all of this, as long as you credit it and do not sell it or use it commercially (<a href="https://github.com/hckmstrrahul/kebabstick/blob/main/LICENSE">CC BY-NC 4.0</a>).</p>
<p>The print files are Bambu Studio projects, already arranged one colour to a plate. Everything else is in the <a href="https://github.com/hckmstrrahul/kebabstick">GitHub repository</a>.</p>
<div class="dl"><a href="https://github.com/hckmstrrahul/kebabstick/raw/main/print/Candlestick_120mm_beads_X2D.3mf"><b>Beads and pedestal</b><span>7 plates, 3.0 MB</span><code>Candlestick_120mm_beads_X2D.3mf</code></a>
<a href="https://github.com/hckmstrrahul/kebabstick/raw/main/print/Candlestick_stepper_case_X2D.3mf"><b>Case, lid and knob</b><span>7 plates (three optional), 6.0 MB</span><code>Candlestick_stepper_case_X2D.3mf</code></a>
<a href="https://github.com/hckmstrrahul/kebabstick/raw/main/print/Candlestick_nameplate_X2D.3mf"><b>Nameplate</b><span>1 plate, 0.1 MB</span><code>Candlestick_nameplate_X2D.3mf</code></a>
<a href="https://github.com/hckmstrrahul/kebabstick/raw/main/firmware/candlestick_stepper/candlestick_stepper.ino"><b>Motor code</b><span>Arduino sketch for the XIAO ESP32-C3</span><code>candlestick_stepper.ino</code></a></div>
<table><tbody><tr><th>Original artwork</th><td><a href="https://candlestick-art-1.vercel.app/option-4.html">Interactive candlestick</a></td></tr><tr><th>More pages</th><td><a href="guide.html">3D build guide</a>, <a href="wiring.html">wiring</a>, <a href="jacket.html">jacket</a>, <a href="nameplate.html">nameplate</a>, <a href="builder.html">colour builder</a></td></tr><tr><th>Model scripts</th><td><a href="https://github.com/hckmstrrahul/kebabstick/tree/main/tools"><code>tools/</code></a> on GitHub</td></tr></tbody></table>

<h2 id="next">Upgrade ideas</h2>
<p>The board inside has Wi-Fi and Bluetooth. So far the code uses Wi-Fi for one thing, the <a href="#stock">stock mode</a>. None of the ideas below is built. All of them need only new code: the case stays shut and the wiring stays the same.</p>
<h3>The knob controls other things</h3>
<table class="st"><thead><tr><th>Idea</th><th>How it would work</th></tr></thead><tbody>
<tr><th>Volume or media dial</th><td>The board pairs with a laptop or phone as a Bluetooth keyboard. Turning the knob changes the volume or moves through a video, and the candle speed follows as it does now.</td></tr>
<tr><th>Scroll wheel or brush-size dial</th><td>The same pairing, sending scroll steps or shortcut keys instead.</td></tr>
<tr><th>Smart light dimmer</th><td>Over Wi-Fi, the knob sets the brightness of a smart bulb or an LED strip, through WLED, Home Assistant or MQTT.</td></tr>
<tr><th>A second gadget that follows it</th><td>Another ESP32 board (about $5) listens over ESP-NOW, a direct radio link between two boards. It could be a second Kebabstick turning in step, a desk fan, or a lamp that brightens as the candle speeds up.</td></tr></tbody></table>
<h3>Other things control the Kebabstick</h3>
<table class="st"><thead><tr><th>Idea</th><th>How it would work</th></tr></thead><tbody>
<tr><th>Price alert</th><td>The candle stays still until a price crosses a level I set, then spins at full speed.</td></tr>
<tr><th>Phone remote</th><td>A small web page served by the board, or a Bluetooth app, sets speed, direction and light effects.</td></tr>
<tr><th>Schedule</th><td>The board gets the time from the internet and turns only during market hours, or stops at night.</td></tr>
<tr><th>Focus timer</th><td>The candle turns for 25 minutes of work and stops for a 5-minute break. This needs no network at all.</td></tr>
<tr><th>Notifications</th><td>It spins up briefly for a calendar event, a finished print or a new message.</td></tr>
<tr><th>Smart home device</th><td>It appears in Home Assistant, so voice assistants and automations can start and stop it.</td></tr></tbody></table>
<h3>Worth adding first</h3>
<table class="st"><thead><tr><th>Idea</th><th>How it would work</th></tr></thead><tbody>
<tr><th>Wireless code updates</th><td>New code uploads over Wi-Fi, so the USB port is only needed for power.</td></tr>
<tr><th>Settings page</th><td>Wi-Fi name, top speed and light effects are changed from a web page and saved on the board, with no upload.</td></tr></tbody></table>
<h3>Limits to know</h3>
<table class="st"><thead><tr><th>Limit</th><th>What it means</th></tr></thead><tbody>
<tr><th>Bluetooth type</th><td>The board has Bluetooth Low Energy only. It can act as a keyboard, a dial or a remote, but not as a speaker or headphones.</td></tr>
<tr><th>Unofficial price source</th><td>Stock mode reads a price address on Groww’s website that needs no login. It is not an official service, so it can change or stop without notice.</td></tr>
<tr><th>Wi-Fi type</th><td>2.4 GHz networks only. The Wi-Fi name and password have to be stored on the board.</td></tr>
<tr><th>The knob only turns</th><td>It has no push button and it stops at both ends. Changing modes needs a trick. Stock mode uses one: hold it at zero for 5 seconds. As a volume dial it sends up and down steps, so it can drift from the real volume.</td></tr>
<tr><th>The lights follow the motor</th><td>The four LEDs are wired to the motor coils. They cannot show anything on their own.</td></tr>
<tr><th>Speed</th><td>The candle stalled at 10 rpm, so every idea has to work inside 1 to 8 rpm.</td></tr>
<tr><th>Step timing</th><td>The motor steps come from a timer, so Wi-Fi does not disturb them. With stock mode running, the candle turned smoothly.</td></tr>
<tr><th>Code space</th><td>With Wi-Fi included, the code fills 92% of the board’s storage. Wireless code updates need room for a second copy, so they would need the storage divided differently.</td></tr>
<tr><th>One radio</th><td>Wi-Fi and Bluetooth share one antenna and a small memory. One at a time is safe. Both together may be tight.</td></tr>
<tr><th>Free pins</th><td>Five pins are free (D0, D6, D7, D8, D9) for a button or a small screen. D8 and D9 also have a job at start-up, so they need care.</td></tr></tbody></table>

<h2 id="licence">Licence</h2>
<p>Kebabstick is shared under <a href="https://github.com/hckmstrrahul/kebabstick/blob/main/LICENSE">Creative Commons Attribution-NonCommercial 4.0</a> (CC BY-NC 4.0). That covers the 3D models, print files, code, scripts and this article.</p>
<table class="st"><thead><tr><th>Question</th><th>Answer</th></tr></thead><tbody>
<tr><th>You may</th><td>Copy, print, build, change and share it.</td></tr>
<tr><th>You must</th><td>Give credit: “Kebabstick by <a href="https://github.com/hckmstrrahul">hckmstrrahul</a> × <a href="https://x.com/shreyarao123">shreyarao123</a>. CC BY-NC 4.0.”</td></tr>
<tr><th>You may not</th><td>Use it commercially. Selling the files, prints made from them, or built units is not allowed without written permission.</td></tr></tbody></table>
<p>The original interactive candlestick belongs to Shreya. The three.js files used by the 3D pages and the printer settings from Bambu Studio keep their own terms.</p>
</main>
<footer><div><span>Kebabstick. <a href="https://github.com/hckmstrrahul">hckmstrrahul</a> × <a href="https://x.com/shreyarao123">shreyarao123</a>, Nov–Dec 2026.</span><span><a href="https://github.com/hckmstrrahul/kebabstick">GitHub</a> · <a href="https://candlestick-art-1.vercel.app/option-4.html">Original artwork</a> · <a href="https://github.com/hckmstrrahul/kebabstick/blob/main/LICENSE">CC BY-NC 4.0</a></span></div></footer>
<script>
if(matchMedia('(prefers-reduced-motion: reduce)').matches)document.querySelectorAll('video').forEach(v=>{v.removeAttribute('autoplay');v.pause();v.controls=true});
document.getElementById('cp').onclick=async e=>{const b=e.target,s=document.getElementById('src');try{await navigator.clipboard.writeText(s.textContent);b.textContent='Copied'}catch{getSelection().selectAllChildren(s);b.textContent='Selected, press Cmd+C'}setTimeout(()=>b.textContent='Copy code',2500)};
// small line chart with a hover readout. pts: [x, y, tooltip]
function chart(id,{pts,x1,xt,yt,xl,yl,label,notes=[]}){const W=820,H=330,L=46,R=16,T=34,B=52,X=v=>L+v/x1*(W-L-R),Y=v=>H-B-v/8*(H-T-B),box=document.getElementById(id);
let s=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${label}"><text x="0" y="14">${yl}</text>`;yt.forEach(v=>s+=`<path d="M${L} ${Y(v)}H${W-R}" stroke="var(--line)"/><text x="${L-12}" y="${Y(v)+5}" text-anchor="end">${v}</text>`);xt.forEach(([v,t])=>s+=`<text x="${X(v)}" y="${H-B+24}" text-anchor="middle">${t}</text>`);s+=`<text x="${(L+W-R)/2}" y="${H-4}" text-anchor="middle">${xl}</text><path d="M${pts.map(p=>X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)).join('L')}" fill="none" stroke="var(--mark)" stroke-width="2.5" stroke-linejoin="round"/>`;
notes.forEach(([x,y,t,a,dx,dy])=>s+=`<circle cx="${X(x)}" cy="${Y(y)}" r="5" fill="var(--mark)" stroke="var(--bg)" stroke-width="2"/><text class="k" x="${X(x)+dx}" y="${Y(y)+dy}" text-anchor="${a}">${t}</text>`);
box.innerHTML=s+`<g class="hv" style="display:none"><path stroke="var(--muted)"/><circle r="5" fill="var(--mark)" stroke="var(--bg)" stroke-width="2"/></g></svg><div class="tip"></div>`;const svg=box.firstChild,g=svg.querySelector('.hv'),tip=box.lastChild;
svg.onpointermove=e=>{const b=svg.getBoundingClientRect(),v=((e.clientX-b.left)/b.width*W-L)/(W-L-R)*x1,p=pts.reduce((a,c)=>Math.abs(c[0]-v)<Math.abs(a[0]-v)?c:a),x=X(p[0]),y=Y(p[1]);g.style.display='';g.children[0].setAttribute('d',`M${x} ${T}V${H-B}`);g.children[1].setAttribute('cx',x);g.children[1].setAttribute('cy',y);tip.style.display='block';tip.style.left=Math.min(b.width-70,Math.max(70,x/W*b.width))+'px';tip.style.top=y/H*b.height+'px';tip.textContent=p[2]};svg.onpointerleave=()=>{g.style.display='none';tip.style.display='none'}}
const rpm=k=>k<=4?0:Math.min(8,1+7*(k/100*4095/4000-.04)/.96),sp=[[0,0,'0%: stopped'],[3.9,0,'Below 4%: stopped'],[4,1,'Just above 4%: 1.0 rpm, 60 s a turn']];for(let k=5;k<=100;k++)sp.push([k,rpm(k),`${k}%: ${rpm(k).toFixed(1)} rpm, ${(60/rpm(k)).toFixed(0)} s a turn`]);
chart('c1',{pts:sp,x1:100,xt:[[0,'0%'],[25,'25%'],[50,'50%'],[75,'75%'],[100,'100%']],yt:[0,2,4,6,8],xl:'Knob position',yl:'Speed (rpm)',label:'Speed rises evenly from 1 rpm just above 4% of the knob to 8 rpm at full.',notes:[[4,1,'1 rpm','start',14,18],[50,rpm(50),'4.4 rpm','start',14,18],[100,8,'8 rpm','end',-4,18]]});
const lg=%log%;chart('c2',{pts:lg.map(p=>[p[0],p[2],`${p[0]} s: ${p[2].toFixed(1)} rpm`]),x1:75,xt:[[0,'0 s'],[15,'15 s'],[30,'30 s'],[45,'45 s'],[60,'60 s'],[75,'75 s']],yt:[0,2,4,6,8],xl:'Time at full knob',yl:'Speed the board asked for (rpm)',label:'The board asked for 7 rpm for about 50 seconds, then dropped to about 2.6 rpm within a few seconds.',notes:[[50,7,'Contact lost','start',14,5]]});
</script></body></html>
