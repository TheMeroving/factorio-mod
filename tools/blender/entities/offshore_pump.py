"""offshore-pump: pompa d'acqua 1x2 sulla riva, 4 direzioni x 32 frame.

    blender -b -P tools/blender/entities/offshore_pump.py -- <cartella_output> [--preview]

Direzione nord del gioco: acqua a nord, tubo d'uscita a sud (pipe_connections del vanilla:
(0, 0) verso sud). Nel modello l'acqua e la casella +Y (y da 0,5 a 1,5), la riva la
casella 0. Sulla riva: piastra scura, corpo pompa arancio con la ventola di
raffreddamento in cima (gabbia d'acciaio, 4 pale gialle che girano: 90 gradi su 32
frame) e la flangia del tubo d'uscita verso sud; verso l'acqua un braccio d'acciaio
che scende in una presa con griglia scura e anello a strisce sulla linea dell'acqua.
Il gioco anima la pompa mentre pompa.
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
import pipe_common as pc  # noqa: E402
import style  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
PREVIEW = "--preview" in ARGS
os.makedirs(OUT, exist_ok=True)
NAME = "offshore-pump"
FRAMES = 1 if PREVIEW else 32
DIRECTIONS = [("north", 0.0), ("east", -math.pi / 2), ("south", math.pi), ("west", math.pi / 2)]
FRAME = (3.4, 3.8)
SHIFT = (0.3, -0.4)
BODY_H = 0.6


def build(root):
    dark, steel, orange = style.dark_metal(), style.steel(), style.paint("paint_orange")
    hz, light, yellow, black = style.hazard(0.05), style.paint("steel"), style.paint("hazard_yellow"), style.rubber()
    # riva: piastra, corpo pompa, flangia d'uscita a sud
    ec.box("plate", (0.9, 0.9, 0.08), (0, -0.02, 0.04), dark, root, 0.02)
    ec.box("body", (0.62, 0.56, 0.42), (0, -0.04, 0.08 + 0.21), orange, root, 0.04)
    ec.box("body_band", (0.64, 0.58, 0.05), (0, -0.04, 0.42), dark, root, 0.01)
    # ventola in cima
    ec.cylinder("fan_ring", 0.25, 0.08, (0, -0.04, 0.5), steel, root, vertices=32, bevel=0.01)
    ec.cylinder("fan_well", 0.21, 0.02, (0, -0.04, 0.545), black, root, vertices=32, bevel=0)
    bpy.ops.object.empty_add(location=(0, -0.04, 0.56))
    fan = bpy.context.active_object
    fan.parent = root
    for k in range(4):
        blade = ec.box(f"blade_{k}", (0.19, 0.08, 0.015), (0, 0, 0), yellow, fan, 0.004,
                       rotation=(0, 0, math.radians(90 * k)))
        blade.data.transform(Matrix.Translation((0.1, 0, 0)))
        blade.location = (0, 0, 0)
    ec.cylinder("fan_hub", 0.05, 0.03, (0, 0, 0.005), dark, fan, vertices=16, bevel=0.004)
    # braccio verso l'acqua e presa
    ec.box("arm", (0.18, 0.82, 0.14), (0, 0.56, 0.3), light, root, 0.02)
    ec.box("arm_rib", (0.2, 0.06, 0.18), (0, 0.3, 0.3), dark, root, 0.01)
    ec.cylinder("intake_pipe", 0.11, 0.42, (0, 0.98, 0.12), light, root, vertices=24, bevel=0.01)
    ec.cylinder("intake_cage", 0.24, 0.22, (0, 0.98, -0.05), dark, root, vertices=32, bevel=0.01)
    ec.cylinder("waterline", 0.27, 0.05, (0, 0.98, 0.06), hz, root, vertices=32, bevel=0.006)
    return fan


# uscita dell'acqua (vanilla: (0, 0) verso sud nella direzione nord): punto sul bordo in
# caselle del gioco; le altre direzioni ruotano in senso orario
OUTLET = {"north": ((0, 0.5), "S"), "east": ((-0.5, 0), "W"), "south": ((0, -0.5), "N"), "west": ((0.5, 0), "E")}


def plumbing(pipes, dname):
    """Tronchetto d'uscita fino all'asse dei nostri tubi (pipe_common.stub), per direzione."""
    for o in list(pipes.children):
        bpy.data.objects.remove(o, do_unlink=True)
    g, d = OUTLET[dname]
    sign = 1 if d in ("E", "N") else -1
    along_x = d in ("E", "W")
    inner = sign * 0.2 + (0 if along_x else -0.04)
    pc.stub("outlet", pipes, g, d, inner, BODY_H, pc.mats())


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(*FRAME, center_shift=SHIFT, body_height=BODY_H,
                           samples=24 if PREVIEW else 64)
    root = ec.root_empty(rig)
    fan = build(root)
    pipes = ec.root_empty(rig)
    parts = {}
    for dname, rot in DIRECTIONS:
        root.rotation_euler = (0, 0, rot)
        plumbing(pipes, dname)
        color, shadow = [], []
        for f in range(FRAMES):
            fan.rotation_euler = (0, 0, -(math.pi / 2) * f / 32)
            kinds = ("color", "shadow") if f == 0 else ("color",)
            out = passes.render_all(os.path.join(OUT, f"{dname}_{f:02d}"), rig, kinds=kinds)
            color.append(os.path.basename(out["color"]))
            if "shadow" in out:
                shadow.append(os.path.basename(out["shadow"]))
        parts[dname] = {"color": color, "shadow": shadow, "frame_shift": list(SHIFT)}
        print("DIREZIONE", dname)
    root.rotation_euler = (0, 0, 0)
    plumbing(pipes, "north")
    fan.rotation_euler = (0, 0, math.radians(20))
    icon.render(os.path.join(OUT, "icon.png"), rig)
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump({"name": NAME, "parts": parts, "icon": "icon.png"}, fh, indent=2)


main()
