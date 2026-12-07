"""Lotto 1 energia, metallo con inserti verniciati.  blender -b -P energia2.py -- OUT entita"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *  # noqa
import json

OUT, ENT = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(OUT, exist_ok=True)
Z = pc.Z


def empty(root, loc, rx=0.0, rz=0.0):
    bpy.ops.object.empty_add(location=loc)
    e = bpy.context.active_object
    e.parent = root
    e.rotation_euler = (math.radians(rx), 0, math.radians(rz))
    return e


# ------------------------------------------------------------------ pannello solare 3x3
def module(name, w, l, nx, ny, m, par, corners=True):
    """Modulo fotovoltaico: telaio d'alluminio, celle separate, sbarre cromate, angolari arancio."""
    ec.box(name + "_bk", (w, l, 0.05), (0, 0, 0), m["alu"], par, 0.012)
    ec.box(name + "_in", (w - 0.09, l - 0.09, 0.02), (0, 0, 0.022), m["black"], par, 0)
    cw, cl = (w - 0.12) / nx, (l - 0.12) / ny
    for i in range(nx):
        for j in range(ny):
            x, y = -w / 2 + 0.06 + cw * (i + 0.5), -l / 2 + 0.06 + cl * (j + 0.5)
            ec.box(f"{name}_c{i}_{j}", (cw - 0.03, cl - 0.03, 0.02), (x, y, 0.036), m["glass"] if (i + j) % 2 else m["glass2"], par, 0.006)
            for t in (-0.22, 0.22):
                ec.box(f"{name}_s{i}_{j}_{t}", (0.016, cl - 0.04, 0.006), (x + t * cw, y, 0.049), m["chrome"], par, 0)
    if corners:
        for sx in (-1, 1):
            for sy in (-1, 1):
                ec.box(f"{name}_k{sx}{sy}", (0.14, 0.14, 0.075), (sx * (w / 2 - 0.05), sy * (l / 2 - 0.05), 0.01), m["orange"], par, 0.012)


def solar_mats(m):
    g = m["glass"].copy()
    g.name = "glass2"
    for mat, col in ((m["glass"], (0.02, 0.09, 0.28, 1)), (g, (0.03, 0.14, 0.38, 1))):
        b = mat.node_tree.nodes["Principled BSDF"].inputs
        b["Base Color"].default_value, b["Metallic"].default_value, b["Roughness"].default_value = col, 0.55, 0.22
    m["glass2"] = g


def solar_a(root, m):
    """file inclinate"""
    solar_mats(m); deck(root, m, 3, 3)
    f, c, b = span(3)
    for k, y in enumerate((c - 1.3, c + 0.05, c + 1.4)):
        tube(f"tq{k}", (-1.38, y, 0.5), (1.38, y, 0.5), 0.06, m["chrome"], root)
        for sx in (-1.15, 0, 1.15):
            tube(f"l1{k}{sx}", (sx, y + 0.3, 0.08), (sx, y, 0.5), 0.035, m["iron"], root, v=10)
            tube(f"l2{k}{sx}", (sx, y - 0.3, 0.08), (sx, y, 0.5), 0.035, m["iron"], root, v=10)
        e = empty(root, (0, y, 0.6), 24)
        for sx in (-0.68, 0.68):
            q = empty(e, (sx, 0, 0))
            module(f"m{k}{sx}", 1.31, 0.98, 4, 2, m, q)
        motor(f"am{k}", (1.4, y - 0.02, 0.5), 0.09, 0.16, m, root, "X", 1)
    cabinet("inv", -1.0, f + 0.28, 0.06, 0.46, 0.26, 0.4, m, root)
    cable("cb", [(-0.76, f + 0.22, 0.1), (1.3, f + 0.22, 0.1), (1.3, b - 0.4, 0.1)], m, root, 0.03)


def solar_b(root, m):
    """inseguitore su ralla"""
    solar_mats(m); deck(root, m, 3, 3)
    f, c, b = span(3)
    y = c - 0.35
    ring("base", (0, y, 0.12), 0.75, 0.16, m["iron"], root)
    bolts_ring("bb", (0, y, 0.21), 0.68, 16, m, root)
    ring("ralla", (0, y, 0.26), 0.55, 0.12, m["chrome"], root)
    ring("hz", (0, y, 0.19), 0.77, 0.05, m["hz"], root)
    cyl("mast", 0.26, 0.55, (0, y, 0.55), m["satin"], root)
    for sx in (-1, 1):
        tube(f"ram{sx}", (sx * 0.35, y - 0.75, 0.2), (sx * 0.42, y - 0.5, 0.5), 0.07, m["orange"], root)
        tube(f"rod{sx}", (sx * 0.42, y - 0.5, 0.5), (sx * 0.45, y - 0.35, 0.66), 0.035, m["chrome"], root)
    e = empty(root, (0, c + 0.25, 1.1), 20)
    for i in (-1, 1):
        for j in (-1, 1):
            module(f"m{i}{j}", 1.4, 1.36, 4, 4, m, empty(e, (i * 0.71, j * 0.69, 0)))
    ec.box("spine", (0.07, 2.76, 0.1), (0, 0, 0.03), m["plain"], e, 0.01)
    ec.box("spine2", (2.84, 0.07, 0.1), (0, 0, 0.03), m["plain"], e, 0.01)
    ring("hub", (0, 0, 0.08), 0.14, 0.06, m["orange"], e)
    cabinet("inv", -1.05, f + 0.3, 0.06, 0.5, 0.28, 0.45, m, root)
    motor("slew", (0.95, f + 0.35, 0.22), 0.14, 0.3, m, root, "X", 1)
    cable("cb", [(-0.8, f + 0.3, 0.12), (0.7, f + 0.3, 0.12)], m, root, 0.03)


