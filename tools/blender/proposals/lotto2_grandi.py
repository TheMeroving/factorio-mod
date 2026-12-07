"""Lotto 2, strutture grandi.  blender -b -P grandi.py -- OUT roboport|rocket-silo|cargo-landing-pad"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit2 import *  # noqa

OUT, ENT = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(OUT, exist_ok=True)


def iris(n, x, y, z, r, m, root, blades=8, mat=None):
    """Portello a iride chiuso: corona bullonata e petali sovrapposti."""
    tube_wall(n + "_w", (x, y, z - 0.05), r, r + 0.17, 0.16, m["iron"], root)
    bolts_ring(n + "_b", (x, y, z + 0.12), r + 0.085, blades * 3, m, root, size=0.055)
    ring(n + "_bk", (x, y, z - 0.02), r, 0.02, m["black"], root)
    for k in range(blades):
        a0 = 2 * PI * k / blades
        pts = [(0, 0)]
        P = [(math.cos(a0 + t) * r * q, math.sin(a0 + t) * r * q) for t, q in ((0.0, 1), (0.26, 1), (0.52, 1), (2 * PI / blades, 1), (2 * PI / blades + 0.5, 0.55), (2 * PI / blades + 1.0, 0.16))]
        P += [(math.cos(a0 + 0.6) * r * 0.1, math.sin(a0 + 0.6) * r * 0.1), (math.cos(a0 + 0.35) * r * 0.5, math.sin(a0 + 0.35) * r * 0.5)]
        lo = [(x + px, y + py, z) for px, py in P]
        hi = [(x + px, y + py, z + 0.03 + 0.012 * (i > 3)) for i, (px, py) in enumerate(P)]
        N = len(P)
        mesh_obj(f"{n}_p{k}", lo + hi, [tuple(range(N)), tuple(range(2 * N - 1, N - 1, -1))] + [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)],
                 (mat or (m["satin"], m["alu"]))[k % 2], root)
    ring(n + "_c", (x, y, z + 0.06), r * 0.13, 0.05, m["orange"], root, v=20)


def charger(n, x, y, z, yaw, m, root, k=1.0):
    """Braccio di ricarica: montante, forcella bianca, due contatti accesi."""
    e = pivot(root, (x, y, z), (0, 0, yaw))
    ec.box(n + "_b", (0.34 * k, 0.4 * k, 0.16), (0, 0, 0.08), m["iron"], e, 0.02)
    prism(n + "_m", [(-0.12 * k, 0.1), (0.12 * k, 0.1), (0.3 * k, 0.8 * k), (0.62 * k, 1.12 * k), (0.56 * k, 1.2 * k), (0.16 * k, 0.9 * k)], 0.2 * k, m["satin"], e)
    prism(n + "_o", [(-0.14 * k, 0.2), (-0.1 * k, 0.2), (0.18 * k, 0.88 * k), (0.14 * k, 0.9 * k)], 0.22 * k, m["orange"], e)
    tube(n + "_p", (0.2 * k, 0, 0.14), (0.4 * k, 0, 0.88 * k), 0.03 * k, m["chrome"], e, v=12)
    for s in (-1, 1):
        tube(f"{n}_f{s}", (0.56 * k, 0, 1.14 * k), (0.78 * k, s * 0.2 * k, 1.28 * k), 0.035 * k, m["white"], e, v=10)
        sphere(f"{n}_g{s}", 0.055 * k, (0.79 * k, s * 0.2 * k, 1.29 * k), m["cyan"], e)
    cable(n + "_c", [(-0.1 * k, 0.12 * k, 0.15), (0.12 * k, 0.12 * k, 0.8 * k), (0.5 * k, 0.1 * k, 1.1 * k)], m, e, 0.022)


def antenna(n, x, y, z, h, m, root):
    ring(n + "_b", (x, y, z + 0.05), 0.14, 0.1, m["iron"], root, v=20)
    cyl(n, 0.035, h, (x, y, z + h / 2), m["chrome"], root, v=12)
    for k in range(3):
        zz = z + h * (0.5 + 0.17 * k)
        tube(f"{n}_c{k}", (x - 0.22 + 0.05 * k, y, zz), (x + 0.22 - 0.05 * k, y, zz), 0.018, m["plain"], root, v=8)
    ring(n + "_w", (x, y, z + h * 0.38), 0.07, 0.14, m["white"], root, v=16)
    sphere(n + "_l", 0.05, (x, y, z + h + 0.03), m["red"], root)


def bot(n, x, y, z, m, root, k=1.0):
    """Robottino in sosta."""
    sphere(n, 0.16 * k, (x, y, z + 0.12 * k), m["white"], root, sz=0.6)
    torus(n + "_r", 0.17 * k, 0.025 * k, (x, y, z + 0.11 * k), m["orange"], root)
    ring(n + "_t", (x, y, z + 0.22 * k), 0.06 * k, 0.05 * k, m["iron"], root, v=16)
    for s in (-1, 1):
        ec.box(f"{n}_a{s}", (0.12 * k, 0.05 * k, 0.04 * k), (x + s * 0.22 * k, y, z + 0.12 * k), m["chrome"], root, 0.006)


# ------------------------------------------------------------------ roboport 4x4
def rp_a(root, m):
    """torre con iride"""
    f, c, b = start(root, m, 4, 4)
    y = c + 0.45
    lathe("bd", [(0, 0), (1.42, 0), (1.42, 0.5), (1.3, 0.75), (1.1, 1.2), (1.02, 1.35), (0, 1.35)], (0, y, 0.06), m["satin"], root, 8, phase=PI / 8)
    for k in range(8):
        px, py, a = seg(k, 8, 1.31, 0, y)
        ec.box(f"pb{k}", (0.07, 0.86, 0.4), (px, py, 0.32), m["white"] if k % 2 else m["iron"], root, 0.02, rotation=(0, 0, a))
        qx, qy, a = seg(k, 8, 1.4, 0, y, PI / 8)
        ec.box(f"pv{k}", (0.12, 0.14, 0.62), (qx, qy, 0.36), m["iron"], root, 0.015, rotation=(0, 0, a))
        e = pivot(root, (math.cos(2 * PI * k / 8) * 1.15, y + math.sin(2 * PI * k / 8) * 1.15, 0.98), (0, -0.39, 2 * PI * k / 8))
        ec.box(f"pu{k}", (0.05, 0.62, 0.42), (0, 0, 0), m["alu"], e, 0.015)
        grille_ = [ec.box(f"pg{k}{j}", (0.03, 0.4, 0.035), (0.035, 0, -0.12 + j * 0.08), m["black"], e, 0) for j in range(4)]
    ring("or", (0, y, 1.36), 1.08, 0.1, m["orange"], root); ring("o2", (0, y, 1.43), 1.04, 0.06, m["iron"], root)
    iris("ir", 0, y, 1.5, 0.8, m, root)
    for k in range(8):
        px, py, a = seg(k, 8, 0.98, 0, y, PI / 8); ring(f"gl{k}", (px, py, 1.47), 0.04, 0.04, m["cyan"], root, v=12)
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        charger(f"ch{k}", sx * 1.6, y + sy * 1.5, 0.06, 0 if sx < 0 else PI, m, root, 1.05)
    antenna("an", -0.05, b - 0.35, 0.06, 2.1, m, root)
    greeble("gr", -1.7, 1.7, f + 0.95, b - 0.2, m, root, off([(0, y, 1.6)], [(-2, -1.3, y - 1.8, y - 1.2), (1.3, 2, y - 1.8, y - 1.2), (-2, -1.3, y + 1.2, y + 1.8), (1.3, 2, y + 1.2, y + 1.8), (-0.65, 0.65, f, y - 1), (-1.4, 1.4, b - 0.8, b)]), 3)
    cabinet("cb", 0, f + 0.5, 0.06, 0.7, 0.38, 0.64, m, root)
    for s in (-1, 1):
        skid(f"sk{s}", s * 0.95, f + 0.45, s, m, root, 1.1, to=f + 1.1)
        hose(f"ho{s}", [(s * 0.5, f + 0.95, 0.16), (s * 0.5, y - 1.25, 0.16), (s * 0.5, y - 1.25, 0.5)], 0.08, m, root)
        drum(f"dr{s}", (s * 0.9, b - 0.4, 0.4), 0.22, 0.8, m, root, "X", bands=1)


def rp_b(root, m):
    """hangar basso"""
    f, c, b = start(root, m, 4, 4)
    y = c + 0.35
    W, D, H = 2.5, 3.1, 0.82
    paneled_box("bx", (W, D, H), (0, y, H / 2 + 0.06), m, root, mat=m["satin"], cols=5, rows=1)
    for s in (-1, 1):
        prism(f"sl{s}", [(s * 1.25, 0), (s * 1.62, 0), (s * 1.25, 0.62)], D * 0.94, m["iron"], root, (0, y, 0.06))
        for j in range(5):
            yy = y - D * 0.4 + j * D * 0.2
            prism(f"sr{s}{j}", [(s * 1.24, 0), (s * 1.7, 0), (s * 1.24, 0.72)], 0.1, m["white"] if j % 2 else m["orange"], root, (0, yy, 0.06))
    z = H + 0.06
    ec.box("rt", (W + 0.06, D + 0.06, 0.07), (0, y, z), m["iron"], root, 0.02)
    yd = y + 0.35                                                                    # portellone scorrevole sul tetto
    ec.box("hf", (1.75, 1.75, 0.12), (0, yd, z + 0.06), m["plain"], root, 0.04)
    ec.box("hb", (1.5, 1.5, 0.02), (0, yd, z + 0.125), m["black"], root, 0)
    for s in (-1, 1):
        ec.box(f"hd{s}", (0.73, 1.48, 0.05), (s * 0.375, yd, z + 0.14), m["satin"], root, 0.015)
        for j in range(5):
            ec.box(f"hr{s}{j}", (0.66, 0.05, 0.05), (s * 0.375, yd - 0.6 + j * 0.3, z + 0.175), m["alu"], root, 0.01)
        ec.box(f"hh{s}", (0.1, 1.48, 0.055), (s * 0.06, yd, z + 0.142), m["hz"], root, 0.004)
        for sy in (-1, 1):
            ring(f"hl{s}{sy}", (s * 0.81, yd + sy * 0.81, z + 0.15), 0.05, 0.05, m["cyan"], root, v=14)
    rivets("hq", (-0.8, yd - 0.81, z + 0.13), (0.8, yd - 0.81, z + 0.13), 14, m, root, 0.045)
    fan("f1", (-0.8, y - 1.15, z + 0.12), 0.27, m, root, blades=6); fan("f2", (0.8, y - 1.15, z + 0.12), 0.27, m, root, blades=6)
    grille("gr", (0, y - 1.15, z + 0.06), 0.7, 0.45, m, root, face="U", slats=6)
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):              # quattro piazzole di ricarica
        px, py = sx * 1.52, (f + 0.62 if sy < 0 else b - 0.5)
        ring(f"pp{k}", (px, py, 0.2), 0.34, 0.28, m["satin"], root); ring(f"pr{k}", (px, py, 0.33), 0.36, 0.05, m["orange"], root)
        ring(f"pg{k}", (px, py, 0.355), 0.27, 0.03, m["cyan"], root); ring(f"pc{k}", (px, py, 0.37), 0.2, 0.03, m["graph"], root)
        if k in (0, 2):
            bot(f"bt{k}", px, py, 0.4, m, root, 1.2)
        hose(f"ph{k}", [(px - sx * 0.34, py, 0.2), (px - sx * 0.75, py, 0.2)], 0.06, m, root)
    yf = y - D / 2                                                                   # portone frontale
    ec.box("gd", (1.1, 0.08, 0.62), (0, yf - 0.02, 0.38), m["iron"], root, 0.02)
    for j in range(6):
        ec.box(f"gs{j}", (0.95, 0.04, 0.075), (0, yf - 0.07, 0.13 + j * 0.092), m["alu"] if j % 2 else m["plain"], root, 0.01)
    ec.box("gh", (1.14, 0.05, 0.07), (0, yf - 0.07, 0.72), m["orange"], root, 0.01)
    antenna("an", 1.0, y + D / 2 - 0.2, z, 1.2, m, root)
    cabinet("cb", -0.55, f + 0.42, 0.06, 0.6, 0.34, 0.5, m, root)
    manifold("mf", 0.5, f + 0.42, 1.0, m, root, 4)
    greeble("gr", -1.2, 1.2, f + 0.7, y - D / 2 - 0.2, m, root, off(rects=[(-0.85, -0.2, f, f + 0.75)]), 5)
    for s in (-1, 1):
        for j in range(4):
            jbox(f"rj{s}{j}", (s * 1.06, y - 0.55 + j * 0.5, z + 0.1), m, root, size=(0.22, 0.34, 0.14), mat=m["white"] if j % 2 else m["alu"])
        pipe_round(f"rp{s}", [(s * 0.45, y - 0.8, z + 0.1), (s * 0.45, y - 0.65, z + 0.1), (s * 1.06, y - 0.65, z + 0.1)], 0.04, m, root, mat=m["copper"])


def rp_c(root, m):
    """alveare a due piani"""
    f, c, b = start(root, m, 4, 4)
    y = c + 0.4
    def tier(n, w, d, z, h, cols):
        ec.box(n + "_fl", (w + 0.22, d + 0.22, 0.09), (0, y, z), m["plain"], root, 0.02)
        ec.box(n + "_co", (w - 0.12, d - 0.5, h), (0, y + 0.15, z + h / 2), m["iron"], root, 0.02)
        rivets(n + "_rv", (-w / 2, y - d / 2 - 0.11, z), (w / 2, y - d / 2 - 0.11, z), int(w * 7), m, root, 0.045)
        cw = w / cols
        for i in range(cols + 1):
            x = -w / 2 + i * cw
            ec.box(f"{n}_p{i}", (0.1, d, h), (x, y, z + h / 2), m["satin"], root, 0.015)
            ec.box(f"{n}_q{i}", (0.11, 0.05, h * 0.5), (x, y - d / 2 - 0.01, z + h / 2), m["orange"], root, 0.008)
        for i in range(cols):
            x = -w / 2 + (i + 0.5) * cw
            ec.box(f"{n}_bk{i}", (cw - 0.12, 0.03, h - 0.1), (x, y - d / 2 + 0.36, z + h / 2), m["graph"], root, 0)
            ec.box(f"{n}_li{i}", (cw - 0.2, 0.03, 0.04), (x, y - d / 2 + 0.33, z + h - 0.12), m["cyan"], root, 0)
            bot(f"{n}_b{i}", x, y - d / 2 + 0.14, z + 0.06, m, root, 1.15)
        ec.box(n + "_hd", (w + 0.16, 0.2, 0.08), (0, y - d / 2 + 0.06, z + h), m["plain"], root, 0.015)
    tier("t1", 3.0, 3.0, 0.14, 0.58, 5); tier("t2", 2.3, 2.2, 0.78, 0.55, 4)
    ec.box("d1", (3.2, 3.2, 0.08), (0, y, 0.74), m["iron"], root, 0.02)
    z = 1.38
    ec.box("rf", (2.5, 2.4, 0.1), (0, y, z), m["iron"], root, 0.03)
    iris("ir", 0, y, z + 0.1, 0.72, m, root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ring(f"rl{sx}{sy}", (sx * 1.05, y + sy * 1.0, z + 0.09), 0.08, 0.08, m["cyan"], root, v=16)
        grille(f"rg{sx}", (sx * 1.02, y, z + 0.06), 0.3, 1.2, m, root, face="U", slats=10)
        charger(f"ch{sx}", sx * 1.72, y + 0.7, 0.06, 0 if sx < 0 else PI, m, root, 1.2)
        pipe_round(f"vp{sx}", [(sx * 1.42, y - 1.1, 0.76), (sx * 1.42, y - 1.1, 1.1), (sx * 1.15, y - 0.95, 1.1)], 0.06, m, root, mat=m["chrome"])
        skid(f"sk{sx}", sx * 1.2, f + 0.45, sx, m, root, 1.15)
    antenna("an", 0.95, y + 0.95, z, 1.1, m, root)
    greeble("gr", -1.6, 1.6, f + 0.8, y - 1.65, m, root, None, 8)
    for s in (-1, 1):
        for j in range(3):
            jbox(f"tj{s}{j}", (s * 1.4, y - 0.5 + j * 0.45, 0.88), m, root, size=(0.24, 0.34, 0.2), mat=m["white"] if j % 2 else m["alu"])
    rivets("rr", (-1.15, y - 1.12, z + 0.06), (1.15, y - 1.12, z + 0.06), 22, m, root, 0.05)
    cabinet("cb", 0, f + 0.45, 0.06, 0.7, 0.36, 0.5, m, root)


# ------------------------------------------------------------------ silo 9x9
R = 3.05


def half_door(n, s, y, z, m, root, r=R, cut=0.0):
    """Mezza porta circolare con strisce larghe, nervature e bordo."""
    N = 28
    P = [(math.cos(PI * i / N) * r, math.sin(PI * i / N) * r * s + s * 0.03) for i in range(N + 1)]
    lo = [(px, y + py, z) for px, py in P]; hi = [(px, y + py, z + 0.12) for px, py in P]
    k = len(P)
    mesh_obj(n, lo + hi, [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], m["satin"], root)
    for i in range(-3, 4):
        x = i * r / 3.6
        L = math.sqrt(max(0, r * r - x * x)) - 0.12
        ec.box(f"{n}_r{i}", (0.12, L, 0.1), (x, y + s * (L / 2 + 0.05), z + 0.16), m["iron"], root, 0.015)
        rivets(f"{n}_v{i}", (x, y + s * 0.2, z + 0.22), (x, y + s * L, z + 0.22), int(L * 4), m, root, 0.055)
    for j in (0.35, 0.7):
        L = 2 * math.sqrt(r * r * (1 - j * j)) - 0.2
        ec.box(f"{n}_c{j}", (L, 0.12, 0.08), (0, y + s * r * j, z + 0.15), m["plain"], root, 0.015)
    ec.box(n + "_hz", (2 * r - 0.5, 0.36, 0.13), (0, y + s * 0.24, z + 0.12), m["hzb"], root, 0.01)


def well(root, m, y, ph=0.0, v=72, orange=True):
    """Bocca del pozzo: fondo nero, parete, cordolo con bulloni, fascia verniciata, luci rosse."""
    tube_wall("wl", (0, y, 0.0), R, R + 0.62, 0.55, m["satin"], root, v, ph)
    tube_wall("wi", (0, y, 0.3), R - 0.1, R + 0.12, 0.34, m["iron"], root, v, ph)
    tube_wall("wo", (0, y, 0.02), R + 0.6, R + 0.68, 0.4, m["iron"], root, v, ph)
    if orange:
        tube_wall("wp", (0, y, 0.5), R + 0.36, R + 0.5, 0.075, m["orange"], root, v, ph)
    bolts_ring("wb", (0, y, 0.57), R + 0.22, 60, m, root, size=0.08)
    ring("wk", (0, y, 0.05), R, 0.02, m["void"], root)
    for q, (rr, mt) in enumerate(((R + 0.84, "copper"), (R + 0.98, "chrome"))):             # tubazioni ad anello attorno al pozzo
        for k in range(v if v > 12 else 8):
            pass
        bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=0.06, major_segments=v, minor_segments=12, location=(0, y, 0.2), rotation=(0, 0, ph))
        o = bpy.context.active_object; o.name = f"wt{q}"; o.data.materials.append(m[mt]); o.parent = root
        o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=math.radians(32))
    for k in range(16):
        px, py, a = seg(k, 16, R + 0.91, 0, y, PI / 16)
        ec.box(f"wc{k}", (0.36, 0.14, 0.2), (px, py, 0.2), m["plain"] if k % 4 else m["orange"], root, 0.02, rotation=(0, 0, a))
    for k in range(24):
        a = 2 * PI * k / 24
        ec.box(f"ws{k}", (0.1, 0.12, 0.5), (math.cos(a) * (R + 0.66), y + math.sin(a) * (R + 0.66), 0.27), m["plain"], root, 0.015, rotation=(0, 0, a))
    for k in range(12):
        px, py, a = seg(k, 12, R + 0.43, 0, y, PI / 12)
        ring(f"wr{k}", (px, py, 0.59), 0.1, 0.05, m["iron"], root, v=16); ring(f"wq{k}", (px, py, 0.63), 0.065, 0.06, m["red"], root, v=16)


def fill_silo(root, m, f, c, b, rects, seed):
    """Impianti minuti nelle aree libere: angoli attorno al pozzo, davanti e dietro."""
    greeble("g1", -3.45, 3.45, f + 0.95, b - 0.25, m, root, off([(0, c, R + 1.3)], rects), seed, 0.5)


def silo_base(root, m):
    f, c, b = start(root, m, 9, 9)
    for s in (-1, 1):
        ec.box(f"sf{s}", (8.3, 0.16, 0.12), (0, c + s * 4.0, 0.1), m["iron"], root, 0.015)
        for i in range(9):
            for j in range(3):
                ec.box(f"fp{s}{i}{j}", (0.78, 0.62, 0.04), (-3.4 + i * 0.85, c + s * (4.5 + j * 0.68), 0.075), m["iron"] if (i + j) % 3 else m["plain"], root, 0.01)
    return f, c, b


def genset(n, x, y, m, root, L=2.2, r=0.55):
    """Turbogeneratore lungo X: girante a vista a sinistra, stadi, motore."""
    z = r + 0.2
    cyl(n, r, L * 0.5, (x, y, z), m["satin"], root, "X", 56)
    lathe_e = pivot(root, (x - L * 0.25, y, z), (0, -PI / 2, 0))
    lathe(n + "_in", [(r, 0), (r * 1.2, 0.35), (r * 1.2, 0.5), (r * 1.08, 0.5), (r * 0.9, 0.1)], (0, 0, 0), m["alu"], lathe_e)
    for k in range(12):
        ec.box(f"{n}_bl{k}", (r * 0.95, 0.16, 0.03), (math.cos(k * PI / 6) * r * 0.52, math.sin(k * PI / 6) * r * 0.52, 0.3), m["chrome"], lathe_e, 0.004, rotation=(0.6, 0, k * PI / 6))
    ring(n + "_hb", (0, 0, 0.34), r * 0.25, 0.2, m["orange"], lathe_e, v=24)
    for k in range(4):
        ring(f"{n}_b{k}", (x - L * 0.2 + k * L * 0.14, y, z), r * 1.08, 0.09, (m["iron"], m["orange"], m["iron"], m["chrome"])[k], root, "X", 56)
    lathe_o = pivot(root, (x + L * 0.25, y, z), (0, PI / 2, 0))
    lathe(n + "_out", [(0, 0), (r, 0), (r * 0.62, 0.42), (0, 0.42)], (0, 0, 0), m["satin"], lathe_o)
    motor(n + "_mo", (x + L * 0.5 + 0.15, y, z), r * 0.6, 0.55, m, root, "X", 1)
    for s in (-1, 1):
        ec.box(f"{n}_s{s}", (0.16, r * 1.9, r * 0.8), (x + s * L * 0.18, y, r * 0.45 + 0.05), m["iron"], root, 0.02)
    ec.box(n + "_pl", (L * 1.3, r * 2.2, 0.1), (x + 0.15, y, 0.12), m["iron"], root, 0.02)


def cooler(n, x, y, z, w, d, h, m, root, fans=1):
    """Gruppo di raffreddamento: cassa d'acciaio, griglie, ventole sul tetto."""
    paneled_box(n, (w, d, h), (x, y, z + h / 2), m, root, mat=m["satin"], cols=3, rows=2)
    ec.box(n + "_o", (w + 0.02, 0.04, 0.1), (x, y - d / 2 - 0.01, z + h - 0.1), m["orange"], root, 0.006)
    grille(n + "_g", (x, y - d / 2 - 0.02, z + h * 0.42), w * 0.75, h * 0.5, m, root, slats=6)
    fr = min(w / fans, d) * 0.36
    for k in range(fans):
        xx = x - w / 2 + (k + 0.5) * w / fans
        cyl(f"{n}_w{k}", fr + 0.06, 0.14, (xx, y, z + h + 0.05), m["plain"], root)
        fan(f"{n}_f{k}", (xx, y, z + h + 0.14), fr, m, root, blades=7)


