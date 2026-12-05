"""storage-tank: serbatoio 3x3, 2 orientamenti (two_direction_only) come il vanilla.

    blender -b -P tools/blender/entities/storage_tank.py -- <cartella_output> [--preview]

Cilindro verticale (proposta A, scelta dall'utente il 2026-12-05 fra cilindro, sfera su
gambe e largo e basso): fasce scure, tetto a cupola bassa d'acciaio, passo d'uomo, sfiato,
scala gialla sul fronte destro.

Collegamenti del vanilla (orientamento nord): nord e ovest nella casella in alto a sinistra
(-1, -1), est e sud in quella in basso a destra (1, 1); orientamento est: ruotati di 90
gradi (in alto a destra e in basso a sinistra). Il corpo e simmetrico e si rende una volta;
per orientamento cambiano solo i due collettori d'angolo (casotto scuro con volantino
giallo) dove arrivano i tronchetti dei tubi (pipe_common.stub, sull'asse dei nostri tubi)
e il basamento sull'impronta intera come la vede il gioco (come la caldaia).

Livello del fluido: l'indicatore sul fronte ha un vetro trasparente (holdout); sotto il
gioco disegna il fondo nero (riga window_background) e il fluido nel
window_bounding_box calcolato qui (extra.window).
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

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
NAME = "storage-tank"
FRAME = (5.0, 5.4)
SHIFT = (0.5, -0.5)
BODY_H = 1.6
C45 = math.cos(math.radians(45))
# punto sul bordo in caselle del gioco e verso, per orientamento
CONNECTIONS = {
    "north": [((-1, -1.5), "N", (-1, -1)), ((-1.5, -1), "W", (-1, -1)),
              ((1.5, 1), "E", (1, 1)), ((1, 1.5), "S", (1, 1))],
    "east": [((1.5, -1), "E", (1, -1)), ((1, -1.5), "N", (1, -1)),
             ((-1, 1.5), "S", (-1, 1)), ((-1.5, 1), "W", (-1, 1))],
}
GAUGE = (0.0, -1.16)      # indicatore di livello sul fronte del corpo (x, y del modello)
GAUGE_Z = (0.35, 1.25)
GAUGE_W = 0.16


def model_y(gy, z):
    """y del modello che sullo schermo cade sulla y del gioco gy alla quota z (vedi stub)."""
    return (-gy - (z - BODY_H / 2) * C45) / C45


def tube(name, p0, p1, r, mat, parent):
    d = Vector(p1) - Vector(p0)
    o = ec.cylinder(name, r, d.length, tuple((Vector(p0) + Vector(p1)) / 2), mat, parent, vertices=24, bevel=0.004)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o


def body(root, m):
    """Cilindro verticale: fasce scure, tetto a cupola bassa, passo d'uomo, scala gialla."""
    light, dark, steel, yellow = m["pipe"], m["dark"], m["steel"], m["yellow"]
    r, h = 1.18, 1.55
    ec.cylinder("ring_base", r + 0.06, 0.12, (0, 0, 0.06), dark, root, vertices=64, bevel=0.02)
    ec.cylinder("shell", r, h, (0, 0, 0.1 + h / 2), light, root, vertices=64, bevel=0.03)
    for k, z in enumerate((0.45, 0.95, 1.45)):
        ec.cylinder(f"band_{k}", r + 0.015, 0.07, (0, 0, z), dark, root, vertices=64, bevel=0.005)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(0, 0, 0.1 + h), segments=48, ring_count=24)
    roof = bpy.context.active_object
    roof.scale = (1, 1, 0.22)
    bpy.ops.object.shade_smooth()
    roof.data.materials.append(steel)
    roof.parent = root
    ec.cylinder("manhole", 0.22, 0.1, (0.35, 0.3, 0.1 + h + 0.24), dark, root, vertices=32, bevel=0.02)
    ec.cylinder("vent", 0.08, 0.25, (-0.45, 0.2, 0.1 + h + 0.3), dark, root, vertices=16, bevel=0.01)
    top = 0.1 + h
    for sx in (-1, 1):
        ec.box(f"ladder_rail_{sx}", (0.03, 0.03, top), (0.82 + sx * 0.1, -0.86, top / 2), yellow, root, 0.005)
    for k in range(7):
        ec.box(f"ladder_rung_{k}", (0.2, 0.025, 0.025), (0.82, -0.86, 0.2 + k * 0.22), yellow, root, 0.004)
    # indicatore di livello sul fronte: cornice scura, vetro trasparente
    gx, gy = GAUGE
    z0, z1 = GAUGE_Z
    ec.box("gauge_frame", (GAUGE_W + 0.1, 0.08, z1 - z0 + 0.1), (gx, gy, (z0 + z1) / 2), dark, root, 0.01)
    glass = ec.box("gauge_glass", (GAUGE_W, 0.02, z1 - z0), (gx, gy - 0.045, (z0 + z1) / 2), m["black"], root, 0.003)
    glass.is_holdout = True
    return glass


