"""small-electric-pole: palo piccolo sci-fi (versione bassa e sottile, prova del 2026-12-03) (docs/rete-elettrica.md, 2026-12-03).

Fusto ottagonale rastremato in composito grigio chiaro su piastra scura, fascia arancione
in basso, testa d'acciaio con tre nodi isolanti: il centrale porta il rame, i laterali i
fili dei circuiti. Piede sul centro dell'entita come i pali vanilla; filo di rame a
un'altezza simile al vanilla (-2,6 caselle sullo schermo).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import electric_common as ec  # noqa: E402
import style  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
MAST_H = 1.7
HEAD_Z = MAST_H + 0.08


def build(rig):
    grey, dark, steel, orange = (style.paint("paint_grey"), style.dark_metal(), style.steel(),
                                 style.paint("paint_orange"))
    root = ec.root_empty(rig)
    ec.box("plate", (0.46, 0.46, 0.08), (0, 0, 0.04), dark, root)
    ec.cone("mast", 0.085, 0.05, MAST_H, (0, 0, MAST_H / 2 + 0.08), grey, root)
    ec.cylinder("band", 0.095, 0.2, (0, 0, 0.38), orange, root, vertices=8)
    ec.box("head", (0.54, 0.18, 0.11), (0, 0, HEAD_Z), steel, root, 0.025)
    ec.cylinder("cap", 0.1, 0.07, (0, 0, HEAD_Z + 0.09), dark, root, vertices=8)
    tips = {}
    for key, x in (("wire_red", 0.25), ("wire_copper", 0.0), ("wire_green", -0.25)):
        tips[key] = ec.insulator(key, (x, 0, HEAD_Z + 0.06 + (0.07 if x == 0 else 0)), 3, 0.075,
                                 style.paint("paint_grey"), root)
    POINTS.update(tips)


POINTS = {}   # riempito da build(): estremita degli isolatori

ec.render_static("small-electric-pole", OUT, build, frame=(5.6, 4.6), center_shift=(2.0, -0.7),
                 body_height=0, points=POINTS, top_cut_z=0.9)
