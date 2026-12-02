"""medium-electric-pole: palo medio sci-fi (docs/rete-elettrica.md, 2026-12-03).

Fusto ottagonale piu robusto e piu alto del palo piccolo, base scura a gradino, anello
d'acciaio a meta altezza, fascia arancione, mensola a T d'acciaio con isolatori alle
estremita (circuiti) e al centro (rame). Filo di rame a circa -3,1 caselle sullo schermo.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import electric_common as ec  # noqa: E402
import style  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
MAST_H = 3.9
ARM_Z = MAST_H + 0.1
POINTS = {}   # riempito da build(): estremita degli isolatori


def build(rig):
    grey, dark, steel, orange = (style.paint("paint_grey"), style.dark_metal(), style.steel(),
                                 style.paint("paint_orange"))
    root = ec.root_empty(rig)
    ec.box("plinth", (0.6, 0.6, 0.1), (0, 0, 0.05), dark, root)
    ec.box("plinth_2", (0.42, 0.42, 0.1), (0, 0, 0.15), dark, root)
    ec.cone("mast", 0.15, 0.09, MAST_H, (0, 0, MAST_H / 2 + 0.2), grey, root)
    ec.cylinder("band", 0.165, 0.26, (0, 0, 0.75), orange, root, vertices=8)
    ec.cylinder("ring", 0.16, 0.08, (0, 0, MAST_H * 0.55), steel, root, vertices=8)
    ec.box("arm", (0.86, 0.14, 0.12), (0, 0, ARM_Z), steel, root, 0.02)
    for sx in (-1, 1):
        ec.beam(f"strut_{sx}", (sx * 0.32, 0, ARM_Z - 0.04), (0, 0, ARM_Z - 0.45), 0.05, steel, root)
    ec.cylinder("cap", 0.1, 0.08, (0, 0, ARM_Z + 0.1), dark, root, vertices=8)
    POINTS["wire_copper"] = ec.insulator("ins_c", (0, 0, ARM_Z + 0.14), 3, 0.07, grey, root)
    POINTS["wire_red"] = ec.insulator("ins_r", (0.38, 0, ARM_Z + 0.06), 3, 0.065, grey, root)
    POINTS["wire_green"] = ec.insulator("ins_g", (-0.38, 0, ARM_Z + 0.06), 3, 0.065, grey, root)


ec.render_static("medium-electric-pole", OUT, build, frame=(6.8, 5.4), center_shift=(2.6, -0.9),
                 body_height=0, points=POINTS, top_cut_z=0.9)
