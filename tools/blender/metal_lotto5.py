"""Lotto 5: le entita dei primi lotti rifatte in metallo a densita vanilla (utente, 2026-12-07):
pali, sottostazione, casse, magazzino, trivelle, fornace, vapore, tubi, serbatoio.
Le forme scelte allora restano; cambiano materiali e dettaglio. I formati di uscita sono quelli
gia letti da data-final-fixes.lua."""
import json
import math
import os

import bpy
import metal_run as mr
from kit2 import *  # noqa: F401,F403

C = mr.load("lotto3_circuiti")
Z = pc.Z
DI = {"north": 0, "east": 1, "south": 2, "west": 3, "body": 0}
SPECS = {}


def run_static(name, s):
    """Un'immagine sola (pali e casse): colore e ombra in cima al file, punti dei fili, parte alta."""
    os.makedirs(mr.OUT, exist_ok=True)
    pts = {}

    def build(root, m, d):
        C["colors"](m)
        pts.update(s["build"](root, m) or {})
    rig, root, m = mr.scene(dict(s, build=build))
    out = mr.shot("body", rig, s["shift"], kinds=("color", "shadow"))
    mr.icon.render(os.path.join(mr.OUT, "icon.png"), rig)
    meta = {"name": name, "icon": "icon.png", "extra": {}}
    if pts:
        meta["extra"]["points"] = {k: ec.project(v, s["body_h"]) for k, v in pts.items()}
        meta["top_cut"] = ec.project((0, 0, 0.9), s["body_h"])["screen"][1]
    if mr.PREVIEW:
        meta["parts"] = {"body": out}
    else:
        meta.update(out, frames=1, glow=[])
    with open(os.path.join(mr.OUT, "frames.json"), "w") as fh:
        json.dump(meta, fh, indent=1)


def static(name, build, frame, shift, body_h):
    s = dict(build=build, frame=frame, shift=shift, body_h=body_h)
    SPECS[name] = dict(run=lambda n: run_static(n, s))


# ---------------------------------------------------------------- pali e sottostazione
def bushing(n, p, k, r, m, root, hang=False, col=None):
    """Isolatore passante: base flangiata, gonne di ceramica bianca alternate, capocorda cromato."""
    x, y, z = p
    s = -1 if hang else 1
    ring(n + "_f", (x, y, z + s * 0.02), r * 1.05, 0.05, m["iron"], root, v=20)
    st = r * 0.62
    for i in range(k):
        zz = z + s * (0.06 + i * st)
        rr = r * (1.0 if i % 2 == 0 else 0.8)
        ring(f"{n}_d{i}", (x, y, zz), rr, st * 0.5, m["white"], root, v=20)
    h = 0.06 + k * st
    cyl(n + "_c", r * 0.45, h, (x, y, z + s * h / 2), col or m["iron"], root, v=12)
    e = z + s * (h + 0.02)
    cyl(n + "_t", r * 0.5, 0.07, (x, y, e), col or m["chrome"], root, v=12)
    return (x, y, e + s * 0.03)


def foot(root, m, w, r, steps=1):
    """Plinto: piastra, piastra imbullonata, fazzoletti attorno al fusto."""
    ec.box("ft0", (w, w * 1.25, 0.07), (0, 0, 0.035), m["deck"], root, 0.02)
    ec.box("ft1", (w * 0.78, w * 0.98, 0.07), (0, 0, 0.1), m["iron"], root, 0.015)
    q = w * 0.3
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f"fb{sx}{sy}", 0.035 + w * 0.02, 0.06, (sx * q, sy * q * 1.25, 0.16), m["steel"], root, v=6, bevel=0.004)
    for k in range(4):
        a = k * PI / 2
        o = prism(f"fg{k}", [(r * 0.8, 0), (r + w * 0.18, 0), (r * 0.8, w * 0.42)], 0.035, m["plain"], pivot(root, (0, 0, 0.13), (0, 0, a)))


def mast(root, m, r0, r1, z0, z1, n, v=12):
    """Fusto rastremato d'acciaio a tronchi flangiati."""
    for i in range(n):
        a, b = i / n, (i + 1) / n
        ra, rb = r0 + (r1 - r0) * a, r0 + (r1 - r0) * b
        za, zb = z0 + (z1 - z0) * a, z0 + (z1 - z0) * b
        ec.cone(f"ms{i}", ra, rb, zb - za, (0, 0, (za + zb) / 2), m["plain"], root, vertices=v, bevel=0.004)
        if i:
            ring(f"mf{i}", (0, 0, za), ra * 1.4, 0.05, m["iron"], root, v=20)
            bolts_ring(f"mb{i}", (0, 0, za + 0.035), ra * 1.2, 8, m, root, size=0.028)


def lampb(n, x, y, z, m, root):
    cyl(n, 0.035, 0.05, (x, y, z), m["red"], root, v=12)


def pole_small(root, m):
    foot(root, m, 0.5, 0.09)
    mast(root, m, 0.085, 0.055, 0.13, 1.72, 2)
    ring("ob", (0, 0, 0.5), 0.092, 0.12, m["orange"], root, v=12)
    jbox("jb", (0, -0.13, 0.82), m, root, size=(0.15, 0.1, 0.22), mat=m["alu"])
    cable("cb", [(0.06, -0.12, 0.72), (0.06, -0.12, 0.16)], m, root, 0.018)
    z = 1.72
    ec.box("ar", (0.62, 0.1, 0.07), (0, 0, z), m["plain"], root, 0.012)
    for s in (-1, 1):
        ec.box(f"ae{s}", (0.1, 0.14, 0.09), (s * 0.25, 0, z), m["iron"], root, 0.012)
        tube(f"as{s}", (s * 0.22, 0, z - 0.03), (0, 0, z - 0.26), 0.02, m["iron"], root, v=8)
    ring("hd", (0, 0, z), 0.1, 0.13, m["iron"], root, v=16)
    return {"wire_copper": bushing("bc", (0, 0, z + 0.07), 4, 0.085, m, root, col=m["copper"]),
            "wire_red": bushing("br", (0.25, 0, z + 0.04), 3, 0.07, m, root),
            "wire_green": bushing("bg", (-0.25, 0, z + 0.04), 3, 0.07, m, root)}


def pole_medium(root, m):
    foot(root, m, 0.68, 0.12)
    mast(root, m, 0.12, 0.07, 0.13, 2.3, 3)
    ring("ob", (0, 0, 0.52), 0.128, 0.14, m["orange"], root, v=12)
    jbox("jb", (0, -0.17, 1.05), m, root, size=(0.2, 0.12, 0.28), mat=m["alu"])
    ec.box("jl", (0.06, 0.02, 0.05), (0.03, -0.25, 1.1), m["green"], root, 0.003)
    for s in (-1, 1):
        cable(f"cb{s}", [(s * 0.06, -0.15, 0.92), (s * 0.06, -0.16, 0.16)], m, root, 0.018)
    for k in range(6):                                                       # pioli di salita
        s = 1 if k % 2 else -1
        tube(f"pg{k}", (0, 0, 1.3 + k * 0.13), (s * 0.19, 0, 1.3 + k * 0.13), 0.014, m["steel"], root, v=6)
    z = 2.22
    for y in (-0.07, 0.07):
        ec.box(f"ar{y}", (0.96, 0.04, 0.09), (0, y, z), m["plain"], root, 0.008)
    for k in range(5):
        ec.box(f"at{k}", (0.035, 0.12, 0.06), (-0.36 + k * 0.18, 0, z), m["iron"], root, 0.004)
    for s in (-1, 1):
        ec.box(f"ae{s}", (0.13, 0.22, 0.11), (s * 0.4, 0, z), m["iron"], root, 0.015)
        tube(f"as{s}", (s * 0.34, 0, z - 0.05), (0, 0, z - 0.46), 0.026, m["iron"], root, v=8)
    ring("hd", (0, 0, z + 0.04), 0.13, 0.18, m["iron"], root, v=16)
    return {"wire_copper": bushing("bc", (0, 0, z + 0.13), 5, 0.09, m, root, col=m["copper"]),
            "wire_red": bushing("br", (0.4, 0, z + 0.06), 4, 0.075, m, root),
            "wire_green": bushing("bg", (-0.4, 0, z + 0.06), 4, 0.075, m, root)}