def solar_c(root, m):
    """piastra raffreddata"""
    solar_mats(m); deck(root, m, 3, 3)
    f, c, b = span(3)
    d = (b - f - 0.35) / 3
    ec.box("bed", (2.8, b - f - 0.25, 0.2), (0, c, 0.14), m["satin"], root, 0.03)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            if i or j:
                module(f"m{i}{j}", 0.82, d - 0.12, 2, 3, m, empty(root, (i * 0.92, c + j * d, 0.3)))
    for s in (-0.46, 0.46):
        pipe_round(f"cp{s}", [(s, f + 0.2, 0.32), (s, b - 0.2, 0.32)], 0.04, m, root, mat=m["chrome"])
    for s in (-0.5, 0.5):
        pipe_round(f"cq{s}", [(-1.35, c + s * d, 0.33), (1.35, c + s * d, 0.33)], 0.04, m, root)
    ec.box("jb", (0.6, d * 0.62, 0.3), (0, c, 0.4), m["white"], root, 0.03)
    ec.box("jbt", (0.64, d * 0.66, 0.05), (0, c, 0.56), m["orange"], root, 0.015)
    for k in range(5):
        ec.box(f"fin{k}", (0.5, 0.05, 0.12), (0, c - 0.3 + k * 0.15, 0.63), m["alu"], root, 0.006)
    hmi_panel("h", (0, c - d * 0.31 - 0.02, 0.4), 0.28, 0.12, m, root)
    status_lamp("l", (0.22, c + 0.38, 0.58), m, root)


# ------------------------------------------------------------------ accumulatore 2x2
def cell(name, x, y, z, r, h, m, root, stripe=None):
    """Elemento cilindrico: mantello, fasce, coperchio isolato con polo cromato."""
    ring(name + "_s", (x, y, z + 0.06), r * 1.07, 0.12, m["iron"], root)
    cyl(name, r, h, (x, y, z + h / 2), m["satin"], root, v=48)
    for t in (0.3, 0.6):
        ring(f"{name}_b{t}", (x, y, z + h * t), r * 1.03, 0.04, m["iron"], root)
    ring(name + "_o", (x, y, z + h * 0.83), r * 1.012, h * 0.16, stripe or m["orange"], root)
    ring(name + "_t", (x, y, z + h), r * 1.05, 0.07, m["iron"], root)
    bolts_ring(name + "_tb", (x, y, z + h + 0.04), r * 0.88, 10, m, root, size=0.035)
    ring(name + "_l", (x, y, z + h + 0.05), r * 0.68, 0.05, m["alu"], root)
    for k in range(3):
        ring(f"{name}_i{k}", (x, y, z + h + 0.1 + k * 0.06), r * 0.3, 0.035, m["white"], root, v=24)
    cyl(name + "_p", r * 0.14, 0.3, (x, y, z + h + 0.2), m["chrome"], root, v=16)


def charge(name, x, y, z, h, m, root, n=6):
    ec.box(name, (0.17, 0.05, h), (x, y, z + h / 2), m["iron"], root, 0.01)
    for k in range(n):
        ec.box(f"{name}_{k}", (0.1, 0.02, h / n * 0.6), (x, y - 0.03, z + (k + 0.5) * h / n), m["hmi"], root, 0.002)


def acc_a(root, m):
    """quattro celle"""
    deck(root, m, 2, 2)
    f, c, b = span(2)
    for i, x in enumerate((-0.46, 0.46)):
        for j, y in enumerate((c - 0.45, c + 0.5)):
            cell(f"c{i}{j}", x, y, 0.08, 0.42, 1.1, m, root)
            charge(f"ch{i}{j}", x, y - 0.43, 0.25, 0.5, m, root)
    for y in (c - 0.45, c + 0.5):
        ec.box(f"bus{y}", (1.05, 0.1, 0.05), (0, y, 1.5), m["chrome"], root, 0.01)
    ec.box("busm", (0.1, 1.05, 0.05), (0.0, c, 1.54), m["orange"], root, 0.01)
    for s in (-1, 1):
        ec.box(f"fr{s}", (0.07, 1.95, 0.12), (s * 0.91, c - 0.02, 0.62), m["iron"], root, 0.01)
        for y in (f + 0.45, b - 0.4):
            ec.box(f"pt{s}{y}", (0.08, 0.08, 0.75), (s * 0.91, y, 0.4), m["iron"], root, 0.01)
    ec.box("frf", (1.8, 0.07, 0.12), (0, f + 0.47, 0.24), m["orange"], root, 0.01)
    cable("k", [(0, c, 1.5), (0, c, 0.3), (0, f + 0.2, 0.12)], m, root, 0.035)


def acc_b(root, m):
    """armadio a moduli"""
    deck(root, m, 2, 2)
    f, c, b = span(2)
    y0 = f + 0.3
    ec.box("core", (1.72, 1.8, 1.15), (0, y0 + 0.9, 0.65), m["satin"], root, 0.03)
    for i in range(3):
        for j in range(3):
            x, z = -0.55 + i * 0.55, 0.28 + j * 0.36
            ec.box(f"mo{i}{j}", (0.5, 0.07, 0.31), (x, y0 - 0.02, z), m["alu"] if (i + j) % 2 else m["iron"], root, 0.015)
            ec.box(f"mh{i}{j}", (0.22, 0.04, 0.035), (x, y0 - 0.07, z - 0.08), m["chrome"], root, 0.005)
            ec.box(f"ml{i}{j}", (0.3, 0.02, 0.05), (x, y0 - 0.06, z + 0.07), m["hmi"], root, 0.002)
    for s in (-1, 1):
        for y in (y0 - 0.02, y0 + 1.8):
            ec.box(f"po{s}{y}", (0.13, 0.13, 1.25), (s * 0.88, y, 0.67), m["orange"], root, 0.02)
        rivets(f"rv{s}", (s * 0.88, y0 - 0.095, 0.15), (s * 0.88, y0 - 0.095, 1.25), 9, m, root)
    ec.box("roof", (1.6, 1.7, 0.06), (0, y0 + 0.9, 1.25), m["iron"], root, 0.015)
    for k in range(9):
        ec.box(f"fi{k}", (0.05, 0.75, 0.16), (-0.64 + k * 0.16, y0 + 0.45, 1.36), m["alu"], root, 0.006)
    for x in (-0.4, 0.4):
        fan(f"fa{x}", (x, y0 + 1.3, 1.34), 0.27, m, root, blades=5)
    for x in (-0.3, 0.3):
        for k in range(3):
            ring(f"in{x}{k}", (x, y0 + 1.75, 1.32 + k * 0.07), 0.09, 0.04, m["white"], root, v=20)
        cyl(f"tp{x}", 0.04, 0.36, (x, y0 + 1.75, 1.45), m["chrome"], root, v=14)


