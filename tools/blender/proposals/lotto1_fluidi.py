"""Lotto 1 fluidi, metallo con inserti verniciati.  blender -b -P fluidi2.py -- OUT entita"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa

OUT, ENT = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(OUT, exist_ok=True)
Z = pc.Z


def port(name, x, gy, m, root, inward, h=0.62, w=0.46):
    """Casotto arancio con volantino dove il tubo entra nella macchina. inward = +1 verso nord, -1 verso sud."""
    y = my(gy, Z) + inward * 0.15
    ec.box(name, (w, 0.42, h), (x, y, h / 2 + 0.03), m["orange"], root, 0.04)
    ec.box(name + "_h", (w + 0.01, 0.43, 0.07), (x, y, 0.11), m["hz"], root, 0.004)
    wheel(name + "_w", (x, y, h + 0.02), m, root, r=0.13)
    return y, h


# ------------------------------------------------------------------ pompa 1x2
PC = [((0, -0.5), "N"), ((0, 0.5), "S")]


def pump_base(root, m):
    plinth(root, m, 1, 2, hz_front=False, mat=m["deck"]); stubs(root, m, PC)
    f, c, b = span(2)
    for s in (-1, 1):
        ec.box(f"cu{s}", (0.06, b - f - 0.2, 0.1), (s * 0.43, c, 0.09), m["iron"], root, 0.01)
        rivets(f"cr{s}", (s * 0.43, f + 0.15, 0.145), (s * 0.43, b - 0.15, 0.145), 9, m, root, 0.04)
    tube("thru", (0, my(0.5, Z), Z), (0, my(-0.5, Z), Z), 0.19, m["pipe"], root)
    for y in (my(0.5, Z) + 0.02, my(-0.5, Z) - 0.02):
        ring(f"tf{y}", (0, y, Z), 0.29, 0.07, m["iron"], root, "Y", 32)
        bolts_ring(f"tb{y}", (0, y - 0.045, Z), 0.24, 8, m, root, axis="Y", size=0.05)
    return f, c, b


def arrow(x, y, z, k, m, root):
    a = ec.cone("ar", 0.17 * k, 0.0, 0.03, (x, y + 0.1 * k, z), m["white"], root, vertices=3, bevel=0)
    ec.box("at", (0.1 * k, 0.24 * k, 0.03), (x, y - 0.08 * k, z), m["white"], root, 0)
    a.data.transform(__import__("mathutils").Matrix.Identity(4))


def flat_arrow(x, y, z, L, w, mat, root):
    """Freccia piatta verso nord: triangolo e gambo."""
    me = bpy.data.meshes.new("arrow")
    v = [(x - w / 2, y, z), (x + w / 2, y, z), (x, y + L * 0.5, z), (x - w * 0.2, y - L * 0.5, z), (x + w * 0.2, y - L * 0.5, z), (x + w * 0.2, y, z), (x - w * 0.2, y, z)]
    me.from_pydata(v, [], [(0, 1, 2), (3, 4, 5, 6)])
    o = bpy.data.objects.new("arrow", me)
    bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat)
    o.parent = root


def pump_a(root, m):
    """centrifuga"""
    f, c, b = pump_base(root, m)
    ring("vo", (-0.1, c, 0.46), 0.42, 0.26, m["satin"], root, "X", 48)
    ring("vf", (-0.25, c, 0.46), 0.36, 0.06, m["iron"], root, "X", 48)
    ring("vo2", (0.02, c, 0.46), 0.43, 0.05, m["orange"], root, "X", 48)
    bolts_ring("vb", (-0.29, c, 0.46), 0.31, 10, m, root, axis="X", size=0.045)
    motor("mo", (0.27, c, 0.5), 0.23, 0.32, m, root, "X", 1)
    pipe_round("by", [(-0.36, f + 0.35, 0.3), (-0.36, c, 0.3), (-0.36, b - 0.4, 0.3)], 0.05, m, root, mat=m["chrome"])
    gauge("g", (-0.1, c - 0.43, 0.62), m, root, r=0.08)
    flat_arrow(0, my(-0.5, Z) - 0.35, Z + 0.21, 0.36, 0.26, m["white"], root)


def pump_b(root, m):
    """due pistoni"""
    f, c, b = pump_base(root, m)
    ec.box("bk", (0.74, 0.95, 0.42), (0, c, 0.3), m["satin"], root, 0.04)
    for j, y in enumerate((c - 0.26, c + 0.26)):
        for s in (-1, 1):
            cyl(f"cy{j}{s}", 0.16, 0.5, (s * 0.19, y, 0.7), m["plain"], root, v=28)
            for k in range(3):
                ring(f"cf{j}{s}{k}", (s * 0.19, y, 0.58 + k * 0.09), 0.185, 0.03, m["iron"], root, v=28)
            ring(f"ct{j}{s}", (s * 0.19, y, 0.94), 0.175, 0.1, m["orange"], root, v=28)
            cyl(f"cr{j}{s}", 0.05, 0.16, (s * 0.19, y, 1.04), m["chrome"], root, v=14)
        ec.box(f"yo{j}", (0.5, 0.09, 0.07), (0, y, 1.12), m["plain"], root, 0.015)
    hmi_panel("h", (0, c - 0.5, 0.34), 0.22, 0.12, m, root)
    flat_arrow(0, my(-0.5, Z) - 0.28, Z + 0.21, 0.3, 0.24, m["white"], root)


def pump_c(root, m):
    """in linea con freccia"""
    f, c, b = pump_base(root, m)
    ring("bd", (0, c, 0.4), 0.38, 0.85, m["satin"], root, "Y", 48)
    for y in (c - 0.45, c + 0.45):
        ring(f"bf{y}", (0, y, 0.4), 0.43, 0.08, m["iron"], root, "Y", 48)
        bolts_ring(f"bb{y}", (0, y - 0.05, 0.4), 0.38, 12, m, root, axis="Y", size=0.05)
    ec.box("pl", (0.44, 0.74, 0.12), (0, c, 0.78), m["orange"], root, 0.025)
    flat_arrow(0, c, 0.845, 0.6, 0.36, m["white"], root)
    for s in (-1, 1):
        motor(f"mo{s}", (s * 0.36, c, 0.26), 0.11, 0.5, m, root, "Y", -1, mat=m["alu"])
        for y in (c - 0.3, c + 0.3):
            ec.box(f"bo{s}{y}", (0.06, 0.06, 0.06), (s * 0.17, y, 0.85), m["steel"], root, 0.01)


# ------------------------------------------------------------------ pompa del petrolio 3x3
JC = [((1, -1), "N")]


def pj_base(root, m, wy):
    deck(root, m, 3, 3); stubs(root, m, JC)
    f, c, b = span(3)
    py, ph = port("po", 1, -1, m, root, -1)
    # testa di pozzo a sinistra: croce di valvole, flange, volantini
    x = -0.95
    ring("w0", (x, wy, 0.12), 0.36, 0.14, m["iron"], root)
    bolts_ring("w0b", (x, wy, 0.2), 0.31, 12, m, root, size=0.05)
    cyl("w1", 0.15, 0.65, (x, wy, 0.45), m["satin"], root, v=28)
    for z in (0.3, 0.55, 0.78):
        ring(f"wf{z}", (x, wy, z), 0.22, 0.06, m["iron"], root, v=28)
    ring("wo", (x, wy, 0.67), 0.18, 0.12, m["orange"], root, v=28)
    # linea di mandata dalla testa di pozzo al casotto
    pipe_round("ln", [(x, wy + 0.1, 0.42), (x, py - 0.1, 0.42), (0.75, py - 0.1, 0.42)], 0.11, m, root, bend=0.22, mat=m["chrome"])
    pipe_round("l2", [(x + 0.15, wy, 0.4), (-0.35, wy, 0.4), (-0.35, f + 0.4, 0.4), (-0.95, f + 0.4, 0.4), (-0.95, f + 0.4, 0.1)], 0.08, m, root)
    wheel("wv", (-0.35, wy - 0.4, 0.45), m, root, r=0.12)
    return f, c, b


def prism(name, pts, w, mat, par):
    """Solido estruso lungo Y da un profilo (x, z)."""
    n = len(pts)
    v = [(x, -w / 2, z) for x, z in pts] + [(x, w / 2, z) for x, z in pts]
    fc = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], fc)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = par
    return o


def pj_a(root, m):
    """bilanciere"""
    wy = 0.45
    f, c, b = pj_base(root, m, wy)
    ec.box("sk", (1.9, 0.9, 0.12), (0.35, wy, 0.12), m["iron"], root, 0.02)
    top = (0.05, wy, 1.7)
    for s in (-1, 1):
        for dx in (-0.45, 0.4):
            tube(f"lg{s}{dx}", (0.05 + dx, wy + s * 0.42, 0.15), (0.05, wy + s * 0.12, 1.7), 0.065, m["plain"], root, v=12)
        for t in (0.35, 0.65):
            x0 = 0.45 * (1 - t)
            tube(f"lx{s}{t}", (0.05 - x0, wy + s * (0.42 - 0.3 * t), 0.15 + 1.55 * t), (0.05 + x0 * 0.9, wy + s * (0.42 - 0.3 * t), 0.15 + 1.55 * t), 0.035, m["iron"], root, v=8)
    e_rot = math.radians(6)
    bpy.ops.object.empty_add(location=top); e = bpy.context.active_object; e.parent = root; e.rotation_euler = (0, e_rot, 0)
    ec.box("bm", (2.1, 0.2, 0.26), (0.05, 0, 0.1), m["satin"], e, 0.02)
    for z in (-0.02, 0.24):
        ec.box(f"bmf{z}", (2.1, 0.3, 0.045), (0.05, 0, z), m["orange"], e, 0.01)
    rivets("bmr", (-0.95, -0.11, 0.1), (1.05, -0.11, 0.1), 16, m, e, 0.05)
    # testa di cavallo: arco arancio con bordo cromato
    arc = [(-0.62 - 0.5 * math.cos(t), 0.02 + 0.62 * math.sin(t)) for t in [math.radians(-62 + i * 10.5) for i in range(12)]]
    prism("hh", arc + [(-0.62, 0.36), (-0.62, -0.16)], 0.3, m["orange"], e)
    for i in range(11):
        tube(f"hc{i}", (arc[i][0], -0.1, arc[i][1]), (arc[i + 1][0], -0.1, arc[i + 1][1]), 0.035, m["chrome"], e, v=8)
    prism("hw", [(-0.97, -0.12), (-0.97, 0.28), (-0.72, 0.24), (-0.72, -0.04)], 0.33, m["white"], e)
    ring("pv", (0, 0, 0), 0.14, 0.42, m["chrome"], e, "Y", 28)
    tube("rd", (-0.98, wy, 1.35), (-0.95, wy, 0.75), 0.035, m["chrome"], root)
    # manovella, contrappesi, biella, riduttore, motore
    ec.box("gb", (0.55, 0.6, 0.6), (0.88, wy, 0.46), m["satin"], root, 0.05)
    ec.box("gbt", (0.5, 0.54, 0.06), (0.88, wy, 0.79), m["white"], root, 0.015)
    for s in (-1, 1):
        ring(f"cw{s}", (0.88, wy + s * 0.4, 0.62), 0.36, 0.12, m["iron"], root, "Y", 40)
        ring(f"cwo{s}", (0.88, wy + s * 0.4 - 0.07, 0.62), 0.25, 0.03, m["orange"], root, "Y", 40)
        ring(f"cwh{s}", (0.88, wy + s * 0.4 - 0.09, 0.62), 0.09, 0.05, m["chrome"], root, "Y", 24)
        tube(f"pi{s}", (1.02, wy + s * 0.26, 0.8), (1.08, wy + s * 0.14, 1.65), 0.045, m["plain"], root, v=12)
    motor("mo", (0.75, f + 0.5, 0.3), 0.2, 0.5, m, root, "X", -1)
    cabinet("cb", 0.1, f + 0.45, 0.06, 0.44, 0.28, 0.5, m, root)


def pj_b(root, m):
    """martinetto"""
    wy = 0.6
    f, c, b = pj_base(root, m, wy)
    lattice("tw", -0.95, wy, 0.12, 1.9, 0.72, m, root, n=4, w1=0.5)
    cyl("rm", 0.17, 0.95, (-0.95, wy, 1.4), m["orange"], root, v=32)
    for z in (0.95, 1.4, 1.85):
        ring(f"rr{z}", (-0.95, wy, z), 0.2, 0.06, m["iron"], root, v=32)
    cyl("rd", 0.07, 0.5, (-0.95, wy, 2.05), m["chrome"], root, v=20)
    ring("cr", (-0.95, wy, 2.3), 0.18, 0.1, m["white"], root, v=28)
    ring_walk("wk", -0.95, wy, 1.0, 0.2, 0.52, m, root)
    # centralina idraulica: serbatoio, due pompe, accumulatori
    paneled_box("hp", (1.45, 1.05, 0.5), (0.62, 0.35, 0.33), m, root, mat=m["satin"], cols=3, rows=1)
    ec.box("hpt", (1.35, 0.95, 0.05), (0.62, 0.35, 0.61), m["iron"], root, 0.01)
    for k, x in enumerate((0.15, 0.5)):
        motor(f"hm{k}", (x, 0.35, 0.92), 0.15, 0.4, m, root, "Z", 1)
    for k in range(3):
        x = 0.82 + k * 0.2
        cyl(f"ac{k}", 0.085, 0.62, (x, 0.55, 0.95), m["plain"], root, v=20)
        sphere(f"acd{k}", 0.085, (x, 0.55, 1.26), m["orange"] if k % 2 == 0 else m["white"], root)
    grille("gr", (0.95, 0.05, 0.64), 0.55, 0.3, m, root, face="U")
    bundle("hs", [(0.1, 0.1, 0.66), (0.1, -0.35, 0.66), (-0.6, -0.35, 0.66), (-0.6, 0.35, 0.66), (-0.6, 0.35, 1.05), (-0.8, 0.5, 1.05)], 2, 0.045, m, root, off=(0.0, -0.12, 0))
    cabinet("cb", 0.95, f + 0.42, 0.06, 0.5, 0.3, 0.5, m, root)
    hmi_panel("h", (0.3, -0.2, 0.36), 0.3, 0.16, m, root)


def pj_c(root, m):
    """testa di pozzo"""
    wy = 0.6
    f, c, b = pj_base(root, m, wy)
    x = -0.95
    cyl("sp", 0.13, 1.1, (x, wy, 1.2), m["satin"], root, v=28)
    for k, z in enumerate((0.95, 1.25, 1.55)):
        ec.box(f"vb{k}", (0.36, 0.34, 0.2), (x, wy, z), m["orange"] if k % 2 == 0 else m["white"], root, 0.03)
        ring(f"vf{k}", (x, wy, z + 0.14), 0.2, 0.05, m["iron"], root, v=28)
        for s in (-1, 1):
            tube(f"vs{k}{s}", (x + s * 0.18, wy, z), (x + s * 0.4, wy, z), 0.03, m["chrome"], root, v=10)
            torus(f"vw{k}{s}", 0.12, 0.025, (x + s * 0.4, wy, z), m["yellow"], root, rot=(0, PI / 2, 0))
    ring("cp", (x, wy, 1.78), 0.16, 0.1, m["chrome"], root, v=28)
    # separatore orizzontale e gruppo motopompa
    drum("sep", (0.55, 0.95, 0.62), 0.34, 1.15, m, root, "X", bands=2, stripe=0.0)
    pipe_round("s1", [(x + 0.1, wy + 0.05, 0.85), (-0.45, wy + 0.05, 0.85), (-0.45, 0.95, 0.85), (-0.45, 0.95, 1.2), (0.3, 0.95, 1.2), (0.3, 0.95, 0.95)], 0.08, m, root, mat=m["chrome"])
    pump_unit("pu", 0.55, 0.0, 0.1, 1, m, root, k=1.7)
    pipe_round("s2", [(0.96, 0.0, 0.7), (0.96, 0.0, 0.95), (0.96, 0.62, 0.95)], 0.08, m, root)
    cabinet("cb", 0.25, f + 0.4, 0.06, 0.5, 0.28, 0.46, m, root)
    cabinet("cc", 0.85, f + 0.4, 0.06, 0.5, 0.28, 0.4, m, root, lamp=False)


# ------------------------------------------------------------------ raffineria 5x5
FC = [((-1, 2), "S"), ((1, 2), "S"), ((-2, -2), "N"), ((0, -2), "N"), ((2, -2), "N")]


def rf_base(root, m):
    deck(root, m, 5, 5); stubs(root, m, FC)
    f, c, b = span(5)
    for k, x in enumerate((-1, 1)):
        port(f"pi{k}", x, 2, m, root, 1)
    for k, x in enumerate((-2, 0, 2)):
        port(f"pu{k}", x, -2, m, root, -1)
    return f, c, b


def furnace(x, y, w, d, h, m, root, name="fu"):
    """Forno: cassa di lamiera rivettata, bocca incandescente con griglia, tetto arancio, camino."""
    paneled_box(name, (w, d, h), (x, y, h / 2 + 0.08), m, root, mat=m["satin"], cols=3, rows=2)
    ec.box(name + "_t", (w + 0.1, d + 0.1, 0.08), (x, y, h + 0.1), m["orange"], root, 0.02)
    ec.box(name + "_t2", (w - 0.12, d - 0.12, 0.08), (x, y, h + 0.14), m["alu"], root, 0.02)
    fan(name + "_fa", (x + w * 0.2, y - d * 0.14, h + 0.24), 0.34, m, root, blades=6)
    grille(name + "_rg", (x - w * 0.24, y - d * 0.22, h + 0.19), w * 0.36, d * 0.34, m, root, face="U", slats=5)
    ec.box(name + "_m", (w * 0.62, 0.08, h * 0.42), (x, y - d / 2 - 0.02, h * 0.42), m["iron"], root, 0.02)
    ec.box(name + "_g", (w * 0.52, 0.03, h * 0.32), (x, y - d / 2 - 0.06, h * 0.42), m["glow"], root, 0.003)
    for k in range(5):
        ec.box(f"{name}_b{k}", (0.045, 0.04, h * 0.36), (x - w * 0.22 + k * w * 0.11, y - d / 2 - 0.08, h * 0.42), m["iron"], root, 0.004)


def rack(name, x0, x1, y, z, m, root, n=4):
    """Rastrelliera di tubi est-ovest su cavalletti."""
    for x in (x0 + 0.1, (x0 + x1) / 2, x1 - 0.1):
        for s in (-1, 1):
            ec.box(f"{name}_p{x}{s}", (0.09, 0.09, z), (x, y + s * 0.26, z / 2), m["iron"], root, 0.01)
        ec.box(f"{name}_c{x}", (0.12, 0.72, 0.09), (x, y, z), m["orange"], root, 0.012)
    for k in range(n):
        yy = y - 0.24 + k * 0.48 / (n - 1)
        pipe_round(f"{name}_t{k}", [(x0, yy, z + 0.12), (x1, yy, z + 0.12)], 0.06, m, root, mat=(m["chrome"], m["pipe"], m["white"], m["pipe"])[k % 4])


def rf_a(root, m):
    """colonna"""
    f, c, b = rf_base(root, m)
    t = column("co", 0.95, c + 1.2, 0.08, 0.72, 2.7, m, root, walks=2)
    furnace(-1.25, c + 1.0, 1.7, 1.5, 1.2, m, root)
    stack("ch", -1.7, c + 1.35, 1.25, 0.22, 1.5, m, root)
    pipe_round("ov", [(0.95, c + 1.2, t), (0.95, c + 1.2, t + 0.32), (-0.1, c + 1.2, t + 0.32), (-0.1, c + 1.2, 0.5)], 0.14, m, root, bend=0.3, mat=m["chrome"])
    drum("d1", (-0.95, c - 0.75, 0.75), 0.45, 1.9, m, root, "X", bands=4, stripe=0.0)
    drum("d2", (1.15, c - 0.75, 0.62), 0.34, 1.4, m, root, "X", mat=m["alu"], bands=3, ends=m["white"])
    rack("rk", -2.2, 2.2, c - 1.55, 0.62, m, root)
    for k, x in enumerate((-1, 1)):
        pipe_round(f"in{k}", [(x, my(2, Z) + 0.2, 0.6), (x, my(2, Z) + 0.2, 0.95), (x, c - 1.4, 0.95), (x, c - 1.4, 0.75)], 0.11, m, root, mat=m["chrome"])
        pipe_round(f"up{k}", [(x * 1.6, c - 1.4, 0.75), (x * 1.6, c - 1.4, 1.3), (x * 1.6, c - 0.75, 1.3), (x * 1.6, c - 0.75, 0.95)], 0.1, m, root)
    cabinet("cb", 0, f + 0.6, 0.06, 0.7, 0.36, 0.62, m, root)
    pump_unit("p1", -1.85, f + 0.6, 0.06, -1, m, root, k=1.1)
    pump_unit("p2", 1.85, f + 0.6, 0.06, 1, m, root, k=1.1)


def rf_b(root, m):
    """due colonne"""
    f, c, b = rf_base(root, m)
    t1 = column("c1", -1.2, c + 1.15, 0.08, 0.66, 2.6, m, root, walks=2)
    t2 = column("c2", 1.15, c + 1.25, 0.08, 0.52, 1.9, m, root, walks=1, mat=m["alu"])
    pipe_round("x1", [(-1.2, c + 1.15, t1), (-1.2, c + 1.15, t1 + 0.3), (0.0, c + 1.15, t1 + 0.3), (0.0, c + 1.15, 1.5), (0.7, c + 1.15, 1.5)], 0.14, m, root, bend=0.3, mat=m["chrome"])
    pipe_round("x2", [(1.15, c + 1.25, t2), (1.15, c + 1.25, t2 + 0.25), (2.05, c + 1.25, t2 + 0.25), (2.05, c + 1.25, 0.5)], 0.12, m, root, bend=0.25)
    for k in range(3):
        x = -1.45 + k * 1.45
        for j, z in enumerate((0.4, 0.98)):
            drum(f"h{k}{j}", (x, c - 0.75, z), 0.26, 1.15, m, root, "Y", bands=2, saddles=(j == 0), mat=m["satin"] if j else m["alu"], ends=m["orange"] if j else m["white"])
        pipe_round(f"hp{k}", [(x + 0.32, c - 0.5, 0.45), (x + 0.5, c - 0.5, 0.45), (x + 0.5, c - 0.5, 1.0), (x + 0.28, c - 0.5, 1.0)], 0.075, m, root, mat=m["chrome"])
    rack("rk", -2.2, 2.2, c + 0.2, 1.35, m, root)
    for k, x in enumerate((-1, 1)):
        pipe_round(f"in{k}", [(x, my(2, Z) + 0.2, 0.6), (x, my(2, Z) + 0.2, 0.9), (x * 0.72, my(2, Z) + 0.2, 0.9), (x * 0.72, c - 0.3, 0.9)], 0.11, m, root, mat=m["chrome"])
    cabinet("cb", 0, f + 0.6, 0.06, 0.7, 0.36, 0.62, m, root)
    pump_unit("p1", -1.85, f + 0.6, 0.06, -1, m, root, k=1.1)
    pump_unit("p2", 1.85, f + 0.6, 0.06, 1, m, root, k=1.1)


def rf_c(root, m):
    """blocco compatto"""
    f, c, b = rf_base(root, m)
    paneled_box("bl", (4.2, 3.4, 1.05), (0, c - 0.15, 0.6), m, root, mat=m["satin"], cols=6, rows=2)
    ec.box("bt", (4.28, 3.48, 0.08), (0, c - 0.15, 1.15), m["iron"], root, 0.02)
    ec.box("bo", (4.22, 0.05, 0.16), (0, c - 1.87, 0.98), m["orange"], root, 0.01)
    zt = 1.19
    column("co", 0.0, c + 0.75, zt, 0.78, 1.3, m, root, walks=1)
    for s in (-1, 1):
        vessel(f"v{s}", s * 1.4, c + 0.75, zt, 0.46, 0.7, m, root, top="nozzle", bands=1, stripe_mat=m["orange"] if s < 0 else m["white"])
        pipe_round(f"vp{s}", [(s * 1.4, c + 0.75, zt + 1.0), (s * 1.4, c + 0.75, zt + 1.2), (s * 0.65, c + 0.75, zt + 1.2)], 0.11, m, root, bend=0.2, mat=m["chrome"])
        fan(f"fa{s}", (s * 1.55, c - 1.05, zt + 0.08), 0.4, m, root, blades=6)
        bolts_ring(f"fb{s}", (s * 1.55, c - 1.05, zt + 0.02), 0.52, 14, m, root, size=0.06)
        pipe_round(f"fr{s}", [(s * 1.0, my(2, Z) + 0.2, 0.6), (s * 1.0, my(2, Z) + 0.2, zt + 0.2), (s * 1.0, c - 0.2, zt + 0.2), (s * 1.0, c - 0.2, zt)], 0.12, m, root, bend=0.22, mat=m["chrome"])
    drum("dr", (0, c - 0.75, zt + 0.42), 0.3, 1.35, m, root, "X", mat=m["alu"], bands=3, stripe=0.0, z0=zt)
    for k, x in enumerate((-0.35, 0.0, 0.35)):
        stack(f"st{k}", x * 1.0, c - 1.45, zt, 0.1, 0.55, m, root)
    furnace_y = c - 1.87
    ec.box("gm", (1.0, 0.06, 0.5), (0, furnace_y, 0.45), m["iron"], root, 0.02)
    ec.box("gg", (0.86, 0.03, 0.36), (0, furnace_y - 0.04, 0.45), m["glow"], root, 0.003)
    for k in range(6):
        ec.box(f"gb{k}", (0.05, 0.04, 0.4), (-0.375 + k * 0.15, furnace_y - 0.06, 0.45), m["iron"], root, 0.004)
    grille("g1", (-1.6, furnace_y, 0.5), 0.6, 0.5, m, root, slats=5)
    hmi_panel("h", (1.6, furnace_y - 0.01, 0.55), 0.46, 0.26, m, root)
    status_lamp("sl", (1.95, c - 1.7, zt), m, root)
    cabinet("cb", 0, f + 0.55, 0.06, 0.7, 0.36, 0.5, m, root)
    for q in (-1, 1):
        pump_unit(f"pp{q}", q * 1.85, f + 0.6, 0.06, q, m, root, k=1.15)
        pipe_round(f"pq{q}", [(q * 2.12, f + 0.6, 0.45), (q * 2.12, f + 0.6, 0.7), (q * 2.12, f + 1.35, 0.7), (q * 2.12, f + 1.35, 0.2)], 0.08, m, root)


# ------------------------------------------------------------------ impianto chimico 3x3
CC = [((-1, -1), "N"), ((1, -1), "N"), ((-1, 1), "S"), ((1, 1), "S")]


def cp_base(root, m):
    deck(root, m, 3, 3); stubs(root, m, CC)
    for k, x in enumerate((-1, 1)):
        port(f"o{k}", x, 1, m, root, 1, h=0.55, w=0.42)
        port(f"i{k}", x, -1, m, root, 1, h=0.55, w=0.42)
    return span(3)


def cp_a(root, m):
    """due reattori"""
    f, c, b = cp_base(root, m)
    z, yi = 0.1, my(-1, Z) + 0.15
    for k, x in enumerate((-0.68, 0.68)):
        s = 1 if x > 0 else -1
        t = vessel(f"v{k}", x, 1.45, z, 0.64, 1.25, m, root)
        pipe_round(f"r{k}", [(s, yi + 0.25, 0.5), (s, yi + 0.25, t + 0.22), (x - s * 0.12, yi + 0.25, t + 0.22), (x - s * 0.12, 1.8, t + 0.22),
                             (x - s * 0.12, 1.8, t - 0.12)], 0.1, m, root, bend=0.2, mat=m["chrome"])
        pump_unit(f"p{k}", s * 0.78, -0.3, z, s, m, root, k=1.12)
        pipe_round(f"a{k}", [(s * 0.96, 0.42, z + 0.5), (s * 1.22, 0.42, z + 0.5), (s * 1.22, -0.3, z + 0.5), (s * 1.22, -0.3, z + 0.24), (s * 1.12, -0.3, z + 0.24)],
                   0.085, m, root, bend=0.12)
        pipe_round(f"d{k}", [(s * 0.36, 0.86, z + 0.98), (s * 0.36, 0.42, z + 0.98), (s * 0.36, 0.42, z + 0.75)], 0.08, m, root, bend=0.12, mat=m["chrome"])
    drum("hx", (0, 0.42, z + 0.5), 0.29, 1.7, m, root, "X", mat=m["alu"], bands=3, stripe=0.0, z0=z)
    cabinet("cab", 0, -0.62, z, 0.62, 0.34, 0.66, m, root)
    catwalk("walk", -0.17, 0.17, 0.95, 2.3, z + 1.35, m, root, rail_sides="EW")
    ladder("lad", 0.0, 0.9, z, z + 1.35, m, root)


def cp_b(root, m):
    """sfera"""
    f, c, b = cp_base(root, m)
    C = (0, c + 0.6, 1.2)
    r = 0.92
    ring("bs", (0, C[1], 0.16), 0.98, 0.16, m["iron"], root, v=56)
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 8
        x, y = math.cos(a) * 0.88, C[1] + math.sin(a) * 0.88
        cyl(f"lg{k}", 0.085, 1.05, (x, y, 0.65), m["orange"] if k % 2 else m["white"], root, v=20)
        ring(f"lf{k}", (x, y, 0.24), 0.14, 0.05, m["plain"], root, v=20)
    sphere("sp", r, C, m["satin"], root)
    torus("eq", r + 0.01, 0.06, C, m["iron"], root)
    bolts_ring("eb", (0, C[1], C[2] + 0.06), r + 0.03, 26, m, root, size=0.055)
    zz = 0.5
    ring("ob", (0, C[1], C[2] + zz), math.sqrt(r * r - zz * zz) + 0.035, 0.13, m["orange"], root, v=56)
    ring_walk("wk", 0, C[1], C[2] + 0.83, 0.2, 0.52, m, root)
    ec.box("gb", (0.3, 0.3, 0.16), (0, C[1], C[2] + 0.95), m["alu"], root, 0.02)
    motor("mo", (0, C[1], C[2] + 1.2), 0.17, 0.34, m, root, "Z", 1)
    ladder("ld", 0.0, C[1] - r - 0.1, 0.1, 1.75, m, root)
    yi = my(-1, Z) + 0.15
    for k, s in enumerate((-1, 1)):
        pipe_round(f"r{k}", [(s * 1.1, yi, 0.5), (s * 1.1, yi, 1.55), (s * 1.1, C[1] - 0.05, 1.55), (s * 0.78, C[1] - 0.05, 1.55)], 0.11, m, root, bend=0.22, mat=m["chrome"])
        pump_unit(f"p{k}", s * 0.72, -0.2, 0.08, s, m, root, k=1.15)
        pipe_round(f"u{k}", [(s * 0.35, C[1] - 0.75, 0.7), (s * 0.35, 0.15, 0.7), (s * 1.2, 0.15, 0.7), (s * 1.2, -0.2, 0.7), (s * 1.2, -0.2, 0.32), (s * 1.08, -0.2, 0.32)], 0.085, m, root, bend=0.14)
    gauge("g", (0.4, C[1] - r * 0.93, 1.2), m, root, r=0.11)
    cabinet("cab", 0, f + 0.62, 0.08, 0.62, 0.34, 0.6, m, root)


def cp_c(root, m):
    """vasche"""
    f, c, b = cp_base(root, m)
    paneled_box("bl", (2.6, 2.2, 0.62), (0, c + 0.55, 0.4), m, root, mat=m["satin"], cols=4, rows=1)
    y = c + 0.6
    for k, x in enumerate((-0.64, 0.64)):
        cyl(f"va{k}", 0.6, 0.6, (x, y, 0.85), m["satin"], root, v=56)
        ring(f"vo{k}", (x, y, 0.93), 0.61, 0.15, m["orange"] if k == 0 else m["white"], root, v=56)
        ring(f"vr{k}", (x, y, 1.15), 0.66, 0.08, m["iron"], root, v=56)
        bolts_ring(f"vb{k}", (x, y, 1.2), 0.61, 18, m, root, size=0.05)
        ring(f"vl{k}", (x, y, 1.19), 0.53, 0.02, m["hmi"], root, v=56)
        for j in range(3):
            ec.box(f"pd{k}{j}", (0.9, 0.09, 0.03), (x, y, 1.21), m["chrome"], root, 0.005, rotation=(0, 0, j * PI / 3 + 0.3))
        cyl(f"sh{k}", 0.05, 0.4, (x, y, 1.4), m["chrome"], root, v=16)
        ec.box(f"gb{k}", (0.28, 0.28, 0.12), (x, y, 1.6), m["alu"], root, 0.02)
        motor(f"mo{k}", (x, y, 1.82), 0.14, 0.28, m, root, "Z", 1)
    ec.box("be", (2.65, 0.16, 0.1), (0, y, 1.5), m["orange"], root, 0.015)
    for s in (-1, 1):
        ec.box(f"bp{s}", (0.11, 0.16, 0.9), (s * 1.3, y, 1.05), m["iron"], root, 0.015)
        pipe_round(f"r{s}", [(s * 1.0, my(-1, Z) + 0.3, 0.5), (s * 1.0, my(-1, Z) + 0.3, 1.45), (s * 0.75, my(-1, Z) + 0.3, 1.45), (s * 0.75, y + 0.4, 1.45), (s * 0.75, y + 0.4, 1.22)],
                   0.09, m, root, bend=0.16, mat=m["chrome"])
        pipe_round(f"d{s}", [(s * 0.6, y - 1.1, 0.45), (s * 0.6, 0.0, 0.45), (s * 1.0, 0.0, 0.45), (s * 1.0, my(1, Z) + 0.25, 0.45)], 0.11, m, root, bend=0.18)
        valve(f"dv{s}", (s * 0.6, y - 1.25, 0.5), m, root, r=0.12)
    cabinet("cab", 0, f + 0.6, 0.08, 0.6, 0.34, 0.6, m, root)
    ladder("ld", 0.0, y - 1.15, 0.1, 0.75, m, root)


V = {
    "pump": ([("A", pump_a), ("B", pump_b), ("C", pump_c)], (3, 4), (0.4, -0.3), 0.7),
    "pumpjack": ([("A", pj_a), ("B", pj_b), ("C", pj_c)], (6, 7), (0.6, -0.9), 1.2),
    "oil-refinery": ([("A", rf_a), ("B", rf_b), ("C", rf_c)], (9, 11), (1.0, -1.6), 1.9),
    "chemical-plant": ([("A", cp_a), ("B", cp_b), ("C", cp_c)], (6, 8), (0.6, -1.2), 1.6),
}
vs, fr, sh, bh = V[ENT]
run_metal(OUT, ENT, vs, fr, sh, bh)
