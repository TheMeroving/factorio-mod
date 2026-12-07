"""Lotto 2, macchine medie e piccole.  blender -b -P medie.py -- OUT entita [LETTERE]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit2 import *  # noqa

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT, ENT = ARGS[:2]
os.makedirs(OUT, exist_ok=True)


# ------------------------------------------------------------------ forno in acciaio 2x2
def sf_a(root, m):
    """altoforno"""
    f, c, b = start(root, m, 2, 2)
    x, y = -0.16, c + 0.28
    lathe("sh", [(0, 0), (0.74, 0), (0.74, 0.5), (0.8, 0.62), (0.48, 1.55), (0.48, 1.7), (0, 1.7)], (x, y, 0.06), m["satin"], root)
    for k, (z, r) in enumerate(((0.1, 0.78), (0.5, 0.78), (0.66, 0.83), (0.95, 0.72), (1.22, 0.63), (1.5, 0.53))):
        ring(f"h{k}", (x, y, z + 0.04), r, 0.055, m["iron"], root)
        bolts_ring(f"hb{k}", (x, y, z + 0.04), r, 22, m, root, size=0.035)
    ring("oz", (x, y, 1.66), 0.51, 0.14, m["orange"], root)
    ring("tp", (x, y, 1.79), 0.56, 0.06, m["iron"], root)
    lathe("bell", [(0.3, 0), (0.3, 0.08), (0.1, 0.22), (0, 0.22)], (x, y, 1.8), m["chrome"], root, 40)
    bolts_ring("tb", (x, y, 1.83), 0.48, 14, m, root, size=0.04)
    torus("bus", 0.9, 0.075, (x, y, 0.52), m["pipe"], root)                           # anello del vento caldo
    for k in range(7):
        px, py, a = seg(k, 12, 0.9, x, y, PI + 0.05)
        tube(f"tu{k}", (px, py, 0.5), (x + math.cos(a) * 0.72, y + math.sin(a) * 0.72, 0.3), 0.04, m["copper"], root, v=12)
    # gas di testa verso il filtro a destra
    pipe_round("dc", [(x + 0.3, y, 1.62), (0.72, y, 1.62), (0.72, y, 1.0)], 0.1, m, root, bend=0.22, mat=m["chrome"])
    lathe("cy", [(0, 0), (0.07, 0), (0.2, 0.28), (0.2, 0.75), (0.12, 0.88), (0, 0.88)], (0.72, y, 0.22), m["alu"], root, 36)
    ring("cyo", (0.72, y, 0.78), 0.21, 0.1, m["white"], root)
    for s in (-1, 1):
        tube(f"cl{s}", (0.72 + s * 0.17, y - 0.1, 0.06), (0.72 + s * 0.17, y - 0.1, 0.6), 0.025, m["iron"], root, v=8)
    ec.box("he", (0.92, 0.5, 0.5), (x, f + 0.5, 0.3), m["satin"], root, 0.04)
    ec.box("he2", (0.98, 0.54, 0.06), (x, f + 0.5, 0.56), m["iron"], root, 0.015)
    mouth("mo", x, f + 0.24, 0.3, 0.52, 0.24, m, root, bars=4)
    motor("bl", (0.68, f + 0.42, 0.28), 0.17, 0.36, m, root, "Y", -1)
    pipe_round("bp", [(0.68, f + 0.7, 0.3), (0.68, f + 1.05, 0.3), (0.5, f + 1.05, 0.5)], 0.07, m, root)


def sf_b(root, m):
    """camera corazzata"""
    f, c, b = start(root, m, 2, 2)
    fy = f + 0.28
    paneled_box("bx", (1.66, 1.9, 0.86), (0, fy + 0.95, 0.5), m, root, mat=m["satin"], cols=3, rows=2)
    prism_x("hd", [(-0.95, 0), (-0.55, 0.36), (0.75, 0.36), (0.95, 0)], 1.5, m["iron"], root, (0, fy + 0.95, 0.93))
    ec.box("pl", (0.72, 0.9, 0.05), (-0.3, fy + 1.05, 1.31), m["alu"], root, 0.012)
    mouth("mo", -0.1, fy - 0.02, 0.42, 0.78, 0.34, m, root, bars=5)
    ec.box("ob", (1.6, 0.05, 0.1), (0, fy - 0.02, 0.83), m["orange"], root, 0.01)
    rivets("or", (-0.76, fy - 0.05, 0.83), (0.76, fy - 0.05, 0.83), 14, m, root, 0.035)
    for s in (-1, 1):
        prism_x(f"bu{s}", [(-0.16, 0), (0.1, 0), (0.1, 0.8), (-0.02, 0.8)], 0.12, m["iron"], root, (s * 0.8, fy - 0.02, 0.06))
    stack("ch", 0.58, fy + 1.35, 0.95, 0.2, 1.15, m, root)
    ring("chb", (0.58, fy + 1.35, 1.32), 0.3, 0.1, m["iron"], root)
    for k in range(3):
        xx = -0.62 + k * 0.2
        pipe_round(f"tp{k}", [(xx, fy + 0.3, 0.95), (xx, fy + 0.3, 1.42), (xx, fy + 1.55, 1.42), (xx, fy + 1.55, 1.1)], 0.065, m, root, bend=0.16, mat=(m["chrome"], m["pipe"], m["copper"])[k])
    pipe_round("xp", [(-0.1, fy + 0.8, 1.46), (0.58, fy + 0.8, 1.46), (0.58, fy + 1.2, 1.46)], 0.08, m, root, bend=0.16, mat=m["pipe"])
    hatch("ha", (0.12, fy + 0.52, 1.28), 0.17, m, root)
    grille("rg", (0.5, fy + 0.62, 1.3), 0.34, 0.4, m, root, face="U", slats=5)
    for s in (-1, 1):
        rivets(f"rr{s}", (s * 0.7, fy + 0.45, 1.3), (s * 0.7, fy + 1.65, 1.3), 10, m, root, 0.045)
    pipe_round("xq", [(-0.1, fy + 1.15, 1.4), (0.3, fy + 1.15, 1.4), (0.3, fy + 1.6, 1.4), (0.3, fy + 1.6, 1.2)], 0.055, m, root, bend=0.12, mat=m["copper"])
    gauge("g", (0.62, fy - 0.05, 0.58), m, root, r=0.09)
    valve("v", (0.62, fy - 0.08, 0.3), m, root, r=0.1)


def sf_c(root, m):
    """forno a tamburo"""
    f, c, b = start(root, m, 2, 2)
    z, r = 0.74, 0.62
    y0, y1 = f + 0.42, b - 0.3
    ym = (y0 + y1) / 2
    cyl("dr", r, y1 - y0, (0, ym, z), m["satin"], root, "Y", 64)
    for k in range(5):
        yy = y0 + 0.12 + k * (y1 - y0 - 0.24) / 4
        ring(f"ti{k}", (0, yy, z), r + (0.07 if k % 2 == 0 else 0.03), 0.1 if k % 2 == 0 else 0.05, (m["iron"], m["chrome"])[k % 2], root, "Y", 64)
    ring("or", (0, y0 + 0.46, z), r + 0.015, 0.16, m["orange"], root, "Y", 64)
    ring("ff", (0, y0 - 0.02, z), r + 0.04, 0.1, m["iron"], root, "Y", 64)
    bolts_ring("fb", (0, y0 - 0.08, z), r - 0.03, 20, m, root, axis="Y", size=0.05)
    ring("dg", (0, y0 - 0.06, z), 0.42, 0.06, m["plain"], root, "Y", 48)
    ring("gl", (0, y0 - 0.08, z), 0.34, 0.05, m["glow"], root, "Y", 48)
    for k in range(4):
        ec.box(f"gb{k}", (0.7, 0.04, 0.045), (0, y0 - 0.12, z), m["graph"], root, 0.006, rotation=(0, k * PI / 4, 0))
    ring("gh", (0, y0 - 0.13, z), 0.1, 0.05, m["iron"], root, "Y", 24)
    for s in (-1, 1):
        ec.box(f"sd{s}", (0.2, y1 - y0, 0.26), (s * 0.52, ym, 0.2), m["iron"], root, 0.02)
        for k in range(3):
            ring(f"ro{s}{k}", (s * 0.62, y0 + 0.2 + k * 0.75, 0.36), 0.13, 0.16, m["chrome"], root, "Y", 24)
        ring(f"hg{s}", (s * 0.5, y0 - 0.05, z), 0.05, 0.16, m["white"], root, "Z", 16)
    stack("ch", 0.0, y1 - 0.25, z + r - 0.08, 0.17, 0.75, m, root)
    ec.box("hp", (0.5, 0.56, 0.2), (0, ym - 0.1, z + r + 0.05), m["alu"], root, 0.03)
    grille("hg", (0, ym - 0.1, z + r + 0.17), 0.4, 0.44, m, root, face="U", slats=4)
    pipe_round("gp", [(0.82, y0 + 0.1, 0.2), (0.82, y0 + 0.1, 0.95), (0.82, y1 - 0.3, 0.95), (0.82, y1 - 0.3, 0.2)], 0.06, m, root, bend=0.15, mat=m["chrome"])
    pipe_round("gq", [(-0.82, y0 + 0.1, 0.2), (-0.82, y0 + 0.1, 0.9), (-0.82, y1 - 0.3, 0.9), (-0.82, y1 - 0.3, 0.2)], 0.06, m, root, bend=0.15, mat=m["copper"])
    jbox("jb", (0.78, f + 0.2, 0.22), m, root, size=(0.24, 0.16, 0.3), mat=m["white"])
    ec.box("tr", (0.8, 0.2, 0.08), (0, f + 0.22, 0.12), m["iron"], root, 0.01)


# ------------------------------------------------------------------ forno elettrico 3x3
def ef_a(root, m):
    """arco elettrico"""
    f, c, b = start(root, m, 3, 3)
    x, y, r = 0.18, c + 0.1, 1.02
    ring("bs", (x, y, 0.14), r + 0.12, 0.16, m["iron"], root)
    lathe("ve", [(0, 0), (0.8, 0), (r, 0.25), (r, 0.85), (0, 0.85)], (x, y, 0.2), m["satin"], root)
    for k in range(34):                                                              # pannelli raffreddati: tubi verticali
        px, py, a = seg(k, 34, r + 0.02, x, y)
        cyl(f"wp{k}", 0.055, 0.5, (px, py, 0.72), m["alu"] if k % 3 else m["copper"], root, v=10)
    ring("r1", (x, y, 0.45), r + 0.07, 0.07, m["iron"], root); ring("r2", (x, y, 1.02), r + 0.09, 0.1, m["iron"], root)
    bolts_ring("rb", (x, y, 1.08), r + 0.03, 28, m, root, size=0.055)
    lathe("rf", [(r, 0), (0.85, 0.16), (0.45, 0.3), (0, 0.32)], (x, y, 1.06), m["satin"], root)
    for k in range(10):
        px, py, a = seg(k, 10, 0.7, x, y, 0.2)
        ec.box(f"rr{k}", (0.5, 0.05, 0.05), (px, py, 1.28), m["iron"], root, 0.008, rotation=(0, 0.33, a))
    ring("rc", (x, y, 1.38), 0.46, 0.08, m["white"], root)
    mx = -1.12                                                                       # colonna e bracci degli elettrodi
    paneled_box("ma", (0.42, 0.62, 1.75), (mx, y + 0.35, 0.95), m, root, mat=m["satin"], cols=1, rows=4)
    ec.box("mt", (0.48, 0.68, 0.07), (mx, y + 0.35, 1.86), m["plain"], root, 0.015); ec.box("mto", (0.49, 0.1, 0.075), (mx, y + 0.02, 1.86), m["orange"], root, 0.01); fan("mf", (mx, y + 0.42, 1.94), 0.16, m, root)
    for k, (ex, ey) in enumerate(((-0.02, 0.2), (0.22, 0.0), (-0.02, -0.2))):
        X, Y, h = x + ex, y + ey, 1.05 + 0.1 * k
        cyl(f"el{k}", 0.095, h, (X, Y, 1.42 + h / 2), m["graph"], root, v=24)
        ring(f"eg{k}", (X, Y, 1.44), 0.125, 0.05, m["glow"], root, v=24)
        zz = 1.98 + 0.12 * k
        ring(f"ec{k}", (X, Y, zz), 0.15, 0.13, m["copper"], root, v=24)
        yy = y + 0.35 + (0.2, 0.0, -0.2)[k]
        ec.box(f"ar{k}", (X - mx, 0.1, 0.1), ((X + mx) / 2, yy if False else Y, zz), (m["orange"], m["plain"], m["orange"])[k], root, 0.015)
        cyl(f"pi{k}", 0.05, zz - 1.85, (mx, Y, (zz + 1.85) / 2), m["chrome"], root, v=14)
    for k in range(3):
        hose(f"ca{k}", [(mx - 0.1 + k * 0.1, y - 0.0, 1.6), (mx - 0.1 + k * 0.1, y - 0.42, 1.6), (mx - 0.1 + k * 0.1, y - 0.42, 0.7)], 0.05, m, root, bend=0.2, mat=m["copper"])
    paneled_box("tr", (0.62, 0.8, 0.62), (-1.05, f + 0.85, 0.4), m, root, mat=m["white"], cols=2, rows=1)
    for k in range(5):
        ec.box(f"tf{k}", (0.5, 0.05, 0.12), (-1.05, f + 0.58 + k * 0.13, 0.77), m["iron"], root, 0.008)
    ec.box("sp", (0.72, 0.5, 0.34), (x, y - r - 0.15, 0.42), m["iron"], root, 0.04)
    mouth("mo", x, y - r - 0.42, 0.42, 0.5, 0.22, m, root, bars=4)
    cabinet("cb", 1.1, f + 0.42, 0.06, 0.5, 0.3, 0.52, m, root)
    manifold("mf", 0.12, f + 0.36, 1.1, m, root, 5)
    skid("sk", 1.0, f + 1.05, 1, m, root, 0.9)
    pipe_round("cw", [(1.32, f + 0.8, 0.25), (1.32, y + 0.9, 0.25), (1.32, y + 0.9, 0.9), (0.95, y + 0.9, 0.9)], 0.07, m, root, mat=m["chrome"])


def ef_b(root, m):
    """due crogioli a induzione"""
    f, c, b = start(root, m, 3, 3)
    y = c - 0.3
    for k, x in enumerate((-0.68, 0.68)):
        ring(f"b{k}", (x, y, 0.16), 0.66, 0.2, m["iron"], root)
        lathe(f"cr{k}", [(0.3, 0), (0.5, 0), (0.5, 0.95), (0.42, 1.0), (0.38, 0.86), (0, 0.86)], (x, y, 0.2), m["white"], root, 48)
        for j in range(6):
            torus(f"co{k}{j}", 0.565, 0.052, (x, y, 0.36 + j * 0.125), m["copper"], root)
        ring(f"gl{k}", (x, y, 1.08), 0.39, 0.02, m["glow"], root)
        tube_wall(f"ri{k}", (x, y, 1.08), 0.42, 0.64, 0.12, m["satin"], root)
        bolts_ring(f"rb{k}", (x, y, 1.21), 0.54, 16, m, root, size=0.05)
        for j in range(6):
            px, py, a = seg(j, 6, 0.66, x, y, PI / 6)
            ec.box(f"yo{k}{j}", (0.1, 0.16, 0.92), (px, py, 0.66), m["iron"] if j % 2 else m["plain"], root, 0.015, rotation=(0, 0, a))
        ec.box(f"pb{k}", (0.1, 0.55, 0.1), (x, y + 0.85, 0.75), m["copper"], root, 0.01)
    yb = b - 0.75                                                                    # armadio di potenza
    paneled_box("pw", (2.6, 0.95, 1.0), (0, yb, 0.56), m, root, mat=m["satin"], cols=5, rows=2)
    ec.box("pt", (2.66, 1.0, 0.06), (0, yb, 1.09), m["iron"], root, 0.015)
    ec.box("po", (2.5, 0.04, 0.12), (0, yb - 0.49, 0.93), m["orange"], root, 0.006)
    fan("f1", (-0.9, yb, 1.19), 0.32, m, root, blades=6); fan("f2", (-0.12, yb, 1.19), 0.32, m, root, blades=6)
    for k in range(4):
        xx = 0.45 + k * 0.22
        cyl(f"cp{k}", 0.09, 0.4, (xx, yb + 0.1, 1.32), m["alu"], root, v=20)
        ring(f"cq{k}", (xx, yb + 0.1, 1.5), 0.095, 0.06, m["white"] if k % 2 else m["orange"], root, v=20)
        cyl(f"cs{k}", 0.025, 0.12, (xx, yb + 0.1, 1.58), m["copper"], root, v=10)
    ec.box("cbus", (0.78, 0.07, 0.04), (0.78, yb + 0.1, 1.64), m["copper"], root, 0.005)
    cabinet("cb", 0, f + 0.5, 0.06, 0.6, 0.34, 0.6, m, root)
    for s in (-1, 1):
        pump_unit(f"pu{s}", s * 0.92, f + 0.42, 0.06, s, m, root, k=1.0)
        pipe_round(f"pp{s}", [(s * 1.16, f + 0.42, 0.42), (s * 1.16, f + 0.42, 0.62), (s * 1.36, f + 0.42, 0.62), (s * 1.36, yb - 0.6, 0.62), (s * 1.2, yb - 0.6, 0.62)], 0.06, m, root, mat=m["chrome"])


def ef_c(root, m):
    """muffola con scambiatori"""
    f, c, b = start(root, m, 3, 3)
    y0 = f + 0.35
    paneled_box("bx", (2.05, 2.9, 0.8), (-0.28, y0 + 1.75, 0.46), m, root, mat=m["satin"], cols=4, rows=1)
    prism_x("fr", [(-0.28, 0), (0.35, 0), (0.35, 0.95), (0.12, 0.95)], 2.1, m["satin"], root, (-0.28, y0 + 0.25, 0.06))
    ec.box("ft", (2.16, 0.3, 0.08), (-0.28, y0 + 0.5, 1.02), m["plain"], root, 0.02)
    ec.box("fto", (2.17, 0.1, 0.085), (-0.28, y0 + 0.38, 1.02), m["orange"], root, 0.01)
    rivets("fq", (-1.28, y0 + 0.4, 1.07), (0.72, y0 + 0.4, 1.07), 20, m, root, 0.045)
    for s in (-1, 1):
        prism_x(f"fs{s}", [(-0.34, 0), (0.4, 0), (0.4, 0.98), (0.08, 0.98)], 0.14, m["iron"], root, (-0.28 + s * 1.02, y0 + 0.22, 0.06))
    e = pivot(root, (-0.28, y0 + 0.12, 0.5), (-0.36, 0, 0))
    mouth("mo", 0, 0, 0, 0.95, 0.42, m, e, bars=0)
    for s in (-1, 1):
        ec.box(f"hn{s}", (0.2, 0.08, 0.3), (s * 0.72, -0.04, 0.0), m["iron"], e, 0.02)
        tube(f"hp{s}", (s * 0.72, -0.1, -0.2), (s * 0.72, -0.1, 0.2), 0.035, m["chrome"], e, v=12)
        gauge(f"hg{s}", (s * 0.78, -0.07, 0.32), m, e, r=0.07)
    rivets("hr", (-0.9, -0.03, -0.38), (0.9, -0.03, -0.38), 18, m, e, 0.045)
    for k in range(6):
        tube(f"rs{k}", (-0.38 + k * 0.15, -0.13, -0.18), (-0.38 + k * 0.15, -0.13, 0.18), 0.03, m["graph"], e, v=10)
    zt = 0.86
    ec.box("rt", (1.95, 2.1, 0.07), (-0.28, y0 + 2.0, zt + 0.02), m["iron"], root, 0.015)
    for k, (fx, fy, fr) in enumerate(((-0.82, y0 + 1.35, 0.36), (0.1, y0 + 2.55, 0.28))):
        cyl(f"fw{k}", fr + 0.07, 0.2, (fx, fy, zt + 0.12), m["plain"], root)
        fan(f"fa{k}", (fx, fy, zt + 0.25), fr, m, root, blades=5)
        bolts_ring(f"fb{k}", (fx, fy, zt + 0.06), fr + 0.13, 14, m, root, size=0.045)
    ec.box("gr0", (0.85, 0.6, 0.16), (-0.82, y0 + 2.5, zt + 0.12), m["plain"], root, 0.05)
    grille("gr", (-0.82, y0 + 2.5, zt + 0.22), 0.74, 0.48, m, root, face="U", slats=6)
    for k in range(3):                                                               # tre scambiatori a destra
        yy = y0 + 0.95 + k * 0.52
        drum(f"hx{k}", (0.42, yy, zt + 0.3), 0.2, 0.62, m, root, "X", mat=m["alu"], bands=1, ends=m["white"] if k % 2 else m["orange"], z0=zt)
        pipe_round(f"hp{k}", [(0.78, yy, zt + 0.3), (1.24, yy, zt + 0.3), (1.24, yy, 0.3)], 0.08, m, root, bend=0.18, mat=m["chrome"] if k != 1 else m["copper"])
    pipe_round("mn", [(1.24, y0 + 0.5, 0.3), (1.24, y0 + 2.9, 0.3)], 0.13, m, root)
    drum("ac", (1.14, b - 0.6, 0.5), 0.26, 0.6, m, root, "Y", bands=1)
    pipe_round("vp", [(-0.3, y0 + 1.35, zt + 0.1), (-0.3, y0 + 1.35, zt + 0.34), (-0.3, y0 + 0.75, zt + 0.34), (-1.2, y0 + 0.75, zt + 0.34), (-1.42, y0 + 0.75, zt + 0.34), (-1.42, y0 + 0.75, 0.2)], 0.07, m, root, bend=0.14, mat=m["pipe"])
    cabinet("cb", 1.1, f + 0.4, 0.06, 0.5, 0.3, 0.5, m, root)
    status_lamp("s", (0.6, y0 + 2.95, zt + 0.04), m, root)


# ------------------------------------------------------------------ centrifuga 3x3
def cf_unit(n, x, y, r, h, m, root):
    lathe(n + "_b", [(0, 0), (r * 1.22, 0), (r * 1.22, 0.3), (r * 1.05, 0.45), (0, 0.45)], (x, y, 0.06), m["iron"], root, 48)
    bolts_ring(n + "_bb", (x, y, 0.4), r * 1.16, 18, m, root, size=0.05)
    ring(n + "_gl", (x, y, 0.53), r * 0.98, 0.07, m["green"], root)
    perforated(n, x, y, 0.56, r, h, m, root, rows=3, n=15, hole=r * 0.085)
    z = 0.56 + h
    ring(n + "_o", (x, y, z - 0.03), r + 0.02, 0.11, m["orange"], root)
    ring(n + "_lid", (x, y, z + 0.035), r - 0.0, 0.035, m["satin"], root); bolts_ring(n + "_lb", (x, y, z + 0.06), r * 0.91, 16, m, root, size=0.045)
    for k, (q, mt) in enumerate(((0.8, "iron"), (0.68, "chrome"), (0.56, "plain"), (0.44, "chrome"))):
        ring(f"{n}_t{k}", (x, y, z + 0.06 + k * 0.085), r * q, 0.075, m[mt], root)
    ring(n + "_c", (x, y, z + 0.42), r * 0.26, 0.14, m["white"], root)
    return z + 0.45


def cf_a(root, m):
    """tre cestelli"""
    f, c, b = start(root, m, 3, 3)
    P = ((0.0, c + 0.95), (-0.7, c - 0.55), (0.7, c - 0.55))
    T = [cf_unit(f"u{k}", x, y, 0.54, 0.75, m, root) for k, (x, y) in enumerate(P)]
    cx, cy = 0.0, c + 0.02
    cyl("mn", 0.17, 1.3, (cx, cy, 0.7), m["satin"], root); ring("mo", (cx, cy, 1.38), 0.24, 0.12, m["iron"], root)
    sphere("md", 0.19, (cx, cy, 1.45), m["copper"], root)
    for k, (x, y) in enumerate(P[1:]):
        s = -1 if x < 0 else 1
        pipe_round(f"fp{k}", [(x, y, T[0]), (x, y, T[0] + 0.2), (x, cy, T[0] + 0.2), (s * 0.15, cy, T[0] + 0.2)] if False else [(x, y, T[0] - 0.02), (x, y, T[0] + 0.2), (x - s * 0.5, y, T[0] + 0.2), (x - s * 0.5, y, 0.9)], 0.055, m, root, bend=0.13, mat=m["chrome"])
    pipe_round("fb", [(0, P[0][1], T[0] - 0.02), (0, P[0][1], T[0] + 0.22), (0, cy + 0.05, T[0] + 0.22), (0, cy + 0.05, 1.5)], 0.065, m, root, bend=0.16, mat=m["chrome"])
    hose("h1", [(-0.08, cy - 0.15, 0.95), (-0.08, cy - 0.5, 0.95), (-0.08, cy - 0.5, 0.2), (-0.08, f + 0.75, 0.2)], 0.085, m, root, bend=0.2, mat=m["copper"])
    hose("h2", [(0.12, cy - 0.15, 0.8), (0.12, cy - 0.42, 0.8), (0.12, cy - 0.42, 0.2), (0.12, f + 0.75, 0.2)], 0.07, m, root, bend=0.2)
    for s in (-1, 1):
        motor(f"m{s}", (s * 1.1, c + 0.75, 0.36), 0.2, 0.46, m, root, "Y", 1)
        vessel(f"v{s}", s * 1.08, b - 0.5, 0.08, 0.28, 0.7, m, root, top="nozzle", bands=1, stripe_mat=m["white"])
        gauge(f"g{s}", (s * 0.45, c - 1.2, 0.3), m, root, r=0.08)
    cabinet("cb", 0.02, f + 0.4, 0.06, 0.62, 0.32, 0.46, m, root)
    for s in (-1, 1):
        skid(f"sk{s}", s * 0.88, f + 0.48, s, m, root, 1.0, to=c - 1.15)


def cf_b(root, m):
    """cascata di colonne"""
    f, c, b = start(root, m, 3, 3)
    y0 = c - 0.75
    ec.box("sk", (2.7, 2.75, 0.16), (0, c + 0.45, 0.14), m["iron"], root, 0.02)
    for j in range(3):
        y = y0 + j * 1.0
        for i in range(5):
            x = -1.08 + i * 0.54
            h = 1.35
            ring(f"f{j}{i}", (x, y, 0.28), 0.235, 0.12, m["iron"], root, v=28)
            ring(f"g{j}{i}", (x, y, 0.37), 0.2, 0.05, m["green"], root, v=28)
            cyl(f"c{j}{i}", 0.19, h, (x, y, 0.38 + h / 2), m["satin"] if (i + j) % 2 else m["alu"], root, v=32)
            for z in (0.62, 1.05, 1.48):
                ring(f"r{j}{i}{z}", (x, y, z), 0.205, 0.04, m["chrome"], root, v=28)
            ring(f"o{j}{i}", (x, y, 1.64), 0.2, 0.1, m["orange"] if j == 0 else m["white"], root, v=28)
            ring(f"t{j}{i}", (x, y, 1.75), 0.15, 0.08, m["iron"], root, v=24)
            cyl(f"s{j}{i}", 0.04, 0.2, (x, y, 1.86), m["copper"], root, v=12)
        pipe_round(f"h{j}", [(-1.36, y, 1.95), (1.36, y, 1.95)], 0.07, m, root, mat=m["chrome"])
        ec.box(f"br{j}", (2.75, 0.06, 0.09), (0, y - 0.22, 0.9), m["iron"], root, 0.01)
    for s in (-1, 1):
        pipe_round(f"v{s}", [(s * 1.36, y0, 1.95), (s * 1.36, y0 + 2.0, 1.95)], 0.07, m, root, mat=m["pipe"])
        for y in (y0 - 0.22, y0 + 2.25):
            ec.box(f"p{s}{y}", (0.09, 0.09, 1.7), (s * 1.36, y, 1.0), m["iron"], root, 0.01)
    cabinet("cb", 0, f + 0.5, 0.06, 0.66, 0.34, 0.6, m, root)
    for s in (-1, 1):
        pump_unit(f"pu{s}", s * 0.9, f + 0.5, 0.06, s, m, root, k=1.1)


def cf_c(root, m):
    """rotore unico"""
    f, c, b = start(root, m, 3, 3)
    y, r = c + 0.3, 1.06
    lathe("bs", [(0, 0), (1.36, 0), (1.36, 0.22), (1.2, 0.42), (0, 0.42)], (0, y, 0.06), m["iron"], root)
    bolts_ring("bb", (0, y, 0.3), 1.32, 30, m, root, size=0.06)
    lathe("bd", [(0, 0), (r, 0), (r, 0.95), (0, 0.95)], (0, y, 0.45), m["satin"], root)
    ring("gl", (0, y, 0.88), r + 0.005, 0.2, m["green"], root)
    for k in range(26):
        px, py, a = seg(k, 26, r + 0.03, 0, y)
        ec.box(f"st{k}", (0.07, 0.09, 0.3), (px, py, 0.88), m["plain"], root, 0.01, rotation=(0, 0, a))
    for z in (0.72, 1.06):
        ring(f"b{z}", (0, y, z), r + 0.06, 0.07, m["chrome"], root)
    ring("or", (0, y, 1.24), r + 0.02, 0.14, m["orange"], root)
    ring("tp", (0, y, 1.4), r + 0.08, 0.08, m["iron"], root)
    bolts_ring("tb", (0, y, 1.45), r + 0.01, 30, m, root, size=0.055)
    tube_wall("wr", (0, y, 1.42), 0.78, 0.9, 0.08, m["plain"], root)
    ring("wl", (0, y, 1.43), 0.78, 0.02, m["graph"], root)
    for k in range(8):
        px, py, a = seg(k, 8, 0.52, 0, y, 0.2)
        ec.box(f"sp{k}", (0.56, 0.13, 0.08), (px, py, 1.48), m["alu"] if k % 2 else m["white"], root, 0.02, rotation=(0, 0, a))
        qx, qy, _ = seg(k, 8, 0.66, 0, y, 0.2 + PI / 8)
        ring(f"sl{k}", (qx, qy, 1.46), 0.08, 0.04, m["green"], root, v=16)
    ring("hb", (0, y, 1.55), 0.3, 0.2, m["iron"], root); ec.box("gb", (0.42, 0.42, 0.18), (0, y, 1.72), m["alu"], root, 0.03)
    motor("mo", (0, y, 2.02), 0.2, 0.4, m, root, "Z", 1)
    for k in range(4):
        px, py, a = seg(k, 4, 1.45, 0, y, PI / 4)
        py = y + (py - y) * 1.15
        px = max(-1.22, min(1.22, px))
        cyl(f"da{k}", 0.13, 0.7, (px, py, 0.45), m["graph"], root, v=24)
        for j in range(5):
            torus(f"ds{k}{j}", 0.15, 0.025, (px, py, 0.25 + j * 0.13), m["chrome"], root)
        ring(f"dt{k}", (px, py, 0.9), 0.2, 0.08, m["orange"], root, v=28); ring(f"du{k}", (px, py, 0.95), 0.185, 0.04, m["plain"], root, v=28)
        ring(f"dv{k}", (px, py, 0.99), 0.08, 0.08, m["chrome"], root, v=6)
    pipe_round("p1", [(0.3, y + 0.1, 1.66), (1.3, y + 0.1, 1.66), (1.3, y + 0.1, 0.3)], 0.075, m, root, bend=0.2, mat=m["chrome"])
    pipe_round("p2", [(-0.3, y + 0.1, 1.66), (-1.3, y + 0.1, 1.66), (-1.3, y + 0.1, 0.3)], 0.075, m, root, bend=0.2, mat=m["copper"])
    cabinet("cb", 0, f + 0.42, 0.06, 0.62, 0.32, 0.5, m, root)
    for s in (-1, 1):
        skid(f"sk{s}", s * 0.88, f + 0.45, s, m, root, 1.0, to=f + 0.95)


# ------------------------------------------------------------------ laboratorio 3x3
FL = ("#e0433a", "#4fc24a", "#3a8ee8", "#b455e0", "#f2c53a")


def bench(n, x, y, z, w, m, root, k0=0):
    ec.box(n, (w, 0.3, 0.22), (x, y, z + 0.11), m["plain"], root, 0.02)
    ec.box(n + "t", (w + 0.04, 0.34, 0.03), (x, y, z + 0.23), m["white"], root, 0.006)
    q = max(2, int(w / 0.2))
    for i in range(q):
        xx = x - w / 2 + (i + 0.5) * w / q
        fl = emit(f"fl{(i + k0) % 5}", FL[(i + k0) % 5], 1.1)
        lathe(f"{n}f{i}", [(0, 0), (0.07, 0), (0.07, 0.03), (0.025, 0.12), (0.025, 0.17), (0, 0.17)], (xx, y, z + 0.25), fl, root, 16)


def lab_a(root, m):
    """cupola geodetica"""
    f, c, b = start(root, m, 3, 3)
    y, r = c + 0.1, 1.3
    ring("b0", (0, y, 0.16), r + 0.12, 0.24, m["iron"], root)
    ring("b1", (0, y, 0.33), r + 0.06, 0.12, m["orange"], root)
    bolts_ring("bb", (0, y, 0.28), r + 0.1, 36, m, root, size=0.06)
    ring("fl", (0, y, 0.4), r - 0.04, 0.03, m["alu"], root)
    z0 = 0.42
    bench("b1n", -0.5, y - 0.35, z0, 0.62, m, root); bench("b2n", 0.52, y - 0.3, z0, 0.62, m, root, 2); bench("b3n", 0.0, y + 0.6, z0, 1.2, m, root, 1)
    ring("ho", (0, y, z0 + 0.14), 0.22, 0.28, m["iron"], root); sphere("hs", 0.2, (0, y, z0 + 0.55), m["cyan"], root)
    torus("ht", 0.3, 0.02, (0, y, z0 + 0.55), m["chrome"], root, rot=(0.6, 0.3, 0))
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(0, 0, 0))
    o = bpy.context.active_object
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
    ed = [(tuple(e.verts[0].co), tuple(e.verts[1].co)) for e in bm.edges]
    vv = [tuple(v.co) for v in bm.verts]
    bm.to_mesh(o.data); bm.free()
    o.location = (0, y, z0); o.scale = (1, 1, 0.92); o.data.materials.clear(); o.data.materials.append(m["clear"]); o.parent = root
    T = lambda p: (p[0] * 1.005, y + p[1] * 1.005, z0 + p[2] * 0.925)
    for k, (p, q) in enumerate(ed):
        tube(f"e{k}", T(p), T(q), 0.034, m["plain"], root, v=8)
    for k, p in enumerate(vv):
        d = Vector(p).normalized()
        P = Vector(T(p))
        tube(f"n{k}", tuple(P - d * 0.02), tuple(P + d * 0.05), 0.075, m["white"] if p[2] > 0.9 else m["iron"], root, v=12)
    prism_x("dr", [(-0.3, 0), (0.35, 0), (0.35, 0.62), (-0.2, 0.62)], 0.62, m["satin"], root, (0, y - r - 0.02, 0.06))
    ec.box("dd", (0.4, 0.03, 0.42), (0, y - r - 0.3, 0.32), m["iron"], root, 0.01, rotation=(-0.16, 0, 0))
    ec.box("do", (0.68, 0.7, 0.05), (0, y - r + 0.0, 0.7), m["plain"], root, 0.012); ec.box("doo", (0.69, 0.1, 0.055), (0, y - r - 0.3, 0.7), m["orange"], root, 0.01)
    hmi_panel("dh", (0.0, y - r - 0.28, 0.38), 0.24, 0.12, m, root)
    for s in (-1, 1):
        jbox(f"j{s}", (s * 1.15, f + 0.45, 0.28), m, root, size=(0.4, 0.4, 0.44), mat=m["white"])
        fan(f"fa{s}", (s * 1.15, f + 0.45, 0.55), 0.15, m, root)
        vessel(f"v{s}", s * 1.2, b - 0.4, 0.08, 0.2, 0.55, m, root, top="nozzle", bands=1)
    status_lamp("sl", (0.25, y - r + 0.05, 0.73), m, root)
    for s in (-1, 1):
        manifold(f"mf{s}", s * 0.66, f + 0.3, 0.5, m, root, 2)


def lab_b(root, m):
    """camera bianca"""
    f, c, b = start(root, m, 3, 3)
    y0, y1 = f + 0.5, b - 0.3
    W, H = 2.6, 0.78
    ym, D = (y0 + y1) / 2, y1 - y0
    ec.box("fl", (W, D, 0.1), (0, ym, 0.11), m["alu"], root, 0.01)
    for s in (-1, 1):
        ec.box(f"ws{s}", (0.12, D, H), (s * (W / 2 - 0.06), ym, H / 2 + 0.06), m["satin"], root, 0.015)
    ec.box("wb", (W, 0.12, H), (0, y1 - 0.06, H / 2 + 0.06), m["satin"], root, 0.015)
    ec.box("wf", (W, 0.12, H), (0, y0 + 0.06, H / 2 + 0.06), m["satin"], root, 0.015)
    for k in range(4):                                                               # finestre sul fronte
        x = -0.98 + k * 0.4 + (0.36 if k > 1 else 0)
        ec.box(f"wi{k}", (0.32, 0.03, 0.3), (x, y0 - 0.01, 0.52), m["iron"], root, 0.01)
        ec.box(f"wj{k}", (0.25, 0.03, 0.23), (x, y0 - 0.025, 0.52), m["cyan"] if k % 2 else m["glass"], root, 0.004)
    ec.box("fo", (W + 0.02, 0.05, 0.09), (0, y0 - 0.01, 0.8), m["orange"], root, 0.008)
    bench("b1", -0.62, ym - 0.75, 0.16, 1.0, m, root); bench("b2", 0.62, ym - 0.75, 0.16, 1.0, m, root, 3)
    bench("b3", -0.62, ym + 0.25, 0.16, 1.0, m, root, 2)
    ring("rx", (0.62, ym + 0.3, 0.36), 0.28, 0.4, m["chrome"], root); ring("rg", (0.62, ym + 0.3, 0.58), 0.2, 0.05, m["cyan"], root)
    zr = H + 0.06
    ec.box("gl", (W - 0.2, D * 0.66, 0.02), (0, ym - D * 0.14, zr + 0.02), m["clear"], root, 0)
    for k in range(6):
        ec.box(f"gx{k}", (0.06, D * 0.66, 0.08), (-W / 2 + 0.1 + k * (W - 0.2) / 5, ym - D * 0.14, zr + 0.04), m["plain"], root, 0.01)
    for k in range(4):
        ec.box(f"gy{k}", (W, 0.07, 0.09), (0, ym - D * 0.47 + k * D * 0.66 / 3, zr + 0.04), m["iron"], root, 0.01)
    yy = y1 - D * 0.095 - 0.12                                                          # locale tecnico sul retro
    ec.box("te", (W, D * 0.2, 0.3), (0, yy, zr + 0.14), m["satin"], root, 0.03)
    fan("f1", (-0.85, yy, zr + 0.34), 0.25, m, root, blades=6); fan("f2", (-0.2, yy, zr + 0.34), 0.25, m, root, blades=6)
    drum("dr", (0.7, yy, zr + 0.46), 0.17, 0.75, m, root, "X", mat=m["alu"], bands=1, z0=zr + 0.28, ends=m["white"])
    ec.box("dp", (0.62, 0.3, 0.72), (0.02, y0 - 0.12, 0.42), m["white"], root, 0.03)
    ec.box("dd", (0.4, 0.03, 0.5), (0.02, y0 - 0.28, 0.36), m["iron"], root, 0.01)
    ec.box("dw", (0.22, 0.03, 0.14), (0.02, y0 - 0.3, 0.47), m["hmi"], root, 0.004)
    ec.box("dt", (0.7, 0.36, 0.05), (0.02, y0 - 0.12, 0.8), m["orange"], root, 0.01)
    for s in (-1, 1):
        pipe_round(f"p{s}", [(s * 1.38, y0 + 0.2, 0.25), (s * 1.38, y1 - 0.4, 0.25), (s * 1.38, y1 - 0.4, 1.02), (s * 1.2, y1 - 0.4, 1.02)], 0.06, m, root, mat=m["chrome"] if s > 0 else m["copper"])
        jbox(f"jb{s}", (s * 0.95, f + 0.28, 0.2), m, root, size=(0.42, 0.22, 0.26), mat=m["white"])
    status_lamp("sl", (1.15, y0 + 0.08, zr), m, root)


def lab_c(root, m):
    """camera di prova centrale"""
    f, c, b = start(root, m, 3, 3)
    y = c + 0.25
    lathe("bs", [(0, 0), (1.0, 0), (1.0, 0.25), (0.82, 0.4), (0, 0.4)], (0, y, 0.06), m["iron"], root, 8, phase=PI / 8)
    ring("b2", (0, y, 0.52), 0.68, 0.14, m["orange"], root); bolts_ring("b2b", (0, y, 0.6), 0.64, 20, m, root, size=0.05)
    cyl("co", 0.14, 0.95, (0, y, 1.05), m["cyan"], root, v=28)
    for k in range(4):
        torus(f"cc{k}", 0.26, 0.03, (0, y, 0.75 + k * 0.2), m["copper"], root)
    cyl("gl", 0.56, 0.9, (0, y, 1.05), m["clear"], root, v=48, bevel=0)
    for k in range(8):
        px, py, a = seg(k, 8, 0.58, 0, y, PI / 8)
        cyl(f"po{k}", 0.045, 0.95, (px, py, 1.05), m["chrome"], root, v=14)
    ring("tp", (0, y, 1.56), 0.7, 0.14, m["satin"], root); bolts_ring("tb", (0, y, 1.64), 0.63, 20, m, root, size=0.05)
    ring("to", (0, y, 1.67), 0.5, 0.08, m["white"], root); ring("ti", (0, y, 1.74), 0.34, 0.1, m["iron"], root)
    fan("tf", (0, y, 1.82), 0.26, m, root, blades=6)
    for k, (px, py) in enumerate(((-1.0, c - 0.85), (1.0, c - 0.85), (-1.0, c + 1.45), (1.0, c + 1.45))):
        s = 1 if px > 0 else -1
        paneled_box(f"pd{k}", (0.74, 0.95, 0.58), (px, py, 0.36), m, root, mat=m["satin"], cols=2, rows=1)
        prism_x(f"cs{k}", [(-0.4, 0), (0.4, 0), (0.4, 0.28), (0.1, 0.28)], 0.66, m["white"], root, (px, py, 0.65))
        e = pivot(root, (px, py - 0.17, 0.82), (-0.82 + 0.1, 0, 0))
        ec.box(f"sc{k}", (0.5, 0.02, 0.3), (0, 0, 0), m["hmi"], e, 0.004)
        fl = emit(f"fl{k}", FL[k], 1.3)
        for j in range(3):
            xx = px - 0.2 + j * 0.2
            lathe(f"t{k}{j}", [(0, 0), (0.06, 0), (0.06, 0.16), (0, 0.2)], (xx, py + 0.26, 0.92), fl, root, 16)
            ring(f"u{k}{j}", (xx, py + 0.26, 0.95), 0.075, 0.04, m["iron"], root, v=16)
        yy = py + (0.1 if py < y else -0.1)
        pipe_round(f"pp{k}", [(px - s * 0.3, yy, 0.5), (px - s * 0.62, yy, 0.5), (px - s * 0.62, y + (0.7 if py > y else -0.7) * 0.75, 0.5)], 0.075, m, root, bend=0.14, mat=m["chrome"] if k % 2 else m["copper"])
    for s in (-1, 1):
        pipe_round(f"ov{s}", [(s * 0.62, y, 1.56), (s * 1.2, y, 1.56), (s * 1.2, y, 0.2)], 0.09, m, root, bend=0.22, mat=m["pipe"])
    cabinet("cb", 0, f + 0.5, 0.06, 0.66, 0.36, 0.6, m, root)
    for s in (-1, 1):
        skid(f"sk{s}", s * 0.92, f + 0.4, s, m, root, 0.95)


# ------------------------------------------------------------------ radar 3x3
def rd_turret(root, m, y, z, r):
    lathe("tu", [(0, 0), (r * 1.25, 0), (r * 1.15, 0.2), (r, 0.24), (r, 0.42), (0, 0.42)], (0, y, z), m["satin"], root)
    ring("tr", (0, y, z + 0.3), r + 0.03, 0.09, m["orange"], root)
    bolts_ring("tb", (0, y, z + 0.2), r * 1.15, 24, m, root, size=0.05)
    ring("tc", (0, y, z + 0.46), r * 0.85, 0.08, m["chrome"], root)
    return z + 0.5


def rd_a(root, m):
    """parabola"""
    f, c, b = start(root, m, 3, 3)
    y = c + 0.25
    paneled_box("bx", (1.7, 1.8, 0.62), (0, y, 0.38), m, root, mat=m["satin"], cols=3, rows=1)
    ec.box("bt", (1.78, 1.88, 0.07), (0, y, 0.71), m["iron"], root, 0.015)
    z = rd_turret(root, m, y, 0.74, 0.52)
    for s in (-1, 1):
        prism_x(f"fk{s}", [(-0.24, 0), (0.24, 0), (0.12, 0.72), (-0.12, 0.72)], 0.12, m["plain"], root, (s * 0.36, y, z))
        ring(f"fp{s}", (s * 0.43, y, z + 0.6), 0.14, 0.08, m["orange"], root, "X", 28)
    e = pivot(root, (0, y, z + 0.62), (math.radians(40), math.radians(0), math.radians(-28)))
    ring("bk", (0, 0, 0.02), 0.26, 0.34, m["iron"], e)
    h = pivot(e, (0, 0, 0.2))
    dish("di", h, 1.12, 0.36, m)
    drum("gn", (-1.15, y - 0.1, 0.42), 0.24, 1.1, m, root, "Y", mat=m["alu"], bands=2)
    vessel("ve", 1.14, b - 0.75, 0.08, 0.28, 0.8, m, root, top="nozzle", bands=1, stripe_mat=m["white"])
    jbox("jb", (1.13, y - 0.25, 0.35), m, root, size=(0.42, 0.9, 0.56), mat=m["white"])
    fan("fa", (1.13, y - 0.25, 0.68), 0.18, m, root)
    cabinet("cb", -0.5, f + 0.45, 0.06, 0.6, 0.34, 0.56, m, root)
    motor("mo", (0.55, f + 0.5, 0.26), 0.19, 0.5, m, root, "X", 1)
    for k in range(3):
        cable(f"cb{k}", [(0.2 + k * 0.1, f + 0.5, 0.1), (0.2 + k * 0.1, y - 0.95, 0.1), (0.2 + k * 0.1, y - 0.95, 0.5)], m, root, 0.03)
    grille("gr", (-0.1, y - 0.93, 0.4), 0.5, 0.36, m, root, slats=5)
    manifold("mf", -0.55, f + 1.0, 0.9, m, root, 4)
    jbox("jc", (1.15, f + 0.5, 0.3), m, root, size=(0.3, 0.3, 0.44), mat=m["white"]); grille("jg", (1.15, f + 0.5, 0.54), 0.22, 0.22, m, root, face="U", slats=3)


def rd_b(root, m):
    """antenna ad arco"""
    f, c, b = start(root, m, 3, 3)
    y = c + 0.2
    for sx in (-1, 1):
        for sy in (-1, 1):
            fx, fy = sx * 1.2, y + sy * 1.5
            ec.box(f"ft{sx}{sy}", (0.34, 0.34, 0.12), (fx, fy, 0.12), m["iron"], root, 0.02)
            for o in (-0.09, 0.09):
                tube(f"lg{sx}{sy}{o}", (fx + o, fy, 0.14), (sx * 0.55 + o, y + sy * 0.6, 0.95), 0.045, m["plain"], root, v=12)
            for t in (0.2, 0.45, 0.7):
                q = Vector((fx, fy, 0.14)).lerp(Vector((sx * 0.55, y + sy * 0.6, 0.95)), t)
                ec.box(f"lx{sx}{sy}{t}", (0.24, 0.05, 0.05), tuple(q), m["orange"], root, 0.008)
    lathe("pl", [(0, 0), (0.95, 0), (0.95, 0.16), (0, 0.16)], (0, y, 0.92), m["satin"], root, 8, phase=PI / 8)
    for k in range(8):
        px, py, a = seg(k, 8, 0.9, 0, y)
        ec.box(f"pe{k}", (0.07, 0.66, 0.2), (px, py, 1.0), m["iron"], root, 0.01, rotation=(0, 0, a))
        rivets(f"pr{k}", (px - math.sin(a) * 0.3, py + math.cos(a) * 0.3, 1.11), (px + math.sin(a) * 0.3, py - math.cos(a) * 0.3, 1.11), 6, m, root, 0.04)
    cyl("co", 0.5, 0.85, (0, y, 0.5), m["satin"], root)
    for z in (0.3, 0.6):
        ring(f"cr{z}", (0, y, z), 0.54, 0.06, m["iron"], root)
    z = rd_turret(root, m, y, 1.06, 0.45)
    e = pivot(root, (0, y, z), (0, 0, math.radians(-12)))
    for s in (-1, 1):
        prism_x(f"fk{s}", [(-0.05, 0), (0.3, 0), (0.42, 0.42), (0.22, 0.42)], 0.09, m["plain"], e, (s * 0.24, 0, 0)); ring(f"fj{s}", (s * 0.3, 0.3, 0.36), 0.1, 0.06, m["orange"], e, "X", 24)
    R = 1.9                                                                          # riflettore: settore di cilindro con feritoie
    rf = pivot(e, (0, 0.3, 0.5), (math.radians(-14), 0, 0))
    cy0 = -R
    a0, a1 = PI / 2 - 0.62, PI / 2 + 0.62
    for j in range(5):
        lathe(f"sl{j}", [(R, 0), (R + 0.04, 0), (R + 0.04 + 0.02, 0.15), (R + 0.02, 0.15)], (0, cy0, -0.28 + j * 0.185), m["alu"] if j != 2 else m["white"], rf, 24, closed=True, a0=a0, a1=a1)
    for k in range(9):
        a = a0 + (a1 - a0) * k / 8
        px, py = math.cos(a) * (R - 0.01), cy0 + math.sin(a) * (R - 0.01)
        ec.box(f"rb{k}", (0.045, 0.06, 1.0), (px, py, 0.16), m["orange"] if k in (0, 8) else m["iron"], rf, 0.008, rotation=(0, 0, a - PI / 2))
    for zz in (-0.3, 0.64):
        for k in range(16):
            a, q = a0 + (a1 - a0) * k / 16, a0 + (a1 - a0) * (k + 1) / 16
            tube(f"rt{zz}{k}", (math.cos(a) * R, cy0 + math.sin(a) * R, zz), (math.cos(q) * R, cy0 + math.sin(q) * R, zz), 0.035, m["plain"], rf, v=8)
    tube("fb", (0, 0.05, -0.15), (0, -0.75, 0.0), 0.045, m["plain"], rf, v=12)
    ec.box("fh", (0.34, 0.14, 0.2), (0, -0.78, 0.06), m["white"], rf, 0.02)
    ec.box("fo", (0.36, 0.05, 0.22), (0, -0.74, 0.06), m["orange"], rf, 0.01)
    vessel("ve", 1.05, y + 0.7, 0.08, 0.3, 0.8, m, root, top="nozzle", bands=1)
    paneled_box("ps", (0.6, 1.1, 0.55), (-1.05, y, 0.35), m, root, mat=m["white"], cols=2, rows=1)
    fan("pf", (-1.05, y, 0.68), 0.2, m, root)
    cabinet("cb", 0, f + 0.45, 0.06, 0.6, 0.34, 0.5, m, root)
    for s in (-1, 1):
        skid(f"sk{s}", s * 0.62, f + 1.0, s, m, root, 0.8, to=y - 0.5)
    for k in range(3):
        cable(f"cv{k}", [(-0.12 + k * 0.12, f + 0.65, 0.12), (-0.12 + k * 0.12, y - 0.55, 0.12), (-0.12 + k * 0.12, y - 0.55, 0.5)], m, root, 0.03)


def rd_c(root, m):
    """pannello a schiera"""
    f, c, b = start(root, m, 3, 3)
    y = c + 0.3
    lathe("tw", [(0, 0), (1.12, 0), (1.12, 0.2), (0.72, 0.5), (0.64, 1.05), (0, 1.05)], (0, y, 0.06), m["iron"], root, 12, phase=PI / 12)
    for k in range(12):
        px, py, a = seg(k, 12, 0.92, 0, y, 0)
        ec.box(f"tg{k}", (0.5, 0.07, 0.07), (px, py, 0.46), m["white"] if k % 3 else m["orange"], root, 0.012, rotation=(0, 0.64, a))
        bolts_ring(f"tq{k}", (math.cos(a) * 1.02, y + math.sin(a) * 1.02, 0.32), 0.0, 1, m, root, size=0.07)
    ring("t1", (0, y, 0.6), 0.76, 0.08, m["iron"], root); ring_walk("wk", 0, y, 1.0, 0.6, 0.95, m, root)
    ladder("ld", 0.0, y - 0.95, 0.15, 1.05, m, root)
    z = rd_turret(root, m, y, 1.08, 0.42)
    e = pivot(root, (0, y, z + 0.5), (math.radians(-24), 0, 0))
    W, H = 2.1, 1.15
    e.rotation_euler = (math.radians(-24), 0, math.radians(-16)); e.rotation_mode = "XYZ"
    ec.box("pn", (W, 0.2, H), (0, 0, 0.1), m["iron"], e, 0.03)
    ec.box("pf", (W + 0.08, 0.12, H + 0.08), (0, 0.02, 0.1), m["plain"], e, 0.025)
    for i in range(10):
        for j in range(5):
            px, pz = -W / 2 + (i + 0.5) * W / 10, 0.1 - H / 2 + (j + 0.5) * H / 5
            ec.box(f"el{i}{j}", (W / 10 - 0.04, 0.05, H / 5 - 0.04), (px, -0.11, pz), m["alu"] if (i + j) % 2 else m["satin"], e, 0.01)
            ring(f"ed{i}{j}", (px, -0.145, pz), 0.04, 0.03, m["copper"], e, "Y", 12)
    for s in (-1, 1):
        ec.box(f"es{s}", (0.1, 0.26, H + 0.14), (s * (W / 2 + 0.03), 0, 0.1), m["orange"], e, 0.02)
        prism_x(f"fk{s}", [(-0.2, 0), (0.26, 0), (0.2, 0.55), (0.0, 0.55)], 0.1, m["white"], root, (s * 0.3, y, z - 0.02))
    ec.box("tb", (W * 0.7, 0.16, 0.12), (0, 0, 0.1 + H / 2 + 0.08), m["satin"], e, 0.015)
    status_lamp("sl", (0, 0, 0.1 + H / 2 + 0.12), m, e)
    for s in (-1, 1):
        paneled_box(f"ps{s}", (0.56, 0.9, 0.5), (s * 1.08, c - 1.0, 0.33), m, root, mat=m["white"] if s > 0 else m["satin"], cols=2, rows=1)
        fan(f"pf{s}", (s * 1.08, c - 1.0, 0.63), 0.19, m, root)
        hose(f"ho{s}", [(s * 1.08, c - 0.5, 0.35), (s * 1.08, y - 0.1, 0.35), (s * 0.7, y - 0.1, 0.35)], 0.08, m, root)
        drum(f"dr{s}", (s * 1.1, b - 0.75, 0.38), 0.22, 0.8, m, root, "Y", bands=1)
    cabinet("cb", 0, f + 0.45, 0.06, 0.6, 0.34, 0.5, m, root)


# ------------------------------------------------------------------ trasmettitore (beacon) 3x3
def bc_base(root, m):
    f, c, b = start(root, m, 3, 3)
    module_slot("s1", -0.92, f + 0.62, 0.06, m, root); module_slot("s2", 0.92, f + 0.62, 0.06, m, root)
    return f, c, b


def bc_a(root, m):
    """guglia con isolatori"""
    f, c, b = bc_base(root, m)
    y = c + 0.2
    lathe("bs", [(0, 0), (1.2, 0), (1.2, 0.18), (0.9, 0.36), (0, 0.36)], (0, y, 0.06), m["iron"], root, 8, phase=PI / 8)
    bolts_ring("bq", (0, y, 0.27), 1.1, 32, m, root, size=0.05)
    for k in range(8):
        px, py, a = seg(k, 8, 0.98, 0, y)
        ec.box(f"rb{k}", (0.44, 0.1, 0.22), (px, py, 0.32), m["orange"] if k % 2 else m["iron"], root, 0.02, rotation=(0, 0.45, a))
    for k in range(5):
        torus(f"co{k}", 0.66 - 0.03 * k, 0.065, (0, y, 0.5 + k * 0.115), m["copper"], root)
    cyl("cc", 0.55, 0.55, (0, y, 0.7), m["graph"], root)
    ring("ct", (0, y, 1.06), 0.64, 0.08, m["iron"], root); bolts_ring("cb", (0, y, 1.11), 0.57, 16, m, root, size=0.05)
    lathe("ms", [(0.24, 0), (0.06, 1.5), (0, 1.5)], (0, y, 1.1), m["plain"], root, 24)
    for k in range(8):
        t = k / 8
        lathe(f"is{k}", [(0.05, 0), (0.34 - 0.2 * t, 0.03), (0.3 - 0.18 * t, 0.08), (0.05, 0.1)], (0, y, 1.18 + k * 0.155), m["white"] if k % 2 else m["chrome"], root, 36)
    sphere("tp", 0.1, (0, y, 2.66), m["cyan"], root); torus("tr", 0.19, 0.025, (0, y, 2.5), m["chrome"], root)
    for k in range(4):
        px, py, a = seg(k, 4, 0.5, 0, y, PI / 4)
        tube(f"st{k}", (px, py, 1.1), (px * 0.28, y + (py - y) * 0.28, 1.75), 0.035, m["orange"], root, v=10)
    for s in (-1, 1):
        hose(f"h{s}", [(s * 0.92, f + 0.9, 0.22), (s * 0.92, y - 0.5, 0.22), (s * 0.92, y - 0.1, 0.6), (s * 0.6, y - 0.1, 0.6)], 0.085, m, root, mat=m["copper"])
        vessel(f"v{s}", s * 1.12, b - 0.5, 0.08, 0.25, 0.65, m, root, top="nozzle", bands=1)
    cabinet("cbn", 0, f + 0.42, 0.06, 0.52, 0.3, 0.42, m, root)


def bc_b(root, m):
    """anelli orbitali"""
    f, c, b = bc_base(root, m)
    y, z = c + 0.3, 1.3
    lathe("bs", [(0, 0), (1.15, 0), (1.15, 0.22), (0.7, 0.42), (0.5, 0.42), (0, 0.42)], (0, y, 0.06), m["satin"], root)
    ring("br", (0, y, 0.24), 1.18, 0.09, m["iron"], root); bolts_ring("bb", (0, y, 0.26), 1.17, 28, m, root, size=0.05)
    for k in range(12):                                                              # settori di bobina sul piatto
        px, py, a = seg(k, 12, 0.8, 0, y, PI / 12)
        q = pivot(root, (px, py, 0.46), (0, 0.36, a))
        ec.box(f"cs{k}", (0.42, 0.26, 0.1), (0, 0, 0), m["iron"], q, 0.02)
        for j in range(4):
            ec.box(f"ct{k}{j}", (0.06, 0.3, 0.13), (-0.14 + j * 0.095, 0, 0.005), m["copper"], q, 0.015)
    cyl("cl", 0.26, 0.5, (0, y, 0.68), m["satin"], root); ring("co", (0, y, 0.6), 0.34, 0.1, m["orange"], root); ring("cp", (0, y, 0.9), 0.3, 0.06, m["iron"], root)
    sphere("sp", 0.34, (0, y, z), m["cyan"], root)
    for k in range(3):
        torus(f"sg{k}", 0.355, 0.03, (0, y, z), m["plain"], root, rot=(PI / 2, 0, k * PI / 3))
    torus("se", 0.36, 0.035, (0, y, z), m["iron"], root)
    for nm, R, rr, rot, mt in (("o1", 0.72, 0.055, (math.radians(25), math.radians(22), 0), "chrome"), ("o2", 1.0, 0.075, (math.radians(-18), math.radians(-14), 0), "satin")):
        e = pivot(root, (0, y, z), rot)
        torus(nm, R, rr, (0, 0, 0), m[mt], e)
        for k in range(12):
            a = k * PI / 6
            ec.box(f"{nm}c{k}", (rr * 3, rr * 2.2, rr * 3), (math.cos(a) * R, math.sin(a) * R, 0), (m["orange"] if k % 3 == 0 else m["copper"] if k % 3 == 1 else m["white"]), e, 0.012, rotation=(0, 0, a))
    for k in range(4):
        px, py, a = seg(k, 4, 1.05, 0, y, PI / 4)
        prism(f"su{k}", [(0, 0), (0.16, 0), (0.1, 0.8), (0.02, 0.8)], 0.12, m["plain"], pivot(root, (px, py, 0.2), (0, 0, a)))
    for s in (-1, 1):
        hose(f"h{s}", [(s * 0.92, f + 0.9, 0.25), (s * 0.92, y - 0.75, 0.25)], 0.1, m, root, mat=m["copper"])
        jbox(f"j{s}", (s * 1.15, b - 0.45, 0.3), m, root, size=(0.4, 0.4, 0.46), mat=m["satin"]); fan(f"jf{s}", (s * 1.15, b - 0.45, 0.57), 0.14, m, root)
    cabinet("cbn", 0, f + 0.42, 0.06, 0.52, 0.3, 0.46, m, root)


def bc_c(root, m):
    """quattro piloni"""
    f, c, b = bc_base(root, m)
    y = c + 0.25
    lathe("pl", [(0, 0), (1.3, 0), (1.3, 0.14), (0, 0.14)], (0, y, 0.06), m["iron"], root, 8, phase=PI / 8)
    ring("w0", (0, y, 0.24), 0.62, 0.12, m["satin"], root); tube_wall("w1", (0, y, 0.26), 0.45, 0.6, 0.2, m["orange"], root)
    ring("wg", (0, y, 0.33), 0.45, 0.02, m["cyan"], root)
    cyl("be", 0.05, 1.3, (0, y, 0.95), m["cyan"], root, v=16)
    torus("wt", 0.26, 0.03, (0, y, 0.37), m["chrome"], root)
    for k in range(6):
        ec.box(f"wb{k}", (0.9, 0.045, 0.05), (0, y, 0.37), m["iron"], root, 0.008, rotation=(0, 0, k * PI / 6))
    bolts_ring("pq", (0, y, 0.22), 1.16, 32, m, root, size=0.055)
    for s in (-1, 1):
        jbox(f"j{s}", (s * 1.12, y, 0.28), m, root, size=(0.34, 0.5, 0.4), mat=m["white"]); grille(f"jg{s}", (s * 1.12, y, 0.5), 0.26, 0.36, m, root, face="U", slats=4)
    for k in range(4):
        px, py, a = seg(k, 4, 1.08, 0, y, PI / 4)
        e = pivot(root, (px, py, 0.18), (0, 0, a + PI))
        pts = [(-0.18, 0), (0.22, 0), (0.22, 0.75), (0.62, 1.35), (0.62, 1.5), (0.42, 1.5), (-0.1, 0.95)]
        prism("py%d" % k, pts, 0.3, m["satin"], e)
        prism("pw%d" % k, [(-0.21, 0.02), (-0.16, 0.02), (-0.08, 0.96), (0.44, 1.53), (0.38, 1.55), (-0.14, 0.98)], 0.2, m["orange"] if k % 2 else m["white"], e)
        for j in range(5):
            ec.box(f"cw{k}{j}", (0.48, 0.4, 0.06), (0.02, 0, 0.16 + j * 0.12), m["copper"], e, 0.02)
        ring(f"em{k}", (0.66, 0, 1.42), 0.12, 0.16, m["chrome"], e, "X", 24); ring(f"eg{k}", (0.76, 0, 1.42), 0.07, 0.04, m["cyan"], e, "X", 20)
        rivets(f"rv{k}", (0.15, -0.16, 0.8), (0.5, -0.16, 1.35), 6, m, e, 0.045)
        cable(f"ca{k}", [(-0.05, 0.2, 0.1), (0.02, 0.2, 0.9), (0.45, 0.17, 1.4)], m, e, 0.03)
    sphere("sp", 0.2, (0, y, 1.62), m["cyan"], root); torus("sr", 0.28, 0.035, (0, y, 1.62), m["chrome"], root)
    for s in (-1, 1):
        hose(f"h{s}", [(s * 0.6, f + 0.75, 0.2), (s * 0.35, f + 0.75, 0.2), (s * 0.35, y - 0.55, 0.2)], 0.07, m, root)
    cabinet("cbn", 0, f + 0.36, 0.06, 0.46, 0.26, 0.4, m, root)


# ------------------------------------------------------------------ lampada 1x1
def lp_a(root, m):
    """faro basso"""
    more(m); f, c, b = span(1)
    ec.box("bs", (0.84, 1.0, 0.1), (0, c, 0.05), m["iron"], root, 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ring(f"b{sx}{sy}", (sx * 0.34, c + sy * 0.4, 0.12), 0.05, 0.05, m["steel"], root, v=12)
    lathe("hs", [(0, 0), (0.37, 0), (0.37, 0.1), (0.31, 0.2), (0, 0.2)], (0, c, 0.1), m["satin"], root, 40)
    ring("or", (0, c, 0.17), 0.385, 0.06, m["orange"], root)
    sphere("gl", 0.26, (0, c, 0.3), m["warm"], root, sz=0.6)
    for k in range(3):
        for j in range(8):
            a0, a1 = PI * j / 8, PI * (j + 1) / 8
            q = k * PI / 3
            P = lambda a: (math.cos(a) * 0.3 * math.cos(q), c + math.cos(a) * 0.3 * math.sin(q), 0.3 + math.sin(a) * 0.2)
            tube(f"cg{k}{j}", P(a0), P(a1), 0.022, m["chrome"], root, v=8)
    torus("ct", 0.3, 0.03, (0, c, 0.31), m["chrome"], root)
    jbox("jb", (0.3, f + 0.13, 0.14), m, root, size=(0.16, 0.1, 0.12), mat=m["white"])


def lp_b(root, m):
    """lanterna"""
    more(m); f, c, b = span(1)
    ec.box("bs", (0.6, 0.72, 0.08), (0, c, 0.04), m["iron"], root, 0.02)
    bolts_ring("bb", (0, c, 0.1), 0.25, 8, m, root, size=0.05)
    cyl("po", 0.09, 0.5, (0, c, 0.33), m["satin"], root, v=20); ring("pf", (0, c, 0.13), 0.17, 0.08, m["plain"], root, v=24)
    ring("po2", (0, c, 0.4), 0.11, 0.1, m["orange"], root, v=20)
    ring("lb", (0, c, 0.6), 0.25, 0.07, m["iron"], root, v=32); cyl("gl", 0.18, 0.28, (0, c, 0.76), m["warm"], root, v=28)
    for k in range(6):
        px, py, a = seg(k, 6, 0.21, 0, c, PI / 6)
        cyl(f"cg{k}", 0.02, 0.3, (px, py, 0.77), m["chrome"], root, v=8)
    lathe("cp", [(0.3, 0), (0.3, 0.04), (0.12, 0.16), (0.05, 0.22), (0, 0.22)], (0, c, 0.9), m["satin"], root, 32)
    ring("ct", (0, c, 0.92), 0.31, 0.04, m["white"], root, v=32)


def lp_c(root, m):
    """proiettore"""
    more(m); f, c, b = span(1)
    ec.box("bs", (0.7, 0.8, 0.08), (0, c, 0.04), m["iron"], root, 0.02)
    for s in (-1, 1):
        ec.box(f"yk{s}", (0.07, 0.22, 0.46), (s * 0.38, c, 0.3), m["orange"], root, 0.015)
        ring(f"kn{s}", (s * 0.43, c, 0.42), 0.08, 0.05, m["chrome"], root, "X", 16)
    e = pivot(root, (0, c, 0.42), (math.radians(-32), 0, 0))
    ec.box("hd", (0.66, 0.5, 0.22), (0, 0, 0) if False else (0, 0, 0), m["satin"], e, 0.04)
    e.rotation_euler = (math.radians(30), 0, 0)
    for k in range(7):
        ec.box(f"fn{k}", (0.03, 0.46, 0.12), (-0.27 + k * 0.09, 0, -0.14), m["alu"], e, 0.005)
    ec.box("bz", (0.6, 0.46, 0.03), (0, 0, 0.115), m["iron"], e, 0.015)
    for i in (-1, 1):
        for j in (-1, 1):
            ring(f"lr{i}{j}", (i * 0.145, j * 0.11, 0.135), 0.105, 0.03, m["chrome"], e, v=24)
            ring(f"lg{i}{j}", (i * 0.145, j * 0.11, 0.15), 0.082, 0.02, m["warm"], e, v=24)
    cable("ca", [(0.2, c + 0.3, 0.1), (0.2, c + 0.3, 0.3), (0.12, c + 0.15, 0.36)], m, root, 0.025)
    jbox("jb", (0.0, f + 0.16, 0.14), m, root, size=(0.2, 0.12, 0.14), mat=m["white"])


V = {
    "steel-furnace": ([("A", sf_a), ("B", sf_b), ("C", sf_c)], (5, 6), (0.6, -0.7), 0.9),
    "electric-furnace": ([("A", ef_a), ("B", ef_b), ("C", ef_c)], (6, 7), (0.7, -0.7), 0.9),
    "centrifuge": ([("A", cf_a), ("B", cf_b), ("C", cf_c)], (6, 8), (0.7, -0.9), 1.0),
    "lab": ([("A", lab_a), ("B", lab_b), ("C", lab_c)], (6, 7), (0.7, -0.7), 0.8),
    "radar": ([("A", rd_a), ("B", rd_b), ("C", rd_c)], (7, 8), (0.9, -1.0), 1.0),
    "beacon": ([("A", bc_a), ("B", bc_b), ("C", bc_c)], (7, 8), (0.9, -1.0), 0.8),
    "small-lamp": ([("A", lp_a), ("B", lp_b), ("C", lp_c)], (3, 3), (0.3, -0.2), 0.3),
}
if __name__ == "__main__":
    vs, fr, sh, bh = V[ENT]
    run_metal(OUT, ENT, vs, fr, sh, bh)
