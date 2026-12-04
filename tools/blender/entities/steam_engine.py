"""steam-engine: motore a vapore 3x5, 2 orientamenti (verticale = nord, orizzontale = est)
x 32 frame.

    blender -b -P tools/blender/entities/steam_engine.py -- <cartella_output> [--preview]

Il vanilla ha solo due immagini (two_direction_only): nord (lungo in verticale) ed est.
Tubi del vapore alle due estremita (pipe_connections (0, +-2)). Modello lungo Y (proposta
B "turbina", scelta dall'utente il 2026-12-05 fra carenato, turbina e compatto a volano):
basamento scuro; carcassa cilindrica arancio su tre selle con anelli scuri e testata
d'acciaio a nord; tubo del vapore che sale dall'ingresso e corre sulla carcassa, con
manometro azzurro; a sud il generatore scuro con alette d'acciaio, fascia a strisce,
pannello azzurro e coperchio arancio con la ventola gialla a 5 pale che gira (72 gradi
su 32 frame, ciclo chiuso). Prima versione (cilindro, biella e volano su una piastra)
scartata dall'utente: "piuttosto brutto", pezzi sparsi.

Profondita allungata di sqrt(2) (come nastri e splitter): con la camera a 45 gradi il
basamento lungo 5 caselle occupava solo 3,5 caselle sullo schermo e due motori in fila
verso sud lasciavano un vuoto fra loro (visto in gioco nello scenario steam-check).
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
NAME = "steam-engine"
FRAMES = 1 if PREVIEW else 32
DIRECTIONS = [("north", 0.0), ("east", -math.pi / 2)]
FRAME = (7.0, 8.0)
SHIFT = (0.6, -1.0)
BODY_H = 0.0                    # basamento esattamente sulle caselle (come nastri e splitter)


def build(root):
    dark, orange, light, yellow, cyan, steel = (style.dark_metal(), style.paint("paint_orange"), style.paint("steel"),
                                                style.paint("hazard_yellow"), style.paint("hmi"), style.steel())
    hz, black = style.hazard(0.07), style.rubber()
    ec.box("plinth", (2.8, 4.8, 0.12), (0, 0, 0.06), dark, root, 0.03)
    for sy in (-1, 1):
        ec.box(f"plinth_edge_{sy}", (2.8, 0.05, 0.07), (0, sy * 2.4, 0.08), hz, root, 0.006)
    # turbina: carcassa cilindrica lungo l'asse su tre selle, anelli scuri, testata d'ingresso
    for y in (1.3, 0.25, -0.8):
        ec.box(f"saddle_{y}", (1.35, 0.3, 0.5), (0, y, 0.37), dark, root, 0.03)
    ec.cylinder("casing", 0.72, 2.9, (0, 0.55, 0.95), orange, root, vertices=64, bevel=0.06,
                rotation=(math.pi / 2, 0, 0))
    for k, y in enumerate((-0.55, 0.05, 0.65, 1.25, 1.85)):
        ec.cylinder(f"ring_{k}", 0.74, 0.08, (0, y, 0.95), dark, root, vertices=64, bevel=0.01,
                    rotation=(math.pi / 2, 0, 0))
    ec.cylinder("inlet_cap", 0.66, 0.22, (0, 2.08, 0.95), light, root, vertices=64, bevel=0.04,
                rotation=(math.pi / 2, 0, 0))
    ec.cylinder("inlet_boss", 0.22, 0.12, (0, 2.22, 0.95), dark, root, vertices=32, bevel=0.02,
                rotation=(math.pi / 2, 0, 0))
    # tubo del vapore: sale dall'ingresso a nord e corre sulla carcassa fino a meta
    ec.beam("steam_riser", (0.45, 2.2, 0.35), (0.45, 2.2, 1.75), 0.14, light, root)
    ec.beam("steam_main", (0.45, 2.2, 1.75), (0.45, 0.2, 1.75), 0.14, light, root)
    ec.beam("steam_drop", (0.45, 0.2, 1.75), (0.3, 0.2, 1.5), 0.14, light, root)
    for y in (1.6, 0.9):
        ec.cylinder(f"steam_flange_{y}", 0.12, 0.04, (0.45, y, 1.75), dark, root, vertices=16, bevel=0.004,
                    rotation=(math.pi / 2, 0, 0))
    ec.cylinder("gauge", 0.12, 0.05, (-0.45, 1.25, 1.55), cyan, root, vertices=24, bevel=0.01,
                rotation=(0, math.radians(-35), 0))
    # generatore in testa (sud): blocco scuro, alette ai lati, coperchio arancio con ventola
    ec.box("gen", (1.9, 1.2, 1.25), (0, -1.55, 0.12 + 0.625), dark, root, 0.08)
    for sx in (-1, 1):
        for k in range(5):
            ec.box(f"fin_{sx}_{k}", (0.06, 1.0, 0.05), (sx * 0.97, -1.55, 0.35 + k * 0.17), light, root, 0.008)
    ec.box("gen_top", (1.7, 1.0, 0.06), (0, -1.55, 1.4), orange, root, 0.02)
    ec.box("panel", (0.45, 0.02, 0.3), (0.45, -2.16, 0.8), cyan, root, 0.004)
    ec.box("gen_band", (1.92, 0.04, 0.1), (0, -2.16, 0.3), hz, root, 0.005)
    ec.cylinder("fan_ring", 0.42, 0.1, (0, -1.55, 1.48), steel, root, vertices=48, bevel=0.01)
    ec.cylinder("fan_well", 0.36, 0.02, (0, -1.55, 1.53), black, root, vertices=48, bevel=0)
    bpy.ops.object.empty_add(location=(0, -1.55, 1.55))
    fan = bpy.context.active_object
    fan.parent = root
    for k in range(5):
        b = ec.box(f"blade_{k}", (0.34, 0.12, 0.02), (0, 0, 0), yellow, fan, 0.004,
                   rotation=(0, 0, math.radians(72 * k)))
        b.data.transform(Matrix.Translation((0.18, 0, 0)))
        b.location = (0, 0, 0)
    ec.cylinder("fan_hub", 0.07, 0.04, (0, 0, 0.01), dark, fan, vertices=16, bevel=0.005)
    return fan


# collegamenti del vapore (vanilla: (0, +-2) verso nord e sud), punto sul bordo in caselle
# del gioco per ogni orientamento
CONNECTIONS = {"north": [((0, -2.5), "N"), ((0, 2.5), "S")], "east": [((2.5, 0), "E"), ((-2.5, 0), "W")]}


def plumbing(pipes, dname):
    """Tronchetti del vapore alle due estremita, fino all'asse dei nostri tubi
    (pipe_common.stub): per orientamento, non ruotano col corpo."""
    for o in list(pipes.children):
        bpy.data.objects.remove(o, do_unlink=True)
    for k, (g, d) in enumerate(CONNECTIONS[dname]):
        sign = 1 if d in ("E", "N") else -1
        pc.stub(f"steam_{k}", pipes, g, d, sign * 2.0, BODY_H, pc.mats(), stretch=math.sqrt(2))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(*FRAME, center_shift=SHIFT, body_height=BODY_H, depth_stretch=math.sqrt(2),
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
            fan.rotation_euler = (0, 0, -math.radians(72) * f / 32)
            kinds = ("color", "shadow") if f == 0 else ("color",)
            out = passes.render_all(os.path.join(OUT, f"{dname}_{f:02d}"), rig, kinds=kinds)
            color.append(os.path.basename(out["color"]))
            if "shadow" in out:
                shadow.append(os.path.basename(out["shadow"]))
        parts[dname] = {"color": color, "shadow": shadow, "frame_shift": list(SHIFT)}
        print("DIREZIONE", dname)
    root.rotation_euler = (0, 0, -math.pi / 2)
    plumbing(pipes, "east")
    fan.rotation_euler = (0, 0, math.radians(20))
    icon.render(os.path.join(OUT, "icon.png"), rig)
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump({"name": NAME, "parts": parts, "icon": "icon.png"}, fh, indent=2)


main()
