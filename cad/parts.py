"""Bought parts, modelled to their envelope so the housing can be checked against them."""
import build123d as bd
from cad import model

import spec as S
from housing import box, cyl, xcyl

# Mini-Rambo parts: (name, gerber x, gerber y, size along gerber x, size along gerber y, height, colour)
BOARD_PARTS = (
    ("usb_b", 33.0, 64.0, 16, 12, 11, "#b9bcc0"),
    ("power_in", 106.2, 38.4, 21, 12, 20, "#1c1c1e"),
    ("heater_out", 125.0, 76.2, 9, 21, 12, "#1c1c1e"),
    ("fuse_f1", 91.3, 36.4, 5, 17, 18, "#a5764f"),
    ("fuse_f2", 111.1, 53.8, 5, 17, 18, "#a5764f"),
    ("fuse_f3", 118.5, 53.9, 5, 17, 18, "#3f6fd1"),
    ("motor_x", 41.0, 29.0, 12.5, 6, 9, "#1c1c1e"),
    ("motor_y", 54.0, 29.0, 12.5, 6, 9, "#1c1c1e"),
    ("motor_z1", 67.0, 29.0, 12.5, 6, 9, "#1c1c1e"),
    ("motor_z2", 67.0, 36.0, 12.5, 6, 9, "#1c1c1e"),
    ("motor_e", 80.0, 29.0, 12.5, 6, 9, "#1c1c1e"),
    ("endstop_x_min", 39.0, 85.0, 9.5, 6, 9, "#1c1c1e"),
    ("endstop_y_min", 49.5, 85.0, 9.5, 6, 9, "#1c1c1e"),
    ("endstop_z_min", 60.0, 85.0, 9.5, 6, 9, "#1c1c1e"),
    ("endstop_x_max", 39.0, 91.0, 9.5, 6, 9, "#1c1c1e"),
    ("endstop_y_max", 49.5, 91.0, 9.5, 6, 9, "#1c1c1e"),
    ("endstop_z_max", 60.0, 91.0, 9.5, 6, 9, "#1c1c1e"),
    ("therm_t0", 85.1, 54.6, 6, 7, 9, "#1c1c1e"),
    ("therm_t1", 85.1, 62.5, 6, 7, 9, "#1c1c1e"),
    ("therm_t2", 85.1, 70.4, 6, 7, 9, "#1c1c1e"),
    ("fan_1", 95.4, 65.1, 7, 6, 9, "#1c1c1e"),
    ("fan_2", 87.7, 78.4, 6, 7, 9, "#1c1c1e"),
    ("header_p1", 75.0, 91.3, 12.7, 5, 8.5, "#1c1c1e"),
    ("header_p2", 74.9, 82.0, 12.7, 5, 8.5, "#1c1c1e"),
    ("header_p3", 87.5, 89.0, 5, 12.7, 8.5, "#1c1c1e"),
    ("icsp_1", 42.4, 76.6, 7.6, 5, 8.5, "#1c1c1e"),
    ("icsp_2", 56.9, 76.6, 7.6, 5, 8.5, "#1c1c1e"),
    ("atmega2560", 66.5, 64.0, 14, 14, 1.4, "#151517"),
    ("driver_x", 32.7, 42.6, 5, 5, 1, "#151517"),
    ("driver_y", 44.1, 42.6, 5, 5, 1, "#151517"),
    ("driver_z", 55.3, 42.6, 5, 5, 1, "#151517"),
    ("driver_e", 77.8, 42.4, 5, 5, 1, "#151517"),
    ("usb_bridge", 45.2, 68.8, 5, 5, 1, "#151517"),
    ("regulator_coil", 97.3, 85.2, 5.5, 5.5, 3, "#8d8a80"),
    ("reset_switch", 29.0, 81.0, 6, 6, 4.3, "#1c1c1e"),
)
BOARD_CAPS = (("cap_470uf", 95.15, 53.2, 12.5, 21), ("cap_c53", 103.2, 60.3, 8, 12), ("cap_c54", 123.1, 39.5, 8, 12))


