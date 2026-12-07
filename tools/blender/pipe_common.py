"""Pezzi comuni dei tubi (pipe, pipe-to-ground, coperture dei tubi delle macchine).

Convenzioni come il resto (1 unita = 1 casella, +Y = nord, +Z = alto). I tubi si rendono
con la profondita allungata di sqrt(2) (camera_rig depth_stretch) cosi un tubo lungo una
casella occupa esattamente una casella sullo schermo e i pezzi vicini combaciano. Per non
schiacciare le sezioni, i pezzi tondi attorno a un asse orizzontale est-ovest e i pezzi
tondi verticali hanno la scala Y ridotta di 1/sqrt(2): dopo l'allungamento tornano tondi.

Guida di stile: la logistica resta su acciaio e scuro. Tubo in acciaio verniciato chiaro,
flange scure grandi su ogni bordo collegato (due caselle vicine formano una flangia unica),
giunti a T e a croce come un tamburo scuro verticale, curve piegate, tappi ciechi scuri.
"""
import math

import bpy

import electric_common as ec
import style

R = 0.20          # raggio del tubo
Z = 0.32          # quota dell'asse
FLANGE_R = 0.28
FLANGE_T = 0.035  # meta flangia per casella
INV = 1 / math.sqrt(2)

DIRS = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}


def mats():
    return {"pipe": style.paint("steel"), "dark": style.dark_metal(), "steel": style.steel(),
            "black": style.rubber(), "hz": style.hazard(0.05), "yellow": style.paint("hazard_yellow")}


def metal():
    """Materiali in metallo (regola del 2026-12-07) per tubi, pozzetti e coperture. Va chiamata dopo camera_rig.setup."""
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "proposals"))
    import kit2
    return kit2.more(kit2.metal_mats())


def band(name, d, at, m, root, mat="orange", r=R + 0.012, t=0.05):
    """Fascia attorno al tubo alla distanza `at` dal centro."""
    dx, dy = DIRS[d]
    o = ec.cylinder(name, r, t, (dx * at, dy * at, Z), m[mat], root, vertices=32, bevel=0.004, rotation=_rot(d))
    _round_across(o, d)


def _round_across(o, d):
    """Sezione tonda dopo l'allungamento in Y: i pezzi con l'asse lungo X si accorciano in Y."""
    if d in ("E", "W"):
        o.scale = (1, INV, 1)


def _rot(d):
    """Rotazione di un cilindro (asse Z) per portarlo lungo la direzione d."""
    return (0, math.pi / 2, 0) if d in ("E", "W") else (math.pi / 2, 0, 0)


def run(name, d, a, b, m, root, r=R, z=Z, mat=None):
    """Tubo lungo d dalla distanza a alla distanza b dal centro."""
    dx, dy = DIRS[d]
    mid = (a + b) / 2
    o = ec.cylinder(name, r, b - a, (dx * mid, dy * mid, z), mat or m["pipe"], root, vertices=32,
                    bevel=0.004, rotation=_rot(d))
    _round_across(o, d)
    return o


def flange(name, d, at, m, root, r=FLANGE_R, t=FLANGE_T, z=Z, mat=None, bolts=True):
    """Flangia scura con la faccia esterna alla distanza `at` dal centro lungo d."""
    dx, dy = DIRS[d]
    c = at - t / 2
    o = ec.cylinder(name, r, t, (dx * c, dy * c, z), mat or m["dark"], root, vertices=32, bevel=0.006,
                    rotation=_rot(d))
    _round_across(o, d)
    if bolts:
        # bulloni d'acciaio sulla faccia interna, ben visibili a 64 px
        for k in range(8):
            ang = math.radians(22.5 + 45 * k)
            u, w = math.cos(ang) * (r - 0.045), math.sin(ang) * (r - 0.045)
            off = at - t - 0.012
            if d in ("E", "W"):
                loc = (dx * off, u * INV, z + w)
            else:
                loc = (u, dy * off, z + w)
            ec.box(f"{name}_bolt{k}", (0.04, 0.04, 0.04), loc, m["steel"], root, 0.008)
    return o


def blind(name, d, at, m, root):
    """Tappo cieco: flangia scura piena con un bordo a strisce di pericolo."""
    flange(name, d, at, m, root, t=0.05)
    dx, dy = DIRS[d]
    o = ec.cylinder(name + "_hz", FLANGE_R * 0.62, 0.012, (dx * (at + 0.004), dy * (at + 0.004), Z), m["hz"], root,
                    vertices=32, bevel=0.002, rotation=_rot(d))
    _round_across(o, d)


def saddle(name, d, at, m, root):
    """Sella d'appoggio scura sotto il tubo (d = direzione del tubo)."""
    dx, dy = DIRS[d]
    along, across = 0.1, 0.36
    size = (along, across * INV, Z) if d in ("E", "W") else (across, along, Z)
    ec.box(name, size, (dx * at, dy * at, Z / 2), m["dark"], root, 0.01)
    if "plain" in m:                                    # collare d'acciaio e tirafondi ai due lati
        band(name + "_c", d, at if d in ("N", "E") else at, m, root, mat="plain", r=R + 0.02, t=0.09)
        ec.box(name + "_p", (0.15, 0.62, 0.04) if dx else (0.62, 0.15, 0.04), (dx * at, dy * at, 0.02), m["iron"], root, 0.01)
        for s in (-1, 1):
            off = s * 0.27
            p = (dx * at, off * (1 if dx else 0) + dy * at) if dx else (off, dy * at)
            ec.box(f"{name}_f{s}", (0.12, 0.12, 0.05), (p[0], p[1], 0.025), m["iron"], root, 0.01)
            ec.box(f"{name}_t{s}", (0.05, 0.05, 0.04), (p[0], p[1], 0.065), m["steel"], root, 0.008)