def corner_pipes(n, sx, y0, y1, m, root, x=4.12, z=0.3, k=3):
    for j in range(k):
        pipe_round(f"{n}{j}", [(sx * (x - j * 0.2), y0, 0.1), (sx * (x - j * 0.2), y0, z + 0.06 * j), (sx * (x - j * 0.2), y1, z + 0.06 * j), (sx * (x - j * 0.2), y1, 0.1)], 0.075, m, root, bend=0.15, mat=(m["chrome"], m["copper"], m["pipe"])[j % 3])


def utilities(root, m, f, c, b):
    """Impianti comuni ai lati e davanti al pozzo."""
    for s in (-1, 1):
        corner_pipes(f"cp{s}", s, c - 3.2, c + 3.2, m, root)
        for j in range(4):
            ec.box(f"cs{s}{j}", (0.66, 0.1, 0.3), (s * 3.95, c - 2.4 + j * 1.6, 0.2), m["orange"] if j % 2 else m["iron"], root, 0.015)


def si_a(root, m):
    """pozzo con bracci robotici"""
    f, c, b = silo_base(root, m)
    well(root, m, c); half_door("d1", 1, c, 0.3, m, root); half_door("d2", -1, c, 0.3, m, root)
    utilities(root, m, f, c, b)
    arm("a1", (-2.55, c + 2.75, 0.5), math.radians(-38), [(0, 0.35), (-0.15, 1.1), (0.75, 1.5), (1.15, 1.0)], m, root, 1.35)
    arm("a2", (3.15, c + 1.75, 0.5), math.radians(200), [(0, 0.35), (-0.15, 1.1), (0.75, 1.5), (1.15, 1.0)], m, root, 1.35)
    arm("a3", (-2.6, c - 2.6, 0.5), math.radians(42), [(0, 0.35), (-0.15, 1.1), (0.7, 1.5), (1.1, 1.0)], m, root, 1.35)
    genset("gs", -2.6, f + 1.1, m, root, 2.2, 0.56)
    for k in range(3):
        vessel(f"v{k}", 0.75 + k * 0.95, b - 0.95, 0.08, 0.44, 1.2, m, root, top="nozzle", bands=2, stripe_mat=m["white"] if k == 1 else m["orange"])
    cooler("co", 3.7, b - 1.1, 0.06, 1.1, 1.2, 1.0, m, root)
    drum("dr", (-1.1, b - 0.9, 0.75), 0.5, 2.0, m, root, "X", bands=4, stripe=0.0)
    drum("dq", (-3.2, b - 0.8, 0.6), 0.36, 1.4, m, root, "X", mat=m["alu"], ends=m["white"], bands=2)
    hose("h1", [(-1.5, b - 0.9, 1.2), (-1.5, b - 0.9, 1.75), (-1.5, c + 3.35, 1.75), (-1.5, c + 3.0, 0.5)], 0.2, m, root, bend=0.5, mat=m["graph"])
    hose("h2", [(-1.3, f + 1.1, 1.15), (-1.3, f + 1.1, 1.6), (-0.6, c - 3.3, 1.6), (-0.6, c - 3.1, 0.5)], 0.2, m, root, bend=0.5, mat=m["copper"])
    hose("h3", [(1.6, f + 1.6, 0.4), (1.6, f + 1.6, 1.3), (1.4, c - 3.1, 1.3), (1.4, c - 3.0, 0.5)], 0.17, m, root, bend=0.4, mat=m["graph"])
    tube_wall("pt", (1.9, f + 1.2, 0.05), 0.62, 0.85, 0.5, m["satin"], root); iris("pi", 1.9, f + 1.2, 0.5, 0.62, m, root)   # caricatore del carico utile
    cooler("cf", 3.7, f + 1.5, 0.06, 1.1, 1.2, 1.1, m, root)
    cabinet("cb", 0.3, f + 0.7, 0.06, 0.9, 0.44, 0.8, m, root)
    cabinet("cc", 3.55, f + 0.55, 0.06, 0.8, 0.36, 0.6, m, root, lamp=False)
    manifold("mf", -0.9, f + 0.5, 1.3, m, root, 5)
    fill_silo(root, m, f, c, b, [(-4.3, -0.9, f, f + 2.0), (-0.3, 0.9, f, f + 1.1), (0.9, 2.95, f, f + 2.25), (3.0, 4.4, f, f + 2.3), (-4.3, 4.4, b - 1.6, b),
                                 (-3.2, -1.9, c + 2.1, c + 3.4), (-3.3, -1.9, c - 3.3, c - 2.0), (2.5, 3.8, c + 1.1, c + 2.4), (-1.8, -1.2, c + 3, b)], 11)


