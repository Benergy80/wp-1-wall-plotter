# wp-3 wall plotter

A hanging pen plotter in the style of [Mural](https://getmural.me), rebuilt around an UltiMachine Mini-Rambo 1.3a. The bot climbs two belts pinned to the wall, carries its own board and motors, and lifts the pen with a servo. Drawings live on a microSD card: turn the wheel to scroll the list on the screen, press to draw. A Wi-Fi board inside serves a page for uploading and starting drawings from a phone.

ChiLab+Burtonwood.

![front](docs/front.png)

| | |
|---|---|
| ![angle](docs/angle.png) | ![signature](docs/signature.png) |

**Status: version 3, untested.** The housing is checked for collisions in CAD and the firmware compiles. Nothing has been printed, wired or flashed yet.

## Versions

- **wp-3** (this folder): adds an ESP32 Wi-Fi board running ESP3D, for a phone page.
- **wp-2**: adds a 1.3 inch screen, an encoder wheel and a microSD reader, so the bot draws without a computer. Kept in [`versions/wp-2`](versions/wp-2) and as the git tag `wp-2`. [Its portal](https://benergy80.github.io/wp-1-wall-plotter/versions/wp-2/site/).
- **wp-1**: the first version, driven over USB. Kept whole in [`versions/wp-1`](versions/wp-1) and as the git tag `wp-1`. [Its portal](https://benergy80.github.io/wp-1-wall-plotter/versions/wp-1/site/).

## What is here

| Folder | Contents |
|---|---|
| `print/` | STL and STEP for every printed part, the two-colour cover as a 3MF, and the whole bot as STEP |
| `cad/` | build123d source. Every dimension is in `spec.py` |
| `firmware/` | Marlin 2.1.3 config for the Mini-Rambo in polargraph mode, a compiled `.hex`, and `build.sh` |
| `site/` | The build portal: wall simulator, parts list, wiring diagram, animated build steps, firmware notes |
| `remote/` | The phone page the plotter serves over Wi-Fi. Opens in demo mode anywhere else |
| `index.html`, `media/` | The launch page, its renders and film |
| `render/`, `film/` | The Blender scene behind the renders, and the film's edit and music scripts |

## The portal

Online: https://benergy80.github.io/wp-1-wall-plotter/

Or locally, from the repo root:

    python3 -m http.server 8796 --bind 127.0.0.1

Then open http://127.0.0.1:8796

## Printed parts

| Part | Pieces | File |
|---|---|---|
| Chassis | 1 | `print/chassis.stl` |
| Cover, two colours | 1 | `print/cover_two_colour.3mf` (or `cover_body.stl` + `cover_inlay.stl`) |
| Pen sleeve | 1 | `print/pen_sleeve.stl` |
| Lift arm | 1 | `print/lift_arm.stl` |
| Wheel | 1 | `print/wheel.stl` |
| Foot | 4 | `print/foot.stl` |

The cover prints face down. Its inlay body takes the same filament as the pen sleeve and the wheel. The pen sleeve needs a little support under its tab and thumbscrew boss.

## Bought parts

Mini-Rambo 1.3a, two NEMA 17 pancake steppers (1 A), two 16-tooth GT2 pulleys (5 mm bore), two 623ZZ bearings, GT2 belt, MG90S servo, 1.3 inch I2C OLED (SH1106), EC11 rotary encoder, 5 V microSD breakout, ESP32-WROOM dev board, logic level shifter, USB-C PD trigger module (20 V) and charger, M3 screws and heat-set inserts, a Crayola broad-line marker. Quantities and screw lengths are in the portal's parts list.

## Firmware

`firmware/README.md` has the settings and the first-run commands. There are no homing switches: position is set from the Set up menu (or `G92`), and `G28` must not be sent.

## To settle before building

- The motor shaft length (22 mm assumed) and the marker diameter (16.5 mm bore) need measuring.
- Signal pins on the P1, P2 and P3 headers are from the board's published pin table. The 5 V and ground pins need checking with a meter.
- The Wi-Fi board clips assume a 55 × 28 mm ESP32 dev board, and ESP3D has not been tried with this build.
- The screen and card-reader rails assume a 36 × 34 mm screen board and a 24 × 42 mm reader; measure the ones you buy.
- Motor direction, servo angles and motor current are set on the bench.

## Rebuilding the CAD

Needs the `cad` tool from [text-to-cad](https://github.com/earthtojake/text-to-cad).

    cad run cad/assembly.py
    cad model export <id> site/models/bot.glb

## Licence

The housing design, print files, CAD source and portal are licensed [CC BY-NC 4.0](LICENSE): share and adapt with credit to ChiLab+Burtonwood, not for commercial use.

Two parts carry their own licences: the files in `firmware/` are derived from Marlin and stay under GPL-3.0, and `site/vendor/` is three.js under MIT.

## Credits and sources

- Layout and concept follow Mural by Nik Ivanov (CC BY-NC 4.0). The housing geometry here is new.
- Board outline, hole pattern and connector positions are from UltiMachine's published Mini-Rambo Gerber, drill and placement files.
- The firmware config is derived from Marlin's Polargraph example (GPL-3.0). The `.hex` is built from Marlin 2.1.3, source at https://github.com/MarlinFirmware/Marlin/tree/2.1.3
- `site/vendor/` holds three.js (MIT).
