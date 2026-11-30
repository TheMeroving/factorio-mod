"""stone-furnace: modello procedurale e render.

    blender -b -P tools/blender/entities/stone_furnace.py -- <cartella_output> [--preview]

Fornace 2x2 della prima era: blocchi refrattari di cemento su basamento scuro,
fasce d'acciaio arancioni (colore delle macchine), bocca sul lato sud e camino a
nord-est come silhouette (guida di stile, 4). Il corpo e statico (1 frame); la
fiamma e solo nel layer glow, animata in FIRE_FRAMES frame che si chiudono in
ciclo, quindi a fornace spenta la bocca resta scura.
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

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = ARGS[0]
PREVIEW = "--preview" in ARGS
os.makedirs(OUT, exist_ok=True)

NAME = "stone-furnace"
FIRE_FRAMES = 1 if PREVIEW else 16
FRAME_W, FRAME_H = 3.5, 3.5
FRAME_SHIFT = (0.3, -0.3)
BODY_HEIGHT = 1.0

PLINTH, PLINTH_H = 1.85, 0.12
BODY_W, BODY_D, BODY_TOP = 1.6, 1.5, 0.95
BODY_Y = 0.05
MOUTH_W, MOUTH_H, MOUTH_Z, MOUTH_DEPTH = 0.66, 0.44, 0.22, 0.24
CHIMNEY = (0.42, 0.38)
CHIMNEY_R, CHIMNEY_TOP = 0.2, 1.85


def box(name, size, location, material, bevel=0.03):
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
    if material:
        o.data.materials.append(material)
    return o


def cylinder(name, radius, depth, location, material, bevel=0.02):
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
    return o


def build(rig):
    orange, steel, dark = style.paint("paint_orange"), style.steel(), style.dark_metal()
    refr = style.refractory()
    parts = []

    parts.append(box("plinth", (PLINTH, PLINTH, PLINTH_H), (0, 0, PLINTH_H / 2), dark))

    # Corpo refrattario con la bocca scavata sul lato sud.
    body_h = BODY_TOP - PLINTH_H
    body = box("body", (BODY_W, BODY_D, body_h), (0, BODY_Y, PLINTH_H + body_h / 2), refr,
               bevel=0.05)
    front = BODY_Y - BODY_D / 2
    cutter = box("mouth_cutter", (MOUTH_W, MOUTH_DEPTH * 2, MOUTH_H),
                 (0, front, MOUTH_Z + MOUTH_H / 2), None, bevel=0)
    boolean = body.modifiers.new("mouth", "BOOLEAN")
    boolean.operation = "DIFFERENCE"
    boolean.object = cutter
    body.modifiers.move(len(body.modifiers) - 1, 0)   # prima il foro, poi lo smusso
    cutter.hide_render = True
    cutter.hide_viewport = True
    parts.append(body)

    # Fondo della bocca annerito, dietro la fiamma.
    parts.append(box("mouth_back", (MOUTH_W, 0.04, MOUTH_H),
                     (0, front + MOUTH_DEPTH - 0.02, MOUTH_Z + MOUTH_H / 2),
                     style.rubber(), bevel=0))

    # Cornice d'acciaio arancione attorno alla bocca.
    t = 0.08
    fy = front - 0.02
    parts.append(box("frame_top", (MOUTH_W + 2 * t, 0.07, t), (0, fy, MOUTH_Z + MOUTH_H + t / 2), orange, 0.015))
    parts.append(box("frame_bottom", (MOUTH_W + 2 * t, 0.07, t), (0, fy, MOUTH_Z - t / 2), orange, 0.015))
    for sx in (-1, 1):
        parts.append(box(f"frame_side_{sx}", (t, 0.07, MOUTH_H), (sx * (MOUTH_W + t) / 2, fy,
                         MOUTH_Z + MOUTH_H / 2), orange, 0.015))

    # Fasce d'acciaio arancioni che cingono il corpo, in basso e in alto.
    for name, z in (("band_low", PLINTH_H + 0.05), ("band_high", BODY_TOP - 0.06)):
        parts.append(box(name, (BODY_W + 0.04, BODY_D + 0.04, 0.08), (0, BODY_Y, z), orange, 0.02))

    # Copertura grigio chiaro (guida 4: basamento scuro, corpo, tetto chiaro).
    parts.append(box("cap", (BODY_W - 0.06, BODY_D - 0.06, 0.06), (0, BODY_Y, BODY_TOP + 0.03),
                     style.paint("paint_grey"), 0.02))

    # Camino: acciaio, fascia arancione in alto, bocca scura.
    cx, cy = CHIMNEY
    ch = CHIMNEY_TOP - BODY_TOP
    parts.append(cylinder("chimney_base", CHIMNEY_R + 0.06, 0.1, (cx, cy, BODY_TOP + 0.08), dark))
    parts.append(cylinder("chimney", CHIMNEY_R, ch, (cx, cy, BODY_TOP + ch / 2), steel))
    parts.append(cylinder("chimney_band", CHIMNEY_R + 0.02, 0.1, (cx, cy, CHIMNEY_TOP - 0.14), orange, 0.015))
    parts.append(cylinder("chimney_lip", CHIMNEY_R + 0.035, 0.05, (cx, cy, CHIMNEY_TOP - 0.01), dark, 0.01))
    parts.append(cylinder("chimney_hole", CHIMNEY_R - 0.04, 0.02, (cx, cy, CHIMNEY_TOP + 0.015), style.rubber(), 0))

    # Fiamma: piano verticale nella bocca, solo glow, con il bordo inferiore a z = 0 locale.
    bpy.ops.mesh.primitive_plane_add(size=1)
    flame = bpy.context.active_object
    flame.name = "flame"
    flame.scale = (MOUTH_W - 0.04, MOUTH_H - 0.03, 1)
    flame.rotation_euler = (math.pi / 2, 0, 0)
    bpy.ops.object.transform_apply(scale=True, rotation=True)
    for v in flame.data.vertices:
        v.co.z += (MOUTH_H - 0.03) / 2
    flame.location = (0, front + 0.09, MOUTH_Z)
    flame.data.materials.append(style.fire())
    parts.append(flame)

    # Letto di braci sul fondo della bocca: dall'alto a 45 gradi si vede bene.
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, front + MOUTH_DEPTH / 2, MOUTH_Z + 0.01))
    embers = bpy.context.active_object
    embers.name = "embers"
    embers.scale = (MOUTH_W - 0.04, MOUTH_DEPTH - 0.02, 1)
    bpy.ops.object.transform_apply(scale=True)
    embers.data.materials.append(style.fire())
    parts.append(embers)

    for p in parts:
        p.parent = rig.stretch
    return style.fire().node_tree.nodes["phase"]


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(FRAME_W, FRAME_H, center_shift=FRAME_SHIFT,
                           body_height=BODY_HEIGHT, samples=24 if PREVIEW else 64)
    phase = build(rig)
    meta = {"name": NAME, "frames": FIRE_FRAMES, "frame_shift": list(FRAME_SHIFT),
            "color": [], "shadow": [], "glow": [],
            "lights": [{"name": f"{NAME}-light", "radius": 2.2, "shift": [0, 0.9],
                        "color": [255, 190, 130]}]}
    for f in range(FIRE_FRAMES):
        phase.outputs[0].default_value = f / FIRE_FRAMES
        kinds = ("color", "shadow", "glow") if f == 0 else ("glow",)
        out = passes.render_all(os.path.join(OUT, f"frame_{f:02d}"), rig, kinds=kinds)
        for k, path in out.items():
            meta[k].append(os.path.basename(path))
        print("FRAME", f, out)
    icon.render(os.path.join(OUT, "icon.png"), rig)
    meta["icon"] = "icon.png"
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump(meta, fh, indent=2)


main()