def si_b(root, m):
    """torre di servizio"""
    f, c, b = silo_base(root, m)
    well(root, m, c); half_door("d1", 1, c, 0.3, m, root); half_door("d2", -1, c, 0.3, m, root)
    utilities(root, m, f, c, b)
    tx, ty, H = 0.0, b - 1.1, 2.7                                                    # torre dietro il pozzo
    ec.box("tb", (2.2, 1.9, 0.3), (tx, ty, 0.2), m["satin"], root, 0.03)
    lattice("tw", tx, ty, 0.35, H, 1.4, m, root, mat=m["plain"], n=6, w1=1.2)
    for k, z in enumerate((1.1, 1.9)):
        catwalk(f"ck{k}", tx - 0.95, tx + 0.95, ty - 0.95, ty + 0.75, z, m, root, rail_sides="SEW")
    cyl("te", 0.3, H - 0.4, (tx + 0.1, ty + 0.1, H / 2 + 0.2), m["satin"], root)
    for k in range(6):
        ring(f"tr{k}", (tx + 0.1, ty + 0.1, 0.6 + k * 0.4), 0.33, 0.07, m["orange"] if k % 2 else m["iron"], root)
    ec.box("th", (1.5, 1.4, 0.3), (tx, ty, H + 0.1), m["satin"], root, 0.04); ec.box("tho", (1.52, 0.08, 0.12), (tx, ty - 0.7, H + 0.12), m["orange"], root, 0.01)
    fan("tf", (tx, ty, H + 0.32), 0.4, m, root, blades=7); antenna("an", tx + 0.6, ty + 0.5, H + 0.2, 0.8, m, root)
    for k, (s, z) in enumerate(((-1, 1.9), (1, 1.2))):                                # bracci ombelicali sopra il bordo
        y1 = c + 1.6
        for o in (-0.14, 0.14):
            tube(f"ub{k}{o}", (s * 0.75 + o, ty - 0.7, z), (s * 0.75 + o, y1, z), 0.06, m["plain"], root, v=10)
            tube(f"uc{k}{o}", (s * 0.75 + o, ty - 0.7, z + 0.3), (s * 0.75 + o, y1, z + 0.1), 0.04, m["plain"], root, v=10)
        for j in range(6):
            yy = ty - 0.8 + (y1 - ty + 0.8) * j / 5
            ec.box(f"ux{k}{j}", (0.36, 0.06, 0.24), (s * 0.75, yy, z + 0.1), m["orange"] if j % 2 else m["white"], root, 0.01)
        ec.box(f"uh{k}", (0.5, 0.35, 0.4), (s * 0.75, y1 - 0.1, z), m["iron"], root, 0.04); ring(f"ug{k}", (s * 0.75, y1 - 0.3, z), 0.14, 0.1, m["chrome"], root, "Y")
        hose(f"uu{k}", [(s * 0.75, ty - 0.8, z - 0.15), (s * 0.75, (ty + y1) / 2, z - 0.4), (s * 0.75, y1, z - 0.12)], 0.07, m, root, bend=0.6)
    for s in (-1, 1):                                                                # sfere del propellente
        C = (s * 2.7, b - 1.25, 1.2)
        ring(f"sb{s}", (C[0], C[1], 0.15), 0.98, 0.14, m["iron"], root)
        for k in range(8):
            px, py, a = seg(k, 8, 0.88, C[0], C[1], PI / 8); cyl(f"sl{s}{k}", 0.08, 1.05, (px, py, 0.62), m["white"], root, v=14)
        sphere(f"ss{s}", 0.95, C, m["satin"], root); torus(f"se{s}", 0.96, 0.06, C, m["iron"], root)
        ring(f"so{s}", (C[0], C[1], C[2] + 0.48), 0.86, 0.12, m["orange"], root, v=56)
        ring_walk(f"sw{s}", C[0], C[1], C[2] + 0.86, 0.2, 0.52, m, root)
        pipe_round(f"sp{s}", [(C[0] - s * 0.9, C[1] - 0.3, 0.5), (s * 1.35, C[1] - 0.3, 0.5), (s * 1.35, c + 3.3, 0.5)], 0.13, m, root, bend=0.25, mat=m["chrome"])
    for s in (-1, 1):
        cooler(f"cf{s}", s * 3.45, f + 1.4, 0.06, 1.5, 1.4, 1.0, m, root, fans=1)
        for k in range(2):
            drum(f"dr{s}{k}", (s * (1.35 + 0.62 * k), f + 1.35, 0.5), 0.27, 1.6, m, root, "Y", mat=m["alu"] if k else m["satin"], bands=2, ends=m["white"] if k else m["orange"])
        hose(f"hs{s}", [(s * 1.35, f + 2.0, 0.75), (s * 1.35, f + 2.0, 1.2), (s * 1.35, c - 3.1, 1.2), (s * 1.35, c - 3.05, 0.5)], 0.14, m, root, bend=0.3, mat=m["copper"])
    cabinet("cb", 0, f + 0.8, 0.06, 1.1, 0.5, 0.9, m, root); cabinet("cc", 0, f + 1.9, 0.06, 1.0, 0.4, 0.6, m, root, lamp=False)
    manifold("mf", 0, f + 0.36, 1.2, m, root, 5)
    fill_silo(root, m, f, c, b, [(-4.3, -2.6, f, f + 2.2), (2.6, 4.3, f, f + 2.2), (-2.35, -1.0, f, f + 2.3), (1.0, 2.35, f, f + 2.3), (-0.7, 0.7, f, f + 2.2), (-1.5, 1.5, c + 3, b), (-3.8, -1.6, b - 2.35, b), (1.6, 3.8, b - 2.35, b)], 12)


