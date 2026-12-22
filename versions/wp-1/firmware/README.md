# Firmware

Marlin 2.1.3, polargraph kinematics, for the UltiMachine Mini-Rambo 1.3a.

- `config/Configuration.h`, `config/Configuration_adv.h`: the Marlin Polargraph example with the changes below
- `wall-plotter-minirambo.hex`: compiled from them (PlatformIO env `rambo`). Compiles clean; not yet flashed or run on the board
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
| SERVO0_PIN | 9 | P1 header pin 2 |
| PWM_MOTOR_CURRENT | 700 mA | 1 A motors |
| EEPROM_SETTINGS | on | M500 keeps the wall size |
| LCD, SD card | off | not fitted |

## First run, over USB at 250000 baud

    M665 L-750 R750 T750 B-750   ; wall pins: change to half your measured pin distance, then M500
    M280 P0 S90                  ; servo to mid travel, fit the lift arm level
    G92 X0 Y400                  ; tell Marlin where the pen is (here: centred, 350 mm below the pins)
    G1 X50 F1200                 ; short move to check direction

- Do not send G28. There are no switches, so the motors would wind the belts to the end.
- If a motor runs the wrong way, turn its plug round or flip INVERT_X_DIR / INVERT_Y_DIR.
- If the steppers time out (2 minutes idle) the bot can slip; set the position again with G92.
- The Z socket stays empty. The example keeps a Z axis and this config leaves it alone.