def manifolds(pipes, dname, m):
    for o in list(pipes.children):
        bpy.data.objects.remove(o, do_unlink=True)
    # basamento sull'impronta 3x3 come la vede il gioco (un punto a terra gy cade su
    # y del modello = BODY_H/2 - gy*sqrt(2))
    y0, y1 = BODY_H / 2 - 1.5 * math.sqrt(2), BODY_H / 2 + 1.5 * math.sqrt(2)
    ec.box("footprint", (2.94, y1 - y0 - 0.06, 0.05), (0, (y0 + y1) / 2, 0.025), m["dark"], pipes, 0.01)
    ec.box("footprint_edge", (2.94, 0.05, 0.03), (0, y0 + 0.05, 0.05), m["hz"], pipes, 0.005)
    done = set()
    for k, (g, d, corner) in enumerate(CONNECTIONS[dname]):
        cx, cy = corner[0], model_y(corner[1], pc.Z)
        pc.stub(f"conn_{k}", pipes, g, d, cx if d in ("E", "W") else cy, BODY_H, m)
        if corner in done:
            continue
        done.add(corner)
        hh = pc.Z + pc.R + 0.12
        ec.box(f"valve_{k}", (0.5, 0.5, hh), (cx, cy, hh / 2), m["dark"], pipes, 0.03)
        ec.box(f"valve_band_{k}", (0.52, 0.52, 0.06), (cx, cy, 0.08), m["hz"], pipes, 0.006)
        ec.cylinder(f"wheel_stem_{k}", 0.03, 0.14, (cx, cy, hh + 0.07), m["dark"], pipes, vertices=12, bevel=0)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.14, minor_radius=0.025, location=(cx, cy, hh + 0.14))
        w = bpy.context.active_object
        w.data.materials.append(m["yellow"])
        w.parent = pipes
        # tubo dal collettore al corpo, diretto al centro
        to_c = Vector((-cx, -cy, 0)).normalized()
        tube(f"feed_{k}", (cx, cy, pc.Z + 0.1), (cx + to_c.x * 0.9, cy + to_c.y * 0.9, pc.Z + 0.1), 0.13,
             m["pipe"], pipes)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(*FRAME, center_shift=SHIFT, body_height=BODY_H, samples=24 if PREVIEW else 64)
    root = ec.root_empty(rig)
    m = pc.mats()
    glass = body(root, m)
    pipes = ec.root_empty(rig)
    parts = {}
    for dname in ("north", "east"):
        manifolds(pipes, dname, m)
        out = passes.render_all(os.path.join(OUT, dname), rig, kinds=("color", "shadow"))
        parts[dname] = {"color": [os.path.basename(out["color"])], "shadow": [os.path.basename(out["shadow"])],
                        "frame_shift": list(SHIFT)}
        print("ORIENTAMENTO", dname)
        if PREVIEW:
            break
    # fondo dell'indicatore (sotto il fluido): il solo vetro nero
    hidden = [o for o in bpy.data.objects if o.type in ("MESH", "CURVE") and o is not glass]
    for o in hidden:
        o.hide_render = True
    glass.is_holdout = False
    out = passes.render_all(os.path.join(OUT, "window"), rig, kinds=("color",))
    parts["window_bg"] = {"color": [os.path.basename(out["color"])], "shadow": [], "frame_shift": list(SHIFT)}
    for o in hidden:
        o.hide_render = False
    glass.is_holdout = True
    manifolds(pipes, "north", m)
    icon.render(os.path.join(OUT, "icon.png"), rig)
    gx, gy = GAUGE
    top = ec.project((gx, gy - 0.05, GAUGE_Z[1]), BODY_H)["screen"]
    bot = ec.project((gx, gy - 0.05, GAUGE_Z[0]), BODY_H)["screen"]
    window = [[round(gx - GAUGE_W / 2, 4), top[1]], [round(gx + GAUGE_W / 2, 4), bot[1]]]
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump({"name": NAME, "parts": parts, "icon": "icon.png", "extra": {"window": window}}, fh, indent=2)


main()