def si_c(root, m):
    """bunker ottagonale a petali"""
    f, c, b = silo_base(root, m)
    well(root, m, c, PI / 8, 8)
    n = 8
    for k in range(n):                                                               # petali triangolari leggermente a cupola
        a0, a1 = 2 * PI * k / n + PI / 8 + 0.012, 2 * PI * (k + 1) / n + PI / 8 - 0.012
        am = (a0 + a1) / 2
        P = [(math.cos(am) * 0.5, math.sin(am) * 0.5, 0.82)] if False else [(math.cos(a0) * 0.45, math.sin(a0) * 0.45, 0.8), (math.cos(a1) * 0.45, math.sin(a1) * 0.45, 0.8), (math.cos(a1) * R, math.sin(a1) * R, 0.38), (math.cos(a0) * R, math.sin(a0) * R, 0.38)]
        hi = [(x, c + y, z) for x, y, z in P]; lo = [(x, y, z - 0.14) for x, y, z in hi]
        mesh_obj(f"pe{k}", hi + lo, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], m["satin"] if k % 2 else m["alu"], root)
        rr = R * math.cos(PI / 8)
        e = pivot(root, (math.cos(am) * 1.75, c + math.sin(am) * 1.75, 0.64), (0, math.atan2(0.42, rr - 0.42), am))
        ec.box(f"pr{k}", (2.1, 0.16, 0.1), (0, 0, 0.0), m["iron"], e, 0.02)
        for q in (-1, 1):
            ec.box(f"pt{k}{q}", (1.3, 0.08, 0.07), (0.3, q * 0.42, 0.0), m["plain"], e, 0.015)
        ec.box(f"ph{k}", (0.34, 1.7, 0.05), (0.78, 0, 0.0), m["hzb"], e, 0.008)
        rivets(f"pv{k}", (-0.95, 0, 0.07), (0.95, 0, 0.07), 10, m, e, 0.07)
        hx, hy = math.cos(am) * (rr + 0.14), math.sin(am) * (rr + 0.14)                  # cerniera e pistone di apertura
        h = pivot(root, (hx, c + hy, 0.6), (0, 0, am))
        ec.box(f"hg{k}", (0.4, 0.7, 0.24), (0.08, 0, 0.06), m["iron"], h, 0.03); ring(f"hc{k}", (-0.04, 0, 0.16), 0.11, 0.9, m["chrome"], h, "Y", 24)
        ec.box(f"ho{k}", (0.22, 0.42, 0.12), (0.16, 0, 0.2), m["orange"] if k % 2 else m["white"], h, 0.02)
    ring("cc", (0, c, 0.82), 0.5, 0.12, m["iron"], root); bolts_ring("cb", (0, c, 0.89), 0.43, 12, m, root, size=0.07); ring("co", (0, c, 0.9), 0.3, 0.08, m["orange"], root); ring("cl", (0, c, 0.95), 0.14, 0.06, m["red"], root)
    utilities(root, m, f, c, b)
    for sx in (-1, 1):
        for sy in (-1, 1):                                                           # quattro torri d'angolo
            X, Y = sx * 3.3, (b - 1.35 if sy > 0 else f + 1.35)
            lathe(f"q{sx}{sy}", [(0, 0), (1.0, 0), (1.0, 0.4), (0.85, 0.6), (0.85, 1.05), (0.7, 1.2), (0, 1.2)], (X, Y, 0.06), m["satin"], root, 8, phase=PI / 8)
            for k in range(8):
                px, py, a = seg(k, 8, 0.93, X, Y); ec.box(f"qp{sx}{sy}{k}", (0.06, 0.56, 0.26), (px, py, 0.3), m["white"] if k % 2 else m["iron"], root, 0.015, rotation=(0, 0, a))
                px, py, a = seg(k, 8, 0.79, X, Y); ec.box(f"qg{sx}{sy}{k}", (0.05, 0.44, 0.24), (px, py, 0.88), m["graph"], root, 0.01, rotation=(0, 0, a))
            ring(f"qo{sx}{sy}", (X, Y, 1.25), 0.7, 0.07, m["orange"], root); ring(f"qr{sx}{sy}", (X, Y, 1.31), 0.64, 0.07, m["iron"], root)
            fan(f"qf{sx}{sy}", (X, Y, 1.42), 0.5, m, root, blades=8)
            hose(f"qh{sx}{sy}", [(X - sx * 0.9, Y, 0.4), (sx * 1.7, Y, 0.4), (sx * 1.7, c + sy * 3.0, 0.4)], 0.17, m, root, bend=0.5, mat=m["copper"] if sx > 0 else m["graph"])
    for k in range(3):
        x = -0.95 + k * 0.95
        vessel(f"v{k}", x, b - 0.85, 0.08, 0.42, 1.0, m, root, top="nozzle", bands=2, stripe_mat=m["white"] if k == 1 else m["orange"])
    paneled_box("cr", (2.2, 1.0, 0.75), (0, f + 1.35, 0.44), m, root, mat=m["satin"], cols=5, rows=1)     # sala di controllo
    ec.box("cw", (2.0, 0.04, 0.2), (0, f + 0.83, 0.58), m["hmi"], root, 0.005)
    for k in range(6):
        ec.box(f"cx{k}", (0.05, 0.05, 0.24), (-1.0 + k * 0.4, f + 0.82, 0.58), m["iron"], root, 0.006)
    ec.box("ct", (2.3, 1.1, 0.08), (0, f + 1.35, 0.85), m["plain"], root, 0.02); ec.box("cto", (2.31, 0.1, 0.085), (0, f + 0.84, 0.85), m["orange"], root, 0.01)
    grille("cg", (-0.5, f + 1.4, 0.9), 0.8, 0.6, m, root, face="U", slats=6); antenna("an", 0.9, f + 1.6, 0.88, 1.0, m, root); status_lamp("sl", (0.4, f + 1.2, 0.88), m, root)
    manifold("mf", 0, f + 0.4, 1.8, m, root, 7)
    fill_silo(root, m, f, c, b, [(sx * 3.3 - 1.15, sx * 3.3 + 1.15, yy - 1.15, yy + 1.15) for sx in (-1, 1) for yy in (f + 1.35, b - 1.35)] +
              [(-1.45, 1.45, b - 1.4, b), (-1.3, 1.3, f, f + 2.0), (-2.4, -1.45, b - 1.7, b - 1.0), (1.45, 2.4, b - 1.7, b - 1.0), (-2.4, -1.45, f + 1.0, f + 1.7), (1.45, 2.4, f + 1.0, f + 1.7),
               (-1.95, -1.45, c + 3, b), (1.45, 1.95, c + 3, b), (-1.95, -1.45, f, c - 3), (1.45, 1.95, f, c - 3)], 13)


