"""Lotto 7: robot logistico e robot di costruzione (proposta B, turbina singola).

Modelli in quarti di casella (proposals/robot.py): 16 px per unita = 64 px per casella. Di ogni posa si rende una
sola immagine con 16 versi per FRAMES passi della girante, poi tagliata in celle. I versi vanno in senso orario da nord
e i fogli sono ordinati per verso e poi per frame, come chiede RotatedAnimation.
In volo e da fermo il gioco mostra sempre il primo frame (misurato con robot-check): li la girante e un solo frame
sfocato dal movimento. Solo la posa di lavoro e animata."""
import json
import math
import os
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

import metal_run as mr
from metal_run import OUT, PREVIEW, PI
import camera_rig
import electric_common as ec
import icon
import kit2
import lib
import passes
from metal_lotto6 import pixels, save

R = mr.load("robot")
PPU, CELL = 16, 6                 # px per unita, lato della cella in unita (96 px)
DIRS, FRAMES = 16, 4
LIFT = -0.1                       # la sagoma sta centrata come quella del gioco base
SHADOW = (1.0, 0.62)              # centro dell'ombra a terra nel gioco base
BLUR = (0.37, 0.29, 0.21, 0.13)   # scia delle pale: peso del passo attuale e dei tre precedenti
FLASH = (1.0, 2.0, 1.3, 2.4)      # arco del saldatore nei quattro frame


def scene(w, h, shift=(0.0, 0.0), ppu=PPU):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lib.CTX.body_h, lib.CTX.stretch = 0.0, 1.0
    rig = camera_rig.setup(w, h, center_shift=shift, samples=32 if PREVIEW else 128, px_per_tile=ppu)
    bpy.context.scene.cycles.filter_width = 1.0        # sprite piccoli: bordi netti
    return rig, ec.root_empty(rig), kit2.more(lib.metal_mats())


def capture(root, build, m, op):
    """Costruisce il robot una volta: [(nome, mesh finita, matrice)], poi lo toglie dalla scena."""
    e = kit2.pivot(root, (0, 0, 0))
    build(e, m, op)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    out = [(o.name, bpy.data.meshes.new_from_object(o.evaluated_get(deps)), o.matrix_world.copy())
           for o in e.children_recursive if o.type in ("MESH", "CURVE")]
    for o in [*e.children_recursive, e]:
        bpy.data.objects.remove(o, do_unlink=True)
    return out


def blade(n):
    return n.startswith("db") and n[2:3].isdigit()


def stamp(parts, at, spin=0.0, flash=1.0, skip=()):
    obs = []
    for n, me, mat in parts:
        if n in skip:
            continue
        o = bpy.data.objects.new(n, me)
        bpy.context.scene.collection.objects.link(o)
        q = mat
        if blade(n):
            q = Matrix.Rotation(spin, 4, "Z") @ mat
        elif n == "tlg":
            q = mat @ Matrix.Scale(flash, 4)
        o.matrix_basis = at @ q
        obs.append(o)
    return obs


def spot(i, j, cols, rows, cell=CELL):
    """Centro della cella (colonna i, riga j) sul piano z = 0."""
    return Matrix.Translation((((i + 0.5) - cols / 2) * cell, -((j + 0.5) - rows / 2) * cell * math.sqrt(2), 0))


def pose(d, tilt):
    return Matrix.Rotation(-2 * PI * d / DIRS, 4, "Z") @ Matrix.Rotation(-tilt, 4, "X")


def cut(path, cols, rows, cell_px, order):
    """Taglia il render in celle; order = [(colonna, riga)] nell'ordine del foglio."""
    a, files = pixels(path), []
    assert a.shape[:2] == (rows * cell_px, cols * cell_px), a.shape
    for k, (i, j) in enumerate(order):
        f = path[:-4] + f"_{k:03d}.png"
        save(f, a[j * cell_px:(j + 1) * cell_px, i * cell_px:(i + 1) * cell_px])
        files.append(os.path.basename(f))
    return files


def blur(path, cell_px):
    """Scia delle pale: ogni riga (passo della girante) diventa la media pesata con le precedenti."""
    a = pixels(path)
    a[..., :3] *= a[..., 3:]
    rows = [a[j * cell_px:(j + 1) * cell_px] for j in range(FRAMES)]
    out = np.concatenate([sum(w * rows[(j - q) % FRAMES] for q, w in enumerate(BLUR)) for j in range(FRAMES)])
    out[..., :3] /= np.maximum(out[..., 3:], 1e-4)
    save(path, out)


