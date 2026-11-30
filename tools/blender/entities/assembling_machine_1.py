"""assembling-machine-1: modello procedurale e render dei frame.

    blender -b -P tools/blender/entities/assembling_machine_1.py -- <cartella_output> [--preview]

Gerarchia dei volumi (guida di stile, 4): basamento scuro, corpo arancione, tetto
chiaro con gli elementi funzionali. Silhouette: due ventole e la pressa sul tetto.
Animazione (guida 6): 32 frame; le ventole fanno FAN_TURNS giri completi per ciclo
(22,5 gradi per frame: sotto i 45 gradi, quindi il verso di rotazione resta chiaro
anche con 4 pale), in versi opposti; una pala ha la punta gialla perche l'occhio
colga la rotazione. La pressa sale e scende una volta per ciclo con accelerazione e
rallentamento (coseno).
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
import passes  # noqa: E402
import style  # noqa: E402
import icon  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
PREVIEW = "--preview" in ARGS
os.makedirs(OUT, exist_ok=True)

NAME = "assembling-machine-1"
CYCLE_FRAMES = 32
FRAMES = 1 if PREVIEW else CYCLE_FRAMES
FAN_TURNS = 2                        # giri completi delle ventole per ciclo
FRAME_W, FRAME_H = 4.5, 4.5          # caselle; abbastanza per l'ombra verso est
FRAME_SHIFT = (0.5, -0.1)
BODY_HEIGHT = 1.5                    # altezza del corpo principale (centratura)

# Misure in caselle.
PLINTH = 2.9
PLINTH_H = 0.18
BODY = 2.6
BODY_TOP = 1.45
ROOF_W, ROOF_D = 2.1, 1.05       # piattaforma grigia delle ventole, a nord
ROOF_Y = 0.6
ROOF_H = 0.1
ROOF_TOP = BODY_TOP + ROOF_H
FANS = [(-0.55, ROOF_Y), (0.55, ROOF_Y)]
FAN_R = 0.38
PRESS = (0.55, -0.5)
PRESS_TRAVEL = 0.22


def _parent(obj, rig):
    obj.parent = rig.stretch
    return obj


def attach(obj, parent, location, rotation=(0, 0, 0)):
    """Aggancia obj a un pivot animato, con posizione e rotazione locali."""
    obj.parent = parent
    obj.location = location
    obj.rotation_euler = rotation
    return obj


def box(name, size, location, material, rig, bevel=0.04, segments=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = segments
        m.limit_method = "ANGLE"
    o.data.materials.append(material)
    return _parent(o, rig)


def cylinder(name, radius, depth, location, material, rig, vertices=48, bevel=0.02):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                        location=location)
    o = bpy.context.active_object
    o.name = name
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = 2
        m.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    return _parent(o, rig)


def build(rig):
    orange, grey = style.paint("paint_orange"), style.paint("paint_grey")
    steel, dark, hazard = style.steel(), style.dark_metal(), style.hazard()

    # Basamento scuro con banda di pericolo sul bordo.
    box("plinth", (PLINTH, PLINTH, PLINTH_H * 0.55), (0, 0, PLINTH_H * 0.275), dark, rig)
    box("plinth_hazard", (PLINTH - 0.02, PLINTH - 0.02, PLINTH_H * 0.45),
        (0, 0, PLINTH_H * 0.55 + PLINTH_H * 0.225), hazard, rig, bevel=0.02)

    # Corpo arancione.
    body_h = BODY_TOP - PLINTH_H
    box("body", (BODY, BODY, body_h), (0, 0, PLINTH_H + body_h / 2), orange, rig, bevel=0.09)

    # Lato sud: pannello operatore grigio con schermo HMI, griglia a 4 lamelle larghe.
    face_y = -BODY / 2
    box("panel", (0.7, 0.06, 0.52), (-0.68, face_y - 0.02, 0.86), grey, rig, bevel=0.025)
    box("screen", (0.44, 0.04, 0.26), (-0.68, face_y - 0.055, 0.93),
        style.glow("hmi"), rig, bevel=0.01)
    for i in range(4):
        box(f"slat_{i}", (0.8, 0.07, 0.07), (0.55, face_y - 0.02, 0.6 + i * 0.14), dark,
            rig, bevel=0.015)

    # Montanti d'acciaio sugli spigoli: interrompono l'arancione e danno scala.
    for sx in (-1, 1):
        for sy in (-1, 1):
            box(f"post_{sx}_{sy}", (0.16, 0.16, body_h + 0.02),
                (sx * (BODY / 2 - 0.04), sy * (BODY / 2 - 0.04), PLINTH_H + body_h / 2),
                steel, rig, bevel=0.03)

    # Piattaforma grigio chiaro per le ventole; il resto della copertura resta arancione.
    box("roof", (ROOF_W, ROOF_D, ROOF_H), (0, ROOF_Y, BODY_TOP + ROOF_H / 2), grey, rig,
        bevel=0.04)

    # Ventole: alloggiamento scuro, pale d'acciaio, mozzo arancione.
    fans = []
    for i, (fx, fy) in enumerate(FANS):
        cylinder(f"fan_ring_{i}", FAN_R, 0.12, (fx, fy, ROOF_TOP + 0.06), dark, rig)
        cylinder(f"fan_well_{i}", FAN_R - 0.06, 0.02, (fx, fy, ROOF_TOP + 0.11),
                 style.rubber(), rig, bevel=0)
        bpy.ops.object.empty_add(location=(fx, fy, ROOF_TOP + 0.13))
        pivot = _parent(bpy.context.active_object, rig)
        pivot.name = f"fan_pivot_{i}"
        blade_len = FAN_R - 0.1
        for b in range(4):
            # pale chiare e larghe: contrastano con il pozzo scuro (test di leggibilita)
            blade = box(f"fan_{i}_blade_{b}", (blade_len, 0.16, 0.03), (0, 0, 0), grey, rig,
                        bevel=0.012)
            # la pala parte dal mozzo: si sposta la mesh di mezza lunghezza lungo X
            blade.data.transform(Matrix.Translation((blade_len / 2, 0, 0)))
            attach(blade, pivot, (0, 0, 0), (math.radians(14), 0, math.radians(90 * b)))
            if b == 0:
                tip = box(f"fan_{i}_tip", (0.09, 0.17, 0.035), (0, 0, 0),
                          style.paint("hazard_yellow"), rig, bevel=0.01)
                attach(tip, blade, (blade_len - 0.05, 0, 0.002))
        hub = cylinder(f"fan_hub_{i}", 0.08, 0.06, (0, 0, 0), orange, rig, bevel=0.015)
        attach(hub, pivot, (0, 0, 0.02))
        fans.append(pivot)

    # Pressa: castello scuro, stelo d'acciaio, testa grigia che sale e scende.
    px, py = PRESS
    box("press_frame", (0.56, 0.5, 0.16), (px, py, BODY_TOP + 0.08), dark, rig, bevel=0.03)
    bpy.ops.object.empty_add(location=(px, py, BODY_TOP + 0.16))
    press = _parent(bpy.context.active_object, rig)
    press.name = "press_pivot"
    attach(cylinder("press_rod", 0.1, 0.36, (0, 0, 0), steel, rig, bevel=0.01),
           press, (0, 0, 0.18))
    attach(box("press_head", (0.46, 0.4, 0.1), (0, 0, 0), grey, rig, bevel=0.03),
           press, (0, 0, 0.38))
    attach(box("press_hazard", (0.47, 0.41, 0.04), (0, 0, 0), hazard, rig, bevel=0.01),
           press, (0, 0, 0.31))

    # Torretta di stato sull'angolo sud-ovest della copertura (verde = lavora).
    tx, ty = -1.0, -0.98
    cylinder("status_post", 0.05, 0.18, (tx, ty, BODY_TOP + 0.09), steel, rig, bevel=0.01)
    cylinder("status_light", 0.085, 0.13, (tx, ty, BODY_TOP + 0.245),
             style.glow("status_working"), rig, bevel=0.015)
    cylinder("status_cap", 0.095, 0.03, (tx, ty, BODY_TOP + 0.325), dark, rig, bevel=0.01)

    return fans, press


def animate(fans, press, frame):
    t = frame / CYCLE_FRAMES
    for i, pivot in enumerate(fans):
        direction = 1 if i == 0 else -1
        pivot.rotation_euler = (0, 0, direction * 2 * math.pi * FAN_TURNS * t)
    press.location.z = BODY_TOP + 0.16 - PRESS_TRAVEL * (1 - math.cos(2 * math.pi * t)) / 2


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(FRAME_W, FRAME_H, center_shift=FRAME_SHIFT,
                           body_height=BODY_HEIGHT, samples=24 if PREVIEW else 64)
    fans, press = build(rig)
    meta = {"name": NAME, "frames": FRAMES, "frame_shift": list(FRAME_SHIFT),
            "color": [], "shadow": [], "glow": []}
    for f in range(FRAMES):
        animate(fans, press, f)
        kinds = ("color", "shadow", "glow") if f == 0 else ("color",)
        out = passes.render_all(os.path.join(OUT, f"frame_{f:02d}"), rig, kinds=kinds)
        for k, path in out.items():
            meta[k].append(os.path.basename(path))
        print("FRAME", f, out)
    icon.render(os.path.join(OUT, "icon.png"), rig)
    meta["icon"] = "icon.png"
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump(meta, fh, indent=2)


main()