def acc_c(root, m):
    """condensatori con bobina"""
    deck(root, m, 2, 2)
    f, c, b = span(2)
    for s in (-1, 1):
        cell(f"c{s}", s * 0.56, c + 0.4, 0.08, 0.38, 1.35, m, root, stripe=m["white"])
        charge(f"ch{s}", s * 0.56, c - 0.0, 0.3, 0.75, m, root, n=7)
    ec.box("bus", (1.3, 0.12, 0.06), (0, c + 0.4, 1.78), m["orange"], root, 0.012)
    ring("coil_c", (0, c - 0.72, 0.4), 0.22, 1.35, m["iron"], root, "X")
    for k in range(13):
        torus(f"w{k}", 0.25, 0.04, (-0.54 + k * 0.09, c - 0.72, 0.4), m["chrome"] if k % 4 else m["orange"], root, rot=(0, PI / 2, 0))
    for s in (-1, 1):
        ec.box(f"cs{s}", (0.12, 0.6, 0.64), (s * 0.7, c - 0.72, 0.38), m["satin"], root, 0.03)
        ring(f"cb{s}", (s * 0.78, c - 0.72, 0.4), 0.15, 0.05, m["orange"], root, "X", 24)
        pipe_round(f"pp{s}", [(s * 0.7, c - 0.72, 0.7), (s * 0.7, c - 0.72, 0.95), (s * 0.2, c - 0.2, 0.95), (s * 0.2, c + 0.4, 0.95)],
                   0.045, m, root)
    ec.box("jb", (0.3, 0.2, 0.5), (0, c + 0.1, 0.35), m["white"], root, 0.02)


# ------------------------------------------------------------------ turbina 3x5 (lunga 5*sqrt2 nel modello)
TC = [((0, -2), "N"), ((0, 2), "S")]


def turb_base(root, m):
    deck(root, m, 3, 5); stubs(root, m, TC)
    f, c, b = span(5)
    for k, y in enumerate((my(2, Z) + 0.12, my(-2, Z) - 0.1)):
        ec.box(f"vb{k}", (0.62, 0.45, 0.66), (0, y, 0.34), m["orange"], root, 0.05)
        ec.box(f"vbh{k}", (0.63, 0.46, 0.07), (0, y, 0.1), m["hz"], root, 0.004)
        wheel(f"vw{k}", (0, y, 0.67), m, root, r=0.15)
    return f, c, b


def blades(name, c, r, n, m, root, mat=None, hub=0.3):
    """Girante vista di fronte (asse Y) inclinata verso la camera dal chiamante tramite root."""
    for k in range(n):
        a = 2 * PI * k / n
        ec.box(f"{name}{k}", (r * 0.1, 0.05, r * (1 - hub)), (c[0] + math.sin(a) * r * (1 + hub) / 2, c[1], c[2] + math.cos(a) * r * (1 + hub) / 2),
               mat or m["chrome"], root, 0.004, rotation=(0, a, 0.5))


def casing(name, y0, y1, r, z, m, root, mat=None, rings=4, split=True):
    """Carcassa lungo Y con anelli flangiati e linea di giunzione bullonata sui fianchi."""
    cyl(name, r, y1 - y0, (0, (y0 + y1) / 2, z), mat or m["satin"], root, axis="Y", v=64)
    for k in range(rings):
        y = y0 + k * (y1 - y0) / (rings - 1)
        ring(f"{name}_r{k}", (0, y, z), r * 1.07, 0.09, m["iron"], root, "Y", 64)
        bolts_ring(f"{name}_b{k}", (0, y - 0.05, z), r * 1.02, 22, m, root, axis="Y", size=0.045)
    if split:
        for s in (-1, 1):
            ec.box(f"{name}_sp{s}", (0.16, y1 - y0, 0.09), (s * (r + 0.02), (y0 + y1) / 2, z + 0.05), m["iron"], root, 0.01)
            rivets(f"{name}_sv{s}", (s * (r + 0.04), y0, z + 0.11), (s * (r + 0.04), y1, z + 0.11), int((y1 - y0) * 6), m, root, 0.045)


def genset(y, z, m, root, w=2.0, L=1.5):
    """Generatore: cassa d'acciaio alettata, coperchio arancio con due ventole, quadro."""
    ec.box("gen", (w, L, 1.0), (0, y, 0.6), m["satin"], root, 0.05)
    for s in (-1, 1):
        for k in range(6):
            ec.box(f"gf{s}{k}", (0.08, 0.1, 0.8), (s * (w / 2 + 0.02), y - L / 2 + 0.2 + k * (L - 0.4) / 5, 0.6), m["alu"], root, 0.008)
    ec.box("gent", (w - 0.12, L - 0.14, 0.08), (0, y, 1.13), m["orange"], root, 0.02)
    for s in (-1, 1):
        fan(f"gfan{s}", (s * w * 0.23, y, 1.22), 0.34, m, root, blades=6)
    hmi_panel("gh", (w * 0.28, y - L / 2 - 0.02, 0.75), 0.34, 0.2, m, root)
    grille("gg", (-w * 0.24, y - L / 2 - 0.02, 0.6), 0.7, 0.55, m, root, slats=5)
    status_lamp("gl", (w / 2 - 0.12, y + L / 2 - 0.15, 1.12), m, root)