# ------------------------------------------------------------------ piattaforma di atterraggio 8x8
def pad_base(root, m):
    f, c, b = start(root, m, 8, 8)
    for i in range(8):
        for j in range(13):
            ec.box(f"fp{i}{j}", (0.84, 0.74, 0.04), (-3.22 + i * 0.92, f + 0.75 + j * 0.82, 0.075), (m["iron"], m["deck"])[(i + j) % 2], root, 0.01)
    return f, c, b


def letter_h(n, x, y, z, s, mat, root):
    for q in (-1, 1):
        ec.box(f"{n}{q}", (0.2 * s, 1.3 * s, 0.02), (x + q * 0.4 * s, y, z), mat, root, 0)
    ec.box(n + "b", (0.6 * s, 0.22 * s, 0.02), (x, y, z), mat, root, 0)


def crate(n, x, y, z, m, root, mat, s=0.6):
    ec.box(n, (s, s, s * 0.8), (x, y, z + s * 0.4), mat, root, 0.03)
    for q in (-1, 1):
        ec.box(f"{n}b{q}", (0.07, s + 0.03, s * 0.8 + 0.03), (x + q * s * 0.3, y, z + s * 0.4), m["iron"], root, 0.01)


def tower(n, x, y, m, root, h=1.6):
    """Torre di controllo: fusto, cabina vetrata, tetto con antenna."""
    lathe(n, [(0, 0), (0.75, 0), (0.75, 0.3), (0.5, 0.55), (0.46, h), (0, h)], (x, y, 0.06), m["satin"], root, 8, phase=PI / 8)
    ring(n + "_o", (x, y, h * 0.7), 0.5, 0.14, m["orange"], root)
    lathe(n + "_c", [(0, 0), (0.5, 0), (0.85, 0.16), (0, 0.16)], (x, y, h), m["iron"], root, 8, phase=PI / 8)
    lathe(n + "_g", [(0.78, 0), (0.92, 0.42)], (x, y, h + 0.16), m["hmi"], root, 8, phase=PI / 8)
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 8
        tube(f"{n}_m{k}", (x + math.cos(a) * 0.79, y + math.sin(a) * 0.79, h + 0.14), (x + math.cos(a) * 0.93, y + math.sin(a) * 0.93, h + 0.6), 0.045, m["plain"], root, v=8)
    lathe(n + "_r", [(0, 0), (1.0, 0), (1.0, 0.08), (0.8, 0.18), (0, 0.18)], (x, y, h + 0.58), m["iron"], root, 8, phase=PI / 8)
    ring(n + "_rr", (x, y, h + 0.79), 0.5, 0.06, m["white"], root); fan(n + "_rf", (x - 0.1, y - 0.1, h + 0.86), 0.28, m, root)
    antenna(n + "_a", x + 0.5, y + 0.35, h + 0.7, 0.9, m, root)


