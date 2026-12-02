"""medium-electric-pole -> micro cabina media (docs/rete-elettrica.md).

Armadio piu alto della micro cabina piccola, con griglia di ventilazione a 4 lamelle
larghe accanto alla porta. Stessa convenzione: piede sul centro dell'entita.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import electric_common as ec  # noqa: E402
import style  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
W, D, H = 0.74, 0.56, 1.0
BASE_H = 0.08
TOP = BASE_H + H


def build(rig):
    grey, dark, steel = style.paint("paint_grey"), style.dark_metal(), style.steel()
    bpy.ops.object.empty_add()
    root = bpy.context.active_object
    root.parent = rig.stretch
    ec.box("plinth", (W + 0.14, D + 0.14, BASE_H), (0, 0, BASE_H / 2), dark, root)
    ec.box("body", (W, D, H), (0, 0, BASE_H + H / 2), grey, root, bevel=0.035)
    ec.box("roof", (W + 0.08, D + 0.08, 0.07), (0, 0, TOP + 0.035), style.paint("concrete"), root)
    ec.box("door", (0.36, 0.02, H - 0.18), (-0.14, -D / 2 - 0.005, BASE_H + H / 2), style.steel(), root, 0.01)
    ec.box("hv_plate", (0.24, 0.015, 0.2), (-0.14, -D / 2 - 0.018, BASE_H + H * 0.74), style.paint("hazard_yellow"), root, 0.005)
    for i in range(4):
        ec.box(f"vent_{i}", (0.2, 0.03, 0.06), (0.22, -D / 2 - 0.01, BASE_H + 0.3 + i * 0.13), dark, root, 0.008)
    ec.cylinder("lamp_housing", 0.075, 0.07, (0.1, -0.1, TOP + 0.105), dark, root)
    ec.cylinder("gland", 0.055, 0.08, (W / 2 + 0.03, 0, BASE_H + 0.08), dark, root, rotation=(0, 1.5708, 0))


POINTS = {
    "status_light": (0.1, -0.1, TOP + 0.15),
    "cable_gland": (W / 2 + 0.07, 0, BASE_H + 0.08),
    "wire_red": (-(W / 2 - 0.06), 0.12, TOP + 0.08),
    "wire_green": (W / 2 - 0.06, 0.12, TOP + 0.08),
}

ec.render_static("medium-electric-pole", OUT, build, frame=(2.2, 2.2), center_shift=(0.45, -0.5),
                 body_height=0, points=POINTS)
