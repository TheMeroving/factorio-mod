"""burner-mining-drill: trivella a combustibile 2x2, 4 direzioni x 32 frame, anche specchiata.

    blender -b -P tools/blender/entities/burner_mining_drill.py -- <cartella_output> [--preview]

Sorella piccola della trivella elettrica (electric_mining_drill.py): stessa torre arancio
a quattro gambe con coclea d'acciaio che gira nel pozzo a strisce, piu bassa; al posto del
motore elettrico un focolare di blocchi refrattari con sportello scuro e fessura arancio,
e un camino d'acciaio da cui il gioco fa uscire il fumo (punto del fumo per direzione in
sprites.lua, "smoke"). Scivolo d'uscita a nord, spostato a sinistra come il vanilla
(vector_to_place_result (-0,35, -1,3)).

Il gioco puo specchiare la trivella (use_mirroring): graphics_set_flipped usa lo stesso
modello specchiato in X, cosi lo scivolo segue l'uscita specchiata.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import camera_rig  # noqa: E402
import electric_common as ec  # noqa: E402
import icon  # noqa: E402
import passes  # noqa: E402
import style  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
PREVIEW = "--preview" in ARGS
os.makedirs(OUT, exist_ok=True)
NAME = "burner-mining-drill"
FRAMES = 1 if PREVIEW else 32
DIRECTIONS = [("north", 0.0), ("east", -math.pi / 2), ("south", math.pi), ("west", math.pi / 2)]
FRAME = (3.6, 4.4)
SHIFT = (0.4, -0.8)
BODY_H = 0.6
DECK = 0.16
TOWER_H = 1.3
TOWER = (0.12, 0.12)           # centro del pozzo e della torre
CHIMNEY = (0.55, -0.55)
CHIMNEY_TOP = 1.25


def build(root):
    dark, steel, orange = style.dark_metal(), style.steel(), style.paint("paint_orange")
    hz, light, black = style.hazard(0.06), style.paint("steel"), style.rubber()
    brick, hot = style.refractory(), style.paint("glow_hot")
    ec.box("deck", (1.8, 1.8, DECK - 0.05), (0, 0, 0.05 + (DECK - 0.05) / 2), dark, root, 0.025)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ec.box(f"foot_{sx}_{sy}", (0.3, 0.3, 0.08), (sx * 0.78, sy * 0.78, 0.04), steel, root, 0.015)
    # focolare dietro (sud) con sportello e fessura arancio, camino a destra
    ec.box("firebox", (1.0, 0.42, 0.28), (-0.25, -0.62, DECK + 0.14), brick, root, 0.03)
    ec.box("firebox_top", (1.04, 0.46, 0.04), (-0.25, -0.62, DECK + 0.3), dark, root, 0.01)
    ec.box("door", (0.34, 0.03, 0.18), (-0.3, -0.84, DECK + 0.13), dark, root, 0.006)
    ec.box("slit", (0.24, 0.035, 0.05), (-0.3, -0.845, DECK + 0.15), hot, root, 0.004)
    ec.cylinder("chimney", 0.1, CHIMNEY_TOP - DECK, (CHIMNEY[0], CHIMNEY[1], DECK + (CHIMNEY_TOP - DECK) / 2),
                light, root, vertices=24, bevel=0.01)
    ec.cylinder("chimney_cap", 0.13, 0.05, (CHIMNEY[0], CHIMNEY[1], CHIMNEY_TOP), dark, root, vertices=24, bevel=0.01)
    # pozzo, coclea e torre
    cx, cy = TOWER
    ec.cylinder("pit_rim", 0.36, 0.05, (cx, cy, DECK + 0.025), hz, root, vertices=40, bevel=0.008)
    ec.cylinder("pit", 0.3, 0.02, (cx, cy, DECK + 0.055), black, root, vertices=40, bevel=0)
    bpy.ops.object.empty_add(location=(cx, cy, 0))
    spin = bpy.context.active_object
    spin.parent = root
    ec.auger("auger", spin, (0, 0), DECK + 0.04, 0.5, 0.24, 2.0, light)
    ec.cylinder("auger_shaft", 0.05, 0.6, (0, 0, DECK + 0.33), dark, spin, vertices=16, bevel=0.004)
    ec.cylinder("collar", 0.09, 0.08, (0, 0, DECK + 0.66), orange, spin, vertices=6, bevel=0.008)
    top = DECK + TOWER_H
    b, t = 0.42, 0.11
    for sx in (-1, 1):
        for sy in (-1, 1):
            ec.beam(f"leg_{sx}_{sy}", (cx + sx * b, cy + sy * b, DECK), (cx + sx * t, cy + sy * t, top), 0.07, orange, root)
    r = b + (t - b) * 0.5
    for sx, sy, ex, ey in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        ec.beam(f"brace_{sx}_{sy}", (cx + sx * r, cy + sy * r, DECK + TOWER_H * 0.5),
                (cx + ex * r, cy + ey * r, DECK + TOWER_H * 0.5), 0.04, dark, root)
    ec.box("crown", (0.34, 0.34, 0.15), (cx, cy, top + 0.075), dark, root, 0.02)
    ec.box("crown_cap", (0.26, 0.26, 0.04), (cx, cy, top + 0.17), orange, root, 0.008)
    ec.cylinder("pipe", 0.035, TOWER_H - 0.62, (cx, cy, DECK + 0.7 + (TOWER_H - 0.62) / 2 - 0.05), steel, root,
                vertices=12, bevel=0)
    # scivolo d'uscita a nord, a sinistra
    ec.box("chute", (0.5, 0.36, 0.14), (-0.35, 0.78, DECK + 0.1), steel, root, 0.015,
           rotation=(math.radians(-14), 0, 0))
    ec.box("chute_lip", (0.56, 0.06, 0.1), (-0.35, 0.97, DECK + 0.04), hz, root, 0.008)
    for sx in (-1, 1):
        ec.box(f"chute_side_{sx}", (0.05, 0.36, 0.2), (-0.35 + sx * 0.27, 0.78, DECK + 0.13), dark, root, 0.006)
    return spin


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(*FRAME, center_shift=SHIFT, body_height=BODY_H,
                           samples=24 if PREVIEW else 64)
    root = ec.root_empty(rig)
    spin = build(root)
    parts, smoke = {}, {}
    for flip in (False, True):
        root.scale = (-1 if flip else 1, 1, 1)
        for dname, rot in DIRECTIONS:
            key = dname + ("_flipped" if flip else "")
            root.rotation_euler = (0, 0, rot)
            color, shadow = [], []
            for f in range(FRAMES):
                spin.rotation_euler = (0, 0, -2 * math.pi * f / 32)
                kinds = ("color", "shadow") if f == 0 else ("color",)
                out = passes.render_all(os.path.join(OUT, f"{key}_{f:02d}"), rig, kinds=kinds)
                color.append(os.path.basename(out["color"]))
                if "shadow" in out:
                    shadow.append(os.path.basename(out["shadow"]))
            parts[key] = {"color": color, "shadow": shadow, "frame_shift": list(SHIFT)}
            p = Vector(((-1 if flip else 1) * CHIMNEY[0], CHIMNEY[1], CHIMNEY_TOP + 0.05))
            p.rotate(__import__("mathutils").Euler((0, 0, rot)))
            smoke[key] = ec.project(tuple(p), BODY_H)["screen"]
            print("DIREZIONE", key)
            if PREVIEW:
                break
    root.scale = (1, 1, 1)
    root.rotation_euler = (0, 0, 0)
    spin.rotation_euler = (0, 0, math.radians(20))
    icon.render(os.path.join(OUT, "icon.png"), rig)
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump({"name": NAME, "parts": parts, "icon": "icon.png", "extra": {"smoke": smoke}}, fh, indent=2)


main()
