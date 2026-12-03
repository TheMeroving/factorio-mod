"""splitter: struttura animata sopra i due nastri, 4 direzioni x 32 frame.

    blender -b -P tools/blender/entities/splitter.py -- <cartella_output> [--preview]

Il nastro sotto e il nostro transport-belt (stesso set di animazione); qui la struttura
(`structure`, Animation4Way): un portale basso a cavallo dei due nastri, al centro
dell'impronta 2x1. Linguaggio della logistica (guida di stile: acciaio e scuro, giallo =
livello del nastro): due piloni laterali scuri, un divisore centrale a cuneo con strisce di
pericolo fra i due nastri, un carter scuro sopra con bordo a strisce e due rulli d'acciaio che girano mentre il
nastro scorre (4 razze gialle: ciclo di 90 gradi su 32 frame, quindi si chiude senza
scatti). Il rullo di sinistra e quello di destra girano in versi opposti.

Modellato per la marcia verso nord (+Y); le altre direzioni ruotano il modello. Piatto
come il nastro: profondita allungata di sqrt(2), piede sul terreno (body_height 0).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix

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
NAME = "splitter"
FRAMES = 1 if PREVIEW else 32
# rotazione del modello (marcia verso nord) per le direzioni di gioco
DIRECTIONS = [("north", 0.0), ("east", -math.pi / 2), ("south", math.pi), ("west", math.pi / 2)]
BEAM_Z = 0.42
ROLLER_X = 0.5


def build(root):
    dark, steel, hz = style.dark_metal(), style.steel(), style.hazard(0.05)
    yellow = style.paint("hazard_yellow")
    # piloni laterali, fuori dai due nastri
    for sx in (-1, 1):
        ec.box(f"pylon_{sx}", (0.12, 0.34, BEAM_Z), (sx * 0.94, 0, BEAM_Z / 2), dark, root, 0.02)
        ec.box(f"foot_{sx}", (0.16, 0.42, 0.06), (sx * 0.94, 0, 0.03), dark, root, 0.01)
    # divisore centrale a cuneo fra i due nastri, punta verso l'ingresso (sud)
    ec.box("divider", (0.2, 0.2, BEAM_Z - 0.04), (0, -0.06, (BEAM_Z - 0.04) / 2), hz, root, 0.01,
           rotation=(0, 0, math.radians(45)))
    ec.box("divider_tail", (0.1, 0.3, BEAM_Z - 0.04), (0, 0.12, (BEAM_Z - 0.04) / 2), dark, root, 0.01)
    # trave d'acciaio sopra i nastri
    ec.box("beam", (2.0, 0.42, 0.13), (0, 0, BEAM_Z + 0.065), dark, root, 0.03)
    ec.box("beam_edge", (2.02, 0.06, 0.07), (0, -0.21, BEAM_Z + 0.04), hz, root, 0.008)
    # rulli che girano: disco scuro con 4 razze gialle
    rollers = []
    for sx in (-1, 1):
        ec.cylinder(f"roller_base_{sx}", 0.18, 0.05, (sx * ROLLER_X, 0, BEAM_Z + 0.15), steel, root,
                    vertices=32, bevel=0.01)
        bpy.ops.object.empty_add(location=(sx * ROLLER_X, 0, BEAM_Z + 0.18))
        pivot = bpy.context.active_object
        pivot.parent = root
        for k in range(4):
            spoke = ec.box(f"spoke_{sx}_{k}", (0.15, 0.06, 0.02), (0, 0, 0), yellow, pivot, 0.005,
                           rotation=(0, 0, math.radians(90 * k)))
            # la razza parte dal mozzo: mesh spostata lungo il proprio asse
            spoke.data.transform(Matrix.Translation((0.075, 0, 0)))
            spoke.location = (0, 0, 0)
        ec.cylinder(f"hub_{sx}", 0.04, 0.03, (0, 0, 0.005), steel, pivot, vertices=16, bevel=0.005)
        rollers.append((pivot, sx))
    return rollers


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(3.0, 3.0, depth_stretch=math.sqrt(2), samples=24 if PREVIEW else 64)
    root = ec.root_empty(rig)
    rollers = build(root)
    parts = {}
    for dname, rot in DIRECTIONS:
        root.rotation_euler = (0, 0, rot)
        color, shadow = [], []
        for f in range(FRAMES):
            for pivot, sx in rollers:
                pivot.rotation_euler = (0, 0, -sx * (math.pi / 2) * f / 32)
            kinds = ("color", "shadow") if f == 0 else ("color",)
            out = passes.render_all(os.path.join(OUT, f"{dname}_{f:02d}"), rig, kinds=kinds)
            color.append(os.path.basename(out["color"]))
            if "shadow" in out:
                shadow.append(os.path.basename(out["shadow"]))
        parts[dname] = {"color": color, "shadow": shadow, "frame_shift": [0, 0]}
        print("DIREZIONE", dname)
    root.rotation_euler = (0, 0, 0)
    for pivot, sx in rollers:
        pivot.rotation_euler = (0, 0, math.radians(20))
    icon.render(os.path.join(OUT, "icon.png"), rig)
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump({"name": NAME, "parts": parts, "icon": "icon.png"}, fh, indent=2)


main()