@model
def mini_rambo():
    z = S.BOARD_Z
    x0, y0 = -S.BOARD_W / 2, S.BOARD_Y0
    pcb = box(x0, x0 + S.BOARD_W, y0, y0 + S.BOARD_L, z, z + S.BOARD_T)
    i = S.BOARD_HOLE_INSET
    for xb, yb in ((25 + i, 25 + i), (130 - i, 25 + i), (25 + i, 96 - i), (130 - i, 96 - i)):
        x, y = S.board_xy(xb, yb)
        pcb -= cyl(x, y, z - 1, z + 3, 3.0)
    pcb.label, pcb.color = "pcb", "#1f7a3d"
    kids = [pcb]
    top = z + S.BOARD_T
    for name, xb, yb, sx, sy, h, colour in BOARD_PARTS:
        x, y = S.board_xy(xb, yb)
        p = box(x - sy / 2, x + sy / 2, y - sx / 2, y + sx / 2, top, top + h)   # board is turned 90 degrees
        p.label, p.color = name, colour
        kids.append(p)
    for name, xb, yb, d, h in BOARD_CAPS:
        x, y = S.board_xy(xb, yb)
        p = cyl(x, y, top, top + h, d)
        p.label, p.color = name, "#3a2f45"
        kids.append(p)
    return bd.Compound(children=kids, label="mini_rambo")


@model
def stepper():
    """NEMA 17 pancake, 20 mm body, shaft pointing +z. Origin on the mounting face at the shaft."""
    s, l = S.MOTOR_SIZE, S.MOTOR_LEN
    body = bd.Pos(0, 0, -l / 2) * bd.Box(s, s, l)
    body = bd.chamfer(body.edges().filter_by(bd.Axis.Z), 4)
    body += cyl(0, 0, 0, 2, 22)
    body.label, body.color = "motor_body", "#26282c"
    shaft = cyl(0, 0, 2, 22, 5)
    shaft.label, shaft.color = "motor_shaft", "#c9ccd1"
    plug = box(-8, 8, -s / 2 - 5, -s / 2, -l + 2, -l + 9)
    plug.label, plug.color = "motor_plug", "#e4e1d6"
    return bd.Compound(children=[body, shaft, plug], label="stepper")


@model
def pulley():
    """GT2 16-tooth, 5 mm bore, hub towards the motor. Origin at the hub end."""
    p = cyl(0, 0, 0, 6, 13) + cyl(0, 0, 6, 7, 13) + cyl(0, 0, 7, 14, 9.7) + cyl(0, 0, 14, 15, 13)
    p -= cyl(0, 0, -1, 16, 5)
    p.label, p.color = "pulley", "#c9ccd1"
    return p


@model
def idler():
    b = cyl(0, 0, 0, 4, 10) - cyl(0, 0, -1, 5, 3)
    b.label, b.color = "idler_623zz", "#c9ccd1"
    return b


@model
def servo():
    """MG90S on its side, output axis along -x, placed in the bot frame."""
    ay, az = S.SERVO_AXIS_Y, S.SERVO_AXIS_Z
    z0, z1 = S.SERVO_PAD_Z, S.SERVO_PAD_Z + 12.2
    case = box(6.8, 29.5, 24.6, 47.4, z0, z1) + box(11.1, 13.6, 19.9, 52.1, z0, z1)
    case += xcyl(1.5, 6.8, ay, az, 11.8)
    for y in (22.25, 49.75):
        case -= xcyl(10, 14, y, az, 2.0)
    case.label, case.color = "servo_case", "#2a4fa3"
    spline = xcyl(-3.0, 1.5, ay, az, 4.6)
    spline.label, spline.color = "servo_spline", "#d8b25a"
    return bd.Compound(children=[case, spline], label="servo_mg90s")


@model
def pd_trigger():
    ceil = S.COVER_TOP - S.COVER_WALL
    y0 = S.TRAY[2] + S.COVER_WALL
    pcb = box(S.PD_X[0], S.PD_X[1], y0, y0 + S.PD_LEN, ceil - 1.6, ceil)
    pcb.label, pcb.color = "pd_pcb", "#1c3f7a"
    cx = sum(S.PD_X) / 2
    port = box(cx - 4.5, cx + 4.5, y0 - 1.5, y0 + 6, ceil - 4.8, ceil - 1.6)
    port.label, port.color = "usb_c_port", "#b9bcc0"
    return bd.Compound(children=[pcb, port], label="pd_trigger")


