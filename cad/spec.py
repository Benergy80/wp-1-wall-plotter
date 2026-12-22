"""Shared dimensions (mm). Frame: x across the wall, y up the wall, z out from the wall (z=0 is the wall)."""

# deck (the flat plate everything bolts to)
DECK_Z0, DECK_T = 24.0, 3.0
DECK_TOP = DECK_Z0 + DECK_T
BAR = (-68.0, 68.0, -23.0, 23.0)      # motor bar  x0,x1,y0,y1
LOBE = (-34.0, 34.0, 0.0, 58.0)       # servo lobe
TRAY = (-40.0, 40.0, -149.0, 0.0)     # board tray
CORNER_R = 3.0

# cover
COVER_WALL = 2.0
COVER_TOP = 66.0                      # outside; inside ceiling is COVER_TOP - COVER_WALL.
                                      # 6 mm deeper than wp-1: the screen, wheel and card reader live in that layer

# motors / pulleys (pulley axis spacing 90, close to Mural's 89.5)
MOTOR_X = 45.0
MOTOR_SIZE, MOTOR_LEN = 42.3, 20.0
MOTOR_HOLE = 15.5                      # NEMA 17: 31 mm hole square
PULLEY_Z0 = 28.0
BELT_Z = 38.5
IDLER = (53.0, -8.0)                   # right idler xy; left is mirrored
IDLER_BOSS_TOP = 36.5

# Mini-Rambo 1.3a, from the UltiMachine Gerber outline and drill file
BOARD_L, BOARD_W, BOARD_T = 105.0, 71.0, 1.6
BOARD_HOLE_INSET = 5.0                 # 3.0 mm holes, 95 x 61 pattern
BOARD_Y0 = -138.0                      # bottom (USB) edge of the board
STANDOFF_H = 5.0
BOARD_Z = DECK_TOP + STANDOFF_H

# one M3x45 per corner, from the face: cover column, deck, then an insert in the top of the foot
COLUMN_D = 8.6
BOLT_HEAD_Z = 62.5                     # underside of the bolt head, in a counterbore in the face
FEET = ((28.0, 52.2), (-28.0, 52.2), (31.0, -143.0), (-31.0, -143.0))
FOOT_D = 12.0

# pen lift
SLEEVE_OD, SLEEVE_ID = 22.0, 16.5
SLEEVE_Z0, SLEEVE_Z1 = 8.0, 78.0       # pen down
TOWER_OD, TOWER_TOP = 28.0, 52.0
TAB_X = (-8.0, -4.0)
SERVO_AXIS_Y, SERVO_AXIS_Z = 30.5, 37.1
SERVO_PAD_Z = 31.0
ARM_R = 11.0
ARM_DOWN_DEG = -18.0                   # pen down; pen up is +18
PEN_TRAVEL = 6.8

# USB-C PD trigger, clipped under the cover ceiling
PD_X = (10.0, 22.0)
PD_LEN = 25.0

INSERT_D = 4.2                         # hole for M3 x 4 x 5 heat-set insert
M3_CLEAR = 3.4


def board_xy(xb, yb):
    """Gerber coordinates (mm) -> bot frame. Board is portrait, USB edge down, parts facing out."""
    return (-(yb - 60.5), (xb - 25.0) + BOARD_Y0)


# wp-2: screen, wheel and card reader, all hung under the cover ceiling
OLED_XY = (8.0, -86.0)                 # centre of a 1.3 inch I2C OLED module
OLED_PCB = (36.0, 34.0)
OLED_WINDOW = (30.0, 16.0)             # opening, 1 mm above the module centre
WHEEL_XY = (-25.5, -114.0)             # EC11 encoder, shaft through the face
SD_X = (-17.0, 7.0)                    # microSD breakout, card slot in the bottom wall
SD_LEN = 42.0

# wp-3: ESP32 dev board (ESP3D) under the cover ceiling, over the servo. 55 x 28 mm is the common
# DevKitC size; measure the board you have and change these two lines.
ESP_X = (-27.5, 27.5)
ESP_Y = (19.5, 47.5)
ESP_DROP = 5.1                         # ceiling to the underside of the board (3.5 mm module + 1.6 mm board)
