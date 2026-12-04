"""electric-mining-drill: trivella elettrica 3x3, 4 direzioni x 32 frame.

    blender -b -P tools/blender/entities/electric_mining_drill.py -- <cartella_output> [--preview]

Linguaggio della produzione (guida di stile: arancio = macchina, acciaio, scuro): telaio
scuro con piedi d'acciaio; al centro una torre di perforazione a quattro gambe arancio
con controventi scuri e testa in cima, da cui scende l'asta fino a una coclea d'acciaio
che gira dentro un pozzo bordato a strisce (giro completo su 32 frame, ciclo chiuso);
dietro il carter basso del motore con griglie e pannello azzurro; davanti lo scivolo
d'uscita con bordo a strisce, dal lato in cui il gioco deposita il minerale
(vector_to_place_result del vanilla: (0, -1,85) verso nord). Prima versione (corona
piatta a 4 bracci) scartata dall'utente: "sembra un'elica", voleva una torre.

Modellata con l'uscita a nord (+Y); le altre direzioni ruotano il modello. Il gioco fa
avanzare l'animazione solo mentre la trivella lavora.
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
import style  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
PREVIEW = "--preview" in ARGS
os.makedirs(OUT, exist_ok=True)
NAME = "electric-mining-drill"
FRAMES = 1 if PREVIEW else 32
DIRECTIONS = [("north", 0.0), ("east", -math.pi / 2), ("south", math.pi), ("west", math.pi / 2)]
FRAME = (4.6, 5.8)
SHIFT = (0.5, -1.0)
TOWER_H = 2.0
TOWER_Y = -0.08
BODY_H = 0.9
DECK = 0.22                    # quota del piano del telaio


def build(root):
    dark, steel, orange = style.dark_metal(), style.steel(), style.paint("paint_orange")
    hz, cyan, light = style.hazard(0.07), style.paint("hmi"), style.paint("steel")
    black = style.rubber()
    # telaio e piedi
    ec.box("deck", (2.6, 2.6, DECK - 0.06), (0, 0, 0.06 + (DECK - 0.06) / 2), dark, root, 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ec.box(f"foot_{sx}_{sy}", (0.42, 0.42, 0.1), (sx * 1.15, sy * 1.15, 0.05), steel, root, 0.02)
    # carter del motore dietro (sud), basso
    ec.box("motor_house", (2.3, 0.44, 0.46), (0, -1.05, DECK + 0.23), orange, root, 0.04)
    ec.box("motor_roof", (2.1, 0.32, 0.04), (0, -1.05, DECK + 0.47), dark, root, 0.01)
    for sx in (-1, 1):
        for k in range(3):
            ec.box(f"grille_{sx}_{k}", (0.42, 0.02, 0.035), (sx * 0.62, -1.28, DECK + 0.12 + k * 0.1), dark, root, 0)
    ec.box("hmi", (0.24, 0.02, 0.14), (0, -1.28, DECK + 0.26), cyan, root, 0.004)
    # pozzo con bordo a strisce e coclea che perfora
    cy = TOWER_Y
    ec.cylinder("pit_rim", 0.5, 0.06, (0, cy, DECK + 0.03), hz, root, vertices=48, bevel=0.01)
    ec.cylinder("pit", 0.42, 0.02, (0, cy, DECK + 0.065), black, root, vertices=48, bevel=0)
    rot = []
    bpy.ops.object.empty_add(location=(0, cy, 0))
    spin = bpy.context.active_object
    spin.parent = root
    a = ec.auger("auger", spin, (0, 0), DECK + 0.05, 0.75, 0.34, 2.5, light)
    a.location = (0, 0, DECK + 0.05)
    ec.cylinder("auger_shaft", 0.07, 0.85, (0, 0, DECK + 0.47), dark, spin, vertices=16, bevel=0.005)
    ec.cylinder("collar", 0.13, 0.1, (0, 0, DECK + 0.95), orange, spin, vertices=6, bevel=0.01)
    # torre: quattro gambe arancio rastremate verso la cima, controventi scuri
    top = DECK + TOWER_H
    b, t = 0.62, 0.17
    for sx in (-1, 1):
        for sy in (-1, 1):
            ec.beam(f"leg_{sx}_{sy}", (sx * b, cy + sy * b, DECK), (sx * t, cy + sy * t, top), 0.09, orange, root)
    for k, f in enumerate((0.35, 0.7)):
        r = b + (t - b) * f
        z = DECK + TOWER_H * f
        for sx, sy, ex, ey in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
            ec.beam(f"brace_{k}_{sx}_{sy}", (sx * r, cy + sy * r, z), (ex * r, cy + ey * r, z), 0.05, dark, root)
    # diagonali sui due fianchi
    for sx in (-1, 1):
        ec.beam(f"diag_{sx}", (sx * b, cy - b, DECK), (sx * (b + (t - b) * 0.35), cy + (b + (t - b) * 0.35), DECK + TOWER_H * 0.35), 0.04, dark, root)
    ec.box("crown", (0.5, 0.5, 0.2), (0, cy, top + 0.1), dark, root, 0.03)
    ec.box("crown_cap", (0.4, 0.4, 0.05), (0, cy, top + 0.22), orange, root, 0.01)
    ec.cylinder("pipe", 0.045, TOWER_H - 0.95, (0, cy, DECK + 1.0 + (TOWER_H - 0.95) / 2 - 0.05), steel, root, vertices=12, bevel=0)
    # scivolo d'uscita davanti (nord): largo, fino al bordo, bocca a strisce
    ec.box("chute", (0.8, 0.5, 0.18), (0, 1.2, DECK + 0.12), steel, root, 0.02,
           rotation=(math.radians(-14), 0, 0))
    ec.box("chute_lip", (0.9, 0.08, 0.12), (0, 1.47, DECK + 0.05), hz, root, 0.01)
    for sx in (-1, 1):
        ec.box(f"chute_side_{sx}", (0.06, 0.5, 0.24), (sx * 0.43, 1.2, DECK + 0.16), dark, root, 0.008)
    return spin


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(*FRAME, center_shift=SHIFT, body_height=BODY_H,
                           samples=24 if PREVIEW else 64)
    root = ec.root_empty(rig)
    crown = build(root)   # parte che gira: coclea
    parts = {}
    for dname, rot in DIRECTIONS:
        root.rotation_euler = (0, 0, rot)
        color, shadow = [], []
        for f in range(FRAMES):
            crown.rotation_euler = (0, 0, -2 * math.pi * f / 32)
            kinds = ("color", "shadow") if f == 0 else ("color",)
            out = passes.render_all(os.path.join(OUT, f"{dname}_{f:02d}"), rig, kinds=kinds)
            color.append(os.path.basename(out["color"]))
            if "shadow" in out:
                shadow.append(os.path.basename(out["shadow"]))
        parts[dname] = {"color": color, "shadow": shadow, "frame_shift": list(SHIFT)}
        print("DIREZIONE", dname)
    root.rotation_euler = (0, 0, 0)
    crown.rotation_euler = (0, 0, math.radians(20))
    icon.render(os.path.join(OUT, "icon.png"), rig)
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump({"name": NAME, "parts": parts, "icon": "icon.png"}, fh, indent=2)


main()
