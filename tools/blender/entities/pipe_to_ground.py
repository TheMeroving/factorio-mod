"""pipe-to-ground: tubo sotterraneo, 4 direzioni (riga = lato del collegamento in superficie).

    blender -b -P tools/blender/entities/pipe_to_ground.py -- <cartella_output> [--preview]

Come pipe-to-ground.pictures del vanilla: tele 128x128 px, north/east/south/west; north =
tubo in superficie verso nord, il tratto sotterraneo parte verso sud. Modello: flangia sul
bordo del collegamento, tubo fino al pozzetto, pozzetto scuro sul lato del tratto interrato
con coperchio d'acciaio e fascia a strisce di pericolo sulla faccia verso il sottosuolo
(come il cassone dei nastri sotterranei). Pezzi dei tubi in pipe_common.py.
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
import icon  # noqa: E402
import passes  # noqa: E402
import pipe_common as pc  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
PREVIEW = "--preview" in ARGS
os.makedirs(OUT, exist_ok=True)
NAME = "pipe-to-ground"
M = {}                     # materiali, riempiti da main()
ROWS = [("north", "N"), ("east", "E"), ("south", "S"), ("west", "W")]
OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}


def build(d, root):
    m = M
    dx, dy = pc.DIRS[d]
    pc.flange("fl", d, 0.5, m, root)
    pc.run("run", d, -0.05, 0.5, m, root)
    # pozzetto: centrato verso il lato interrato, piu largo del tubo
    h = pc.Z + pc.R + 0.1
    cx, cy = -dx * 0.16, -dy * 0.16
    along, across = 0.5, 0.7
    size = (along, across, h) if d in ("E", "W") else (across, along, h)
    ec.box("plate", (size[0] + 0.12, size[1] + 0.12, 0.04), (cx, cy, 0.02), m["dark"], root, 0.01)
    ec.box("pit", size, (cx, cy, h / 2), m["dark"], root, 0.04)
    ec.box("lid", (size[0] - 0.1, size[1] - 0.1, 0.03), (cx, cy, h + 0.01), m["steel"], root, 0.01)
    lz = h + 0.03
    for sx in (-1, 1):
        for sy in (-1, 1):
            ec.box(f"lb{sx}{sy}", (0.055, 0.055, 0.05), (cx + sx * (size[0] / 2 - 0.09), cy + sy * (size[1] / 2 - 0.09), lz), m["steel"], root, 0.01)
    for q in range(3):
        g = (size[0] * 0.5, 0.045, 0.02) if d in ("N", "S") else (0.045, size[1] * 0.5, 0.02)
        o = (0, -0.07 + q * 0.07) if d in ("N", "S") else (-0.07 + q * 0.07, 0)
        ec.box(f"lg{q}", g, (cx + o[0], cy + o[1], lz - 0.002), m["black"], root, 0.003)
    ec.box("lo", (size[0] + 0.012, size[1] + 0.012, 0.04), (cx, cy, h - 0.07), m["orange"], root, 0.006)
    # fascia a strisce sulla faccia verso il sottosuolo
    fx, fy = cx - dx * (along / 2 + 0.005), cy - dy * (along / 2 + 0.005)
    band = (0.02, across - 0.1, 0.1) if d in ("E", "W") else (across - 0.1, 0.02, 0.1)
    ec.box("band", band, (fx, fy, h - 0.12), m["hz"], root, 0.004)
    # anello di raccordo dove il tubo entra nel pozzetto
    pc.flange("collar", d, 0.12, m, root, r=pc.R + 0.05, t=0.06, bolts=False)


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
    pc.clear(keep)
    build("E", root)
    icon.render(os.path.join(OUT, "icon.png"), rig)
    meta = {"name": NAME, "icon": "icon.png",
            "grid": {"rows": [r[0] for r in ROWS], "cols": 1, "size": 128, "color": color, "shadow": shadow},
            "extra": {"shift": [0, pc.SCREEN_LIFT]}}
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump(meta, fh, indent=2)


main()
