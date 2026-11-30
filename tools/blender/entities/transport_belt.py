"""transport-belt: 20 varianti x 16 frame per belt_animation_set.

    blender -b -P tools/blender/entities/transport_belt.py -- <cartella_output> [--preview]

Foglio come il vanilla: frame 128x128 px (2x2 caselle centrate sulla casella del
nastro), righe nell'ordine del gioco:
  1-4 dritti E, O, N, S (direzione di marcia); 5-12 curve "X_to_Y" (entra dal lato X,
  esce dal lato Y); 13-20 capi (inizio/fine per lato).
I capi "starting_X"/"ending_X" si disegnano nella casella accanto, dal lato X,
vicino al bordo in comune con il nastro.

Ciclo: il nastro giallo avanza di 0,03125 caselle per tick e l'animazione di
1 frame per tick (animation_speed_coefficient 32), quindi 16 frame = 0,5 caselle:
il disegno (nervature e frecce) si ripete ogni PERIOD = 0,5 caselle e scorre di
PERIOD/16 a frame. Le curve sono trattate come lunghe 1 casella, come i dritti,
cosi il disegno resta continuo ai giunti.

Il nastro e piatto: DEPTH_STRETCH = sqrt(2), cosi una casella riempie 64x64 px.
Stile (guida 2): la logistica resta su acciaio e gomma scura; il giallo segna il
livello del nastro (frecce e bordo dei binari).
"""

import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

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

NAME = "transport-belt"
FRAMES = 16
PERIOD = 0.5
BELT_HALF = 0.31          # meta larghezza della gomma
RAIL_IN, RAIL_OUT = 0.32, 0.4
RAIL_H, BELT_Z = 0.07, 0.025
CAP_LEN = 0.24
ACCENT = "hazard_yellow"  # colore del livello (nastro base)

E, W, N, S = Vector((1, 0)), Vector((-1, 0)), Vector((0, 1)), Vector((0, -1))
SIDES = {"east": E, "west": W, "north": N, "south": S}
VARIANTS = [
    ("east", "straight", E), ("west", "straight", W),
    ("north", "straight", N), ("south", "straight", S),
    # Curve "X_to_Y": il nastro ENTRA dal lato X ed esce dal lato Y (nomi di lati, non
    # direzioni di marcia: verificato confrontando i bordi toccati con il foglio vanilla).
    # La tupla e (direzione di marcia in entrata, in uscita) = (-X, Y).
    ("east_to_north", "curve", (W, N)), ("north_to_east", "curve", (S, E)),
    ("west_to_north", "curve", (E, N)), ("north_to_west", "curve", (S, W)),
    ("south_to_east", "curve", (N, E)), ("east_to_south", "curve", (W, S)),
    ("south_to_west", "curve", (N, W)), ("west_to_south", "curve", (E, S)),
    ("starting_south", "start", S), ("ending_south", "end", S),
    ("starting_west", "start", W), ("ending_west", "end", W),
    ("starting_north", "start", N), ("ending_north", "end", N),
    ("starting_east", "start", E), ("ending_east", "end", E),
]


def path(kind, arg, samples=24):
    """Campioni (punto, tangente, v) lungo l'asse del nastro, nel verso di marcia."""
    out = []
    if kind == "straight":
        d = arg
        for i in range(samples + 1):
            t = i / samples
            out.append((-d * 0.5 + d * t, d, t))
    elif kind == "curve":
        a, b = arg
        c = (-a + b) * 0.5
        for i in range(samples + 1):
            th = math.pi / 2 * i / samples
            p = c + 0.5 * (math.cos(th) * (-b) + math.sin(th) * a)
            tan = math.sin(th) * b + math.cos(th) * a
            out.append((p, tan.normalized(), i / samples))
    else:
        # capo nella casella accanto, dal lato X: il nastro sta verso -X
        x = arg
        edge, outer = -x * 0.5, -x * 0.5 + x * CAP_LEN
        if kind == "start":   # si muove via da X: dal capo verso il bordo, v < 0
            for i in range(samples + 1):
                t = i / samples
                out.append((outer.lerp(edge, t), -x, -CAP_LEN + CAP_LEN * t))
        else:                 # si muove verso X: dal bordo verso il capo
            for i in range(samples + 1):
                t = i / samples
                out.append((edge.lerp(outer, t), x, CAP_LEN * t))
    return out


