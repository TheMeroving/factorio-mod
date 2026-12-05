"""boiler: caldaia 3x2, 4 direzioni (statica) con il fuoco come layer glow.

    blender -b -P tools/blender/entities/boiler.py -- <cartella_output> [--preview]

Direzione nord del gioco (pipe_connections del vanilla): vapore in uscita al centro del
lato nord, acqua in ingresso/uscita sui lati ovest ed est nella fila sud. Modello 3x2 con
il nord a +Y: basamento scuro; corpo cilindrico orizzontale arancio con fasce scure e
duomo d'acciaio da cui parte il tubo del vapore verso nord; focolare di blocchi
refrattari sul fronte (sud) con sportello scuro e bocca; tubi dell'acqua d'acciaio ai
lati; camino a sinistra dietro. Tronchetti dell'acqua e del vapore disegnati per
direzione fino al bordo delle caselle, alla quota dei nostri tubi (plumbing): prima
finivano a meta caldaia e il collegamento del vapore sembrava nel vuoto (utente,
2026-12-04). Il fuoco nella bocca e solo nel layer glow: il gioco lo
accende mentre la caldaia brucia (pictures.<dir>.fire). Il fumo esce dal camino
(punto per direzione in sprites.lua, "smoke").
"""
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Vector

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
NAME = "boiler"
DIRECTIONS = [("north", 0.0), ("east", -math.pi / 2), ("south", math.pi), ("west", math.pi / 2)]
FRAME = (5.0, 5.0)
SHIFT = (0.5, -0.6)
BODY_H = 1.0
CHIMNEY = (-1.0, 0.55)
CHIMNEY_TOP = 1.9


def build(root):
    dark, steel, orange = style.dark_metal(), style.steel(), style.paint("paint_orange")
    hz, light, black, brick = style.hazard(0.07), style.paint("steel"), style.rubber(), style.refractory()
    ec.box("plinth", (2.86, 1.8, 0.1), (0, 0, 0.05), dark, root, 0.02)
    ec.box("plinth_edge", (2.86, 0.05, 0.06), (0, -0.9, 0.07), hz, root, 0.006)
    # cuna e corpo cilindrico
    for sx in (-1, 1):
        ec.box(f"cradle_{sx}", (0.22, 1.0, 0.4), (sx * 0.8, 0.2, 0.3), dark, root, 0.02)
    ec.cylinder("drum", 0.5, 2.3, (0, 0.2, 0.8), orange, root, vertices=48, bevel=0.03,
                rotation=(0, math.pi / 2, 0))
    for k, x in enumerate((-0.75, 0.0, 0.75)):
        ec.cylinder(f"band_{k}", 0.515, 0.07, (x, 0.2, 0.8), dark, root, vertices=48, bevel=0.005,
                    rotation=(0, math.pi / 2, 0))
    for sx in (-1, 1):
        ec.cylinder(f"drum_end_{sx}", 0.44, 0.04, (sx * 1.16, 0.2, 0.8), steel, root, vertices=48,
                    bevel=0.01, rotation=(0, math.pi / 2, 0))
    # duomo del vapore (il tubo che ne esce e in plumbing(), per direzione)
    ec.cylinder("dome", 0.2, 0.28, (0.0, 0.2, 1.36), light, root, vertices=32, bevel=0.03)
    ec.cylinder("steam_pipe_up", 0.09, 0.2, (0.0, 0.2, 1.52), light, root, vertices=16, bevel=0.005)
    # focolare sul fronte
    ec.box("firebox", (1.3, 0.5, 0.62), (0, -0.55, 0.41), brick, root, 0.03)
    ec.box("firebox_top", (1.34, 0.54, 0.05), (0, -0.55, 0.74), dark, root, 0.01)
    ec.box("mouth", (0.5, 0.03, 0.26), (0, -0.81, 0.34), black, root, 0.004)
    ec.box("mouth_frame", (0.62, 0.03, 0.06), (0, -0.815, 0.5), dark, root, 0.004)
    flame = style.glow("glow_hot")
    fire = bpy.data.materials.get("boiler_fire") or flame.copy()
    fire.name = "boiler_fire"
    fire["glow"] = True
    fire["glow_only"] = True
    ec.box("fire", (0.46, 0.02, 0.22), (0, -0.83, 0.33), fire, root, 0)
    # feritoie incandescenti sul tetto del focolare: si vedono di notte da ogni direzione
    for k, x in enumerate((-0.36, 0.0, 0.36)):
        ec.box(f"vent_{k}", (0.2, 0.3, 0.012), (x, -0.55, 0.772), fire, root, 0)
    # camino
    ec.cylinder("chimney", 0.12, CHIMNEY_TOP - 0.1, (CHIMNEY[0], CHIMNEY[1], 0.1 + (CHIMNEY_TOP - 0.1) / 2),
                light, root, vertices=24, bevel=0.01)
    ec.cylinder("chimney_cap", 0.16, 0.06, (CHIMNEY[0], CHIMNEY[1], CHIMNEY_TOP), dark, root,
                vertices=24, bevel=0.01)


