"""pipe-covers: coperture dei tubi delle macchine, 4 direzioni (fluid_box.pipe_covers).

    blender -b -P tools/blender/entities/pipe_covers.py -- <cartella_output> [--preview]

Il gioco disegna la copertura nella casella accanto a un collegamento di fluido libero
(per north: nella casella a nord della macchina). Tele 128x128 px come il vanilla. Modello:
tronchetto di tubo che esce dal bordo della macchina con una flangia e un tappo cieco a
strisce, alla stessa quota e con lo stesso raggio del tubo (pipe_common.py). Vale per tutte
le macchine a fluido: caldaia, pompe, motori, assemblatori, serbatoi, ecc.
"""
import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import camera_rig  # noqa: E402
import electric_common as ec  # noqa: E402
import passes  # noqa: E402
import pipe_common as pc  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
PREVIEW = "--preview" in ARGS
os.makedirs(OUT, exist_ok=True)
NAME = "pipe-covers"
M = {}                     # materiali, riempiti da main()
ROWS = [("north", "N"), ("east", "E"), ("south", "S"), ("west", "W")]
OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}


def build(d, root):
    m = M
    pc.run("run", d, -0.5, -0.3, m, root)
    pc.flange("fl", d, -0.43, m, root)
    pc.blind("cap", d, -0.27, m, root)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(2, 2, depth_stretch=math.sqrt(2), samples=24 if PREVIEW else 64)
    root = ec.root_empty(rig)
    keep = set(bpy.data.objects)
    M.update(pc.metal())
    color, shadow = [], []
    for rname, d in ROWS:
        pc.clear(keep)
        build(d, root)
        out = passes.render_all(os.path.join(OUT, rname), rig, kinds=("color", "shadow"))
        color.append(os.path.basename(out["color"]))
        shadow.append(os.path.basename(out["shadow"]))
        print("DIREZIONE", rname)
    meta = {"name": NAME,
            "grid": {"rows": [r[0] for r in ROWS], "cols": 1, "size": 128, "color": color, "shadow": shadow},
            "extra": {"shift": [0, pc.SCREEN_LIFT]}}
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump(meta, fh, indent=2)


main()
