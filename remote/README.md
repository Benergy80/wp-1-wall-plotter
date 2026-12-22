# wp-3 remote

A phone page for the plotter. It replaces ESP3D's stock interface on the ESP32.

- `index.html` the whole page, one file. Opened anywhere but on the plotter it runs as a demo.
- `index.html.gz` the same, compressed, which is what goes on the ESP32.

## What it does

- Lists the drawings stored on the ESP32 and previews the one you pick.
- Sends a drawing from the phone. An SVG is turned into plotter G-code in the browser and scaled to fit the 900 × 700 mm drawing area. A G-code file is sent as it is.
- Draw, pause with pen up, resume with pen down, stop.
- "Pen is at start mark", pen up, pen down.

## Installing

1. Flash ESP3D 3.x on the ESP32 with its G-code host feature on (that is what streams a stored file to Marlin).
2. Open ESP3D's own page once, and upload `index.html.gz` to the ESP32's file system. ESP3D serves it as the home page from then on. `/?forcefallback=yes` brings the stock page back.

## How it talks to ESP3D

All from ESP3D's documented web handlers (https://esp3d.io/esp3d/version-3x/documentation/api/webhandlers/):

| Action | Request |
|---|---|
| List drawings | `GET /files?path=/` |
| Send a drawing | `POST /files` |
| Draw | `GET /command?cmd=[ESP700]/fs/<file>` |
| Progress | `GET /command?cmd=[ESP701]json` |
| Pause, resume, stop | `[ESP701]action=PAUSE`, `RESUME`, `ABORT` |
| Pen, position | `M280 P0 S90`, `M280 P0 S50`, `G92 X0 Y400` passed to Marlin |

## Not yet tried on hardware

This page has only run in its demo mode. To check on the first real ESP32:

- the `/fs/` prefix ESP3D expects in `[ESP700]`,
- the upload field names ESP3D expects on `/files`,
- how much room the ESP32's file system has (drawings are stored there, not on the microSD card),
- the pen angles, which must match the firmware's (90 up, 50 down).
