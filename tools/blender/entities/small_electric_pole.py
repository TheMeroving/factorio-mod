"""small-electric-pole -> micro cabina piccola (docs/rete-elettrica.md).

    blender -b -P tools/blender/entities/small_electric_pole.py -- <cartella_output>

Armadietto grigio su zoccolo scuro, porta con targa gialla di alta tensione,
alloggiamento della spia sul tetto, passacavo sul fianco est. Piede sul centro
dell'entita, come i pali vanilla (body_height = 0). Logica del palo invariata.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import electric_common as ec  # noqa: E402
import style  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
W, D, H = 0.56, 0.44, 0.68        # corpo
BASE_H = 0.08
TOP = BASE_H + H


def build(rig):
    grey, dark, steel = style.paint("paint_grey"), style.dark_metal(), style.steel()
    bpy.ops.object.empty_add()
    root = bpy.context.active_object
    root.parent = rig.stretch
    ec.box("plinth", (W + 0.14, D + 0.14, BASE_H), (0, 0, BASE_H / 2), dark, root)
    ec.box("body", (W, D, H), (0, 0, BASE_H + H / 2), grey, root, bevel=0.03)
    ec.box("roof", (W + 0.08, D + 0.08, 0.06), (0, 0, TOP + 0.03), style.paint("concrete"), root)
    ec.box("door", (W - 0.16, 0.02, H - 0.16), (0, -D / 2 - 0.005, BASE_H + H / 2), style.steel(), root, 0.01)
    ec.box("hv_plate", (0.22, 0.015, 0.18), (0, -D / 2 - 0.018, BASE_H + H * 0.72), style.paint("hazard_yellow"), root, 0.005)
    ec.box("handle", (0.03, 0.03, 0.1), (W / 2 - 0.13, -D / 2 - 0.02, BASE_H + H * 0.45), steel, root, 0.005)
    ec.cylinder("lamp_housing", 0.07, 0.06, (0, -0.06, TOP + 0.09), dark, root)
    ec.cylinder("gland", 0.05, 0.08, (W / 2 + 0.03, 0, BASE_H + 0.07), dark, root, rotation=(0, 1.5708, 0))


POINTS = {
    "status_light": (0, -0.06, TOP + 0.13),
    "cable_gland": (W / 2 + 0.07, 0, BASE_H + 0.07),
    "wire_red": (-(W / 2 - 0.05), 0.1, TOP + 0.07),
    "wire_green": (W / 2 - 0.05, 0.1, TOP + 0.07),
}

ec.render_static("small-electric-pole", OUT, build, frame=(1.8, 1.8), center_shift=(0.35, -0.35),
                 body_height=0, points=POINTS)
