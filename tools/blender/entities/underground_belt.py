"""underground-belt: cofano del tunnel (structure), 4 righe x 4 direzioni.

    blender -b -P tools/blender/entities/underground_belt.py -- <cartella_output> [--preview]

Foglio come il vanilla: riquadri 192x192 px (3x3 caselle centrate sulla casella), righe
  0 uscita, 1 ingresso, 2 uscita con carico laterale, 3 ingresso con carico laterale;
colonne N, E, S, O. Il nastro sotto e quello del nostro transport-belt (stesso set di
animazione). Le righe con carico laterale usano lo stesso cofano delle normali.

Quale riquadro usa il gioco (misurato in gioco con un foglio di prova etichettato,
tests/scenario/underground-check): ingresso = riga IN, colonna = direzione di marcia;
uscita = riga OUT, colonna = direzione OPPOSTA a quella di marcia. Quindi la colonna e
sempre il lato in cui sta il tunnel: il cofano va da quel lato con la bocca verso
l'esterno, e le due righe differiscono solo per le frecce (uscita: verso la bocca;
ingresso: verso il tunnel). Prima versione sbagliata: uscita col cofano dal lato
opposto, cioe disegnata come un ingresso.

Cassone (proposta B, scelta dall'utente il 2026-12-04 fra portale, cassone e botola):
scatola bassa in metallo scuro sul lato del tunnel, coperchio d'acciaio, bocca bordata a
strisce di pericolo, interno nero, una freccia gialla grande sul coperchio nel verso di
marcia (uscita: verso la bocca; ingresso: verso il tunnel). La freccia e un solo pezzo
(profilo asta + punta disegnato come un poligono): con due bracci separati la cuspide non
combaciava. Modellato con il tunnel a sud: cassone nella meta sud, bocca verso nord.
Profondita allungata di sqrt(2) come il nastro, per combaciare con la sua casella.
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
NAME = "underground-belt"

# rotazione che porta il lato del tunnel (sud nel modello) sulla colonna N, E, S, O
DIR_ROT = [math.pi, math.pi / 2, 0.0, -math.pi / 2]


def arrow(name, root, center, length, width, sign, material, thickness=0.025):
    """Freccia piatta in un solo pezzo lungo Y; sign = +1 verso nord, -1 verso sud.
    Profilo: asta larga 0,36 della punta, punta lunga 0,48 della freccia."""
    x, y, z = center
    head_len, shaft_w = length * 0.48, width * 0.36
    y0, y1 = -length / 2, length / 2
    yb = y1 - head_len
    outline = [(-shaft_w / 2, y0), (shaft_w / 2, y0), (shaft_w / 2, yb), (width / 2, yb),
               (0.0, y1), (-width / 2, yb), (-shaft_w / 2, yb)]
    verts = [(px, sign * py, 0.0) for px, py in outline]
    face = list(range(len(verts)))
    if sign < 0:
        face.reverse()                      # normale sempre verso l'alto
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], [face])
    mesh.update()
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    o.location = (x, y, z)
    sol = o.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = thickness
    sol.offset = 1.0
    bev = o.modifiers.new("bevel", "BEVEL")
    bev.width = 0.004
    bev.segments = 1
    bev.limit_method = "ANGLE"
    o.data.materials.append(material)
    o.parent = root
    return [o]


def build(root):
    """Cassone basso sul lato del tunnel, una freccia gialla grande sul coperchio."""
    dark, steel, hz = style.dark_metal(), style.steel(), style.hazard(0.05)
    black, yellow = style.rubber(), style.paint("hazard_yellow")
    h = 0.34
    ec.box("body", (0.94, 0.52, h), (0, -0.24, h / 2), dark, root, 0.04)
    ec.box("lid", (0.86, 0.44, 0.04), (0, -0.25, h + 0.02), steel, root, 0.015)
    ec.box("throat", (0.7, 0.04, h - 0.08), (0, 0.025, (h - 0.08) / 2 + 0.02), black, root, 0)
    ec.box("mouth_top", (0.94, 0.06, 0.07), (0, 0.03, h - 0.02), hz, root, 0.008)
    for sx in (-1, 1):
        ec.box(f"mouth_side_{sx}", (0.08, 0.06, h - 0.06), (sx * 0.43, 0.03, (h - 0.06) / 2), hz, root, 0.008)
    return {k: arrow(f"arr_{k}", root, (0, -0.25, h + 0.04), 0.38, 0.46, sg, yellow)
            for k, sg in (("out", 1), ("in", -1))}


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(3, 3, depth_stretch=math.sqrt(2), samples=24 if PREVIEW else 64)
    root = ec.root_empty(rig)
    arrows = build(root)
    rows = [("out", "out"), ("in", "in"), ("out_side", "out"), ("in_side", "in")]
    color, shadow = [], []
    for r, (kind, arrow_kind) in enumerate(rows):
        for k, objs in arrows.items():
            for o in objs:
                o.hide_render = (k != arrow_kind)
        for c, rot in enumerate(DIR_ROT):
            if PREVIEW and (r > 1):
                continue
            root.rotation_euler = (0, 0, rot)
            out = passes.render_all(os.path.join(OUT, f"{kind}_{c}"), rig, kinds=("color", "shadow"))
            color.append(os.path.basename(out["color"]))
            shadow.append(os.path.basename(out["shadow"]))
        print("RIGA", kind)
    root.rotation_euler = (0, 0, math.pi)
    for o in arrows["in"]:
        o.hide_render = True
    for o in arrows["out"]:
        o.hide_render = False
    icon.render(os.path.join(OUT, "icon.png"), rig)
    meta = {"name": NAME, "icon": "icon.png",
            "grid": {"rows": [r[0] for r in rows], "cols": 4, "size": 192,
                     "color": color, "shadow": shadow}}
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump(meta, fh, indent=2)


main()