def pd_a(root, m):
    """piazzola rialzata"""
    f, c, b = pad_base(root, m)
    x, y, r, z = 0.75, c + 1.5, 2.75, 0.75
    lathe("pl", [(0, 0), (r - 0.4, 0), (r - 0.15, z - 0.2), (r, z - 0.15), (r, z), (0, z)], (x, y, 0.06), m["satin"], root)
    for k in range(20):
        px, py, a = seg(k, 20, r - 0.1, x, y); ec.box(f"ps{k}", (0.3, 0.14, z - 0.12), (px, py, z / 2), m["iron"] if k % 2 else m["plain"], root, 0.02, rotation=(0, 0, a))
    zt = z + 0.065
    ring("p1", (x, y, zt), r - 0.03, 0.04, m["deck"], root, v=72)
    for q, w, mt in ((r - 0.3, 0.16, "orange"), (1.55, 0.14, "white")):
        tube_wall(f"pr{q}", (x, y, zt + 0.0), q - w / 2, q + w / 2, 0.04, m[mt], root)
    letter_h("H", x, y, zt + 0.035, 0.95, m["white"], root)
    for k in range(12):
        px, py, a = seg(k, 12, 2.0, x, y, PI / 12); ec.box(f"rd{k}", (0.6, 0.06, 0.03), (px, py, zt + 0.025), m["iron"], root, 0, rotation=(0, 0, a))
    for k in range(16):
        px, py, a = seg(k, 16, r - 0.1, x, y); ring(f"pl{k}", (px, py, zt + 0.06), 0.07, 0.1, m["warm"] if k % 2 else m["cyan"], root, v=14)
    bolts_ring("pb", (x, y, zt + 0.02), r - 0.5, 48, m, root, size=0.06)
    tower("tw", -3.0, b - 1.3, m, root)
    cooler("c1", -3.15, c + 1.6, 0.06, 1.3, 1.4, 0.8, m, root)
    for k in range(3):
        drum(f"dr{k}", (-3.1, c - 0.2 - k * 0.72, 0.5), 0.3, 1.3, m, root, "X", mat=(m["satin"], m["alu"], m["satin"])[k], bands=2, ends=(m["orange"], m["white"], m["orange"])[k])
    paneled_box("wh", (4.6, 1.7, 0.95), (1.4, f + 1.5, 0.54), m, root, mat=m["satin"], cols=8, rows=2)    # magazzino con tre portoni
    ec.box("wt", (4.7, 1.8, 0.08), (1.4, f + 1.5, 1.05), m["iron"], root, 0.02); ec.box("wo", (4.71, 0.1, 0.085), (1.4, f + 0.65, 1.05), m["orange"], root, 0.01)
    for k in range(3):
        xx = -0.1 + k * 1.5
        ec.box(f"wd{k}", (1.0, 0.06, 0.7), (xx, f + 0.63, 0.44), m["iron"], root, 0.015)
        for j in range(6):
            ec.box(f"we{k}{j}", (0.86, 0.04, 0.085), (xx, f + 0.59, 0.16 + j * 0.105), m["alu"] if j % 2 else m["plain"], root, 0.01)
        ec.box(f"wh{k}", (1.0, 0.4, 0.04), (xx, f + 0.4, 0.1), m["hzb"], root, 0.004)
        (fan(f"wf{k}", (xx, f + 1.7, 1.17), 0.36, m, root, blades=7) if k != 1 else grille("wg", (xx, f + 1.65, 1.1), 0.9, 0.9, m, root, face="U", slats=8))
    prism_x("rp", [(-0.9, 0), (0.5, 0), (0.5, z)], 1.1, m["iron"], root, (x, y - r - 0.15, 0.06))
    cabinet("cb", -2.4, f + 0.65, 0.06, 0.8, 0.42, 0.75, m, root); manifold("mf", -3.3, f + 1.3, 0.9, m, root, 4)
    crate("k1", -1.5, f + 1.6, 0.08, m, root, m["orange"]); crate("k2", -1.5, f + 2.35, 0.08, m, root, m["white"]); crate("k3", -2.2, f + 2.2, 0.08, m, root, m["alu"])
    greeble("gr", -3.6, 3.6, f + 0.9, b - 0.25, m, root, off([(x, y, r + 0.2), (-3.0, b - 1.3, 0.95)], [(-1.0, 3.8, f, f + 2.45), (-4, -2.4, c - 2.0, c + 2.35), (x - 0.6, x + 0.6, f, y), (-3.9, -1.1, f, f + 1.6), (-2.6, -1.1, f, f + 2.8)]), 21, 0.5)


