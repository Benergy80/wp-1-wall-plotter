"""The whole bot, pen down, in the wall frame (z=0 is the wall)."""
import build123d as bd
from cad import model

import spec as S
from housing import chassis, cover, foot, lift_arm, pen_sleeve, wheel
from parts import encoder, esp32, idler, marker, mini_rambo, oled, pd_trigger, pulley, sd_module, servo, stepper


def named(shape, label):
    shape.label = label
    return shape


@model
def bot():
    kids = [chassis().shape, cover().shape, pen_sleeve().shape, lift_arm().shape,
            mini_rambo().shape, servo().shape, pd_trigger().shape, marker().shape,
            wheel().shape, oled().shape, encoder().shape, sd_module().shape, esp32().shape]
    for i, (x, y) in enumerate(S.FEET):
        kids.append(named(bd.Pos(x, y, 0) * foot().shape, f"foot_{i + 1}"))
    for side, s in (("left", -1), ("right", 1)):
        kids.append(named(bd.Pos(s * S.MOTOR_X, 0, S.DECK_Z0) * stepper().shape, f"stepper_{side}"))
        kids.append(named(bd.Pos(s * S.MOTOR_X, 0, S.PULLEY_Z0) * pulley().shape, f"pulley_{side}"))
        kids.append(named(bd.Pos(s * S.IDLER[0], S.IDLER[1], S.IDLER_BOSS_TOP) * idler().shape, f"idler_{side}"))
    return bd.Compound(children=kids, label="bot")


if __name__ == "__main__":
    bot()