def sheet(tag, build, op, tilt, blades, parts, flash=None):
    rig, root, m = scene(DIRS * CELL, FRAMES * CELL)
    body = capture(root, build, m, op)
    for d in range(DIRS):
        for f in range(FRAMES):
            stamp(body, spot(d, f, DIRS, FRAMES) @ pose(d, tilt), 2 * PI / blades * f / FRAMES, (flash or (1,) * 4)[f])
    mr.mark_glow(0.3)
    o = passes.render_all(os.path.join(OUT, tag), rig, kinds=("color", "glow"))
    blur(o["color"], CELL * PPU)
    order = [(d, f) for d in range(DIRS) for f in range(FRAMES if flash else 1)]
    parts[tag] = {k: cut(v, DIRS, FRAMES, CELL * PPU, order) for k, v in o.items()}
    parts[tag].update(frame_shift=[0.0, LIFT], line=16)
    # ombra a terra: il robot appena sopra il suolo, poi spostata dove la mette il gioco base
    n, cell = 4, 14
    rig, root, m = scene(n * cell, n * cell)
    passes.GROUND_SIZE, old = 200.0, passes.GROUND_SIZE
    body = capture(root, build, m, op)
    h = 2.0
    for d in range(DIRS):
        stamp(body, Matrix.Translation((0, 0, h)) @ spot(d % n, d // n, n, n, cell) @ pose(d, tilt))
    o = passes.render_all(os.path.join(OUT, tag + "_sh"), rig, kinds=("shadow",))
    passes.GROUND_SIZE = old
    az, el = math.radians(camera_rig.SUN_AZIMUTH), math.radians(camera_rig.SUN_ELEVATION)
    cx, cy = h / math.tan(el) * math.cos(az) / 4, h / math.tan(el) * math.sin(az) * math.sqrt(0.5) / 4
    parts[tag + "_shadow"] = {"shadow": cut(o["shadow"], n, n, cell * PPU, [(d % n, d // n) for d in range(DIRS)]),
                              "frame_shift": [SHADOW[0] - cx, SHADOW[1] - cy], "line": 16}
    print("POSA", tag)


def remnants(build, op, loose, parts):
    """Tre relitti: corpo coricato e annerito, pale mancanti, pezzi staccati attorno."""
    for v in range(3):
        rnd = random.Random(11 + v)
        rig, root, m = scene(14, 12)
        for mat in bpy.data.materials:                  # spente e sporche
            b = mat.node_tree and mat.node_tree.nodes.get("Principled BSDF")
            if b and not b.inputs["Emission Strength"].is_linked:
                b.inputs["Emission Strength"].default_value = 0.0
                if mat.name.startswith("e_"):
                    b.inputs["Base Color"].default_value = (0.05, 0.06, 0.07, 1)
        body = capture(root, build, m, op)
        names = [n for n, _, _ in body]
        off = [g for g in loose if rnd.random() < 0.6] or loose[:1]
        gone = [n for n in names if blade(n) and rnd.random() < 0.45] + [n for n in names if n.startswith(("an", "tlg"))]
        taken = gone + [n for n in names if any(n.startswith(g) for g in off)]

        def lay(obs, sink):
            """Appoggia il gruppo: il punto piu basso scende sotto il suolo di sink."""
            z = min((o.matrix_basis @ v.co).z for o in obs for v in o.data.vertices)
            for o in obs:
                o.matrix_basis = Matrix.Translation((0, 0, -sink - z)) @ o.matrix_basis
        tip = Matrix.Rotation(rnd.uniform(0, 2 * PI), 4, "Z") @ Matrix.Rotation(math.radians(rnd.uniform(22, 40)), 4, "X") @ Matrix.Rotation(rnd.uniform(0, 2 * PI), 4, "Z")
        lay(stamp(body, tip, 0.2, skip=taken), 0.45)
        for k, g in enumerate(off):                     # griffe e bracci a terra
            grp = [p for p in body if p[0].startswith(g) and p[0] not in gone]
            c = sum((mt.translation for _, _, mt in grp), Vector()) / len(grp)
            a = 2 * PI * k / len(off) + rnd.uniform(0, 1)
            at = Matrix.Translation((math.cos(a) * 2.5, math.sin(a) * 2.5, 0)) @ Matrix.Rotation(rnd.uniform(0, 6), 4, "Z") @ Matrix.Rotation(PI / 2 * rnd.choice((-1, 1)), 4, "X") @ Matrix.Translation(-c)
            lay(stamp(grp, at), 0.04)
        for k, n in enumerate([g for g in gone if blade(g)][:4]):
            p = [q for q in body if q[0] == n]
            a = rnd.uniform(0, 2 * PI)
            at = Matrix.Translation((math.cos(a) * rnd.uniform(2, 3), math.sin(a) * rnd.uniform(2, 3), 0)) @ Matrix.Rotation(rnd.uniform(0, 6), 4, "Z") @ p[0][2].inverted()
            lay(stamp(p, at), 0.0)
        o = passes.render_all(os.path.join(OUT, f"wreck{v}"), rig, kinds=("color", "shadow"))
        parts[f"wreck{v + 1}"] = {k: [os.path.basename(p)] for k, p in o.items()}
        parts[f"wreck{v + 1}"]["frame_shift"] = [0.0, 0.0]


def draw_icon(build, op):
    rig, root, m = scene(8, 8)
    stamp(capture(root, build, m, op), pose(7, math.radians(8)))
    icon.render(os.path.join(OUT, "icon.png"), rig)


def run_robot(name):
    os.makedirs(OUT, exist_ok=True)
    parts, t = {}, R["TILT"]
    if name == "logistic-robot":
        b, n = R["log_b"], 11
        poses = (("idle", 1.0, 0), ("motion", 1.0, t), ("idle_cargo", 0.0, 0), ("motion_cargo", 0.0, t))
        loose = ["c0", "c1", "c2", "c3"]
        wreck = 1.0
    else:
        b, n = R["con_b"], 9
        poses = (("idle", 0.0, 0), ("motion", 0.0, t), ("working", 1.0, 0))
        loose = ["tl", "tr"]
        wreck = 0.0
    for tag, op, tilt in poses[:1] if PREVIEW else poses:
        sheet(tag, b, op, tilt, n, parts, FLASH if tag == "working" else None)
    remnants(b, wreck, loose, parts)
    draw_icon(b, poses[0][1])
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump({"name": name, "parts": parts, "icon": "icon.png", "extra": {}, "lights": []}, fh, indent=1)


SPECS = {
    "logistic-robot": dict(run=run_robot),
    "construction-robot": dict(run=run_robot),
}