def bearing(y, z, r, m, root):
    """Testata verso il generatore: disco bianco bullonato, supporto arancio, albero cromato."""
    ring("be0", (0, y - 0.06, z), r * 0.86, 0.06, m["white"], root, "Y", 48)
    bolts_ring("beb", (0, y - 0.1, z), r * 0.74, 14, m, root, axis="Y", size=0.06)
    ring("be1", (0, y - 0.12, z), r * 0.5, 0.1, m["orange"], root, "Y", 40)
    ring("be2", (0, y - 0.2, z), r * 0.25, 0.2, m["chrome"], root, "Y", 32)


def turb_a(root, m):
    """girante a vista"""
    f, c, b = turb_base(root, m)
    z = 0.95
    genset(f + 1.45, z, m, root)
    casing("ca", -0.35, 1.15, 0.86, z, m, root, rings=4)
    bearing(-0.35, z, 0.86, m, root)
    cyl("neck", 0.6, 1.0, (0, 1.6, z), m["alu"], root, axis="Y", v=48)
    ring("st", (0, 0.4, z), 0.872, 0.3, m["orange"], root, "Y", 64)
    # bocca d'aspirazione inclinata con la girante, come nel vanilla
    e = empty(root, (0, 2.6, 1.25), -55)
    ring("mouth", (0, 0, 0), 1.08, 0.34, m["plain"], e, "Y", 64)
    torus("lip", 1.04, 0.11, (0, -0.18, 0), m["chrome"], e, rot=(PI / 2, 0, 0))
    ring("bore", (0, -0.175, 0), 0.94, 0.02, m["black"], e, "Y", 64)
    blades("bl", (0, -0.22, 0), 0.92, 22, m, e)
    cap = sphere("spin", 0.28, (0, -0.24, 0), m["orange"], e)
    bolts_ring("mb", (0, -0.2, 0), 1.13, 24, m, e, axis="Y", size=0.05)
    for s in (-1, 1):
        for y in (0.1, 0.9):
            ec.box(f"sd{s}{y}", (0.5, 0.3, 0.6), (s * 0.6, y, 0.36), m["iron"], root, 0.03)
        pipe_round(f"sp{s}", [(s * 0.35, my(-2, Z) - 0.15, 0.45), (s * 1.2, my(-2, Z) - 0.15, 0.45), (s * 1.2, 0.65, 0.45), (s * 1.2, 0.65, 1.2),
                              (s * 0.7, 0.65, 1.2)], 0.11, m, root, bend=0.25, mat=m["chrome"])
        pipe_round(f"oil{s}", [(s * 1.12, 0.4, 0.3), (s * 1.12, 0.4, 0.85), (s * 0.82, 0.4, 1.1)], 0.05, m, root)


def turb_b(root, m):
    """carenata"""
    f, c, b = turb_base(root, m)
    y0, y1 = f + 0.75, b - 0.95
    ec.box("body", (2.3, y1 - y0, 0.9), (0, (y0 + y1) / 2, 0.55), m["satin"], root, 0.06)
    cyl("top", 1.0, y1 - y0 - 0.1, (0, (y0 + y1) / 2, 0.75), m["alu"], root, axis="Y", v=64)
    n = 7
    for k in range(n):
        y = y0 + 0.12 + k * (y1 - y0 - 0.24) / (n - 1)
        ring(f"rib{k}", (0, y, 0.75), 1.04, 0.08, m["iron"] if k % 2 else m["orange"], root, "Y", 64)
    for s in (-1, 1):
        rivets(f"rv{s}", (s * 1.1, y0 + 0.1, 1.02), (s * 1.1, y1 - 0.1, 1.02), 26, m, root, 0.045)
        bundle(f"bu{s}", [(s * 1.26, y0 + 0.2, 0.3), (s * 1.26, y1 - 0.2, 0.3)], 3, 0.05, m, root, off=(0, 0, 0.14))
    for k, y in enumerate((y0 + 0.95, (y0 + y1) / 2, y1 - 0.95)):
        ring(f"fb{k}", (0, y, 1.72), 0.5, 0.12, m["plain"], root)
        fan(f"fn{k}", (0, y, 1.8), 0.4, m, root, blades=6)
        bolts_ring(f"fbb{k}", (0, y, 1.79), 0.5, 12, m, root, size=0.04)
    ec.box("dh", (0.6, 0.06, 0.5), (-0.6, y0 - 0.02, 0.5), m["white"], root, 0.02)
    grille("gg", (0.62, y0 - 0.02, 0.5), 0.6, 0.5, m, root, slats=5)
    hmi_panel("hh", (-0.6, y0 - 0.06, 0.55), 0.34, 0.2, m, root)
    status_lamp("gl", (1.05, y0 + 0.15, 1.0), m, root)


def turb_c(root, m):
    """doppio stadio"""
    f, c, b = turb_base(root, m)
    z = 0.95
    genset(f + 1.4, z, m, root, w=1.9, L=1.35)
    casing("lp", -0.55, 1.15, 0.98, z, m, root, rings=4)
    bearing(-0.55, z, 0.98, m, root)
    ring("lps", (0, 0.02, z), 0.992, 0.3, m["orange"], root, "Y", 64)
    co = ec.cone("tr", 0.98, 0.58, 0.6, (0, 1.5, z), m["alu"], root, vertices=64, bevel=0.01)
    co.rotation_euler = (-PI / 2, 0, 0)
    casing("hp", 1.8, 3.0, 0.58, z, m, root, rings=4, mat=m["plain"])
    ring("hps", (0, 2.2, z), 0.59, 0.22, m["white"], root, "Y", 64)
    for s in (-1, 1):
        # condotti di trasferimento cromati dal primo al secondo stadio
        pipe_round(f"x{s}", [(s * 0.45, 2.6, z + 0.35), (s * 0.95, 2.6, z + 0.5), (s * 1.0, 1.3, z + 0.65), (s * 0.62, 0.55, z + 0.95), (s * 0.55, 0.55, z + 0.7)],
                   0.15, m, root, bend=0.35, mat=m["chrome"])
        ec.box(f"sk{s}", (0.45, 0.35, 0.6), (s * 0.7, 0.3, 0.36), m["iron"], root, 0.03)
        ec.box(f"sj{s}", (0.35, 0.3, 0.6), (s * 0.42, 2.4, 0.36), m["iron"], root, 0.03)
        pump_unit(f"lub{s}", s * 1.0, 3.35, 0.06, s, m, root, k=0.8)
    for y in (2.2, 2.75):
        valve(f"gv{y}", (0, y, z + 0.66), m, root, r=0.14)