def pole_big(root, m):
    f, c, b = span(2)
    plinth(root, m, 1.9, 1.9, hz_front=False, mat=m["deck"])
    ec.box("pd", (1.36, 1.7, 0.12), (0, 0, 0.11), m["concrete"], root, 0.04)
    for sx in (-1, 1):
        ec.box(f"cu{sx}", (0.08, 2.3, 0.09), (sx * 0.84, 0, 0.1), m["iron"], root, 0.01); rivets(f"cr{sx}", (sx * 0.84, -1.05, 0.15), (sx * 0.84, 1.05, 0.15), 10, m, root, 0.035)
    ring("bf", (0, 0, 0.2), 0.46, 0.08, m["iron"], root); bolts_ring("bb", (0, 0, 0.26), 0.39, 12, m, root, size=0.07)
    for k in range(8):
        prism(f"fg{k}", [(0.18, 0), (0.42, 0), (0.18, 0.4)], 0.04, m["plain"], pivot(root, (0, 0, 0.23), (0, 0, k * PI / 4 + PI / 8)))
    mast(root, m, 0.23, 0.11, 0.22, 3.12, 4, v=16)
    ring("o1", (0, 0, 0.8), 0.222, 0.16, m["orange"], root, v=16)
    ring("o2", (0, 0, 2.12), 0.162, 0.2, m["orange"], root, v=16)
    ladder("ld", 0, -0.27, 0.3, 2.5, m, root)
    cabinet("cq", -0.56, -0.6, 0.15, 0.36, 0.26, 0.42, m, root, lamp=False)
    cable("cc", [(-0.4, -0.5, 0.2), (-0.2, -0.16, 0.24)], m, root, 0.03)
    z = 2.6
    for s in (-1, 1):                                                        # mensole a traliccio
        for y in (-0.1, 0.1):
            tube(f"au{s}{y}", (0, y, z + 0.1), (s * 1.0, y * 0.5, z), 0.032, m["plain"], root, v=8)
            tube(f"al{s}{y}", (0, y, z - 0.34), (s * 1.0, y * 0.5, z - 0.04), 0.032, m["plain"], root, v=8)
            for k in range(4):
                a, e = k / 4, (k + 1) / 4
                up = lambda t: (s * t, y * (1 - 0.5 * t), z + 0.1 - 0.1 * t)
                lo = lambda t: (s * t, y * (1 - 0.5 * t), z - 0.34 + 0.3 * t)
                tube(f"ad{s}{y}{k}", lo(a) if k % 2 else up(a), up(e) if k % 2 else lo(e), 0.018, m["iron"], root, v=6)
        ec.box(f"ae{s}", (0.14, 0.16, 0.12), (s * 0.98, 0, z - 0.02), m["iron"], root, 0.015)
        lampb(f"lr{s}", s * 0.98, 0, z + 0.07, m, root)
    ring("cl", (0, 0, z - 0.1), 0.19, 0.56, m["iron"], root, v=16)
    ring("hd", (0, 0, 3.14), 0.17, 0.1, m["iron"], root, v=20)
    return {"wire_copper": bushing("bc", (0, 0, 3.18), 6, 0.1, m, root, col=m["copper"]),
            "wire_red": bushing("br", (0.9, 0, z - 0.06), 5, 0.085, m, root, hang=True),
            "wire_green": bushing("bg", (-0.9, 0, z - 0.06), 5, 0.085, m, root, hang=True)}


def substation(root, m):
    """Trasformatore: cassa d'acciaio nervata, due banchi di radiatori con ventole, conservatore
    dell'olio dietro, tre passanti di ceramica, quadro di comando sul fronte."""
    start(root, m, 2, 2)
    f, c, b = span(2)
    y, w, dd, h = 0.02, 0.98, 1.3, 1.22
    z0 = 0.1
    for s in (-1, 1):
        ec.box(f"rl{s}", (0.1, 1.9, 0.1), (s * 0.34, y - 0.1, 0.11), m["plain"], root, 0.01)
    ec.box("tk", (w, dd, h), (0, y, z0 + 0.06 + h / 2), m["satin"], root, 0.05)
    t = z0 + 0.06 + h
    for k in range(4):                                                       # nervature della cassa
        ec.box(f"rb{k}", (0.05, 0.05, h - 0.16), (-0.36 + k * 0.24, y - dd / 2 - 0.02, z0 + 0.06 + h / 2), m["alu"], root, 0.01)
    ec.box("obn", (w + 0.03, dd + 0.03, 0.1), (0, y, t - 0.16), m["orange"], root, 0.012)
    ec.box("ld", (w + 0.12, dd + 0.12, 0.07), (0, y, t + 0.02), m["iron"], root, 0.02)
    for sy in (-1, 1):
        rivets(f"lv{sy}", (-w / 2, y + sy * (dd / 2 + 0.02), t + 0.065), (w / 2, y + sy * (dd / 2 + 0.02), t + 0.065), 9, m, root, 0.04)
    for s in (-1, 1):
        rivets(f"lu{s}", (s * (w / 2 + 0.02), y - dd / 2, t + 0.065), (s * (w / 2 + 0.02), y + dd / 2, t + 0.065), 10, m, root, 0.04)
        # radiatori: collettori e lamelle d'alluminio, ventola in testa
        for k in range(4):
            ec.box(f"fn{s}{k}", (0.04, 1.14, 0.86), (s * 0.71 - 0.12 + k * 0.08, y, 0.62), m["alu"], root, 0.01)
        ec.box(f"fk{s}", (0.2, 1.0, 0.8), (s * 0.71, y, 0.62), m["black"], root, 0)
        for zz in (0.26, 0.98):
            tube(f"fc{s}{zz}", (s * 0.7, y - 0.58, zz), (s * 0.7, y + 0.58, zz), 0.055, m["pipe"], root, v=14)
        ec.box(f"ft{s}", (0.3, 1.2, 0.04), (s * 0.71, y, 1.08), m["iron"], root, 0.01)
        for q in (-1, 1):
            fan(f"fa{s}{q}", (s * 0.71, y + q * 0.3, 1.13), 0.125, m, root, blades=4)
    # conservatore dell'olio dietro i passanti
    zc = t + 0.36
    cyl("cs", 0.16, 0.92, (0, y + 0.46, zc), m["satin"], root, axis="X", v=32)
    for s in (-1, 1):
        ring(f"ce{s}", (s * 0.46, y + 0.46, zc), 0.18, 0.05, m["iron"], root, "X", 32)
        ring(f"co{s}", (s * 0.28, y + 0.46, zc), 0.166, 0.07, m["orange"], root, "X", 32)
        ec.box(f"cl{s}", (0.07, 0.22, 0.26), (s * 0.28, y + 0.46, t + 0.14), m["iron"], root, 0.01)
    pipe_round("op", [(0.12, y + 0.46, zc - 0.1), (0.12, y + 0.2, zc - 0.1), (0.12, y + 0.2, t + 0.05)], 0.035, m, root, bend=0.08, mat=m["copper"])
    # quadro sul fronte, partenze dei cavi, pompa dell'olio
    for k in range(3):
        x = 0.16 + k * 0.2
        cyl(f"sb{k}", 0.075, 0.34, (x, f + 0.36, 0.25), m["plain"], root, v=20)
        ring(f"sc{k}", (x, f + 0.36, 0.36), 0.08, 0.06, (m["yel"], m["orange"], m["yel"])[k], root, v=20)
        sphere(f"sd{k}", 0.07, (x, f + 0.36, 0.42), m["chrome"], root, sz=0.6)
        pipe_round(f"se{k}", [(x, f + 0.36, 0.44), (x, f + 0.36, 0.56), (x, y - dd / 2, 0.56)], 0.032, m, root, bend=0.09, mat=m["copper"])
    motor("om", (-0.62, f + 0.3, 0.27), 0.13, 0.3, m, root, "X", -1)
    ring("ov", (-0.36, f + 0.3, 0.27), 0.14, 0.12, m["plain"], root, "X", 28)
    pipe_round("oq", [(-0.36, f + 0.3, 0.4), (-0.36, f + 0.3, 0.5), (-0.7, f + 0.3, 0.5), (-0.7, y - 0.55, 0.5)], 0.045, m, root, bend=0.09, mat=m["chrome"])
    fy = y - dd / 2 - 0.16
    ec.box("cb", (0.46, 0.24, 0.68), (-0.16, fy, 0.41), m["white"], root, 0.02)
    ec.box("ct", (0.5, 0.28, 0.04), (-0.16, fy, 0.76), m["plain"], root, 0.01)
    hmi_panel("cm", (-0.23, fy - 0.12, 0.6), 0.2, 0.12, m, root)
    grille("cg", (-0.16, fy - 0.12, 0.32), 0.32, 0.16, m, root, slats=3)
    ec.box("cd", (0.025, 0.04, 0.16), (0.01, fy - 0.14, 0.56), m["chrome"], root, 0.004)
    gauge("tg", (0.3, y - dd / 2 - 0.05, 0.9), m, root, r=0.09)
    pts = {}
    for key, x, k, col in (("wire_green", -0.34, 5, None), ("wire_copper", 0.0, 6, m["copper"]), ("wire_red", 0.34, 5, None)):
        pts[key] = bushing(key, (x, y - 0.18, t + 0.06), k, 0.105, m, root, col=col)
    return pts


static("small-electric-pole", pole_small, (5.6, 4.6), (2.0, -0.7), 0)
static("medium-electric-pole", pole_medium, (6.8, 5.4), (2.6, -0.9), 0)
static("big-electric-pole", pole_big, (9.4, 7.0), (3.4, -1.5), 0)
static("substation", substation, (7.4, 5.6), (2.4, -0.8), 0)