# Collegamenti del vanilla nella direzione nord: (x, y) sul bordo dell'entita in caselle
# del gioco (y verso sud) e verso d'uscita. Le altre direzioni ruotano in senso orario.
CONNECTIONS = [("water_w", (-1.5, 0.5), "W"), ("water_e", (1.5, 0.5), "E"), ("steam", (0.0, -1.0), "N")]
TURN = {"N": "E", "E": "S", "S": "W", "W": "N"}
PIPE_Z = pc.Z


def plumbing(root, rot):
    """Tronchetti dei tubi (acqua ai lati, vapore) fino al punto in cui il gioco disegna
    l'asse dei nostri tubi (pipe_common.stub), per la direzione con rotazione rot. Non
    ruotano col corpo: la prospettiva della caldaia e quella dei tubi sono diverse."""
    light, dark, orange, hz = style.paint("steel"), style.dark_metal(), style.paint("paint_orange"), style.hazard(0.06)
    turns = round(-rot / (math.pi / 2)) % 4
    # basamento sull'impronta intera (3x2 o 2x3 caselle) come la vede il gioco: un punto a
    # terra (gx, gy) cade sullo schermo dove y del modello = BODY_H/2 - gy * sqrt(2). Cosi i
    # tronchetti corrono sopra il basamento e non sopra l'erba.
    w, h = (1.5, 1.0) if turns % 2 == 0 else (1.0, 1.5)
    y_front, y_back = BODY_H / 2 - h * math.sqrt(2), BODY_H / 2 + h * math.sqrt(2)
    ec.box("footprint", (2 * w - 0.06, y_back - y_front - 0.06, 0.05), (0, (y_front + y_back) / 2, 0.025),
           dark, root, 0.01)
    north_like = turns % 2 == 0
    ext = (1.43, 0.9) if north_like else (0.9, 1.43)        # mezza impronta del corpo nel modello
    dome = Vector((0.0, 0.2, 0))
    dome.rotate(Euler((0, 0, rot)))
    water = []
    for name, g, d in CONNECTIONS:
        for _ in range(turns):
            g, d = (-g[1], g[0]), TURN[d]
        along_x = d in ("E", "W")
        sign = 1 if d in ("E", "N") else -1
        inner = pc.stub(name, root, g, d, sign * (ext[0 if along_x else 1] - 0.15), BODY_H, pc.mats())
        c45 = math.cos(math.radians(45))
        bxy = (g[0], (-g[1] - (PIPE_Z - BODY_H / 2) * c45) / c45)      # punto sul bordo (come stub)
        if name == "steam":
            # dal duomo: tratti dritti in quota con gomiti scuri, poi giu sul tronchetto
            top = 1.62
            pts = [(dome.x, dome.y), (inner[0], dome.y), (inner[0], inner[1])]
            if abs(dome.x - inner[0]) < 1e-3 or not along_x:
                pts = [(dome.x, dome.y), (dome.x, inner[1]), (inner[0], inner[1])]
            for k in range(2):
                (x0, y0), (x1, y1) = pts[k], pts[k + 1]
                seg = math.hypot(x1 - x0, y1 - y0)
                if seg < 1e-3:
                    continue
                rot_seg = (0, math.pi / 2, 0) if abs(x1 - x0) > abs(y1 - y0) else (math.pi / 2, 0, 0)
                ec.cylinder(f"steam_seg{k}", 0.09, seg, ((x0 + x1) / 2, (y0 + y1) / 2, top), light, root,
                            vertices=16, bevel=0.005, rotation=rot_seg)
            for k, (x, y) in enumerate(pts[1:]):
                ec.box(f"steam_elbow_top{k}", (0.22, 0.22, 0.22), (x, y, top), dark, root, 0.03)
            ec.cylinder("steam_drop", 0.09, top - PIPE_Z, (inner[0], inner[1], (top + PIPE_Z) / 2), light, root,
                        vertices=16, bevel=0.005)
            ec.box("steam_elbow", (0.3, 0.3, 0.3), (inner[0], inner[1], PIPE_Z), dark, root, 0.03)
        else:
            # casotto arancio a terra, attaccato al corpo, con coperchio scuro e fascia
            hh = PIPE_Z + pc.R + 0.14
            ec.box(f"{name}_house", (0.5, 0.5, hh), (inner[0], inner[1], hh / 2), orange, root, 0.03)
            ec.box(f"{name}_lid", (0.54, 0.54, 0.05), (inner[0], inner[1], hh + 0.02), dark, root, 0.01)
            ec.box(f"{name}_band", (0.52, 0.52, 0.06), (inner[0], inner[1], 0.07), hz, root, 0.006)
            water.append(inner)
        # sella sotto ogni tronchetto, a meta fra il corpo e il bordo
        mid = ((bxy[0] + inner[0]) / 2, (bxy[1] + inner[1]) / 2)
        ec.box(f"{name}_saddle", (0.3, 0.3, PIPE_Z), (mid[0], mid[1], PIPE_Z / 2), dark, root, 0.02)
    # collettore dell'acqua: le due prese stanno nella fila del focolare (posizione fissata
    # dal gioco), un tubo unico le unisce passando davanti al corpo, cosi si legge che
    # l'acqua attraversa la caldaia
    (x0, y0), (x1, y1) = water
    along_x = abs(x1 - x0) > abs(y1 - y0)
    ec.cylinder("water_header", pc.R * 0.85, math.hypot(x1 - x0, y1 - y0), ((x0 + x1) / 2, (y0 + y1) / 2, PIPE_Z),
                light, root, vertices=32, bevel=0.004,
                rotation=(0, math.pi / 2, 0) if along_x else (math.pi / 2, 0, 0))


