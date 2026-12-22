# Firmware

Marlin 2.1.3, polargraph kinematics, for the UltiMachine Mini-Rambo 1.3a.

- `config/Configuration.h`, `config/Configuration_adv.h`: the Marlin Polargraph example with the changes below
- `wp-3-minirambo.hex`: compiled from them (PlatformIO env `rambo`). Compiles; not yet flashed or run on the board
- `build.sh`: rebuild. `./build.sh -t upload` flashes over USB

## What was changed from Marlin's Polargraph example

| Setting | Value | Why |
|---|---|---|
| MOTHERBOARD | BOARD_MINIRAMBO | this board |
| X/Y endstop pin overrides | removed | they were for a RUMBA |
| Endstop hit state | LOW | no switches fitted; an empty input reads HIGH |
| NO_MOTION_BEFORE_HOMING, HOME_AFTER_DEACTIVATE | off | no switches, position is set with G92 |
| Steps per mm | 100 | 16-tooth GT2 pulley, 1/16 stepping |
| Max feedrate | 60 mm/s | a hanging bot swings if driven hard |
| Acceleration | 300 mm/s² | same reason |
| X and Y range | ±750 mm | wall pins 1500 mm apart, X0 Y0 midway between them and 750 mm below |
| POLARGRAPH_MAX_BELT_LEN | 1700 mm | |
| SERVO0_PIN | 18 | P1 header pin 3. Pin 9 is the wheel's push switch |
| SERIAL_PORT_2 | 2, 115200 baud | ESP32 running ESP3D on P3 pins 3 (TX2, pin 16) and 5 (RX2, pin 17). Serial 1 could not be used: its pins clash with Marlin's LCD pin map for this board |
| U8GLIB_SH1106 | on | 1.3 inch I2C OLED on P3 pins 8 (SDA) and 6 (SCL), with Marlin's menus |
| Encoder | board defaults | A on pin 14 (P2-5), B on pin 72 (P2-3), switch on pin 9 (P1-2) |
| SDSUPPORT | on | microSD breakout on P2: MISO 1, SCK 2, CS 4, MOSI 6. SD_DETECT_PIN is -1 |
| PEN_UP_DOWN_MENU | on | pen up and down from the wheel |
| CUSTOM_MENU_MAIN | "Pause and pen" | Pause, pen up (M25 then M280 S90); Resume, pen down; Resume, pen up; Pen up; Pen down. Shown while drawing |
| CUSTOM_MENU_CONFIG | "Set up" | Under Configuration, idle only: Pen is at start mark (G92 X0 Y400), Go to start mark, Motors off |
| EVENT_GCODE_SD_ABORT | M280 P0 S90 | Stop lifts the pen. The example's G28XY would home with no switches |
| DEFAULT_STEPPER_TIMEOUT_SEC | 0 | motors keep holding the bot through a pause |
| PWM_MOTOR_CURRENT | 700 mA | 1 A motors |
| EEPROM_SETTINGS | on | M500 keeps the wall size |

## Wi-Fi

The ESP32 runs ESP3D 3.x (https://esp3d.io/esp3d/version-3x/documentation/api/webhandlers/), built for Marlin with its serial port on Serial 2 (GPIO 16 receive, GPIO 17 transmit) at 115200 baud and its G-code host feature on. The Mini-Rambo's transmit line is 5 V and must reach the ESP32 through a level shifter. The phone page in `../remote/` replaces ESP3D's stock interface. Neither has been flashed or tried with this build.

## Drawing from the card

Copy G-code files to the microSD card. Hang the bot with its pen on the start mark (centred between the pins, 350 mm below them), choose Configuration > Set up > Pen is at start mark, then pick a file from the card menu.

## First run, over USB at 250000 baud

    M665 L-750 R750 T750 B-750   ; wall pins: change to half your measured pin distance, then M500
    M280 P0 S90                  ; servo to mid travel, fit the lift arm level
    G92 X0 Y400                  ; tell Marlin where the pen is (here: centred, 350 mm below the pins)
    G1 X50 F1200                 ; short move to check direction

- Do not send G28. There are no switches, so the motors would wind the belts to the end.
- If a motor runs the wrong way, turn its plug round or flip INVERT_X_DIR / INVERT_Y_DIR.
- The pen scripts use S90 for up and S50 for down. Change them in `Configuration_adv.h` to the angles your servo needs, and use the same angles in your G-code.
- Marlin's own Pause Print menu item and a plain M25 do not lift the pen. Use Pause and pen > Pause, pen up.
- The Z socket stays empty. The example keeps a Z axis and this config leaves it alone.
