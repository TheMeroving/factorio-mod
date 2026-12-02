"""substation: sottostazione sci-fi (docs/rete-elettrica.md, 2026-12-03).

Blocco trasformatore 2x2: basamento scuro, corpo grigio chiaro smussato con alette di
raffreddamento d'acciaio sui lati est e ovest, fascia arancione, copertura scura e tre
isolatori passanti in cima (rame al centro, circuiti ai lati). Filo di rame a circa
-2,7 caselle sullo schermo, come il vanilla.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import electric_common as ec  # noqa: E402
import style  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
BASE_H = 0.14
BODY_H = 1.6
TOP = BASE_H + BODY_H
POINTS = {}   # riempito da build(): estremita degli isolatori


def build(rig):
    grey, dark, steel, orange = (style.paint("paint_grey"), style.dark_metal(), style.steel(),
                                 style.paint("paint_orange"))
    root = ec.root_empty(rig)
    ec.box("plinth", (1.85, 1.8, BASE_H), (0, 0, BASE_H / 2), dark, root, 0.03)
    ec.box("body", (1.1, 1.2, BODY_H), (0, 0, BASE_H + BODY_H / 2), grey, root, 0.08)
    ec.box("band", (1.14, 1.24, 0.18), (0, 0, BASE_H + BODY_H * 0.72), orange, root, 0.03)
    ec.box("lid", (1.16, 1.26, 0.1), (0, 0, TOP + 0.05), dark, root, 0.03)
    for sx in (-1, 1):
        for i in range(5):
            ec.box(f"fin_{sx}_{i}", (0.22, 0.06, BODY_H * 0.6), (sx * 0.66, -0.4 + i * 0.2, BASE_H + BODY_H * 0.4),
                   steel, root, 0.012)
    ec.box("panel", (0.36, 0.03, 0.42), (0, -0.61, BASE_H + 0.45), steel, root, 0.01)
    for key, x in (("wire_green", -0.34), ("wire_copper", 0.0), ("wire_red", 0.34)):
        ec.cylinder(f"flange_{key}", 0.1, 0.06, (x, 0.05, TOP + 0.13), steel, root, vertices=12)
        POINTS[key] = ec.insulator(key, (x, 0.05, TOP + 0.16), 5 if x == 0 else 4, 0.08, grey, root)


ec.render_static("substation", OUT, build, frame=(7.4, 5.6), center_shift=(2.4, -0.8),
                 body_height=0, points=POINTS, top_cut_z=0.9)