# ------------------------------------------------------------------ scambiatore 3x2
HC = [((-1, 0.5), "W"), ((1, 0.5), "E"), ((0, -0.5), "N")]


def hx_base(root, m):
    deck(root, m, 3, 2, curb=False); stubs(root, m, HC)
    f, c, b = span(2)
    for s in (-1, 1):
        ec.box(f"wb{s}", (0.4, 0.5, 0.62), (s * 1.18, my(0.5, Z), 0.32), m["orange"], root, 0.04)
        ec.box(f"wbh{s}", (0.41, 0.51, 0.07), (s * 1.18, my(0.5, Z), 0.1), m["hz"], root, 0.004)
        wheel(f"ww{s}", (s * 1.18, my(0.5, Z), 0.63), m, root, r=0.12)
    # presa del calore a sud: morsa di ferro con cuore incandescente
    y = f + 0.2
    ec.box("hp", (0.56, 0.4, 0.4), (0, y, 0.22), m["iron"], root, 0.03)
    ec.box("hpg", (0.3, 0.3, 0.03), (0, y, 0.43), m["glow"], root, 0.004)
    ec.box("hpf", (0.3, 0.03, 0.2), (0, y - 0.2, 0.2), m["glow"], root, 0.004)
    for s in (-1, 1):
        ec.box(f"hpc{s}", (0.09, 0.46, 0.48), (s * 0.24, y, 0.25), m["plain"], root, 0.015)
    for q in (-1, 1):
        # tubo del calore alettato dalla presa verso i lati, e cassetta con cavo
        pipe_round(f"hs{q}", [(q * 0.26, y + 0.05, 0.2), (q * 0.72, y + 0.05, 0.2), (q * 0.72, y + 0.5, 0.2)], 0.075, m, root, mat=m["chrome"])
        for i in range(3):
            ring(f"hsf{q}{i}", (q * (0.4 + i * 0.1), y + 0.05, 0.2), 0.12, 0.03, m["iron"], root, "X", 20)
    return f, c, b


def hx_a(root, m):
    """tamburo"""
    f, c, b = hx_base(root, m)
    drum("dr", (0, c + 0.25, 0.85), 0.55, 2.2, m, root, "X", bands=5, z0=0.06)
    for s in (-0.55, 0.55):
        ring(f"so{s}", (s, c + 0.25, 0.85), 0.557, 0.2, m["orange"], root, "X", 56)
        pipe_round(f"wr{s}", [(s * 2.1, my(0.5, Z) + 0.12, 0.5), (s * 2.1, my(0.5, Z) + 0.12, 0.86), (s * 1.3, my(0.5, Z) + 0.12, 0.86), (s * 1.3, c - 0.2, 0.86)], 0.1, m, root, mat=m["chrome"])
    ring("dm", (0, c + 0.35, 1.45), 0.26, 0.36, m["plain"], root)
    ring("dmf", (0, c + 0.35, 1.62), 0.32, 0.06, m["iron"], root)
    bolts_ring("dmb", (0, c + 0.35, 1.66), 0.28, 10, m, root, size=0.04)
    pipe_round("st", [(0, c + 0.35, 1.6), (0, c + 0.35, 1.95), (0, my(-0.5, Z), 1.95), (0, my(-0.5, Z), Z)], 0.15, m, root, bend=0.22)
    for s in (-1, 1):
        bundle(f"hb{s}", [(s * 0.14, f + 0.35, 0.3), (s * 0.14, f + 0.55, 0.3), (s * 0.14, c - 0.25, 0.6)], 3, 0.04, m, root, off=(s * 0.11, 0, 0))
    gauge("g1", (-0.28, c - 0.31, 0.95), m, root, r=0.1)
    gauge("g2", (0.28, c - 0.31, 0.95), m, root, r=0.1)


def hx_b(root, m):
    """due colonne"""
    f, c, b = hx_base(root, m)
    for k, x in enumerate((-0.72, 0.72)):
        vessel(f"v{k}", x, c + 0.35, 0.06, 0.5, 0.95, m, root, top="nozzle", bands=2)
    pipe_round("hd", [(-0.72, c + 0.35, 1.3), (-0.72, c + 0.35, 1.62), (0.72, c + 0.35, 1.62), (0.72, c + 0.35, 1.3)], 0.12, m, root, bend=0.2, mat=m["chrome"])
    pipe_round("st", [(0, c + 0.35, 1.62), (0, my(-0.5, Z), 1.62), (0, my(-0.5, Z), Z)], 0.14, m, root, bend=0.2)
    ec.box("core", (0.4, 0.7, 0.9), (0, c + 0.1, 0.5), m["iron"], root, 0.03)
    for k in range(4):
        ec.box(f"cg{k}", (0.28, 0.03, 0.08), (0, c - 0.26, 0.3 + k * 0.17), m["glow"], root, 0.003)
    ec.box("ct", (0.44, 0.74, 0.06), (0, c + 0.1, 0.98), m["orange"], root, 0.015)
    for s in (-1, 1):
        pipe_round(f"hh{s}", [(s * 0.2, f + 0.25, 0.3), (s * 0.5, f + 0.25, 0.3), (s * 0.5, c - 0.1, 0.3)], 0.07, m, root)


