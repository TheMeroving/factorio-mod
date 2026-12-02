"""big-electric-pole -> traliccio (docs/rete-elettrica.md).

Torre a traliccio d'acciaio su 4 plinti scuri: montanti che si stringono verso l'alto,
crociere a X su 3 campate, mensola con isolatori, fascia arancione in cima per la
visibilita. I fili restano visibili e si agganciano agli isolatori.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import electric_common as ec  # noqa: E402
import style  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
BASE, TOP_W, HEIGHT = 0.72, 0.16, 4.6   # meta larghezza alla base e in cima, altezza
ARM_Z, ARM_HALF = 4.25, 0.95
LEVELS = [0.0, 1.5, 2.8, 3.8, HEIGHT]
LEG = 0.07
BRACE = 0.045


def half_at(z):
    return BASE + (TOP_W - BASE) * z / HEIGHT


def build(rig):
    steel, dark, orange = style.steel(), style.dark_metal(), style.paint("paint_orange")
    insul = style.paint("paint_grey")
    bpy.ops.object.empty_add()
    root = bpy.context.active_object
    root.parent = rig.stretch
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i, (sx, sy) in enumerate(corners):
        ec.box(f"footing_{i}", (0.26, 0.26, 0.14), (sx * BASE, sy * BASE, 0.07), dark, root)
        ec.beam(f"leg_{i}", (sx * BASE, sy * BASE, 0.1), (sx * TOP_W, sy * TOP_W, HEIGHT), LEG, steel, root)
    # crociere a X sulle quattro facce, una per campata
    for a, b in zip(LEVELS, LEVELS[1:]):
        ha, hb = half_at(a + 0.1), half_at(b)
        for f in range(4):
            (x0, y0), (x1, y1) = corners[f], corners[(f + 1) % 4]
            ec.beam(f"brace_{a}_{f}_1", (x0 * ha, y0 * ha, a + 0.1), (x1 * hb, y1 * hb, b), BRACE, steel, root)
            ec.beam(f"brace_{a}_{f}_2", (x1 * ha, y1 * ha, a + 0.1), (x0 * hb, y0 * hb, b), BRACE, steel, root)
            ec.beam(f"ring_{b}_{f}", (x0 * hb, y0 * hb, b), (x1 * hb, y1 * hb, b), BRACE, steel, root)
    # mensola e isolatori
    ec.box("arm", (2 * ARM_HALF, 0.1, 0.1), (0, 0, ARM_Z), steel, root, 0.01)
    for sx in (-1, 1):
        ec.beam(f"arm_strut_{sx}", (sx * ARM_HALF * 0.9, 0, ARM_Z), (sx * TOP_W, 0, HEIGHT - 0.05), BRACE, steel, root)
        ec.cylinder(f"insulator_{sx}", 0.06, 0.24, (sx * ARM_HALF * 0.9, 0, ARM_Z - 0.17), insul, root)
    ec.cylinder("insulator_top", 0.07, 0.28, (0, 0, HEIGHT + 0.14), insul, root)
    ec.box("band", (2 * TOP_W + 0.12, 2 * TOP_W + 0.12, 0.22), (0, 0, HEIGHT - 0.35), orange, root, 0.02)


POINTS = {
    "wire_copper": (0, 0, HEIGHT + 0.28),
    "wire_red": (ARM_HALF * 0.9, 0, ARM_Z - 0.3),
    "wire_green": (-ARM_HALF * 0.9, 0, ARM_Z - 0.3),
}

ec.render_static("big-electric-pole", OUT, build, frame=(8.0, 6.8), center_shift=(2.8, -1.7),
                 body_height=0, points=POINTS)
