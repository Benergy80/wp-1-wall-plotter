"""Printed parts: chassis, cover, pen sleeve, lift arm, foot. All print without supports
(chassis deck-down, cover ceiling-down, sleeve and feet upright, arm flat)."""
import math

import build123d as bd
from cad import model
from cad.build123d import memo

import spec as S

SIGNATURE = "ChiLab+Burtonwood"
BODY, BLACK, ORANGE = "#d6d6d1", "#1b1c1f", "#ff5a1f"   # one light grey, black details, one orange


def rect(b):
    x0, x1, y0, y1 = b
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2) * bd.Rectangle(x1 - x0, y1 - y0)


def outline():
    sk = rect(S.BAR) + rect(S.LOBE) + rect(S.TRAY)
    return bd.fillet(sk.vertices(), radius=S.CORNER_R)


def box(x0, x1, y0, y1, z0, z1):
    return bd.Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * bd.Box(x1 - x0, y1 - y0, z1 - z0)


def cyl(x, y, z0, z1, d):
    return bd.Pos(x, y, z0) * bd.Cylinder(d / 2, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))


def xcyl(x0, x1, y, z, d):
    c = bd.Cylinder(d / 2, x1 - x0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    return bd.Pos(x0, y, z) * bd.Rot(0, 90, 0) * c


def board_holes():
    i = S.BOARD_HOLE_INSET
    pts = [(25 + i, 25 + i), (130 - i, 25 + i), (25 + i, 96 - i), (130 - i, 96 - i)]
    return [S.board_xy(*p) for p in pts]


@model
def chassis():
    T = S.DECK_TOP
    body = bd.Pos(0, 0, S.DECK_Z0) * bd.extrude(outline(), S.DECK_T)
    # pen tower
    body += cyl(0, 0, T, S.TOWER_TOP, S.TOWER_OD)
    # board standoffs
    for x, y in board_holes():
        body += cyl(x, y, T, T + S.STANDOFF_H, 8)
    # idler bosses
    for s in (1, -1):
        body += cyl(s * S.IDLER[0], S.IDLER[1], T, S.IDLER_BOSS_TOP, 7.5)
    # servo cradle: pad under the case, a post behind each ear
    body += box(6.8, 29.5, 24.6, 47.4, T, S.SERVO_PAD_Z)
    body += box(13.6, 21.6, 19.9, 24.4, T, 43.2)
    body += box(13.6, 21.6, 47.6, 52.1, T, 43.2)

    # --- cuts ---
    body -= cyl(0, 0, S.DECK_Z0 - 1, S.TOWER_TOP + 1, S.SLEEVE_OD + 0.6)
    body -= box(S.TAB_X[0] - 0.4, S.TAB_X[1] + 0.4, 0, 16, T, S.TOWER_TOP + 1)   # key slot for the sleeve tab
    for x, y in board_holes():
        body -= cyl(x, y, S.DECK_Z0 - 1, T + S.STANDOFF_H + 1, S.INSERT_D)
    for s in (1, -1):
        body -= cyl(s * S.IDLER[0], S.IDLER[1], S.IDLER_BOSS_TOP - 6, S.IDLER_BOSS_TOP + 1, S.INSERT_D)
        mx = s * S.MOTOR_X
        body -= cyl(mx, 0, S.DECK_Z0 - 1, T + 1, 23.0)                             # motor pilot
        for dx in (-S.MOTOR_HOLE, S.MOTOR_HOLE):
            for dy in (-S.MOTOR_HOLE, S.MOTOR_HOLE):
                body -= cyl(mx + dx, dy, S.DECK_Z0 - 1, T + 1, S.M3_CLEAR)
        body -= box(s * 29 - 7, s * 29 + 7, -31, -26, S.DECK_Z0 - 1, T + 1)        # motor lead slot
    for x, y in S.FEET:
        body -= cyl(x, y, S.DECK_Z0 - 1, T + 1, S.M3_CLEAR)
    for y in (22.25, 49.75):                                                        # servo ear screws
        body -= xcyl(12, 22, y, S.SERVO_AXIS_Z, 1.7)
    body.label = "chassis"
    body.color = BODY
    return body


def label(text, x, y, size, bold=False, left=False):
    """Text sunk 0.4 mm into the face of the cover."""
    t = bd.Text(text, font_size=size, font="Arial", font_style=bd.FontStyle.BOLD if bold else bd.FontStyle.REGULAR,
                align=(bd.Align.MIN if left else bd.Align.CENTER, bd.Align.CENTER))
    return bd.Pos(x, y, S.COVER_TOP - 0.4) * bd.extrude(t, 0.6)


def rails(x0, x1, y0, y1, ceil, pcb_z):
    """Two ribs with lips, hanging from the cover ceiling, that a board slides between along y."""
    r = box(x0 - 1.5, x0 - 0.3, y0, y1, ceil - pcb_z - 1.0, ceil) + box(x1 + 0.3, x1 + 1.5, y0, y1, ceil - pcb_z - 1.0, ceil)
    r += box(x0 - 0.3, x0 + 0.9, y0, y1, ceil - pcb_z - 1.0, ceil - pcb_z - 0.1)
    r += box(x1 - 0.9, x1 + 0.3, y0, y1, ceil - pcb_z - 1.0, ceil - pcb_z - 0.1)
    return r


def frame(x, y, w, hgt, width=0.8):
    z = S.COVER_TOP - 0.4
    return box(x - w / 2, x + w / 2, y - hgt / 2, y + hgt / 2, z, z + 0.6) - box(x - w / 2 + width, x + w / 2 - width, y - hgt / 2 + width, y + hgt / 2 - width, z - 1, z + 2)


def ring(x, y, d, width=0.8):
    z = S.COVER_TOP - 0.4
    return cyl(x, y, z, z + 0.6, d + width) - cyl(x, y, z - 1, z + 2, d - width)


@memo
def cover_solids():
    """The cover as two bodies for a two-colour print: the shell, and the inlay that fills its marks."""
    T = S.DECK_TOP
    h = S.COVER_TOP - T
    w = S.COVER_WALL
    shell = bd.Pos(0, 0, T) * bd.extrude(outline(), h)
    shell = bd.chamfer(shell.edges().group_by(bd.Axis.Z)[-1], 0.8)                  # crisp edge round the face
    shell -= bd.Pos(0, 0, T) * bd.extrude(bd.offset(outline(), amount=-w), h - w)
    ceil = S.COVER_TOP - w
    # bolt columns at the four corners
    for x, y in S.FEET:
        shell += cyl(x, y, T, ceil, S.COLUMN_D)
    # rails that hold the USB-C PD trigger against the ceiling
    y0, y1 = S.TRAY[2] + w, S.TRAY[2] + w + S.PD_LEN
    for s, xe in ((-1, S.PD_X[0]), (1, S.PD_X[1])):
        shell += box(xe + s * 0.3, xe + s * 1.5, y0, y1, ceil - 2.6, ceil) if s > 0 else box(xe - 1.5, xe - 0.3, y0, y1, ceil - 2.6, ceil)
        lip = (xe - 0.3, xe + 0.9) if s < 0 else (xe - 0.9, xe + 0.3)
        shell += box(lip[0], lip[1], y0, y1, ceil - 2.6, ceil - 1.7)

    # rails for the card reader (slides in from above the board, card slot in the bottom wall)
    shell += rails(S.SD_X[0], S.SD_X[1], y0, y0 + S.SD_LEN, ceil, pcb_z=1.6)
    # rails and an end stop for the screen: glass against the ceiling, board under it
    ox, oy = S.OLED_XY
    hw, hh = S.OLED_PCB[0] / 2, S.OLED_PCB[1] / 2
    shell += rails(ox - hw, ox + hw, oy - hh, oy + hh, ceil, pcb_z=3.2)
    shell += box(ox - 12, ox + 12, oy + hh + 0.2, oy + hh + 1.4, ceil - 3.2, ceil)

    # corner clips for the Wi-Fi board: it slides in from the pen side, antenna end over the servo
    ex0, ex1 = S.ESP_X
    ey0, ey1 = S.ESP_Y
    zl = ceil - S.ESP_DROP
    for ya in (ey0, ey1 - 6):
        shell += box(ex0 - 1.5, ex0 - 0.3, ya, ya + 6, zl - 1.0, ceil) + box(ex0 - 0.3, ex0 + 0.9, ya, ya + 6, zl - 1.0, zl - 0.1)
        shell += box(ex1 + 0.3, ex1 + 1.5, ya, ya + 6, zl - 1.0, ceil) + box(ex1 - 0.9, ex1 + 0.3, ya, ya + 6, zl - 1.0, zl - 0.1)
    shell += box(-8, 8, ey1 + 0.2, ey1 + 1.4, zl - 1.0, ceil)

    for x, y in S.FEET:                                                             # bolts show on the face
        shell -= cyl(x, y, T - 1, S.COVER_TOP + 1, S.M3_CLEAR)
        shell -= cyl(x, y, S.BOLT_HEAD_Z, S.COVER_TOP + 1, 6.2)
    shell -= cyl(0, 0, ceil - 1, S.COVER_TOP + 1, 30)                               # pen
    for s in (1, -1):
        a, b = sorted((s * 36, s * 70))                                             # belt windows
        shell -= box(a, b, -10, 25, 33, 45)
        a, b = sorted((s * 44, s * 70))
        shell -= box(a, b, -25, -10, 33, 45)
        shell -= cyl(s * S.MOTOR_X, 0, ceil - 1, S.COVER_TOP + 1, 16)               # round window on each pulley
    yb = S.TRAY[2]
    shell -= box(-12.5, 5.5, yb - 1, yb + w + 1, S.BOARD_Z, S.BOARD_Z + 16)         # USB-B
    cx = sum(S.PD_X) / 2
    shell -= box(cx - 5, cx + 5, yb - 1, yb + w + 1, ceil - 5.2, ceil - 1.4)        # USB-C
    for i in range(5):                                                              # dot grid vent
        for j in range(4):
            shell -= cyl(10 + i * 4, -121 + j * 4, ceil - 1, S.COVER_TOP + 1, 2.2)
    ww, wh = S.OLED_WINDOW
    shell -= box(ox - ww / 2, ox + ww / 2, oy + 1 - wh / 2, oy + 1 + wh / 2, ceil - 1, S.COVER_TOP + 1)   # screen
    shell -= cyl(*S.WHEEL_XY, ceil - 1, S.COVER_TOP + 1, 7.3)                       # encoder bushing
    sx = sum(S.SD_X) / 2
    shell -= box(sx - 6.5, sx + 6.5, yb - 1, yb + w + 1, ceil - 4.0, ceil - 1.4)    # microSD card
    # everything printed in the second colour: lettering, rings, panel line, signature
    marks = box(-37, 37, -26.4, -25.6, S.COVER_TOP - 0.4, S.COVER_TOP + 1)
    marks += ring(-S.MOTOR_X, 0, 21.5) + ring(S.MOTOR_X, 0, 21.5) + ring(0, 0, 35.5, 1.2) + ring(*S.WHEEL_XY, 30.5)
    marks += frame(ox, oy + 1, ww + 4, wh + 4)
    for m in (label("wp-3", -33, -44, 11, bold=True, left=True),
              label("wall plotter", -33, -55, 4.0, bold=True, left=True),
              label("polargraph  mini-rambo  wifi", -33, -61.5, 4.0, bold=True, left=True),
              label("usb  sd", -5, -143.5, 4.0, bold=True),
              label("file", S.WHEEL_XY[0], S.WHEEL_XY[1] - 19.5, 4.0, bold=True),
              label("pwr 20v", cx + 1, -143.5, 4.0, bold=True),
              label("left", -S.MOTOR_X, -17, 4.0, bold=True),
              label("right", S.MOTOR_X, -17, 4.0, bold=True),
              label("pen", 0, -21.5, 4.0, bold=True)):
        marks += m
    inlay = shell & marks
    body = shell - marks - signature()          # the signature is sunk into the body, not coloured
    return body, inlay


def signature():
    """The edition signature: small, sunk 0.5 mm into the right side wall at its bottom end,
    reading bottom to top like a spine."""
    t = bd.Text(SIGNATURE, font_size=4.5, font="Arial", align=(bd.Align.MIN, bd.Align.CENTER))
    x = S.TRAY[1]
    plane = bd.Plane(origin=(x - 0.5, S.TRAY[2] + 7, 33.5), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return plane * bd.extrude(t, 1.0)


@model
def cover_body():
    body = cover_solids()[0]
    body.label = "cover_body"
    body.color = BODY
    return body


@model
def cover_inlay():
    inlay = cover_solids()[1]
    inlay.label = "cover_inlay"
    inlay.color = ORANGE
    return inlay


@model
def cover():
    return bd.Compound(children=[cover_body().shape, cover_inlay().shape], label="cover")


@model
def cover_print():
    """Both colours turned face down on the bed, as they print."""
    flip = bd.Pos(0, 0, S.COVER_TOP) * bd.Rot(180, 0, 0)
    return bd.Compound(children=[flip * cover_body().shape, flip * cover_inlay().shape], label="cover_print")


@model
def pen_sleeve():
    """Modelled pen-down. Slides in the tower; the tab keys it and takes the servo pin."""
    z0, z1 = S.SLEEVE_Z0, S.SLEEVE_Z1
    pin_z = S.SERVO_AXIS_Z + S.ARM_R * math.sin(math.radians(S.ARM_DOWN_DEG))
    body = cyl(0, 0, z0, z1, S.SLEEVE_OD)
    body += box(S.TAB_X[0], S.TAB_X[1], 8, 26, pin_z - 4.65, pin_z + 4.65)
    body += box(9, 14, -4, 4, z1 - 10, z1 - 2)                                      # thumbscrew boss
    body -= cyl(0, 0, z0 - 1, z1 + 1, S.SLEEVE_ID)
    body -= box(S.TAB_X[0] - 1, S.TAB_X[1] + 1, 17, 27, pin_z - 1.65, pin_z + 1.65) # fork for the pin
    body -= xcyl(7, 15, 0, z1 - 6, S.INSERT_D)
    body.label = "pen_sleeve"
    body.color = ORANGE
    return body


@model
def lift_arm():
    """Modelled pen-down. Presses onto the servo spline. The pin is an M3 x 8 screw fitted last,
    through the sleeve fork, so the sleeve and the servo can both drop in from above."""
    ay, az = S.SERVO_AXIS_Y, S.SERVO_AXIS_Z
    a = math.radians(S.ARM_DOWN_DEG)
    py, pz = ay - S.ARM_R * math.cos(a), az + S.ARM_R * math.sin(a)
    hub = xcyl(-3.5, -0.5, ay, az, 9)
    end = xcyl(-3.5, -0.5, py, pz, 6)
    bar = bd.Pos(-2, (ay + py) / 2, (az + pz) / 2) * bd.Rot(S.ARM_DOWN_DEG, 0, 0) * bd.Box(3, S.ARM_R, 6)
    body = hub + end + bar
    body -= xcyl(-4, 0, ay, az, 4.7)
    body -= xcyl(-4, 0, py, pz, 2.7)          # an M3 x 8 screw threads in here and is the pin
    body.label = "lift_arm"
    body.color = BLACK
    return body


@model
def wheel():
    """Thumb wheel for the encoder: turn to scroll the file list, press to choose. Prints in the inlay colour."""
    x, y = S.WHEEL_XY
    z0 = S.COVER_TOP + 0.6
    body = cyl(x, y, z0, z0 + 13, 26)
    body = bd.chamfer(body.edges().group_by(bd.Axis.Z)[-1], 1.2)
    for i in range(24):                                              # grip flutes round the rim
        a = math.radians(i * 15)
        body -= cyl(x + 13.3 * math.cos(a), y + 13.3 * math.sin(a), z0 + 1.5, z0 + 14, 1.8)
    body -= cyl(x, y, z0 - 1, z0 + 5, 15)                            # clears the bushing nut
    bore = cyl(x, y, z0 + 4, z0 + 11.5, 6.2) - box(x - 4, x + 4, y + 1.6, y + 4, z0 + 4, z0 + 12)   # D shaft, flat 4.6
    body -= bore
    body.label = "wheel"
    body.color = ORANGE
    return body


@model
def foot():
    """Stands the deck off the wall. The corner bolt threads into an insert in its top."""
    body = bd.Cylinder(S.FOOT_D / 2, S.DECK_Z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    body = bd.fillet(body.edges().group_by(bd.Axis.Z)[0], radius=3.5)
    body -= cyl(0, 0, S.DECK_Z0 - 6, S.DECK_Z0 + 1, S.INSERT_D)
    body -= cyl(0, 0, S.DECK_Z0 - 10, S.DECK_Z0 - 5, S.M3_CLEAR)
    body.label = "foot"
    body.color = BLACK
    return body


if __name__ == "__main__":
    chassis()
    cover_body()
    cover_inlay()
    cover()
    cover_print()
    pen_sleeve()
    lift_arm()
    foot()
    wheel()