def strip(name, samples, u0, u1, z, material, uv=True):
    """Striscia di mesh tra le distanze laterali u0 e u1 dall'asse, a quota z."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new("UVMap")
    rows = []
    for p, t, v in samples:
        left = Vector((-t.y, t.x))
        rows.append((bm.verts.new((*(p + left * u0), z)), bm.verts.new((*(p + left * u1), z)), v))
    for (a0, a1, va), (b0, b1, vb) in zip(rows, rows[1:]):
        f = bm.faces.new((a0, a1, b1, b0))
        for loop, (uu, vv) in zip(f.loops, ((u0, va), (u1, va), (u1, vb), (u0, vb))):
            loop[uv_layer].uv = (uu, vv)
    bm.normal_update()
    for f in bm.faces:
        if f.normal.z < 0:
            f.normal_flip()
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    return obj


def belt_material():
    """Gomma con nervature trasversali ogni PERIOD/4 e una freccia gialla ogni PERIOD.
    Il nodo Value "scroll" sposta il disegno nel verso di marcia."""
    mat = bpy.data.materials.new("belt")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.85
    uvn = nt.nodes.new("ShaderNodeUVMap")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    scroll = nt.nodes.new("ShaderNodeValue"); scroll.name = "scroll"
    nt.links.new(uvn.outputs["UV"], sep.inputs["Vector"])

    def math_node(op, a=None, b=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    v = math_node("SUBTRACT", sep.outputs["Y"], scroll.outputs[0])
    absu = math_node("ABSOLUTE", sep.outputs["X"])
    # nervature: fasce chiare strette
    rib = math_node("LESS_THAN", math_node("FRACT", math_node("DIVIDE", v, PERIOD / 4)), 0.3)
    # frecce: v + k|u| costante -> punta in avanti
    chev_phase = math_node("FRACT", math_node("DIVIDE", math_node("ADD", v, math_node("MULTIPLY", absu, 0.55)), PERIOD))
    chev = math_node("LESS_THAN", chev_phase, 0.16)
    chev = math_node("MULTIPLY", chev, math_node("LESS_THAN", absu, 0.22))
    base = (*style.srgb_to_linear(style.PALETTE["rubber"]), 1)
    light = tuple(c * 1.9 for c in base[:3]) + (1,)
    mix1 = nt.nodes.new("ShaderNodeMix"); mix1.data_type = "RGBA"
    mix1.inputs["A"].default_value = base
    mix1.inputs["B"].default_value = light
    nt.links.new(rib, mix1.inputs["Factor"])
    mix2 = nt.nodes.new("ShaderNodeMix"); mix2.data_type = "RGBA"
    mix2.inputs["B"].default_value = (*style.srgb_to_linear(style.PALETTE[ACCENT]), 1)
    nt.links.new(mix1.outputs["Result"], mix2.inputs["A"])
    nt.links.new(chev, mix2.inputs["Factor"])
    nt.links.new(mix2.outputs["Result"], bsdf.inputs["Base Color"])
    return mat, scroll


def rail(name, samples, u0, u1, material, rig):
    o = strip(name, samples, u0, u1, 0.0, material)
    sol = o.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = RAIL_H
    sol.offset = 1.0
    bev = o.modifiers.new("bevel", "BEVEL")
    bev.width = 0.012
    bev.segments = 2
    o.parent = rig.stretch
    return o


def build_variant(kind, arg, rig, belt_mat):
    samples = path(kind, arg)
    objs = [strip("belt", samples, -BELT_HALF, BELT_HALF, BELT_Z, belt_mat)]
    steel, accent = style.steel(), style.paint(ACCENT)
    for side in (-1, 1):
        objs.append(rail(f"rail_{side}", samples, side * RAIL_IN, side * RAIL_OUT, steel, rig))
        top = strip(f"rail_top_{side}", samples, side * (RAIL_IN + 0.02), side * (RAIL_OUT - 0.02),
                    RAIL_H + 0.002, accent)
        objs.append(top)
    if kind in ("start", "end"):
        # rullo alla fine del capo, asse trasversale
        p, t, _ = samples[0] if kind == "start" else samples[-1]
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.06, depth=RAIL_OUT * 2,
                                            location=(*p, 0.05))
        roller = bpy.context.active_object
        roller.rotation_euler = (math.pi / 2, 0, math.atan2(t.y, t.x))
        bpy.ops.object.shade_smooth()
        roller.data.materials.append(style.rubber())
        objs.append(roller)
    for o in objs:
        o.parent = rig.stretch
    return objs


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(2, 2, depth_stretch=math.sqrt(2), samples=16 if PREVIEW else 32)
    belt_mat, scroll = belt_material()
    variants = VARIANTS if not PREVIEW else [VARIANTS[i] for i in (0, 2, 4, 9, 12, 13, 18, 19)]
    if "--icon-only" in ARGS:
        # rigenera solo l'icona e la aggiunge a frames.json esistente
        scroll.outputs[0].default_value = PERIOD / 4
        build_variant("straight", E, rig, belt_mat)
        icon.render(os.path.join(OUT, "icon.png"), rig)
        path_json = os.path.join(OUT, "frames.json")
        meta = json.load(open(path_json))
        meta["icon"] = "icon.png"
        json.dump(meta, open(path_json, "w"), indent=2)
        return
    frames = 1 if PREVIEW else FRAMES
    files = []
    for name, kind, arg in variants:
        objs = build_variant(kind, arg, rig, belt_mat)
        for f in range(frames):
            scroll.outputs[0].default_value = PERIOD * f / FRAMES
            out = passes.render_all(os.path.join(OUT, f"{name}_{f:02d}"), rig, kinds=("color",))
            files.append(os.path.basename(out["color"]))
        for o in objs:
            bpy.data.objects.remove(o, do_unlink=True)
        print("VARIANT", name)
    # Icona: un tratto dritto verso est, con le frecce a meta corsa.
    scroll.outputs[0].default_value = PERIOD / 4
    build_variant("straight", E, rig, belt_mat)
    icon.render(os.path.join(OUT, "icon.png"), rig)
    meta = {"name": NAME, "icon": "icon.png",
            "belt": {"files": files, "variants": [v[0] for v in variants],
                     "frames": frames, "size": 128}}
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump(meta, fh, indent=2)


main()
