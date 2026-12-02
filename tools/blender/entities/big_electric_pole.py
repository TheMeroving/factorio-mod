"""big-electric-pole: monopalo moderno (docs/rete-elettrica.md, 2026-12-03).

Fusto tubolare rastremato in composito grigio chiaro su fondazione 2x2 scura a gradini,
fascia arancione da segnalazione in alto, ampia mensola d'acciaio con catene di isolatori
appese alle estremita (circuiti) e isolatore verticale in cima (rame). Filo di rame a
circa -3,8 caselle sullo schermo, come il vanilla.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import electric_common as ec  # noqa: E402
import style  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
MAST_H = 4.9
ARM_Z = 4.55
ARM_HALF = 1.0
POINTS = {}   # riempito da build(): estremita degli isolatori


def build(rig):
    grey, dark, steel, orange = (style.paint("paint_grey"), style.dark_metal(), style.steel(),
                                 style.paint("paint_orange"))
    root = ec.root_empty(rig)
    ec.box("found_1", (1.7, 1.7, 0.12), (0, 0, 0.06), dark, root, 0.03)
    ec.box("found_2", (1.1, 1.1, 0.14), (0, 0, 0.19), dark, root, 0.03)
    ec.cone("mast", 0.3, 0.13, MAST_H, (0, 0, MAST_H / 2 + 0.26), grey, root, vertices=16)
    ec.cylinder("band_low", 0.29, 0.16, (0, 0, 0.75), orange, root, vertices=16)
    ec.cylinder("band_high", 0.165, 0.3, (0, 0, ARM_Z - 0.45), orange, root, vertices=16)
    ec.box("arm", (2 * ARM_HALF, 0.16, 0.16), (0, 0, ARM_Z), steel, root, 0.03)
    for sx in (-1, 1):
        ec.beam(f"strut_{sx}", (sx * ARM_HALF * 0.75, 0, ARM_Z - 0.06), (0, 0, ARM_Z - 0.8), 0.07, steel, root)
    ec.cylinder("cap", 0.15, 0.1, (0, 0, MAST_H + 0.3), dark, root, vertices=16)
    POINTS["wire_copper"] = ec.insulator("ins_top", (0, 0, MAST_H + 0.35), 4, 0.09, grey, root)
    POINTS["wire_red"] = ec.insulator("ins_r", (ARM_HALF * 0.9, 0, ARM_Z - 0.08), 4, 0.08, grey, root, hanging=True)
    POINTS["wire_green"] = ec.insulator("ins_g", (-ARM_HALF * 0.9, 0, ARM_Z - 0.08), 4, 0.08, grey, root, hanging=True)


ec.render_static("big-electric-pole", OUT, build, frame=(9.4, 7.0), center_shift=(3.4, -1.5),
                 body_height=0, points=POINTS, top_cut_z=0.9)