@model
def marker():
    """Broad-line washable marker, cap off, tip on the wall: white barrel, black bands and ends."""
    def cone(r0, r1, z0, z1):
        return bd.Pos(0, 0, z0) * bd.Cone(r0, r1, z1 - z0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    black, white = "#141518", "#f3f2ee"
    parts = [("marker_nib", cone(1.1, 3.2, 0, 7), "#08080a"),
             ("marker_tip", cone(3.4, 6.3, 7, 17), black),
             ("marker_barrel", cyl(0, 0, 17, 92, 15.2) + cyl(0, 0, 100, 102.5, 15.2) + cyl(0, 0, 104, 119, 15.2), white),
             ("marker_bands", cyl(0, 0, 92, 100, 15.3) + cyl(0, 0, 102.5, 104, 15.3), black),
             ("marker_end", cyl(0, 0, 119, 127, 14) + cyl(0, 0, 127, 131, 11.2), black)]
    kids = []
    for label, shape, colour in parts:
        shape.label, shape.color = label, colour
        kids.append(shape)
    return bd.Compound(children=kids, label="marker")


@model
def oled():
    """1.3 inch I2C OLED module (SH1106), glass against the cover ceiling."""
    ceil = S.COVER_TOP - S.COVER_WALL
    x, y = S.OLED_XY
    w, h = S.OLED_PCB
    pcb = box(x - w / 2, x + w / 2, y - h / 2, y + h / 2, ceil - 3.2, ceil - 1.6)
    pcb.label, pcb.color = "oled_pcb", "#1c3f7a"
    glass = box(x - 17, x + 17, y - 10, y + 12, ceil - 1.6, ceil)
    glass.label, glass.color = "oled_glass", "#0c0d10"
    return bd.Compound(children=[pcb, glass], label="oled")


@model
def encoder():
    """EC11 rotary encoder with push switch, panel-mounted through the face."""
    ceil = S.COVER_TOP - S.COVER_WALL
    x, y = S.WHEEL_XY
    body = box(x - 6, x + 6, y - 6, y + 6, ceil - 6.5, ceil)
    body.label, body.color = "encoder_body", "#3a3d42"
    bush = cyl(x, y, ceil, ceil + 7, 7)
    bush.label, bush.color = "encoder_bushing", "#c9ccd1"
    shaft = cyl(x, y, ceil + 7, ceil + 13.9, 6)
    shaft.label, shaft.color = "encoder_shaft", "#c9ccd1"
    return bd.Compound(children=[body, bush, shaft], label="encoder")


@model
def sd_module():
    """5 V microSD breakout, card slot at the bottom wall."""
    ceil = S.COVER_TOP - S.COVER_WALL
    y0 = S.TRAY[2] + S.COVER_WALL
    pcb = box(S.SD_X[0], S.SD_X[1], y0, y0 + S.SD_LEN, ceil - 1.6, ceil)
    pcb.label, pcb.color = "sd_pcb", "#1c3f7a"
    sx = sum(S.SD_X) / 2
    sock = box(sx - 7, sx + 7, y0, y0 + 15, ceil - 3.6, ceil - 1.6)
    sock.label, sock.color = "sd_socket", "#b9bcc0"
    card = box(sx - 5.5, sx + 5.5, y0 - 4.5, y0 + 10.5, ceil - 3.1, ceil - 2.1)
    card.label, card.color = "sd_card", "#16161a"
    return bd.Compound(children=[pcb, sock, card], label="sd_module")


@model
def esp32():
    """ESP32-WROOM dev board, module side against the cover ceiling, header pins pointing at the deck."""
    ceil = S.COVER_TOP - S.COVER_WALL
    x0, x1 = S.ESP_X
    y0, y1 = S.ESP_Y
    zb = ceil - S.ESP_DROP
    pcb = box(x0, x1, y0, y1, zb, zb + 1.6)
    pcb.label, pcb.color = "esp_pcb", "#16161a"
    mod = box(x1 - 25.5, x1, (y0 + y1) / 2 - 9, (y0 + y1) / 2 + 9, zb + 1.6, ceil - 0.3)
    mod.label, mod.color = "esp_module", "#b9bcc0"
    usb = box(x0 - 1.2, x0 + 4.5, (y0 + y1) / 2 - 4, (y0 + y1) / 2 + 4, zb + 1.6, zb + 4.2)
    usb.label, usb.color = "esp_usb", "#b9bcc0"
    pins = box(x0 + 3.5, x1 - 3.5, y0 + 0.2, y0 + 2.7, zb - 8.5, zb) + box(x0 + 3.5, x1 - 3.5, y1 - 2.7, y1 - 0.2, zb - 8.5, zb)
    pins.label, pins.color = "esp_pins", "#c9a24a"
    return bd.Compound(children=[pcb, mod, usb, pins], label="esp32")


if __name__ == "__main__":
    for m in (mini_rambo, stepper, pulley, idler, servo, pd_trigger, marker, oled, encoder, sd_module, esp32):
        m()
