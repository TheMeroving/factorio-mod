"""inserter: base nelle 4 direzioni, braccio e pinza (aperta e chiusa).

    blender -b -P tools/blender/entities/inserter.py -- <cartella_output> [--preview]

Il gioco compone l'inserter da pezzi che ruota e allunga da solo:
- platform: vista a 45 gradi, 64 px/casella, 4 frame = nord, est, sud, ovest;
  la lingua a strisce indica il lato da cui l'inserter prende (pickup), verificato
  in gioco con lo scenario visual-check.
- hand_base, hand_open, hand_closed: vista dall'alto, 128 px/casella (scale 0.25),
  orientati verso nord; tele con le proporzioni del vanilla (i giunti stanno ai bordi)
  ma piu larghe del 35%, perche il braccio deve essere piu spesso del naturale
  (brief, fase 3). Le ombre dei bracci sono la sagoma del colore.
"""

import json
import math
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import camera_rig  # noqa: E402
import passes  # noqa: E402
import style  # noqa: E402
import icon  # noqa: E402
from mathutils import Vector  # noqa: E402

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
PREVIEW = "--preview" in ARGS
os.makedirs(OUT, exist_ok=True)
NAME = "inserter"

# Tele dei bracci in pixel a 128 px/casella (vanilla: 32x136 e 72x164, qui +35% in larghezza).
HAND_BASE_PX = (44, 136)
HAND_PX = (84, 164)
ELBOW_R = 0.15                     # raggio del gomito, uguale nei due pezzi
PLATFORM_FRAME = (1.6, 1.4)
PLATFORM_SHIFT = (0.2, 0.0)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def box(name, size, location, material, parent, bevel=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = 3
        m.limit_method = "ANGLE"
    o.data.materials.append(material)
    o.parent = parent
    return o


def cylinder(name, radius, depth, location, material, parent, bevel=0.015):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=radius, depth=depth, location=location)
    o = bpy.context.active_object
    o.name = name
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = 2
        m.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    o.parent = parent
    return o


def platform(out_dir):
    reset()
    # Il gioco fa ruotare il braccio attorno a (0, +0,02) caselle dal centro dell'entita
    # (misurato in gioco con marcatori su inserter in moto, 2026-12-04). La cima del disco
    # girevole (z = 0,265) deve cadere li: con body_height = 0,57 cade a +0,01. Con 0,2
    # cadeva a -0,12, cioe 7-8 px sopra il perno: braccio non centrato sulla base.
    rig = camera_rig.setup(*PLATFORM_FRAME, center_shift=PLATFORM_SHIFT, body_height=0.57,
                           samples=24 if PREVIEW else 64)
    bpy.ops.object.empty_add()
    root = bpy.context.active_object
    root.parent = rig.stretch
    dark, steel, orange = style.dark_metal(), style.steel(), style.paint("paint_orange")
    box("plate", (0.66, 0.66, 0.06), (0, 0, 0.03), dark, root)
    # Lingua a strisce sul lato di presa. Verificato in gioco: nel frame della
    # direzione nord (presa a nord) la lingua deve stare a sud del modello, perche
    # il gioco disegna la base vista dal lato opposto; vale per tutte e 4 le direzioni.
    box("pickup_tongue", (0.22, 0.2, 0.05), (0, -0.36, 0.035), style.hazard(0.06), root, 0.01)
    cylinder("turntable", 0.25, 0.14, (0, 0, 0.13), orange, root)
    cylinder("turntable_top", 0.19, 0.04, (0, 0, 0.21), steel, root)
    cylinder("hub", 0.08, 0.04, (0, 0, 0.245), dark, root)
    files = {"color": [], "shadow": []}
    directions = 1 if PREVIEW else 4
    for d in range(directions):
        root.rotation_euler = (0, 0, -math.pi / 2 * d)   # nord, est, sud, ovest
        out = passes.render_all(os.path.join(out_dir, f"platform_{d}"), rig,
                                kinds=("color", "shadow"))
        for k in files:
            files[k].append(os.path.basename(out[k]))
    return {**files, "frame_shift": list(PLATFORM_SHIFT)}


def top_down(px_size):
    reset()
    w, h = px_size[0] / 128, px_size[1] / 128
    rig = camera_rig.setup(w, h, elevation=90, samples=24 if PREVIEW else 64, px_per_tile=128)
    bpy.ops.object.empty_add()
    root = bpy.context.active_object
    root.parent = rig.stretch
    return rig, root, w, h


def hand_base(out_dir):
    """Braccio. Misurato in gioco con sprite marcatori: il bordo inferiore della tela sta
    sul centro della base, il bordo superiore sul gomito (il gioco allunga la tela per
    coprire la distanza). Quindi la barra va da bordo a bordo, la spalla e centrata sul
    bordo inferiore e il gomito sul bordo superiore: si vede meta disco, l'altra meta
    la disegna la pinza."""
    rig, root, w, h = top_down(HAND_BASE_PX)
    orange, steel = style.paint("paint_orange"), style.steel()
    top, bottom = h / 2, -h / 2
    box("beam", (0.24, h + 0.1, 0.09), (0, 0, 0.05), orange, root)
    cylinder("elbow", ELBOW_R, 0.12, (0, top, 0.08), steel, root)
    cylinder("elbow_pin", 0.06, 0.03, (0, top, 0.15), style.dark_metal(), root, 0.008)
    cylinder("shoulder", 0.13, 0.1, (0, bottom, 0.08), steel, root)
    out = passes.render_all(os.path.join(out_dir, "hand_base"), rig, kinds=("color",))
    return {"color": [os.path.basename(out["color"])], "px_per_tile": 128, "crop": False,
            "shadow_from_color": True}