# ---------------------------------------------------------------- casse 1x1: chiara, media, scura, azzurra
def shell(root, m, body, post, H=0.5, W=0.84, D=1.1):
    c = span(1)[1]
    ec.box("sk", (W + 0.06, D + 0.06, 0.07), (0, c, 0.035), m["iron"], root, 0.01)
    ec.box("bd", (W, D, H), (0, c, H / 2 + 0.05), body, root, 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ec.box(f"co{sx}{sy}", (0.11, 0.11, H + 0.04), (sx * (W / 2 - 0.02), c + sy * (D / 2 - 0.02), H / 2 + 0.06), post, root, 0.015)
    return c, H + 0.05, c - D / 2


def latch(n, x, y, z, m, root, mat=None):
    ec.box(n, (0.09, 0.05, 0.15), (x, y, z), mat or m["chrome"], root, 0.012)
    ec.box(n + "b", (0.05, 0.03, 0.06), (x, y - 0.03, z - 0.02), m["iron"], root, 0.006)


def chest_wood(root, m):
    """Cassa leggera d'alluminio: coperchio a doghe, cinghie scure, maniglia."""
    c, z, f = shell(root, m, m["alu"], m["alu"])
    for k in range(4):
        ec.box(f"fs{k}", (0.15, 0.03, 0.36), (-0.255 + k * 0.17, f - 0.005, 0.28), m["alu"], root, 0.01)
    ec.box("rm", (0.88, 1.14, 0.06), (0, c, z), m["plain"], root, 0.02)
    for k in range(5):
        ec.box(f"ls{k}", (0.8, 0.185, 0.04), (0, c - 0.42 + k * 0.21, z + 0.045), m["white"] if k == 2 else m["alu"], root, 0.014)
    for s in (-1, 1):
        ec.box(f"st{s}", (0.07, 1.16, 0.05), (s * 0.24, c, z + 0.06), m["graph"], root, 0.008)
        ec.box(f"sf{s}", (0.07, 0.03, 0.44), (s * 0.24, f - 0.03, 0.3), m["graph"], root, 0.006)
        latch(f"la{s}", s * 0.24, f - 0.05, z - 0.12, m, root)
    ec.box("tg", (0.2, 0.03, 0.1), (0, f - 0.03, 0.26), m["yel"], root, 0.005)


def chest_iron(root, m):
    """Cassa di ferro: due ante d'acciaio nervate, bordo rivettato, cerniere e chiusura cromate."""
    c, z, f = shell(root, m, m["iron"], m["plain"])
    for k in range(5):
        ec.box(f"ri{k}", (0.05, 0.045, 0.34), (-0.26 + k * 0.13, f - 0.01, 0.28), m["plain"], root, 0.01)
    ec.box("rm", (0.88, 1.14, 0.07), (0, c, z + 0.01), m["iron"], root, 0.02)
    for s in (-1, 1):
        ec.box(f"dr{s}", (0.37, 0.98, 0.05), (s * 0.195, c, z + 0.05), m["iron"], root, 0.02)
        for k in range(4):
            ec.box(f"dn{s}{k}", (0.27, 0.07, 0.035), (s * 0.2, c - 0.345 + k * 0.23, z + 0.085), m["plain"], root, 0.014)
        rivets(f"rv{s}", (s * 0.415, c - 0.52, z + 0.055), (s * 0.415, c + 0.52, z + 0.055), 8, m, root, 0.035)
        for q in (-1, 1):
            cyl(f"hg{s}{q}", 0.035, 0.16, (s * 0.385, c + q * 0.3, z + 0.08), m["chrome"], root, axis="Y", v=12)
    ec.box("lk", (0.12, 0.3, 0.05), (0, c, z + 0.1), m["iron"], root, 0.015)
    ec.box("lh", (0.05, 0.2, 0.05), (0, c, z + 0.14), m["orange"], root, 0.012)
    ec.box("hd", (0.3, 0.05, 0.05), (0, f - 0.06, z - 0.1), m["chrome"], root, 0.012)


def chest_steel(root, m):
    """Cassa d'acciaio: corpo blindato scuro, cantonali chiari, portello a volantino, strisce."""
    c, z, f = shell(root, m, m["graph"], m["plain"], H=0.54)
    ec.box("hz", (0.66, 0.03, 0.11), (0, f - 0.015, 0.2), m["hz"], root, 0.005)
    ec.box("fp", (0.6, 0.04, 0.16), (0, f - 0.015, 0.4), m["iron"], root, 0.012)
    ec.box("rm", (0.9, 1.16, 0.08), (0, c, z + 0.01), m["graph"], root, 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ec.box(f"cc{sx}{sy}", (0.22, 0.28, 0.05), (sx * 0.34, c + sy * 0.44, z + 0.05), m["plain"], root, 0.02)
            cyl(f"cb{sx}{sy}", 0.04, 0.05, (sx * 0.35, c + sy * 0.46, z + 0.085), m["steel"], root, v=6, bevel=0.004)
        ec.box(f"br{sx}", (0.07, 0.6, 0.05), (sx * 0.36, c, z + 0.05), m["iron"], root, 0.012)
    ring("hh", (0, c, z + 0.07), 0.29, 0.06, m["iron"], root, v=40); bolts_ring("hb", (0, c, z + 0.11), 0.245, 10, m, root, size=0.04)
    ring("hi", (0, c, z + 0.1), 0.19, 0.05, m["satin"], root, v=32)
    torus("wh", 0.13, 0.025, (0, c, z + 0.17), m["orange"], root)
    for k in range(3):
        ec.box(f"ws{k}", (0.25, 0.03, 0.025), (0, c, z + 0.165), m["chrome"], root, 0.004, rotation=(0, 0, k * PI / 3))
    for s in (-1, 1):
        latch(f"la{s}", s * 0.22, f - 0.04, z - 0.12, m, root)


def chest_infinity(root, m):
    """Cassa infinita (editor): nucleo azzurro acceso sotto una gabbia d'acciaio."""
    c, z, f = shell(root, m, m["graph"], m["chrome"])
    ec.box("gl", (0.64, 0.03, 0.12), (0, f - 0.01, 0.3), m["cyan"], root, 0.006)
    ec.box("rm", (0.88, 1.14, 0.07), (0, c, z + 0.01), m["plain"], root, 0.02)
    ec.box("ig", (0.7, 0.94, 0.04), (0, c, z + 0.05), m["cyan"], root, 0.01)
    for k in range(3):
        ec.box(f"gx{k}", (0.74, 0.045, 0.05), (0, c - 0.24 + k * 0.24, z + 0.08), m["iron"], root, 0.01)
    for s in (-1, 1):
        ec.box(f"gy{s}", (0.045, 1.0, 0.05), (s * 0.18, c, z + 0.08), m["iron"], root, 0.01)
        rivets(f"rv{s}", (s * 0.395, c - 0.5, z + 0.055), (s * 0.395, c + 0.5, z + 0.055), 8, m, root, 0.035)
    ring("cr", (0, c, z + 0.1), 0.15, 0.07, m["chrome"], root, v=32); ring("cc", (0, c, z + 0.14), 0.1, 0.03, m["cyan"], root, v=32)


for _n, _b in (("wooden-chest", chest_wood), ("iron-chest", chest_iron), ("steel-chest", chest_steel), ("infinity-chest", chest_infinity)):
    static(_n, _b, (3, 3), (0.3, -0.2), 0.4)


# ---------------------------------------------------------------- magazzino 3x3
def warehouse(root, m):
    """Capannone d'acciaio: tetto grecato con lucernari, estrattori e condotta, serranda a strisce."""
    plinth(root, m, 3, 3, mat=m["deck"])
    f, _, b = span(3)
    H = 1.05
    y0, y1 = f + 0.34, my(-1.5, H) + 0.02
    D, y, W = y1 - y0, (y0 + y1) / 2, 2.72
    ec.box("bd", (W, D, H), (0, y, H / 2 + 0.06), m["satin"], root, 0.03)
    for k in range(17):                                                      # lamiera grecata sul fronte
        x = -1.28 + k * 0.16
        if abs(x) > 0.86:
            ec.box(f"cf{k}", (0.07, 0.05, 0.78), (x, y0 - 0.01, 0.56), m["plain"], root, 0.015)
    for sx in (-1, 1):
        ec.box(f"pl{sx}", (0.16, 0.16, H), (sx * (W / 2 - 0.03), y0 + 0.02, H / 2 + 0.04), m["iron"], root, 0.02)
    z = H + 0.07
    ec.box("ev", (W + 0.1, D + 0.08, 0.08), (0, y, z), m["iron"], root, 0.02)
    ec.box("evo", (W + 0.11, 0.06, 0.09), (0, y0 - 0.03, z), m["orange"], root, 0.01)
    for k in range(13):                                                      # greche del tetto
        ec.box(f"rf{k}", (0.1, D - 0.16, 0.045), (-1.2 + k * 0.2, y, z + 0.055), m["alu"] if k % 2 else m["plain"], root, 0.018)
    ec.box("rg", (W - 0.06, 0.16, 0.08), (0, y + 0.1, z + 0.08), m["iron"], root, 0.02)
    rivets("rr", (-1.25, y + 0.1, z + 0.125), (1.25, y + 0.1, z + 0.125), 18, m, root, 0.04)
    sky = rich("m_sky", "#4c7f98", 0.2, 0.15, seams=False, edge=0.3, cavity=0.4)
    for s in (-1, 1):                                                        # lucernari
        ec.box(f"sk{s}", (0.56, 0.78, 0.1), (s * 0.42, y - 0.78, z + 0.1), m["iron"], root, 0.02)
        for i in (-1, 1):
            for j in (-1, 0, 1):
                ec.box(f"sg{s}{i}{j}", (0.22, 0.21, 0.02), (s * 0.42 + i * 0.125, y - 0.78 + j * 0.235, z + 0.155), sky, root, 0.006)
    for s in (-1, 1):                                                        # estrattori
        ec.box(f"ex{s}", (0.6, 0.68, 0.2), (s * 0.82, y + 0.84, z + 0.14), m["satin"], root, 0.03)
        fan(f"ef{s}", (s * 0.82, y + 0.84, z + 0.28), 0.22, m, root, blades=5)
        bolts_ring(f"eb{s}", (s * 0.82, y + 0.84, z + 0.25), 0.3, 8, m, root, size=0.04)
    pipe_round("du", [(-0.5, y + 0.84, z + 0.16), (0.5, y + 0.84, z + 0.16)], 0.09, m, root, mat=m["chrome"])
    ec.box("dv", (0.22, 0.3, 0.2), (0, y + 0.84, z + 0.14), m["orange"], root, 0.02)
    hatch("ht", (1.08, y - 0.84, z + 0.11), 0.16, m, root); hatch("hu", (-1.08, y - 0.84, z + 0.11), 0.16, m, root)
    # serranda, guide, strisce, fari, quadro, pluviali
    ec.box("df", (1.6, 0.1, 0.92), (0, y0 - 0.02, 0.52), m["iron"], root, 0.015)
    for s in (-1, 1):
        ec.box(f"dh{s}", (0.1, 0.06, 0.84), (s * 0.72, y0 - 0.07, 0.5), m["hz"], root, 0.004)
        tube(f"pv{s}", (s * 1.24, y0 - 0.1, 0.08), (s * 1.24, y0 - 0.1, H), 0.04, m["pipe"], root, v=12)
        ec.box(f"lm{s}", (0.2, 0.12, 0.07), (s * 0.45, y0 - 0.14, 0.99), m["iron"], root, 0.01)
        ec.box(f"ll{s}", (0.15, 0.03, 0.04), (s * 0.45, y0 - 0.2, 0.975), m["warm"], root, 0.004)
        ec.box(f"bl{s}", (0.1, 0.12, 0.22), (s * 0.84, f + 0.16, 0.17), m["yellow"], root, 0.02)
    ec.box("dt", (1.54, 0.1, 0.12), (0, y0 - 0.07, 0.92), m["plain"], root, 0.02)
    for k in range(9):
        ec.box(f"ds{k}", (1.32, 0.05, 0.07), (0, y0 - 0.07, 0.12 + k * 0.085), m["alu"], root, 0.016)
    ec.box("dk", (0.3, 0.04, 0.04), (0, y0 - 0.12, 0.2), m["chrome"], root, 0.008)
    hmi_panel("hp", (1.05, y0 - 0.06, 0.56), 0.16, 0.14, m, root)
    ec.box("ba", (0.2, 0.08, 0.3), (-1.05, y0 - 0.06, 0.5), m["white"], root, 0.015); ec.box("bb", (0.1, 0.02, 0.05), (-1.05, y0 - 0.11, 0.56), m["green"], root, 0.003)
    ec.box("rp", (1.4, 0.26, 0.05), (0, f + 0.2, 0.08), m["iron"], root, 0.01)
    for k in range(8):
        ec.box(f"rq{k}", (0.1, 0.2, 0.02), (-0.6 + k * 0.171, f + 0.2, 0.11), m["plain"], root, 0.004)


static("warehouse", warehouse, (5, 5), (0.6, -0.4), 1.05)


# ---------------------------------------------------------------- pezzi comuni delle macchine che girano
def place(k, flip=False):
    """P(gx, gy, z) -> punto del modello di una casella del verso nord, girata di k quarti."""
    def P(gx, gy, z=0.0):
        x, y = mr.rot_game((-gx if flip else gx, gy), k)
        return (x, my(y, z), z)
    return P


def house(n, p, d, m, root, w=0.44, h=0.56, mat=None):
    """Casotto d'acciaio con volantino e filo arancio sull'attacco di un tubo."""
    dx, dy = DIRV[d]
    x, y = p[0] + dx * 0.1, my(p[1] + dy * 0.1, Z)
    sx, sy = (w * 0.85, w) if dx else (w, w * 0.85)
    ec.box(n, (sx, sy, h), (x, y, h / 2 + 0.03), mat or m["satin"], root, 0.035)
    ec.box(n + "_o", (sx + 0.012, sy + 0.012, 0.06), (x, y, h - 0.06), m["orange"], root, 0.006)
    ec.box(n + "_t", (sx * 0.82, sy * 0.82, 0.03), (x, y, h + 0.04), m["iron"], root, 0.01)
    wheel(n + "_w", (x, y, h + 0.03), m, root, r=0.12)


def chute(n, P, k, x, y0, y1, w, z, m, root):
    """Canala a rulli dal pozzo (y0) al bordo d'uscita (y1) nel verso nord, con sponde e labbro a strisce."""
    a, b = P(x, y0, z), P(x, y1, 0 if k == 2 else z)             # verso sud conta il piede del fronte
    c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    odd = k % 2
    L = abs(b[0] - a[0]) if odd else abs(b[1] - a[1])
    W = w * 1.25 if odd else w
    box = lambda nn, l, ww, h, u, v, zz, mt, bv=0.01: ec.box(
        n + nn, (l, ww, h) if odd else (ww, l, h), (c[0] + (u if odd else v), c[1] + (v if odd else u), zz), mt, root, bv)
    s = 1 if ((b[0] - a[0]) if odd else (b[1] - a[1])) > 0 else -1
    box("_b", L, W, z - 0.06, 0, 0, z / 2 + 0.01, m["iron"])
    box("_i", L - 0.02, W * 0.84, 0.02, 0, 0, z, m["black"], 0)
    nr = max(3, int(L / 0.11))
    for i in range(nr):
        u = -L / 2 + (i + 0.5) * L / nr
        p = (c[0] + u, c[1], z + 0.02) if odd else (c[0], c[1] + u, z + 0.02)
        cyl(f"{n}_r{i}", 0.036, W * 0.82, p, m["steel"], root, axis="Y" if odd else "X", v=12, bevel=0.003)
    for q in (-1, 1):
        box(f"_s{q}", L, 0.05, 0.2, 0, q * W / 2, z + 0.02, m["plain"])
        box(f"_o{q}", L, 0.056, 0.04, 0, q * W / 2, z + 0.11, m["orange"], 0.004)
    box("_l", 0.09, W + 0.06, 0.07, s * (L / 2 - 0.03), 0, z - 0.02, m["hz"], 0.005)


def derrick(root, m, c, z0, h, w, w1, r, ah, turns, n=4):
    """Torre di perforazione: pozzo a strisce, coclea che gira, traliccio d'acciaio, testa motrice."""
    x, y = c
    ring("pr", (x, y, z0 + 0.04), r + 0.17, 0.1, m["iron"], root, v=48); bolts_ring("pb", (x, y, z0 + 0.1), r + 0.125, 14, m, root, size=0.04)
    ring("pz", (x, y, z0 + 0.08), r + 0.08, 0.05, m["hz"], root, v=48); ring("pv", (x, y, z0 + 0.1), r + 0.02, 0.02, m["void"], root, v=48)
    sp = pivot(root, (x, y, 0)); sp.name = "spin"
    ec.auger("sp_au", sp, (0, 0), z0 + 0.08, ah, r, turns, m["chrome"])
    cyl("sp_sh", r * 0.22, ah + 0.14, (0, 0, z0 + 0.08 + ah / 2), m["iron"], sp, v=16)
    cyl("sp_co", r * 0.42, 0.1, (0, 0, z0 + ah + 0.16), m["orange"], sp, v=6)
    top = z0 + h
    cyl("sp_rd", r * 0.15, h - ah, (0, 0, (z0 + ah + top) / 2), m["chrome"], sp, v=6)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ec.box(f"lf{sx}{sy}", (0.2 * w + 0.04, 0.2 * w + 0.04, 0.08), (x + sx * w / 2, y + sy * w / 2, z0 + 0.04), m["plain"], root, 0.012)
            ec.beam(f"lg{sx}{sy}", (x + sx * w / 2, y + sy * w / 2, z0), (x + sx * w1 / 2, y + sy * w1 / 2, top), 0.075 * w + 0.01, m["plain"], root)
            q = 0.86
            a, b = w / 2 + (w1 - w) / 2 * q, w / 2 + (w1 - w) / 2 * (q - 0.16)
            ec.beam(f"lo{sx}{sy}", (x + sx * a, y + sy * a, z0 + h * q), (x + sx * b, y + sy * b, z0 + h * (q - 0.16)), 0.075 * w + 0.03, m["orange"], root)
    cor = lambda i, t: (x + ((-1, 1, 1, -1)[i % 4]) * (w + (w1 - w) * t) / 2, y + ((-1, -1, 1, 1)[i % 4]) * (w + (w1 - w) * t) / 2, z0 + h * t)
    lv = [0.0, 0.42, 0.68, 0.86]
    for i in range(4):
        for j in range(1, len(lv)):
            tube(f"tb{i}{j}", cor(i, lv[j]), cor(i + 1, lv[j]), 0.022 * w + 0.004, m["iron"], root, v=8)
            if j > 1 or i in (1, 3):
                tube(f"td{i}{j}", cor(i + j % 2, lv[j - 1]), cor(i + 1 - j % 2, lv[j]), 0.016 * w + 0.004, m["iron"], root, v=8)
    ec.box("cw", (w1 + 0.16, w1 + 0.16, 0.12), (x, y, top + 0.02), m["iron"], root, 0.02)
    ec.box("cg", (w1 * 0.9, w1 * 0.9, 0.12), (x, y, top + 0.13), m["alu"], root, 0.02)
    motor("cm", (x, y, top + 0.33), w1 * 0.36, 0.28, m, root, "Z", 1)
    return top


def drill_anim(full):
    def anim(t):
        sp = bpy.data.objects["spin"]
        sp.rotation_euler.z = -2 * PI * t
        f = mr.spin_fans((t * 8) % 1.0)
        return [o for o in bpy.data.objects if o.parent is sp] + f
    return anim


# ---------------------------------------------------------------- trivella elettrica 3x3
def drill(root, m, d):
    C["colors"](m)
    k = DI[d]
    P = place(k)
    start(root, m, 3, 3)
    conns = mr.rot_conns([((-1, 0), "W"), ((1, 0), "E"), ((0, 1), "S")], k)
    stubs(root, m, conns)
    f, _, b = span(3)
    cy = my(0, 0.2)
    ec.box("dk", (1.7, 1.9, 0.14), (0, cy, 0.13), m["iron"], root, 0.03)
    for s in (-1, 1):
        rivets(f"dr{s}", (s * 0.79, cy - 0.88, 0.21), (s * 0.79, cy + 0.88, 0.21), 11, m, root, 0.04)
        rivets(f"dq{s}", (-0.72, cy + s * 0.89, 0.21), (0.72, cy + s * 0.89, 0.21), 9, m, root, 0.04)
    for i, (p, v) in enumerate(conns):
        house(f"cs{i}", p, v, m, root)
    derrick(root, m, (0, cy), 0.2, 2.0, 1.26, 0.4, 0.36, 0.8, 2.5)
    chute("ch", P, k, 0, -0.62, -1.49, 0.62, 0.3, m, root)
    # gli angoli: quadro e centralina sul fronte, radiatore e bombole dietro (fermi in ogni verso)
    cabinet("cb", -1.08, f + 0.6, 0.07, 0.5, 0.34, 0.6, m, root)
    ec.box("hy", (0.56, 0.6, 0.34), (1.05, f + 0.58, 0.25), m["satin"], root, 0.03)
    ec.box("ho", (0.57, 0.61, 0.06), (1.05, f + 0.58, 0.36), m["orange"], root, 0.008)
    motor("hm", (0.98, f + 0.5, 0.56), 0.12, 0.28, m, root, "X", -1, mat=m["alu"])
    gauge("hg", (1.22, f + 0.26, 0.28), m, root, r=0.07)
    hose("hh", [(1.1, f + 0.8, 0.45), (1.1, f + 0.95, 0.62), (0.75, cy - 0.5, 0.5), (0.6, cy - 0.42, 0.3)], 0.045, m, root, bend=0.2)
    for s in (-1, 1):
        ec.box(f"rd{s}", (0.6, 0.72, 0.36), (s * 1.05, b - 0.6, 0.25), m["satin"], root, 0.03)
        fan(f"rf{s}", (s * 1.05, b - 0.6, 0.47), 0.22, m, root, blades=5)
        bolts_ring(f"rb{s}", (s * 1.05, b - 0.6, 0.44), 0.3, 8, m, root, size=0.035)
        tube(f"rt{s}", (s * 0.78, b - 0.72, 0.26), (s * 0.6, cy + 0.5, 0.26), 0.04, m["copper"], root, v=10)


SPECS["electric-mining-drill"] = dict(build=drill, frame=(6, 6), shift=(0.7, -0.8), body_h=0.9, dirs=mr.DIRS, frames=32, anim=drill_anim(1), anim_dirs="all", preview_all=True)


# ---------------------------------------------------------------- trivella a combustibile 2x2, anche specchiata
def chimney(n, x, y, z0, h, r, m, root):
    stack(n, x, y, z0, r, h, m, root)
    for k in range(3):
        a = k * 2 * PI / 3 + 0.5
        prism(f"{n}_g{k}", [(r * 0.9, 0), (r * 1.9, 0), (r * 0.9, r * 2)], 0.025, m["iron"], pivot(root, (x, y, z0), (0, 0, a)))
    return (x, y, z0 + h + 0.05)


BURNER = {}


def burner(root, m, d):
    C["colors"](m)
    d0, _, fl = d.partition("_")
    k = DI[d0]
    P = place(k, bool(fl))
    deck(root, m, 2, 2)
    cx, cy, _ = P(0.1, -0.1, 0.15)
    ec.box("dk", (1.16, 1.3, 0.08), (cx, cy, 0.1), m["iron"], root, 0.02)
    derrick(root, m, (cx, cy), 0.13, 1.3, 0.86, 0.3, 0.25, 0.52, 2.0)
    chute("ch", P, k, -0.35, -0.42, -0.99, 0.46, 0.24, m, root)
    # focolare sul lato opposto all'uscita: blocchi refrattari cerchiati di ferro, bocca a sbarre
    x, y, _ = P(-0.3, 0.64, 0.2)
    w, dd = (0.96, 0.6) if k % 2 == 0 else (0.5, 1.2)
    brick = style.refractory()
    ec.box("fb", (w, dd, 0.42), (x, y, 0.27), brick, root, 0.03)
    for zz in (0.12, 0.44):
        ec.box(f"fs{zz}", (w + 0.03, dd + 0.03, 0.055), (x, y, zz), m["iron"], root, 0.008)
    ec.box("ft", (w + 0.05, dd + 0.05, 0.05), (x, y, 0.5), m["satin"], root, 0.015)
    for s in (-1, 1):
        rivets(f"fr{s}", (x - w / 2, y + s * dd * 0.46, 0.535), (x + w / 2, y + s * dd * 0.46, 0.535), int(w / 0.11), m, root, 0.035)
    mouth("mo", x, y - dd / 2 + 0.01, 0.27, min(0.4, w - 0.2), 0.17, m, root, bars=4, round_=False)
    for j in range(3):
        ec.box(f"fg{j}", (w * 0.44, 0.045, 0.02), (x, y - 0.09 + j * 0.09, 0.53), m["glow"], root, 0.003)
    ex, ey, _ = P(0.7, 0.66, 0.2)
    top = chimney("sk", ex, ey, 0.07, 1.16, 0.11, m, root)
    hx, hy, _ = P(0.35, 0.66, 0.3)
    pipe_round("fl", [(x, y, 0.36), (ex, y, 0.36), (ex, ey, 0.36)] if abs(ex - x) > 0.1 and abs(ey - y) > 0.1 else [(x, y, 0.36), (ex, ey, 0.36)], 0.07, m, root, mat=m["pipe"])
    qx, qy, _ = P(0.78, -0.7, 0.2)
    vessel_ = cyl("ol", 0.13, 0.36, (qx, qy, 0.25), m["satin"], root, v=28)
    ring("oo", (qx, qy, 0.34), 0.134, 0.07, m["orange"], root, v=28); sphere("od", 0.125, (qx, qy, 0.43), m["chrome"], root, sz=0.5)
    BURNER[d] = ec.project(top, 0.6)["screen"]


def burner_after(rig, root, m, d, parts, extra):
    extra.setdefault("smoke", {})[d] = BURNER[d]


SPECS["burner-mining-drill"] = dict(build=burner, frame=(4, 5), shift=(0.5, -0.6), body_h=0.6, dirs=mr.DIRS + tuple(q + "_flipped" for q in mr.DIRS), frames=32,
                                    anim=drill_anim(1), anim_dirs="all", preview_all=True, after=burner_after, idle=0.0)


# ---------------------------------------------------------------- fornace di pietra 2x2
def furnace(root, m):
    f, c, b = span(2)
    deck(root, m, 2, 2)
    H, W = 0.92, 1.56
    y0, y1 = f + 0.36, my(-1, H) - 0.04
    D, y = y1 - y0, (y0 + y1) / 2
    brick = style.refractory()
    m["stone"] = rich("m_stone", "#a39d90", 0.0, 0.85, plate=0.34, edge=0.2, cavity=0.6)
    ec.box("bd", (W, D, H), (0, y, H / 2 + 0.06), brick, root, 0.04)
    for sx in (-1, 1):                                                        # cantonali e cerchiature
        for yy in (y0, y1):
            ec.box(f"cn{sx}{yy:.1f}", (0.14, 0.14, H + 0.04), (sx * (W / 2 - 0.04), yy + (0.04 if yy == y0 else -0.04), H / 2 + 0.07), m["iron"], root, 0.015)
        rivets(f"cr{sx}", (sx * (W / 2 - 0.04), y0 - 0.04, 0.14), (sx * (W / 2 - 0.04), y0 - 0.04, H), 8, m, root, 0.035)
    for zz in (0.16, H - 0.02):
        ec.box(f"bn{zz:.1f}", (W + 0.05, D + 0.05, 0.085), (0, y, zz), m["plain"], root, 0.012)
        rivets(f"br{zz:.1f}", (-W / 2 + 0.1, y0 - 0.035, zz), (W / 2 - 0.1, y0 - 0.035, zz), 14, m, root, 0.032)
    t = H + 0.06
    ec.box("cp", (W + 0.06, D + 0.06, 0.07), (0, y, t + 0.02), m["iron"], root, 0.02)
    ec.box("cq", (W - 0.14, D - 0.16, 0.05), (0, y, t + 0.07), m["stone"], root, 0.02)
    for s in (-1, 1):
        rivets(f"tu{s}", (-W / 2 + 0.02, y + s * (D / 2 - 0.02), t + 0.065), (W / 2 - 0.02, y + s * (D / 2 - 0.02), t + 0.065), 13, m, root, 0.035)
        rivets(f"tv{s}", (s * (W / 2 - 0.01), y - D / 2 + 0.06, t + 0.065), (s * (W / 2 - 0.01), y + D / 2 - 0.06, t + 0.065), 11, m, root, 0.035)
    # tetto: bocca di carico, griglia dei fumi, camino
    hatch("lh", (-0.36, y - 0.14, t + 0.12), 0.28, m, root)
    grille("gv", (0.4, y - 0.34, t + 0.11), 0.42, 0.34, m, root, face="U", slats=4)
    x, yc = 0.4, y + 0.28
    ring("kb", (x, yc, t + 0.12), 0.29, 0.08, m["iron"], root); bolts_ring("kc", (x, yc, t + 0.17), 0.245, 10, m, root, size=0.04)
    stack("sk", x, yc, t + 0.1, 0.18, 0.78, m, root)
    pipe_round("fp", [(-0.5, y + 0.36, t + 0.1), (-0.5, y + 0.36, t + 0.26), (x - 0.1, y + 0.36, t + 0.26)], 0.065, m, root, bend=0.12, mat=m["chrome"])
    # bocca: nicchia nera, cornice d'acciaio, sbarre, davanzale; soffiante e attrezzi sul fronte
    mw, mh, mz = 0.64, 0.4, 0.42
    fy = y0 - 0.02
    ec.box("mv", (mw, 0.04, mh), (0, fy, mz), m["void"], root, 0)
    for s in (-1, 1):
        ec.box(f"mj{s}", (0.1, 0.13, mh + 0.2), (s * (mw / 2 + 0.05), fy - 0.05, mz), m["plain"], root, 0.014)
        ec.box(f"mk{s}", (mw + 0.2, 0.13, 0.1), (0, fy - 0.05, mz + s * (mh / 2 + 0.05)), m["plain"] if s < 0 else m["orange"], root, 0.014)
    fire = style.fire()
    for n, sz, loc in (("flame", (mw - 0.04, 0.004, mh - 0.03), (0, fy - 0.03, mz)), ("embers", (mw - 0.04, 0.1, 0.004), (0, fy - 0.08, mz - mh / 2 + 0.01))):
        o = ec.box(n, sz, loc, fire, root, 0)
        if n == "flame":
            for v in o.data.vertices:
                v.co.z += sz[2] / 2
            o.location.z -= sz[2] / 2
    motor("bl", (0.7, f + 0.26, 0.25), 0.12, 0.26, m, root, "X", 1, mat=m["alu"])
    ring("bv", (0.46, f + 0.26, 0.25), 0.14, 0.12, m["iron"], root, "X", 28)
    ec.box("an", (0.42, 0.3, 0.16), (-0.66, f + 0.28, 0.15), m["iron"], root, 0.02)
    for q in range(3):
        ec.box(f"ap{q}", (0.1, 0.2, 0.05), (-0.78 + q * 0.12, f + 0.28, 0.25), m["plain"], root, 0.01)
    return (x, yc, t + 0.95)


def run_furnace(name):
    os.makedirs(mr.OUT, exist_ok=True)
    top = []
    sh = (0.4, -0.4)
    rig, root, m = mr.scene(dict(frame=(4, 4), shift=sh, body_h=1.0, idle=0.0, build=lambda r, mm, d: top.append(furnace(r, mm))))
    ph = style.fire().node_tree.nodes["phase"]
    n = 1 if mr.PREVIEW else 16
    meta = mr.shot("body", rig, sh, kinds=("color", "shadow"))
    meta["glow"] = []
    for f in range(n):
        ph.outputs[0].default_value = f / n
        meta["glow"] += mr.shot(f"g{f:02d}", rig, sh, kinds=("glow",))["glow"]
    mr.icon.render(os.path.join(mr.OUT, "icon.png"), rig)
    out = {"name": name, "icon": "icon.png", "frames": n, "extra": {"smoke": ec.project(top[0], 1.0)["screen"]},
           "lights": [{"name": f"{name}-light", "radius": 2.2, "shift": [0, 0.9], "color": [255, 190, 130]}]}
    out.update({"parts": {"body": meta}} if mr.PREVIEW else meta)
    with open(os.path.join(mr.OUT, "frames.json"), "w") as fh:
        json.dump(out, fh, indent=1)


SPECS["stone-furnace"] = dict(run=run_furnace)


# ---------------------------------------------------------------- caldaia 3x2, quattro versi
BOILER = {}


def boiler(root, m, d):
    C["colors"](m)
    k = DI[d]
    P = place(k)
    odd = k % 2
    w, h = (2, 3) if odd else (3, 2)
    deck(root, m, w, h, curb=False); dress(root, m, w, h)
    conns = mr.rot_conns([((-1, 0.5), "W"), ((1, 0.5), "E"), ((0, -0.5), "N")], k)
    stubs(root, m, conns)
    for i, (p, v) in enumerate(conns):
        house(f"cs{i}", p, v, m, root, w=0.46, h=0.6)
    # focolare refrattario cerchiato, sotto e davanti al corpo cilindrico
    x, y, _ = P(0, 0.42, 0.3)
    fw, fd = (0.86, 1.36) if odd else (1.22, 0.9)
    brick = style.refractory()
    ec.box("fb", (fw, fd, 0.56), (x, y, 0.34), brick, root, 0.03)
    for zz in (0.12, 0.58):
        ec.box(f"fs{zz}", (fw + 0.04, fd + 0.04, 0.07), (x, y, zz), m["iron"], root, 0.01)
    ec.box("ft", (fw + 0.06, fd + 0.06, 0.05), (x, y, 0.65), m["satin"], root, 0.015)
    for s in (-1, 1):
        rivets(f"fr{s}", (x - fw / 2, y + s * fd * 0.47, 0.69), (x + fw / 2, y + s * fd * 0.47, 0.69), int(fw / 0.11), m, root, 0.035)
    mouth("mo", x, y - fd / 2 + 0.02, 0.34, 0.5, 0.26, m, root, bars=5, round_=False)
    for j in range(3):
        ec.box(f"vn{j}", (fw * 0.6, 0.06, 0.02), (x, y - fd * 0.32 + j * 0.12, 0.685), m["glow"], root, 0.003)
    # corpo cilindrico d'acciaio con fasce, testate flangiate, passerella di valvole
    bx, by, _ = P(0, -0.22, 0.85)
    r, L, zc = 0.44, (2.5 if odd else 2.1), 0.9
    drum("dr", (bx, by, zc), r, L, m, root, axis="Y" if odd else "X", bands=5, ends=m["plain"], z0=0.06)
    A = "Y" if odd else "X"
    for s in (-1, 1):
        ring(f"do{s}", ax(A, (bx, by, zc), s * L * 0.41), r * 1.014, 0.12, m["orange"], root, A, 56)
    top = zc + r
    c0 = ax(A, (bx, by, 0), 0)
    ring("dm", (c0[0], c0[1], top + 0.08), 0.19, 0.28, m["satin"], root, v=32); ring("dn", (c0[0], c0[1], top + 0.02), 0.25, 0.06, m["iron"], root, v=32)
    bolts_ring("db", (c0[0], c0[1], top + 0.06), 0.22, 8, m, root, size=0.04); sphere("ds", 0.185, (c0[0], c0[1], top + 0.22), m["chrome"], root, sz=0.5)
    for s in (-1, 1):
        q = ax(A, (bx, by, top + 0.06), s * L * 0.24)
        valve(f"sv{s}", q, m, root, r=0.1)
    # vapore: dal duomo all'attacco
    sx, sy, _ = P(0, -0.5, Z)
    sp, sd = conns[2]
    q = (sp[0], my(sp[1], Z))
    pipe_round("st", [(c0[0], c0[1], top + 0.2), (c0[0], c0[1], top + 0.42), (q[0], c0[1], top + 0.42), (q[0], q[1], top + 0.42), (q[0], q[1], 0.6)]
               if abs(q[0] - c0[0]) > 0.05 and abs(q[1] - c0[1]) > 0.05 else [(c0[0], c0[1], top + 0.2), (c0[0], c0[1], top + 0.42), (q[0], q[1], top + 0.42), (q[0], q[1], 0.6)],
               0.085, m, root, bend=0.14, mat=m["chrome"])
    # acqua: i due attacchi alimentano il corpo
    for i in (0, 1):
        p = (conns[i][0][0], my(conns[i][0][1], Z))
        e = ax(A, (bx, by, zc - 0.1), (1 if ((p[1] - by) if odd else (p[0] - bx)) > 0 else -1) * L * 0.4)
        pipe_round(f"wf{i}", [(p[0], p[1], 0.5), (p[0], p[1], zc - 0.1), e], 0.06, m, root, bend=0.12, mat=m["copper"])
    kx, ky, _ = P(-1.12, -0.62, 0.1)
    BOILER[d] = (ec.project(chimney("sk", kx, ky, 0.06, 1.75, 0.13, m, root), 1.0)["screen"], ec.project((x, y - fd / 2, 0), 1.0)["screen"])
    gx, gy, _ = P(0.62, 0.72, 0.1)
    gauge("gg", (x + fw * 0.4, y - fd / 2 - 0.03, 0.46), m, root, r=0.075)


def boiler_after(rig, root, m, d, parts, extra):
    extra.setdefault("smoke", {})[d], extra.setdefault("fire_light", {})[d] = BOILER[d]


SPECS["boiler"] = dict(build=boiler, frame=(5, 5), shift=(0.5, -0.5), body_h=1.0, dirs=mr.DIRS, after=boiler_after, idle=0.0, preview_all=True,
                       lights=[{"name": "boiler-light", "radius": 2.4, "shift": [0, 0], "color": [255, 170, 110]}])


# ---------------------------------------------------------------- motore a vapore 3x5, due orientamenti
def engine(root, m, d):
    C["colors"](m)
    k = DI[d]
    w, h = (5, 3) if k % 2 else (3, 5)
    deck(root, m, w, h); dress(root, m, w, h)
    conns = mr.rot_conns([((0, -2), "N"), ((0, 2), "S")], k)
    stubs(root, m, conns)
    for i, (p, v) in enumerate(conns):
        house(f"cs{i}", p, v, m, root, w=0.5, h=0.6)
    _, c, _ = span(5)
    if k % 2:
        f, _, b = span(3)
        greeble("gf", -1.9, 1.9, f + 0.26, f + 0.8, m, root, None, 11, 0.46)
        manifold("mf", 0.0, b - 0.5, 3.2, m, root, n=7)
    r = mr.turned(pivot(root, (0, -0.42 if k % 2 else 0, 0)), k, c)          # di traverso il corpo viene avanti
    f, _, b = span(5)
    # turbina: carcassa d'acciaio a tronchi flangiati, piu larga verso il generatore
    z = 0.86
    segs = [(2.15, 1.45, 0.5), (1.45, 0.75, 0.6), (0.75, -0.15, 0.7)]
    for i, (a, e, rr) in enumerate(segs):
        cyl(f"ca{i}", rr, a - e, (0, c + (a + e) / 2, z), m["satin"], r, axis="Y", v=56)
        for yy in (a, e):
            ring(f"cf{i}{yy:.1f}", (0, c + yy, z), rr + 0.06, 0.08, m["iron"], r, "Y", 56)
        bolts_ring(f"cb{i}", (0, c + e - 0.045, z), rr + 0.02, 18, m, r, axis="Y", size=0.05)
        bolts_ring(f"cc{i}", (0, c + a - 0.045, z), rr + 0.02, 18, m, r, axis="Y", size=0.05)
        ring(f"cr{i}", (0, c + (a + e) / 2, z), rr + 0.012, 0.1, m["orange"] if i == 1 else m["chrome"], r, "Y", 56)
        for s in (-1, 1):                                                    # giunto orizzontale bullonato
            ec.box(f"cj{i}{s}", (0.07, a - e - 0.1, 0.1), (s * (rr + 0.02), c + (a + e) / 2, z), m["iron"], r, 0.01)
            rivets(f"ck{i}{s}", (s * (rr + 0.03), c + e + 0.08, z + 0.065), (s * (rr + 0.03), c + a - 0.08, z + 0.065), 5, m, r, 0.045)
        ec.box(f"cs_{i}", (rr * 1.5, 0.22, z - 0.3), (0, c + (a + e) / 2, (z - 0.3) / 2 + 0.06), m["iron"], r, 0.02)
    cap = sphere("cp", 0.46, (0, c + 2.15, z), m["plain"], r); cap.scale = (1, 0.35, 1)
    # vapore vivo: collettore lungo la carcassa con valvole e derivazioni
    for s in (-1, 1):
        pipe_round(f"sp{s}", [(s * 0.2, c + 2.5, 0.5), (s * 0.5, c + 2.42, 0.7), (s * 0.62, c + 2.3, z + 0.62), (s * 0.62, c + 0.3, z + 0.62), (s * 0.45, c + 0.3, z + 0.5)], 0.085, m, r, bend=0.18, mat=m["chrome"])
        for yy in (1.75, 1.1):
            valve(f"sv{s}{yy}", (s * 0.62, c + yy, z + 0.68), m, r, r=0.11)
        gauge(f"sg{s}", (s * 0.34, c - 0.2, z + 0.52), m, r, r=0.085)
    # giunto scoperto fra turbina e generatore, sotto una gabbia
    ring("jo", (0, c - 0.3, z), 0.3, 0.22, m["chrome"], r, "Y", 40)
    for q in (-1, 0, 1):
        ec.box(f"jg{q}", (0.05, 0.3, 0.05), (q * 0.22, c - 0.3, z + 0.36 - abs(q) * 0.08), m["yellow"], r, 0.008)
    # generatore: blocco alettato, coperchio con ventola grande, quadro
    gy, gl = c - 1.42, 1.9
    ec.box("gb", (1.62, gl, 1.02), (0, gy, 0.6), m["satin"], r, 0.06)
    for s in (-1, 1):
        for q in range(9):
            ec.box(f"gf{s}{q}", (0.14, 0.07, 0.84), (s * 0.86, gy - gl / 2 + 0.16 + q * 0.2, 0.6), m["alu"], r, 0.012)
    ec.box("gc", (1.68, gl + 0.06, 0.08), (0, gy, 1.14), m["iron"], r, 0.02)
    for s in (-1, 1):
        rivets(f"gr{s}", (s * 0.78, gy - gl / 2 + 0.05, 1.195), (s * 0.78, gy + gl / 2 - 0.05, 1.195), 14, m, r, 0.045)
        ec.box(f"gp{s}", (1.3, 0.07, 0.05), (0, gy + s * 0.78, 1.19), m["orange"], r, 0.008)
    ring("fr", (0, gy, 1.22), 0.62, 0.1, m["plain"], r, v=56); bolts_ring("fb", (0, gy, 1.28), 0.565, 16, m, r, size=0.05)
    fan("bf", (0, gy, 1.31), 0.47, m, r, blades=6)
    for s in (-1, 1):
        for q in (-1, 1):
            ec.box(f"ge{s}{q}", (0.22, 0.24, 0.12), (s * 0.56, gy + q * 0.56, 1.22), m["alu"], r, 0.02)
    if k % 2 == 0:
        ec.box("pn", (0.6, 0.12, 0.5), (0.36, gy - gl / 2 - 0.05, 0.62), m["white"], r, 0.015)
        hmi_panel("ph", (0.3, gy - gl / 2 - 0.12, 0.72), 0.26, 0.15, m, r)
        grille("pg", (-0.4, gy - gl / 2 - 0.02, 0.62), 0.56, 0.5, m, r, slats=5)
        for s in (-1, 1):
            greeble(f"gs{s}", min(s * 0.86, s * 1.24), max(s * 0.86, s * 1.24), c + 0.2, c + 2.6, m, r, None, 5 + s, 0.42)
        for q in (-1, 1):
            cabinet(f"qa{q}", q * 0.95, f + 0.42, 0.07, 0.46, 0.3, 0.5, m, r, lamp=q > 0)


SPECS["steam-engine"] = dict(build=engine, frame=(8, 8), shift=(0.8, -0.6), body_h=0.9, dirs=("north", "east"), frames=32, anim_dirs="all", icon_dir="east", preview_all=True,
                             anim=lambda t: mr.spin_fans((t * 2) % 1.0))


# ---------------------------------------------------------------- pompa d'acqua 1x2 sulla riva
def offshore(root, m, d):
    C["colors"](m)
    k = DI[d]
    P = place(k)
    plinth(root, m, 1, 1, hz_front=False, mat=m["deck"])
    stubs(root, m, mr.rot_conns([((0, 0), "S")], k))
    x, y, _ = P(0, -0.04, 0.3)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f"ab{sx}{sy}", 0.05, 0.06, (sx * 0.37, my(sy * 0.37, 0.08), 0.09), m["steel"], root, v=6, bevel=0.004)
    # chiocciola d'acciaio, lanterna, motore verticale con ventola
    ring("v0", (x, y, 0.12), 0.36, 0.1, m["iron"], root, v=40); bolts_ring("vb", (x, y, 0.18), 0.32, 10, m, root, size=0.04)
    ring("v1", (x, y, 0.3), 0.3, 0.28, m["satin"], root, v=40)
    ring("v2", (x, y, 0.45), 0.33, 0.05, m["iron"], root, v=40); bolts_ring("vc", (x, y, 0.49), 0.285, 10, m, root, size=0.036)
    motor("mo", (x, y, 0.68), 0.21, 0.32, m, root, "Z", -1)
    ring("mc", (x, y, 0.88), 0.22, 0.06, m["plain"], root, v=32)
    fan("fa", (x, y, 0.94), 0.17, m, root, blades=4)
    # aspirazione: tubo fino alla casella d'acqua, gomito, presa a gabbia con anello a strisce
    a, b = P(0, -0.2, 0.34), P(0, -1.0, 0.34)
    pipe_round("su", [a, b, (b[0], b[1], -0.12)], 0.13, m, root, bend=0.2, mat=m["pipe"])
    q = P(0, -0.52, 0.34)
    A = "X" if k % 2 else "Y"
    ring("sf", q, 0.19, 0.08, m["iron"], root, A, 28); bolts_ring("sb", ax(A, q, 0.045 if k in (0, 1) else -0.045), 0.16, 8, m, root, axis=A, size=0.035)
    bx, by = b[0], b[1]
    ring("cg", (bx, by, -0.06), 0.26, 0.3, m["iron"], root, v=32)
    for i in range(14):
        an = 2 * PI * i / 14
        ec.box(f"cb{i}", (0.035, 0.035, 0.28), (bx + math.cos(an) * 0.265, by + math.sin(an) * 0.265, -0.05), m["plain"], root, 0.006)
    ring("ch", (bx, by, 0.1), 0.29, 0.06, m["hz"], root, v=32)
    for s in (-1, 1):                                                        # tiranti verso la riva
        e = P(s * 0.24, -0.4, 0.14); g = P(s * 0.24, -0.96, 0.14)
        tube(f"tr{s}", e, g, 0.028, m["orange"], root, v=8)
    jx, jy, _ = P(0.33, 0.32, 0.2)
    jbox("jb", (jx, jy, 0.24), m, root, size=(0.18, 0.16, 0.3), mat=m["white"]); ec.box("jl", (0.06, 0.02, 0.04), (jx, jy - 0.1, 0.3), m["green"], root, 0.003)


SPECS["offshore-pump"] = dict(build=offshore, frame=(4, 4), shift=(0.3, -0.3), body_h=0.6, dirs=mr.DIRS, frames=32, anim_dirs="all", preview_all=True, glow=False,
                              anim=lambda t: mr.spin_fans((t * 2) % 1.0))


# ---------------------------------------------------------------- serbatoio 3x3, due orientamenti, livello vero
GZ, GW = (0.36, 1.26), 0.17


def tank(root, m, d):
    C["colors"](m)
    deck(root, m, 3, 3); dress(root, m, 3, 3)
    conns = [((-1, -1), "N"), ((-1, -1), "W"), ((1, 1), "E"), ((1, 1), "S")]
    if d == "east":
        conns = mr.rot_conns(conns, 1)
    stubs(root, m, conns)
    r, h = 1.14, 1.5
    y = 0.05
    ring("sk", (0, y, 0.13), r + 0.09, 0.14, m["iron"], root, v=72); bolts_ring("sb", (0, y, 0.21), r + 0.055, 34, m, root, size=0.05)
    cyl("sh", r, h, (0, y, 0.1 + h / 2), m["satin"], root, v=72)
    for i, zz in enumerate((0.5, 0.95, 1.4)):
        ring(f"bd{i}", (0, y, zz), r + 0.02, 0.06, m["iron"], root, v=72)
        for q in range(27):
            a = -PI / 2 + (q - 13) * 0.115
            ec.box(f"br{i}_{q}", (0.034, 0.034, 0.034), (math.cos(a) * (r + 0.03), y + math.sin(a) * (r + 0.03), zz), m["steel"], root, 0.005)
    ring("ob", (0, y, 1.2), r + 0.008, 0.16, m["orange"], root, v=72)
    t = 0.1 + h
    sphere("ro", r, (0, y, t), m["plain"], root, sz=0.2); ring("rr", (0, y, t), r + 0.05, 0.07, m["iron"], root, v=72)
    for q in range(16):                                                      # nervature radiali del tetto
        a = 2 * PI * q / 16
        for j in range(6):
            p, e = 0.3 + j * 0.14, 0.3 + (j + 1) * 0.14
            zf = lambda v: t + 0.2 * math.sqrt(max(0, r * r - v * v)) + 0.008
            tube(f"rn{q}{j}", (math.cos(a) * p, y + math.sin(a) * p, zf(p)), (math.cos(a) * e, y + math.sin(a) * e, zf(e)), 0.016, m["iron"], root, v=6)
    zt = t + 0.2 * r
    ring("c0", (0, y, zt), 0.3, 0.1, m["iron"], root, v=40); bolts_ring("cb", (0, y, zt + 0.06), 0.255, 12, m, root, size=0.045)
    ring("c1", (0, y, zt + 0.08), 0.18, 0.1, m["satin"], root, v=32); wheel("cw", (0, y, zt + 0.1), m, root, r=0.15)
    ring("mi", (0.5, y - 0.3, t + 0.2), 0.2, 0.14, m["iron"], root, v=32); hatch("mh", (0.5, y - 0.3, t + 0.27), 0.2, m, root)
    pipe_round("vt", [(-0.5, y + 0.1, t + 0.16), (-0.5, y + 0.1, t + 0.42), (-0.72, y + 0.1, t + 0.42), (-0.72, y + 0.1, t + 0.32)], 0.055, m, root, bend=0.1, mat=m["chrome"])
    R_ = r - 0.02                                                            # parapetto sul bordo del tetto
    for zz in (0.13, 0.25):
        torus(f"pa{zz}", R_, 0.016, (0, y, t + zz), m["yellow"], root)
    for q in range(22):
        a = 2 * PI * q / 22
        ec.box(f"pp{q}", (0.026, 0.026, 0.24), (math.cos(a) * R_, y + math.sin(a) * R_, t + 0.14), m["yellow"], root, 0)
    # scala sul fronte dalla parte senza collettore
    s = -1 if d != "east" else 1
    lx = s * 0.62
    ladder("ld", lx, y - math.sqrt(r * r - lx * lx) - 0.07, 0.1, t + 0.22, m, root)
    # indicatore di livello: vetro trasparente (holdout)
    gy = y - r - 0.03
    ec.box("gf", (GW + 0.13, 0.1, GZ[1] - GZ[0] + 0.14), (0, gy, sum(GZ) / 2), m["iron"], root, 0.015)
    for sx in (-1, 1):
        ec.box(f"gr{sx}", (0.035, 0.03, GZ[1] - GZ[0] + 0.06), (sx * (GW / 2 + 0.025), gy - 0.055, sum(GZ) / 2), m["chrome"], root, 0.006)
        rivets(f"gv{sx}", (sx * (GW / 2 + 0.055), gy - 0.055, GZ[0]), (sx * (GW / 2 + 0.055), gy - 0.055, GZ[1]), 7, m, root, 0.026)
    g = ec.box("glass", (GW, 0.02, GZ[1] - GZ[0]), (0, gy - 0.05, sum(GZ) / 2), m["void"], root, 0)
    g.is_holdout = True
    # collettori d'angolo: casotto e tubo flangiato fino al mantello
    for i in (0, 2):
        (px, py), v = conns[i]
        qx, qy = px, my(py, Z)
        ec.box(f"hs{i}", (0.5, 0.56, 0.6), (qx, qy, 0.33), m["satin"], root, 0.035); ec.box(f"ho{i}", (0.515, 0.575, 0.07), (qx, qy, 0.54), m["orange"], root, 0.006)
        ec.box(f"ht{i}", (0.42, 0.48, 0.03), (qx, qy, 0.65), m["iron"], root, 0.01); wheel(f"hw{i}", (qx, qy, 0.64), m, root, r=0.14)
        u = Vector((-qx, y - qy, 0)).normalized()
        L = math.hypot(qx, qy - y) - r
        tube(f"fd{i}", (qx, qy, 0.4), (qx + u.x * (L + 0.1), qy + u.y * (L + 0.1), 0.4), 0.13, m["pipe"], root)
        tube(f"ff{i}", (qx + u.x * (L - 0.05), qy + u.y * (L - 0.05), 0.4), (qx + u.x * (L + 0.02), qy + u.y * (L + 0.02), 0.4), 0.2, m["iron"], root)


def tank_after(rig, root, m, d, parts, extra):
    g = bpy.data.objects["glass"]
    if d == "north":
        g.is_holdout = False
        with mr.only([g]):
            parts["window_bg"] = mr.shot("window", rig, SPECS["storage-tank"]["shift"])
        g.is_holdout = True
        y = g.location.y - 0.01
        a, b = ec.project((0, y, GZ[1]), 1.5)["screen"], ec.project((0, y, GZ[0]), 1.5)["screen"]
        extra["window"] = [[-GW / 2, a[1]], [GW / 2, b[1]]]


SPECS["storage-tank"] = dict(build=tank, frame=(5, 5.4), shift=(0.5, -0.5), body_h=1.5, dirs=("north", "east"), glow=False, after=tank_after, preview_all=True)