def drum(name, m, root, r=0.27):
    """Giunto a T o a croce: tamburo verticale scuro con coperchio d'acciaio."""
    h = Z + R + 0.05
    o = ec.cylinder(name, r, h, (0, 0, h / 2), m["dark"], root, vertices=48, bevel=0.02)
    o.scale = (1, INV, 1)
    c = ec.cylinder(name + "_cap", r * 0.72, 0.03, (0, 0, h + 0.012), m["steel"], root, vertices=48, bevel=0.008)
    c.scale = (1, INV, 1)
    hub = ec.cylinder(name + "_hub", 0.06, 0.03, (0, 0, h + 0.035), m["dark"], root, vertices=16, bevel=0.006)
    hub.scale = (1, INV, 1)
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        ec.box(f"{name}_b{k}", (0.04, 0.04, 0.04), (math.cos(a) * r * 0.85, math.sin(a) * r * 0.85 * INV * 1.0, h + 0.01), m["steel"], root, 0.008)


def bend(name, d1, d2, m, root):
    """Curva da un bordo (d1) all'altro (d2): arco di raggio 0,5 col centro nell'angolo."""
    (ax, ay), (bx, by) = DIRS[d1], DIRS[d2]
    cx, cy = (ax + bx) * 0.5, (ay + by) * 0.5          # angolo della casella
    p0 = (ax * 0.5 - cx, ay * 0.5 - cy)                 # dal centro dell'arco ai due bordi
    p1 = (bx * 0.5 - cx, by * 0.5 - cy)
    a0, a1 = math.atan2(p0[1], p0[0]), math.atan2(p1[1], p1[0])
    if a1 - a0 > math.pi:
        a1 -= 2 * math.pi
    if a0 - a1 > math.pi:
        a1 += 2 * math.pi
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = R
    cu.bevel_resolution = 6
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    n = 24
    sp.points.add(n)
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        sp.points[i].co = (cx + 0.5 * math.cos(a), cy + 0.5 * math.sin(a), Z, 1)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(m["pipe"])
    o.parent = root
    # anello scuro a meta curva, come un giunto saldato
    a = (a0 + a1) / 2
    ring = ec.cylinder(name + "_weld", R + 0.025, 0.05, (cx + 0.5 * math.cos(a), cy + 0.5 * math.sin(a), Z),
                       m["dark"], root, vertices=32, bevel=0.006,
                       rotation=(math.pi / 2, 0, a))
    return o


def clear(keep):
    """Toglie dalla scena tutto tranne gli oggetti in keep (camera, sole, empty)."""
    for o in list(bpy.data.objects):
        if o not in keep:
            bpy.data.objects.remove(o, do_unlink=True)


# I tubi si disegnano come quelli del gioco: l'asse del tubo cade sul centro della casella
# sullo schermo. Il modello ha l'asse alla quota Z, che la camera a 45 gradi alza di
# Z * cos(45) caselle: gli sprite dei tubi (pipe, pipe-to-ground, coperture) hanno quindi
# shift = (0, SCREEN_LIFT). Senza, tubo e anteprima di piazzamento apparivano staccati
# sopra la loro casella (utente, 2026-12-04).
SCREEN_LIFT = round(Z * math.cos(math.radians(45)), 4)


def stub(name, root, g, d, inner, body_h, m, stretch=1.0, z=Z):
    """Tronchetto di una macchina fino al punto di collegamento g del gioco.

    g: punto sul bordo dell'entita in caselle del gioco (y verso sud), d: verso d'uscita
    ('N', 'E', 'S', 'O' come 'W'). La macchina e resa con body_height body_h e profondita
    allungata di stretch; il tronchetto (quota z) cade sullo schermo dove il gioco
    disegna l'asse dei nostri tubi (centro della casella). inner: coordinata del modello
    lungo l'asse dove il tronchetto entra nella macchina. Restituisce il punto interno (x, y).
    """
    c = math.cos(math.radians(45))
    bx = g[0]
    by = (-g[1] - (z - body_h / 2) * c) / (stretch * c)
    along_x = d in ("E", "W")
    sign = 1 if d in ("E", "N") else -1
    if along_x:
        p_in, length, mid = (inner, by), abs(bx - inner), ((bx + inner) / 2, by)
        rotation, fl = (0, math.pi / 2, 0), (bx - sign * FLANGE_T / 2, by)
    else:
        p_in, length, mid = (bx, inner), abs(by - inner), (bx, (by + inner) / 2)
        rotation, fl = (math.pi / 2, 0, 0), (bx, by - sign * FLANGE_T / (2 * stretch))
    run = ec.cylinder(f"{name}_run", R, length, (mid[0], mid[1], z), m["pipe"], root, vertices=32, bevel=0.004,
                      rotation=rotation)
    fla = ec.cylinder(f"{name}_flange", FLANGE_R, FLANGE_T, (fl[0], fl[1], z), m["dark"], root, vertices=32,
                      bevel=0.006, rotation=rotation)
    for o in (run, fla):
        if along_x and stretch != 1.0:
            o.scale = (1, 1 / stretch, 1)
        elif not along_x and stretch != 1.0:
            # lunghezza in Y gia in caselle del modello; la flangia resta sottile
            pass
    return p_in