def hx_c(root, m):
    """pacco di piastre"""
    f, c, b = hx_base(root, m)
    y = c + 0.22
    for s in (-1, 1):
        ec.box(f"hd{s}", (0.16, 1.35, 1.2), (s * 0.95, y, 0.68), m["satin"], root, 0.04)
        ec.box(f"hdp{s}", (0.05, 1.0, 0.8), (s * 1.05, y, 0.68), m["orange"], root, 0.03)
        for dy in (-0.5, 0, 0.5):
            for dz in (-0.45, 0.45):
                ring(f"nu{s}{dy}{dz}", (s * 1.07, y + dy, 0.68 + dz), 0.06, 0.12, m["steel"], root, "X", 6)
    for k in range(15):
        x = -0.8 + k * 1.6 / 14
        ec.box(f"pl{k}", (0.07, 1.2, 1.05), (x, y, 0.64), m["alu"] if k % 2 else m["iron"], root, 0.012)
    for dy in (-0.5, 0.5):
        tube(f"tie{dy}", (-1.05, y + dy, 1.2), (1.05, y + dy, 1.2), 0.04, m["chrome"], root)
    ec.box("bar", (2.2, 0.16, 0.1), (0, y, 1.3), m["orange"], root, 0.02)
    pipe_round("st", [(0, y + 0.3, 1.1), (0, y + 0.3, 1.5), (0, my(-0.5, Z), 1.5), (0, my(-0.5, Z), Z)], 0.14, m, root, bend=0.2, mat=m["chrome"])
    for k in range(7):
        ec.box(f"gl{k}", (0.05, 0.03, 0.4), (-0.34 + k * 0.1143, y - 0.6, 0.42), m["glow"], root, 0.002)
    for s in (-1, 1):
        pipe_round(f"wp{s}", [(s * 1.18, my(0.5, Z) + 0.1, 0.5), (s * 1.18, my(0.5, Z) + 0.1, 0.9), (s * 1.18, y, 0.9), (s * 1.05, y, 0.9)], 0.11, m, root, mat=m["chrome"])
    gauge("g1", (-0.95, y - 0.69, 0.95), m, root, r=0.1)
    gauge("g2", (0.95, y - 0.69, 0.95), m, root, r=0.1)


# ------------------------------------------------------------------ reattore 5x5
RH = [((-2, -2), "N"), ((0, -2), "N"), ((2, -2), "N"), ((2, -2), "E"), ((2, 0), "E"), ((2, 2), "E"),
      ((2, 2), "S"), ((0, 2), "S"), ((-2, 2), "S"), ((-2, 2), "W"), ((-2, 0), "W"), ((-2, -2), "W")]


def r_base(root, m):
    deck(root, m, 5, 5)
    f, c, b = span(5)
    for k, (p, d) in enumerate(RH):
        dx, dy = DIRV[d]
        x, y = p[0] + dx * 0.33, my(p[1] + dy * 0.33, 0.2)
        ec.box(f"hp{k}", (0.42, 0.46, 0.34), (x, y, 0.2), m["iron"], root, 0.03)
        ec.box(f"hg{k}", (0.22, 0.26, 0.03), (x, y, 0.385), m["glow"], root, 0.003)
        for s in (-1, 1):
            ec.box(f"hc{k}{s}", (0.07, 0.5, 0.4), (x + s * 0.18, y, 0.22), m["plain"], root, 0.012)
    return f, c, b


def heat_lines(c, r, z, m, root, mat=None):
    """Tubi grossi dal corpo ai dodici attacchi del calore (solo tratti ortogonali)."""
    for sx in (-1, 1):
        for sy in (-1, 1):
            y = my(sy * -2, 0.2)
            pipe_round(f"hl{sx}{sy}", [(sx * 2.0, y, 0.3), (sx * 2.0, y, 0.62), (sx * 2.0, c + sy * 1.2, 0.62), (sx * r * 0.7, c + sy * 1.2, 0.62)],
                       0.14, m, root, bend=0.28, mat=mat or m["chrome"])
        pipe_round(f"hm{sx}", [(sx * 2.15, c, 0.42), (sx * r * 0.9, c, 0.42)], 0.14, m, root)
    for sy in (-1, 1):
        pipe_round(f"hn{sy}", [(0, my(sy * -2.2, 0.2), 0.42), (0, c + sy * r * 0.9, 0.42)], 0.14, m, root)


def front_gear(f, m, root, y=0.72):
    cabinet("cab", -1.42, f + y, 0.08, 0.62, 0.36, 0.66, m, root)
    cabinet("cab2", -0.74, f + y, 0.08, 0.5, 0.36, 0.5, m, root, lamp=False)
    pump_unit("pu", 1.3, f + y + 0.25, 0.08, 1, m, root, k=1.15)
    pump_unit("pv", 1.3, f + y - 0.25, 0.08, 1, m, root, k=1.15)
    for s in (-1, 1):
        pipe_round(f"fg{s}", [(1.58, f + y + s * 0.25, 0.5), (1.58, f + y + s * 0.25, 0.66), (0.45, f + y + s * 0.25, 0.66), (0.45, f + y + s * 0.25, 0.1)],
                   0.07, m, root, mat=m["chrome"])
    for j in range(3):
        cable(f"fc{j}", [(-1.2 + j * 0.08, f + y + 0.2, 0.1), (-1.2 + j * 0.08, f + y + 1.1, 0.1)], m, root, 0.03)