def funnel(n, x, y, r, h, m, root):
    """Pozzo di raccolta profondo: parete esterna, interno scuro con costole e anelli, cordolo."""
    lathe(n, [(r * 0.8, -0.0), (r + 0.3, 0.0), (r + 0.3, h), (r, h), (r * 0.82, 0.04)], (x, y, 0.06), m["satin"], root, closed=True)
    ring(n + "_bt", (x, y, 0.1), r * 0.84, 0.02, m["void"], root)
    for t in (0.3, 0.62):
        torus(f"{n}_i{t}", r * (0.82 + 0.18 * t) - 0.02, 0.05, (x, y, 0.06 + h * t), m["copper"] if t < 0.5 else m["pipe"], root)
    for k in range(18):
        a = 2 * PI * k / 18
        tube(f"{n}_v{k}", (x + math.cos(a) * r * 0.82, y + math.sin(a) * r * 0.82, 0.1), (x + math.cos(a) * (r - 0.01), y + math.sin(a) * (r - 0.01), h), 0.045, m["iron"], root, v=8)
        ec.box(f"{n}_x{k}", (0.1, 0.16, h), (x + math.cos(a) * (r + 0.32), y + math.sin(a) * (r + 0.32), h / 2 + 0.06), m["iron"] if k % 3 else m["orange"], root, 0.015, rotation=(0, 0, a))
    tube_wall(n + "_r", (x, y, h + 0.04), r - 0.02, r + 0.36, 0.1, m["iron"], root)
    tube_wall(n + "_o", (x, y, h + 0.1), r + 0.02, r + 0.12, 0.06, m["orange"], root)
    bolts_ring(n + "_b", (x, y, h + 0.15), r + 0.23, int(r * 22), m, root, size=0.07)
    for k in range(8):
        px, py, a = seg(k, 8, r + 0.23, x, y, PI / 8); ring(f"{n}_l{k}", (px, py, h + 0.2), 0.07, 0.1, m["warm"], root, v=14)


def pd_b(root, m):
    """due pozzi di raccolta"""
    f, c, b = pad_base(root, m)
    funnel("w1", 1.55, b - 2.5, 1.85, 1.3, m, root)
    funnel("w2", -1.75, c - 1.3, 1.15, 0.9, m, root)
    arm("a1", (-3.3, c - 2.9, 0.06), math.radians(50), [(0, 0.35), (-0.1, 1.2), (0.9, 1.6), (1.5, 1.25)], m, root, 1.2)
    paneled_box("bl", (2.6, 2.6, 1.1), (-2.3, b - 1.9, 0.6), m, root, mat=m["satin"], cols=5, rows=2)
    ec.box("bt", (2.7, 2.7, 0.08), (-2.3, b - 1.9, 1.19), m["iron"], root, 0.02); ec.box("bo", (2.71, 0.1, 0.085), (-2.3, b - 3.22, 1.19), m["orange"], root, 0.01)
    for k, (dx, dy) in enumerate(((-0.6, 0.6), (0.6, 0.6))):
        cyl(f"bw{k}", 0.5, 0.16, (-2.3 + dx, b - 1.9 + dy, 1.28), m["plain"], root); fan(f"bf{k}", (-2.3 + dx, b - 1.9 + dy, 1.38), 0.42, m, root, blades=7)
    drum("bd", (-2.3, b - 2.55, 1.55), 0.28, 1.8, m, root, "X", bands=3, stripe=0.0, z0=1.22)
    antenna("an", -3.4, b - 0.8, 1.2, 1.2, m, root)
    ec.box("cw", (2.2, 0.04, 0.24), (-2.3, b - 3.23, 0.82), m["hmi"], root, 0.005)
    lathe("dp", [(0, 0), (0.62, 0), (0.62, 0.3), (0.42, 0.5), (0.36, 0.95), (0, 0.95)], (2.95, c - 1.35, 0.06), m["satin"], root, 12)
    ring("dr", (2.95, c - 1.35, 0.85), 0.4, 0.12, m["orange"], root)
    dish("di", pivot(root, (2.95, c - 1.35, 1.3), (math.radians(38), 0, math.radians(-30))), 0.95, 0.3, m)
    for k in range(3):
        drum(f"d{k}", (0.75 + k * 0.0, c - 0.9 - k * 0.75, 0.5), 0.3, 1.5, m, root, "X", mat=(m["satin"], m["alu"], m["satin"])[k], bands=2, ends=(m["orange"], m["white"], m["orange"])[k])
    paneled_box("cn", (2.5, 1.3, 0.7), (2.4, f + 1.4, 0.42), m, root, mat=m["satin"], cols=4, rows=1)
    prism_x("cp", [(-0.65, 0), (0.65, 0), (0.65, 0.4), (0.0, 0.4)], 2.4, m["white"], root, (2.4, f + 1.4, 0.78))
    e = pivot(root, (2.4, f + 1.07, 0.99), (-1.02 + 0.0, 0, 0))
    for k in range(4):
        ec.box(f"cs{k}", (0.42, 0.02, 0.4), (-0.84 + k * 0.56, 0, 0), m["hmi"] if k != 2 else m["green"], e, 0.004)
    hose("h1", [(-0.5, c - 1.3, 0.5), (-0.1, c - 1.3, 0.5), (-0.1, c + 1.0, 0.5), (0.1, b - 3.8, 0.5)], 0.16, m, root, bend=0.4, mat=m["copper"])
    hose("h2", [(-1.0, b - 1.4, 0.9), (-0.6, b - 1.4, 0.9)], 0.18, m, root)
    cooler("co", -0.35, f + 1.15, 0.06, 1.2, 1.1, 0.75, m, root); cabinet("cb", -1.55, f + 0.7, 0.06, 0.8, 0.42, 0.75, m, root)
    manifold("mf", -2.7, f + 0.5, 1.2, m, root, 5); skid("sk", 3.2, c + 0.1, 1, m, root, 1.2)
    bundle("bu", [(3.75, f + 0.6, 0.2), (3.75, f + 0.6, 0.5), (3.75, c + 1.0, 0.5), (3.75, c + 1.0, 0.2)], 2, 0.08, m, root, off=(-0.2, 0, 0.04))
    greeble("gr", -3.6, 3.4, f + 0.9, b - 0.25, m, root, off([(1.55, b - 2.5, 2.35), (-1.75, c - 1.3, 1.65), (2.95, c - 1.35, 0.8), (-3.3, c - 2.9, 0.5)],
            [(-3.8, -0.9, b - 3.3, b), (-0.1, 1.6, c - 2.8, c - 0.5), (1.0, 3.8, f, f + 2.15), (-1.05, 0.35, f, f + 1.8), (-2.0, -1.1, f, f + 1.0), (2.7, 3.8, c - 0.3, c + 0.4), (-0.35, 0.15, c - 1.5, b - 3.5)]), 22, 0.5)
    for k in range(4):
        jbox(f"tj{k}", (-3.3 + k * 0.42, b - 3.0, 1.32), m, root, size=(0.3, 0.26, 0.18), mat=m["white"] if k % 2 else m["alu"])


