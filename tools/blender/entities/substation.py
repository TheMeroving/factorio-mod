"""substation -> cabina grande (docs/rete-elettrica.md).

Casetta 2x2 grigia su basamento scuro, porta con targa di alta tensione, alette del
trasformatore sul fianco est (silhouette), spia sul tetto. Piede sul centro dell'entita.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import electric_common as ec  # noqa: E402
import style  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
W, D, H = 1.4, 1.3, 1.05
BASE_H = 0.1
TOP = BASE_H + H


def build(rig):
    grey, dark, steel = style.paint("paint_grey"), style.dark_metal(), style.steel()
    bpy.ops.object.empty_add()
    root = bpy.context.active_object
    root.parent = rig.stretch
    ec.box("plinth", (1.85, 1.75, BASE_H), (0, 0, BASE_H / 2), dark, root, 0.03)
    ec.box("body", (W, D, H), (-0.12, 0, BASE_H + H / 2), grey, root, bevel=0.04)
    ec.box("roof", (W + 0.1, D + 0.1, 0.08), (-0.12, 0, TOP + 0.04), style.paint("concrete"), root, 0.02)
    ec.box("door", (0.42, 0.025, 0.78), (-0.42, -D / 2 - 0.005, BASE_H + 0.42), style.steel(), root, 0.01)
    ec.box("hv_plate", (0.3, 0.015, 0.24), (-0.42, -D / 2 - 0.02, BASE_H + 0.66), style.paint("hazard_yellow"), root, 0.005)
    for i in range(4):
        ec.box(f"vent_{i}", (0.34, 0.03, 0.07), (0.22, -D / 2 - 0.01, BASE_H + 0.35 + i * 0.15), dark, root, 0.01)
    # alette del trasformatore sul fianco est
    for i in range(5):
        ec.box(f"fin_{i}", (0.22, 0.05, 0.7), (W / 2 - 0.12 + 0.13, -0.44 + i * 0.22, BASE_H + 0.42), steel, root, 0.01)
    ec.cylinder("lamp_housing", 0.09, 0.08, (-0.12, -0.35, TOP + 0.12), dark, root)
    ec.cylinder("gland", 0.07, 0.1, (0.55, -0.82, BASE_H + 0.06), dark, root, rotation=(1.5708, 0, 0))


POINTS = {
    "status_light": (-0.12, -0.35, TOP + 0.17),
    "cable_gland": (0.55, -0.88, BASE_H + 0.06),
    "wire_red": (0.5, 0.5, TOP + 0.1),
    "wire_green": (-0.7, 0.5, TOP + 0.1),
}

ec.render_static("substation", OUT, build, frame=(3.4, 3.2), center_shift=(0.7, -0.55),
                 body_height=0, points=POINTS)