def reactor_a(root, m):
    """cupola"""
    f, c, b = r_base(root, m)
    heat_lines(c, 1.8, 0.6, m, root)
    ring("b0", (0, c, 0.35), 2.0, 0.6, m["iron"], root, v=72)
    ring("bh", (0, c, 0.68), 2.02, 0.09, m["hz"], root, v=72)
    cyl("wall", 1.82, 0.75, (0, c, 1.05), m["satin"], root, v=72)
    for k in range(20):
        a = 2 * PI * k / 20
        ec.box(f"bt{k}", (0.12, 0.16, 0.85), (math.cos(a) * 1.86, c + math.sin(a) * 1.86, 1.02), m["orange"] if k % 5 == 0 else m["alu"], root, 0.015,
               rotation=(0, 0, a))
    ring("fl", (0, c, 1.46), 1.92, 0.12, m["iron"], root, v=72)
    bolts_ring("flb", (0, c, 1.54), 1.83, 36, m, root, size=0.075)
    sphere("dome", 1.7, (0, c, 1.48), m["satin"], root, sz=0.62)
    for k in range(8):           # costole della cupola
        a = 2 * PI * k / 8 + PI / 8
        pts = [(math.cos(a) * 1.71 * math.cos(t), c + math.sin(a) * 1.71 * math.cos(t), 1.48 + 1.71 * 0.62 * math.sin(t)) for t in [i * 1.3 / 8 for i in range(9)]]
        for i in range(8):
            tube(f"rb{k}_{i}", pts[i], pts[i + 1], 0.045, m["orange"] if k % 2 else m["iron"], root, v=8)
    ring("cr", (0, c, 2.5), 0.5, 0.16, m["iron"], root)
    bolts_ring("crb", (0, c, 2.6), 0.42, 12, m, root, size=0.06)
    ring("crg", (0, c, 2.59), 0.3, 0.03, m["glow"], root)
    for k in range(4):
        ec.box(f"crs{k}", (0.64, 0.05, 0.05), (0, c - 0.2 + k * 0.133, 2.62), m["iron"], root, 0.005)
    front_gear(f, m, root)
    ladder("ld", 0.7, c - 1.97, 0.1, 1.5, m, root)


def reactor_b(root, m):
    """torre"""
    f, c, b = r_base(root, m)
    heat_lines(c, 1.7, 0.6, m, root)
    paneled_box("bl", (3.3, 3.5, 1.2), (0, c, 0.68), m, root, mat=m["satin"], cols=4, rows=2)
    ec.box("ledge", (3.45, 3.65, 0.1), (0, c, 1.32), m["iron"], root, 0.02)
    railing("rl", [(-1.68, c - 1.78, 1.36), (1.68, c - 1.78, 1.36), (1.68, c + 1.78, 1.36), (-1.68, c + 1.78, 1.36), (-1.68, c - 1.78, 1.36)], 0.26, m, root)
    ring("t0", (0, c, 1.55), 1.35, 0.4, m["alu"], root, v=64)
    ring("t0o", (0, c, 1.6), 1.36, 0.14, m["orange"], root, v=64)
    ring("t1", (0, c, 1.79), 1.42, 0.1, m["iron"], root, v=64)
    bolts_ring("t1b", (0, c, 1.86), 1.34, 28, m, root, size=0.07)
    ring("core", (0, c, 1.84), 1.1, 0.03, m["glow"], root, v=64)
    for k in range(9):
        x = -0.96 + k * 0.24
        L = 2 * math.sqrt(max(0.02, 1.12 ** 2 - x * x))
        ec.box(f"gr{k}", (0.1, L, 0.12), (x, c, 1.92), m["iron"], root, 0.01)
    for y in (-0.5, 0.5):
        ec.box(f"gx{y}", (2.0, 0.1, 0.12), (0, c + y, 1.94), m["plain"], root, 0.01)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 1.5, c + sy * 1.62
            cyl(f"pi{sx}{sy}", 0.27, 1.85, (x, y, 0.98), m["plain"], root, v=32)
            for zz in (0.5, 1.0, 1.45):
                ring(f"pr{sx}{sy}{zz}", (x, y, zz), 0.3, 0.05, m["iron"], root, v=32)
            ring(f"pc{sx}{sy}", (x, y, 1.8), 0.285, 0.24, m["orange"], root, v=32)
            sphere(f"pd{sx}{sy}", 0.27, (x, y, 1.92), m["white"], root, sz=0.5)
    grille("g1", (-0.75, c - 1.78, 0.65), 0.75, 0.6, m, root, slats=5)
    grille("g2", (0.1, c - 1.78, 0.65), 0.75, 0.6, m, root, slats=5)
    hmi_panel("h", (0.85, c - 1.79, 0.8), 0.4, 0.24, m, root)
    front_gear(f, m, root)


def reactor_c(root, m):
    """vasca con barre"""
    f, c, b = r_base(root, m)
    heat_lines(c, 1.9, 0.6, m, root)
    cyl("pool", 1.98, 0.85, (0, c, 0.5), m["satin"], root, v=72)
    for zz in (0.2, 0.55):
        ring(f"pr{zz}", (0, c, zz), 2.02, 0.07, m["iron"], root, v=72)
    ring("rim", (0, c, 0.95), 2.06, 0.12, m["iron"], root, v=72)
    ring("rimh", (0, c, 0.99), 2.0, 0.07, m["hz"], root, v=72)
    ring("lid", (0, c, 1.02), 1.78, 0.14, m["alu"], root, v=72)
    bolts_ring("lb", (0, c, 1.11), 1.68, 32, m, root, size=0.075)
    ring("l2", (0, c, 1.12), 1.45, 0.1, m["plain"], root, v=64)
    ring("cg", (0, c, 1.18), 1.28, 0.02, m["glow"], root, v=64)
    ring("l3", (0, c, 1.18), 1.18, 0.07, m["iron"], root, v=64)
    n = 0
    for i in range(-2, 3):
        for j in range(-2, 3):
            if i * i + j * j > 5:
                continue
            x, y = i * 0.42, c + j * 0.42
            h = 0.35 + 0.22 * ((i * 2 + j * 3) % 3)
            ring(f"rs{n}", (x, y, 1.24), 0.15, 0.08, m["plain"], root, v=20)
            cyl(f"rd{n}", 0.075, h, (x, y, 1.22 + h / 2), m["chrome"], root, v=16)
            ring(f"rt{n}", (x, y, 1.25 + h), 0.12, 0.13, m["orange"] if (i + j) % 2 == 0 else m["white"], root, v=16)
            n += 1
    for s in (-1, 1):                # carroponte dietro la vasca
        for y in (c + 1.2, c + 1.9):
            ec.box(f"gl{s}{y}", (0.14, 0.14, 1.75), (s * 1.95, y, 0.95), m["iron"], root, 0.015)
        ec.box(f"gb{s}", (0.2, 1.0, 0.14), (s * 1.95, c + 1.55, 1.86), m["plain"], root, 0.015)
    ec.box("br", (4.1, 0.28, 0.26), (0, c + 1.55, 2.02), m["orange"], root, 0.03)
    rivets("brv", (-1.9, c + 1.4, 2.1), (1.9, c + 1.4, 2.1), 26, m, root, 0.05)
    ec.box("tr", (0.6, 0.5, 0.28), (0.5, c + 1.55, 2.25), m["satin"], root, 0.03)
    motor("trm", (0.15, c + 1.55, 2.28), 0.13, 0.26, m, root, "X", -1)
    front_gear(f, m, root)
    ladder("ld", 0.9, c - 2.0, 0.1, 1.0, m, root)


