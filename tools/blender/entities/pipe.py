"""pipe: tubo con tutte le varianti di giunzione, una riga del foglio per variante.

    blender -b -P tools/blender/entities/pipe.py -- <cartella_output> [--preview]

Come il vanilla (pipe.pictures): tele fisse 128x128 px (2x2 caselle centrate sulla casella,
scale 0.5, senza shift), una variante per ogni insieme di collegamenti: dritto
verticale/orizzontale (anche con finestra), dritto isolato, 4 curve, 4 T, croce, 4 terminali.
Pezzi in tools/blender/pipe_common.py. La finestra e una cassetta scura con un oblo sul
coperchio. Come nel vanilla l'oblo e un buco trasparente (holdout): sotto il gioco disegna
il fondo (righe *_window_background, il solo vetro nero) e il fluido (horizontal/vertical_window_bounding_box,
calcolati qui e passati al Lua in extra.window).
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
NAME = "pipe"
M = {}                     # materiali, riempiti da main()

# nome della variante nel prototipo -> (collegamenti, finestra)
VARIANTS = [
    ("straight_vertical_single", "", False),
    ("straight_vertical", "NS", False),
    ("straight_horizontal", "EW", False),
    ("straight_vertical_window", "NS", True),
    ("straight_horizontal_window", "EW", True),
    ("corner_up_right", "NE", False),
    ("corner_up_left", "NW", False),
    ("corner_down_right", "SE", False),
    ("corner_down_left", "SW", False),
    ("t_up", "NEW", False),
    ("t_down", "SEW", False),
    ("t_right", "NSE", False),
    ("t_left", "NSW", False),
    ("cross", "NESW", False),
    ("ending_up", "N", False),
    ("ending_down", "S", False),
    ("ending_right", "E", False),
    ("ending_left", "W", False),
]
OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}
WIN = 0.30                 # lato dell'oblo
BOX_TOP = pc.Z + 0.25      # quota del coperchio della cassetta della finestra


def window(axis, m, root):
    """Cassetta scura attorno al tubo con oblo nero sul coperchio (axis = 'NS' o 'EW').
    Con la profondita allungata una faccia orizzontale a x b appare a x b sullo schermo:
    le misure in Y non vanno corrette."""
    h = BOX_TOP - (pc.Z - 0.2)
    ec.box("win_box", (0.46, 0.46, h), (0, 0, pc.Z - 0.2 + h / 2), m["dark"], root, 0.03)
    ec.box("win_lid", (0.42, 0.42, 0.02), (0, 0, BOX_TOP - 0.004), m["steel"], root, 0.008)
    glass = ec.box("win_glass", (WIN, WIN, 0.02), (0, 0, BOX_TOP + 0.002), m["black"], root, 0.006)
    glass.is_holdout = True     # buco trasparente: sotto il gioco disegna fondo e fluido
    for sx in (-1, 1):
        for sy in (-1, 1):
            ec.box(f"win_b{sx}{sy}", (0.045, 0.045, 0.04), (sx * 0.19, sy * 0.19, BOX_TOP + 0.012), m["steel"], root, 0.008)
    for s in (-1, 1):
        if axis == "EW":
            ec.box(f"win_strip_{s}", (0.035, WIN, 0.02), (s * (WIN / 2 + 0.03), 0, BOX_TOP + 0.004),
                   m["yellow"], root, 0.005)
        else:
            ec.box(f"win_strip_{s}", (WIN, 0.035, 0.02), (0, s * (WIN / 2 + 0.03), BOX_TOP + 0.004),
                   m["yellow"], root, 0.005)


def build(conns, win, root):
    m = M
    if not conns:
        # pezzo isolato: tratto corto nord-sud con due tappi ciechi e una sella
        pc.run("run", "N", -0.3, 0.3, m, root)
        pc.blind("cap_n", "N", 0.32, m, root)
        pc.blind("cap_s", "S", 0.32, m, root)
        pc.saddle("saddle", "N", 0.0, m, root)
        return
    for d in conns:
        pc.flange(f"fl_{d}", d, 0.5, m, root)
    if len(conns) == 1:
        d = conns
        pc.run("run", d, -0.14, 0.5, m, root)
        pc.blind("cap", OPP[d], 0.16, m, root)
        pc.saddle("saddle", d, 0.12, m, root)
    elif len(conns) == 2 and OPP[conns[0]] == conns[1]:
        pc.run("run", conns[0], -0.5, 0.5, m, root)
        for q in (-0.3, 0.3):
            pc.band(f"bd{q}", conns[0], q, m, root, mat="chrome", r=pc.R + 0.008, t=0.035)
        if win:
            window("NS" if conns[0] in "NS" else "EW", m, root)
        else:
            pc.saddle("saddle", conns[0], 0.0, m, root)
    elif len(conns) == 2:
        pc.bend("bend", conns[0], conns[1], m, root)
    else:
        pc.drum("drum", m, root)
        for d in conns:
            pc.run(f"run_{d}", d, 0.15, 0.5, m, root)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(2, 2, depth_stretch=math.sqrt(2), samples=24 if PREVIEW else 64)
    root = ec.root_empty(rig)
    keep = set(bpy.data.objects)
    M.update(pc.metal())
    color, shadow, rows = [], [], []
    variants = VARIANTS if not PREVIEW else [v for v in VARIANTS if v[0] in (
        "straight_vertical_single", "straight_horizontal", "straight_vertical_window", "corner_up_right",
        "t_up", "cross", "ending_left")]
    for vname, conns, win in variants:
        pc.clear(keep)
        build(conns, win, root)
        out = passes.render_all(os.path.join(OUT, vname), rig, kinds=("color", "shadow"))
        color.append(os.path.basename(out["color"]))
        shadow.append(os.path.basename(out["shadow"]))
        rows.append(vname)
        print("VARIANTE", vname)
    # fondo della finestra (sotto il fluido): il solo oblo nero, senza buco
    for bname, axis in (("horizontal_window_background", "EW"), ("vertical_window_background", "NS")):
        pc.clear(keep)
        build(axis, True, root)
        for o in bpy.data.objects:
            if o.type == "MESH":
                o.hide_render = o.name != "win_glass"
                o.is_holdout = False
        out = passes.render_all(os.path.join(OUT, bname), rig, kinds=("color", "shadow"))
        color.append(os.path.basename(out["color"]))
        shadow.append(os.path.basename(out["shadow"]))
        rows.append(bname)
    pc.clear(keep)
    build("NE", False, root)
    icon.render(os.path.join(OUT, "icon.png"), rig)
    # oblo sullo schermo (caselle, y in basso): profondita allungata, quindi y_schermo = -(y + z cos45)
    c = -(BOX_TOP * math.cos(math.radians(camera_rig.ELEVATION)))
    c += pc.SCREEN_LIFT      # gli sprite dei tubi sono spostati in basso di SCREEN_LIFT
    box = [[-WIN / 2, round(c - WIN / 2, 4)], [WIN / 2, round(c + WIN / 2, 4)]]
    meta = {"name": NAME, "icon": "icon.png",
            "grid": {"rows": rows, "cols": 1, "size": 128, "color": color, "shadow": shadow},
            "extra": {"window": box, "shift": [0, pc.SCREEN_LIFT]}}
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump(meta, fh, indent=2)


main()