def hand(out_dir, opened):
    rig, root, w, h = top_down(HAND_PX)
    orange, steel, dark = style.paint("paint_orange"), style.steel(), style.dark_metal()
    y0 = -h / 2
    # Bordo inferiore = gomito (misurato in gioco): l'avambraccio parte dal bordo e il
    # disco del gomito e centrato sul bordo, come la sua meta nel braccio.
    box("forearm", (0.24, 0.92, 0.09), (0, y0 + 0.41, 0.05), orange, root)
    box("forearm_slot", (0.1, 0.38, 0.02), (0, y0 + 0.5, 0.1), dark, root, 0.008)
    cylinder("elbow", ELBOW_R, 0.12, (0, y0, 0.08), steel, root)
    cylinder("elbow_pin", 0.06, 0.03, (0, y0, 0.15), dark, root, 0.008)
    box("wrist", (0.3, 0.14, 0.1), (0, y0 + 0.92, 0.06), steel, root)
    box("crossbar", (w - 0.04, 0.1, 0.08), (0, y0 + 1.02, 0.05), dark, root)
    spread = 0.24 if opened else 0.1
    for sx in (-1, 1):
        box(f"finger_{sx}", (0.08, 0.26, 0.08), (sx * spread, y0 + 1.18, 0.05), steel, root, 0.012)
        box(f"tip_{sx}", (0.085, 0.07, 0.085), (sx * spread, y0 + 1.27, 0.05),
            style.paint("hazard_yellow"), root, 0.01)
    name = "hand_open" if opened else "hand_closed"
    out = passes.render_all(os.path.join(out_dir, name), rig, kinds=("color",))
    return {"color": [os.path.basename(out["color"])], "px_per_tile": 128, "crop": False,
            "shadow_from_color": True}


def segment(name, p0, p1, width, thick, material, parent):
    """Barra a sezione rettangolare da p0 a p1 (per la posa dell'icona)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = box(name, (width, d.length, thick), (0, 0, 0), material, parent)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Y", "Z")
    o.location = (p0 + p1) / 2
    return o


def icon_pose(out_dir):
    """Base con il braccio alzato e la pinza aperta, vista a 45 gradi come in gioco."""
    reset()
    rig = camera_rig.setup(*PLATFORM_FRAME, body_height=0.2, samples=64)
    bpy.ops.object.empty_add()
    root = bpy.context.active_object
    root.parent = rig.stretch
    dark, steel, orange = style.dark_metal(), style.steel(), style.paint("paint_orange")
    box("plate", (0.66, 0.66, 0.06), (0, 0, 0.03), dark, root)
    box("pickup_tongue", (0.22, 0.2, 0.05), (0, -0.36, 0.035), style.hazard(0.06), root, 0.01)
    cylinder("turntable", 0.25, 0.14, (0, 0, 0.13), orange, root)
    cylinder("turntable_top", 0.19, 0.04, (0, 0, 0.21), steel, root)
    shoulder, elbow, wrist = (0, 0, 0.26), (-0.12, 0.08, 0.95), (0.42, 0.02, 0.62)
    cylinder("shoulder", 0.1, 0.12, shoulder, steel, root)
    segment("arm", shoulder, elbow, 0.2, 0.09, orange, root)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=elbow)
    joint = bpy.context.active_object
    joint.data.materials.append(steel)
    joint.parent = root
    bpy.ops.object.shade_smooth()
    segment("forearm", elbow, wrist, 0.18, 0.08, orange, root)
    box("crossbar", (0.08, 0.42, 0.08), (wrist[0] + 0.04, wrist[1], wrist[2] - 0.02), dark, root)
    for sy in (-1, 1):
        box(f"finger_{sy}", (0.07, 0.07, 0.24), (wrist[0] + 0.06, wrist[1] + sy * 0.17, wrist[2] - 0.16),
            steel, root, 0.01)
        box(f"tip_{sy}", (0.075, 0.075, 0.06), (wrist[0] + 0.06, wrist[1] + sy * 0.17, wrist[2] - 0.3),
            style.paint("hazard_yellow"), root, 0.01)
    return icon.render(os.path.join(out_dir, "icon.png"), rig)


def main():
    parts = {
        "platform": platform(OUT),
        "hand_base": hand_base(OUT),
        "hand_open": hand(OUT, True),
        "hand_closed": hand(OUT, False),
    }
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump({"name": NAME, "parts": parts, "icon": os.path.basename(icon_pose(OUT))},
                  fh, indent=2)
    print("PARTS", list(parts))


main()