def pd_c(root, m):
    """baia con carroponte"""
    f, c, b = pad_base(root, m)
    X0, X1, Y0, Y1 = -2.75, 2.75, c - 1.9, b - 1.0
    ym, D = (Y0 + Y1) / 2, Y1 - Y0
    ec.box("pd", (X1 - X0, D, 0.3), (0, ym, 0.2), m["satin"], root, 0.03); ec.box("pt", (X1 - X0 - 0.3, D - 0.3, 0.04), (0, ym, 0.36), m["deck"], root, 0.01)
    for s in (-1, 1):
        ec.box(f"ph{s}", (0.2, D - 0.3, 0.05), (s * 2.5, ym, 0.365), m["hzb"], root, 0); ec.box(f"pg{s}", (X1 - X0 - 0.3, 0.2, 0.05), (0, ym + s * (D / 2 - 0.25), 0.365), m["hzb"], root, 0)
        for j in range(7):
            ring(f"pl{s}{j}", (s * 2.68, Y0 + 0.3 + j * (D - 0.6) / 6, 0.4), 0.07, 0.1, m["warm"] if j % 2 else m["cyan"], root, v=14)
    tube_wall("t1", (0, ym, 0.36), 1.65, 1.82, 0.045, m["white"], root); tube_wall("t2", (0, ym, 0.36), 0.95, 1.05, 0.045, m["orange"], root)
    letter_h("H", 0, ym, 0.39, 0.75, m["white"], root)
    for k in range(8):
        px, py, a = seg(k, 8, 2.1, 0, ym); ec.box(f"tr{k}", (0.35, 0.1, 0.03), (px, py, 0.39), m["white"], root, 0, rotation=(0, 0, a))
    zr = 1.7                                                                         # vie di corsa e carroponte
    for s in (-1, 1):
        for j in range(4):
            yy = Y0 + 0.2 + j * (D - 0.4) / 3
            ec.box(f"cl{s}{j}", (0.22, 0.22, zr), (s * 3.15, yy, zr / 2 + 0.05), m["plain"], root, 0.02); ec.box(f"cb{s}{j}", (0.46, 0.46, 0.14), (s * 3.15, yy, 0.14), m["iron"], root, 0.02)
            ec.box(f"co{s}{j}", (0.24, 0.24, 0.2), (s * 3.15, yy, zr * 0.7), m["orange"], root, 0.015)
        ec.box(f"rb{s}", (0.3, D + 0.2, 0.18), (s * 3.15, ym, zr + 0.1), m["satin"], root, 0.02); ec.box(f"rr{s}", (0.08, D + 0.1, 0.07), (s * 3.15, ym, zr + 0.22), m["chrome"], root, 0.01)
    yb = Y1 - 1.1
    for o in (-0.24, 0.24):
        ec.box(f"gb{o}", (6.5, 0.14, 0.28), (0, yb + o, zr + 0.42), m["orange"] if o < 0 else m["satin"], root, 0.02)
        rivets(f"gr{o}", (-3.0, yb + o - 0.075, zr + 0.42), (3.0, yb + o - 0.075, zr + 0.42), 26, m, root, 0.055)
    for s in (-1, 1):
        ec.box(f"ge{s}", (0.34, 0.9, 0.22), (s * 3.15, yb, zr + 0.32), m["iron"], root, 0.03)
    ec.box("tr", (0.9, 0.75, 0.34), (0.9, yb, zr + 0.7), m["alu"], root, 0.04); motor("tm", (0.9, yb - 0.05, zr + 1.0), 0.17, 0.5, m, root, "X", 1)
    for o in (-0.2, 0.2):
        cyl(f"tc{o}", 0.02, 0.75, (0.9 + o, yb - 0.45, zr + 0.2), m["chrome"], root, v=8)
    ec.box("ts", (0.7, 0.5, 0.1), (0.9, yb - 0.45, zr - 0.2), m["yellow"], root, 0.015); crate("tk", 0.9, yb - 0.45, zr - 0.75, m, root, m["white"], 0.62)
    paneled_box("wh", (3.2, 1.5, 0.95), (-1.9, f + 1.5, 0.54), m, root, mat=m["satin"], cols=6, rows=2)
    ec.box("wt", (3.3, 1.6, 0.08), (-1.9, f + 1.5, 1.05), m["iron"], root, 0.02); ec.box("wo", (3.31, 0.1, 0.085), (-1.9, f + 0.74, 1.05), m["orange"], root, 0.01)
    for k in range(2):
        xx = -2.65 + k * 1.5
        ec.box(f"wd{k}", (1.05, 0.06, 0.7), (xx, f + 0.73, 0.44), m["iron"], root, 0.015)
        for j in range(6):
            ec.box(f"we{k}{j}", (0.9, 0.04, 0.085), (xx, f + 0.69, 0.16 + j * 0.105), m["alu"] if j % 2 else m["plain"], root, 0.01)
        fan(f"wf{k}", (xx, f + 1.65, 1.17), 0.36, m, root, blades=7)
    grille("wg", (-1.9, f + 1.65, 1.1), 0.5, 0.9, m, root, face="U", slats=8)
    tower("tw", 3.0, f + 1.35, m, root, 1.3)
    for k, (i, j, q) in enumerate(((0, 0, "orange"), (1, 0, "alu"), (0, 1, "white"), (1, 1, "satin"), (2, 0, "white"), (0, 2, "alu"))):
        crate(f"k{k}", 0.3 + i * 0.7, f + 0.8 + j * 0.75, 0.08, m, root, m[q])
    for s in (-1, 1):
        corner_pipes(f"cp{s}", s, c - 2.2, b - 0.6, m, root, x=3.78, z=0.3, k=2)
    drum("d1", (-1.8, b - 0.5, 0.45), 0.28, 1.6, m, root, "X", bands=2); drum("d2", (1.8, b - 0.5, 0.45), 0.28, 1.6, m, root, "X", bands=2, ends=m["white"])
    cabinet("cbn", 1.65, f + 2.9, 0.06, 0.7, 0.36, 0.6, m, root)
    greeble("gr", -3.6, 3.6, f + 0.9, Y0 - 0.1, m, root, off([(3.0, f + 1.35, 0.95)], [(-3.6, -0.15, f, f + 2.4), (-0.1, 0.65, f, f + 2.7), (0.6, 2.1, f, f + 2.0), (1.2, 2.1, f + 2.6, f + 3.2)]), 23, 0.5)


V = {
    "roboport": ([("A", rp_a), ("B", rp_b), ("C", rp_c)], (8, 9), (0.9, -0.9), 1.1),
    "rocket-silo": ([("A", si_a), ("B", si_b), ("C", si_c)], (13, 16), (1.0, -1.5), 0.6),
    "cargo-landing-pad": ([("A", pd_a), ("B", pd_b), ("C", pd_c)], (12, 15), (1.0, -1.5), 0.6),
}
if __name__ == "__main__":
    vs, fr, sh, bh = V[ENT]
    run_metal(OUT, ENT, vs, fr, sh, bh)