def clear_plumbing(root):
    for o in list(root.children):
        bpy.data.objects.remove(o, do_unlink=True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(*FRAME, center_shift=SHIFT, body_height=BODY_H,
                           samples=24 if PREVIEW else 64)
    root = ec.root_empty(rig)
    build(root)
    pipes = ec.root_empty(rig)
    parts, smoke, fire_light = {}, {}, {}
    for dname, rot in DIRECTIONS:
        root.rotation_euler = (0, 0, rot)
        clear_plumbing(pipes)
        plumbing(pipes, rot)
        out = passes.render_all(os.path.join(OUT, dname), rig, kinds=("color", "shadow", "glow"))
        parts[dname] = {k: [os.path.basename(out[k])] for k in ("color", "shadow", "glow")}
        parts[dname]["frame_shift"] = list(SHIFT)
        p = Vector((CHIMNEY[0], CHIMNEY[1], CHIMNEY_TOP + 0.05))
        p.rotate(Euler((0, 0, rot)))
        smoke[dname] = ec.project(tuple(p), BODY_H)["screen"]
        q = Vector((0, -0.55, 0.0))
        q.rotate(Euler((0, 0, rot)))
        fire_light[dname] = ec.project(tuple(q), BODY_H)["screen"]
        print("DIREZIONE", dname)
        if PREVIEW:
            break
    root.rotation_euler = (0, 0, 0)
    clear_plumbing(pipes)
    plumbing(pipes, 0.0)
    icon.render(os.path.join(OUT, "icon.png"), rig)
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump({"name": NAME, "parts": parts, "icon": "icon.png", "extra": {"smoke": smoke, "fire_light": fire_light},
                   "lights": [{"name": f"{NAME}-light", "radius": 2.4, "shift": [0, 0],
                               "color": [255, 170, 110]}]}, fh, indent=2)


main()