# ------------------------------------------------------------------ tubo di calore (y * sqrt2)
def hp_piece(kind, conns):
    def piece(root, m):
        """tubo di calore"""
        for d in conns:
            dx, dy = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}[d]
            k = R2 if dy else 1.0
            a, e = (0.0, 0.5 * k)
            axis = "X" if dx else "Y"
            z = 0.2
            P = lambda t, off=0.0: (dx * t + (off if dy else 0), dy * t + (off if dx else 0), z)
            if kind == "A":
                tube(f"c{d}", P(a), P(e), 0.11, m["chrome"], root)
                for i in range(5):
                    t = (0.1 + 0.2 * i) * e
                    ring(f"f{d}{i}", P(t), 0.2, 0.045 * k, m["iron"] if i != 2 else m["white"], root, axis, 28)
                for s in (-1, 1):
                    q0, q1 = P(a), P(e)
                    o = (0, 0.06 * s * 0, 0.115)
                tube(f"g{d}", (P(a)[0], P(a)[1], z + 0.1), (P(e)[0], P(e)[1], z + 0.1), 0.028, m["glow"], root, v=8)
            elif kind == "B":
                L = e - a
                size = lambda w, h: (L, w, h) if dx else (w, L, h)
                mid = (a + e) / 2
                for s in (-1, 1):
                    off = s * (0.2 * (R2 if dx else 1))
                    p = (dx * mid + (off if dy else 0), dy * mid + (off if dx else 0), 0.13)
                    ec.box(f"w{d}{s}", size(0.1, 0.22), p, m["satin"], root, 0.012)
                    rivets(f"r{d}{s}", (p[0] - dx * L * 0.5, p[1] - dy * L * 0.5, 0.25), (p[0] + dx * L * 0.5, p[1] + dy * L * 0.5, 0.25), 3, m, root, 0.05)
                ec.box(f"g{d}", size(0.3, 0.04), (dx * mid, dy * mid, 0.08), m["glow"], root, 0)
                for i in range(2):
                    t = (0.25 + 0.5 * i) * L
                    bs = (0.1, 0.5 * R2, 0.06) if dx else (0.5, 0.1 * R2, 0.06)
                    ec.box(f"b{d}{i}", bs, (dx * t, dy * t, 0.26), m["iron"] if i else m["white"], root, 0.01)
            else:
                for s in (-1, 1):
                    off = s * 0.11 * (R2 if dx else 1)
                    tube(f"t{d}{s}", P(a, off), P(e, off), 0.085, m["chrome"] if s > 0 else m["plain"], root)
                tube(f"g{d}", P(a), P(e), 0.045, m["glow"], root)
                for t, mt in ((0.5, m["white"]), (0.97, m["iron"])):
                    bs = (0.07, 0.44 * R2, 0.32) if dx else (0.44, 0.07 * R2, 0.32)
                    ec.box(f"k{d}{t}", bs, (dx * t * e, dy * t * e, 0.17), mt, root, 0.015)
        if len(conns) > 2:
            if kind == "A":
                ring("hub", (0, 0, 0.2), 0.24, 0.36, m["satin"], root)
                ring("hubf", (0, 0, 0.39), 0.27, 0.05, m["iron"], root)
                ring("hubg", (0, 0, 0.42), 0.12, 0.02, m["glow"], root)
                bolts_ring("hb", (0, 0, 0.42), 0.21, 8, m, root, size=0.045)
            elif kind == "B":
                ec.box("hub", (0.5, 0.5 * R2, 0.3), (0, 0, 0.15), m["satin"], root, 0.03)
                ring("hubg", (0, 0, 0.305), 0.13, 0.02, m["glow"], root)
                bolts_ring("hb", (0, 0, 0.31), 0.2, 8, m, root, size=0.045)
            else:
                ec.box("hub", (0.5, 0.5 * R2, 0.36), (0, 0, 0.18), m["satin"], root, 0.04)
                ec.box("hubl", (0.36, 0.36 * R2, 0.04), (0, 0, 0.37), m["white"], root, 0.015)
                ring("hubg", (0, 0, 0.4), 0.09, 0.02, m["glow"], root)
    return piece


V = {
    "solar-panel": ([("A", solar_a), ("B", solar_b), ("C", solar_c)], (6, 6), (0.6, -0.4), 0.5),
    "accumulator": ([("A", acc_a), ("B", acc_b), ("C", acc_c)], (5, 6), (0.8, -0.8), 1.5),
    "steam-turbine": ([("A", turb_a), ("B", turb_b), ("C", turb_c)], (6, 8), (0.8, -0.5), 1.3),
    "heat-exchanger": ([("A", hx_a), ("B", hx_b), ("C", hx_c)], (6, 5.5), (0.6, -0.7), 1.1),
    "nuclear-reactor": ([("A", reactor_a), ("B", reactor_b), ("C", reactor_c)], (9, 9), (0.8, -0.8), 1.7),
}
if ENT == "heat-pipe":
    for L in "ABC":
        for pn, cn in (("h", "EW"), ("v", "NS"), ("x", "NESW")):
            run_metal(OUT, f"heat-pipe-{L}-{pn}", [(pn, hp_piece(L, cn))], (2, 2), (0, 0), 0.0)
else:
    vs, fr, sh, bh = V[ENT]
    run_metal(OUT, ENT, vs, fr, sh, bh)
