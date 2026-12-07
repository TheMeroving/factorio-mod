"""Lotto 3, circuiti.  blender -b -P circuiti.py -- OUT combinators|power-switch|programmable-speaker|display-panel"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit2 import *  # noqa

OUT, ENT = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(OUT, exist_ok=True)


def tint(m, key, hexc):
    m[key] = rich("t_" + key, hexc, 0.0, 0.42, seams=False, edge=0.3, cavity=0.6)


def colors(m):
    more(m)
    for k, h in (("blue", "#2f7fc4"), ("grn", "#4f9e43"), ("red_p", "#b8322a"), ("violet", "#8a4fb5"), ("yel", "#e0aa2c")):
        tint(m, k, h)
    m["lit"] = emit("e_white", "#f4fbff", 2.0)
    m["pcb"] = rich("t_pcb", "#1f4a35", 0.1, 0.4, seams=False, edge=0.2, cavity=0.5)
    m["wr"], m["wg"] = emit("w_red", "#e0392b", 0.5), emit("w_grn", "#3fc04a", 0.5)


def at(root, gx, gy):
    """Origine di un'entita spostata di (gx, gy) caselle nella scena."""
    return pivot(root, (gx, -gy * R2, 0))


def glyph(n, txt, loc, size, mat, root, rot=(0, 0, 0)):
    cu = bpy.data.curves.new(n, "FONT"); cu.body = txt; cu.size = size; cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.004; cu.offset = 0.006
    o = bpy.data.objects.new(n, cu); bpy.context.scene.collection.objects.link(o)
    cu.materials.append(mat); o.location = loc; o.rotation_euler = rot; o.parent = root
    return o


def posts(n, y, z, m, root, w=0.27):
    """Morsetti del filo rosso e verde su isolatori."""
    for s, c in ((-1, "wr"), (1, "wg")):
        ring(f"{n}b{s}", (s * w, y, z + 0.03), 0.09, 0.06, m["iron"], root, v=16)
        for k in range(2):
            ring(f"{n}i{s}{k}", (s * w, y, z + 0.09 + k * 0.06), 0.075, 0.035, m["white"], root, v=16)
        cyl(f"{n}p{s}", 0.03, 0.12, (s * w, y, z + 0.22), m["copper"], root, v=10); sphere(f"{n}c{s}", 0.05, (s * w, y, z + 0.29), m[c], root)


KINDS = (("arit", "+", "orange"), ("deci", ">", "blue"), ("sele", "#", "grn"), ("cost", "1", "red_p"))


def cb_base(e, m, h):
    f, c, b = span(h)
    ec.box("pl", (0.86, b - f - 0.14, 0.07), (0, c, 0.035), m["iron"], e, 0.02)
    for sx in (-1, 1):
        for y in (f + 0.16, b - 0.16):
            ring(f"bo{sx}{y:.1f}", (sx * 0.36, y, 0.09), 0.045, 0.05, m["steel"], e, v=6)
    return f, c, b


def cb_a(e, m, h, sym, col):
    """Centralina: mobile d'acciaio con leggio e schermo, alette ai fianchi."""
    f, c, b = cb_base(e, m, h)
    d = 0.62 if h == 2 else 0.42
    ec.box("bd", (0.74, d * 2 * (0.72 if h == 2 else 0.95), 0.3), (0, c, 0.21), m["satin"], e, 0.03)
    for s in (-1, 1):
        for k in range(5 if h == 2 else 3):
            ec.box(f"fi{s}{k}", (0.05, 0.05, 0.24), (s * 0.39, c - 0.3 + k * (0.15 if h == 2 else 0.2), 0.2), m["alu"], e, 0.006)
    prism_x("le", [(-0.36, 0), (0.3, 0), (0.3, 0.34), (0.12, 0.34), (-0.36, 0.1)], 0.64, m["satin"], e, (0, c, 0.34))
    a = math.atan2(0.24, 0.48)
    q = pivot(e, (0, c - 0.12, 0.575), (a, 0, 0))
    ec.box("sf", (0.56, 0.44, 0.03), (0, 0, 0), m["iron"], q, 0.012); ec.box("sc", (0.46, 0.34, 0.02), (0, 0, 0.02), m["black"], q, 0.004)
    glyph("gl", sym, (0, 0, 0.034), 0.36, m["cyan"], q)
    ec.box("st", (0.66, 0.16, 0.05), (0, c + 0.21, 0.69), m[col], e, 0.01)
    for s in (-1, 1):
        prism_x(f"ls{s}", [(-0.38, 0), (0.31, 0), (0.31, 0.36), (0.12, 0.36), (-0.38, 0.12)], 0.06, m[col], e, (s * 0.33, c, 0.34))
    ring("ld", (0.25, c + 0.22, 0.73), 0.035, 0.04, m["green"], e, v=12)
    if h == 2:
        for s in (-1, 1):
            ec.box(f"tb{s}", (0.72, 0.36, 0.14), (0, c + s * 1.05, 0.14), m["iron"], e, 0.02); ec.box(f"tc{s}", (0.74, 0.07, 0.145), (0, c + s * 0.87, 0.14), m[col], e, 0.006)
            posts(f"po{s}", c + s * 1.08, 0.21, m, e)
            for k in range(3):
                cable(f"ca{s}{k}", [(-0.1 + k * 0.1, c + s * 0.95, 0.22), (-0.1 + k * 0.1, c + s * 0.72, 0.22), (-0.1 + k * 0.1, c + s * 0.62, 0.3)], m, e, 0.02)
    else:
        posts("po", c + 0.42, 0.3, m, e)


def cb_b(e, m, h, sym, col):
    """Scheda a vista: circuito con chip e condensatori dentro un telaio d'acciaio."""
    f, c, b = cb_base(e, m, h)
    D = (b - f - 0.3)
    ec.box("pc", (0.66, D, 0.05), (0, c, 0.14), m["pcb"], e, 0.005)
    for s in (-1, 1):
        ec.box(f"fr{s}", (0.08, D + 0.1, 0.2), (s * 0.37, c, 0.17), m["satin"], e, 0.015); ec.box(f"fo{s}", (0.085, D * 0.4, 0.05), (s * 0.37, c, 0.27), m[col], e, 0.006)
        ec.box(f"fe{s}", (0.82, 0.08, 0.2), (0, c + s * (D / 2 + 0.02), 0.17), m["satin"], e, 0.015)
    for k in range(6):
        tube(f"tr{k}", (-0.25 + k * 0.1, c - D * 0.42, 0.17), (-0.25 + k * 0.1, c + D * 0.42, 0.17), 0.011, m["copper"], e, v=6)
    Y = [(c + s * t) for s in (-1, 1) for t in ((0.5, 0.72) if h == 2 else (0.36,))]
    for j, y in enumerate(Y):
        ec.box(f"ch{j}", (0.22, 0.17, 0.06), (-0.14 if j % 2 else 0.12, y, 0.2), m["graph"], e, 0.008)
        for k in range(3):
            cyl(f"cp{j}{k}", 0.04, 0.15, ((0.1 if j % 2 else -0.26) + k * 0.09, y, 0.24), (m["alu"], m[col], m["alu"])[k], e, v=12)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f"sp{sx}{sy}", 0.03, 0.34, (sx * 0.27, c + sy * 0.22, 0.32), m["chrome"], e, v=10)
    q = pivot(e, (0, c, 0.5), (0.18, 0, 0))
    ec.box("sf", (0.68, 0.58, 0.08), (0, 0, 0), m["satin"], q, 0.025); ec.box("sg", (0.69, 0.07, 0.085), (0, 0.22, 0), m[col], q, 0.008); ec.box("sc", (0.5, 0.36, 0.02), (0, -0.04, 0.042), m["black"], q, 0.004)
    glyph("gl", sym, (0, -0.04, 0.056), 0.38, m["cyan"], q); ring("ld", (0.28, 0.22, 0.05), 0.03, 0.03, m["green"], q, v=12)
    if h == 2:
        posts("p1", b - 0.3, 0.16, m, e, 0.2); posts("p2", f + 0.3, 0.16, m, e, 0.2)
    else:
        posts("p1", b - 0.2, 0.2, m, e, 0.24)


def cb_c(e, m, h, sym, col):
    """Modulo blindato: corpo stondato con oblo tondo e cavi corrugati."""
    f, c, b = cb_base(e, m, h)
    lathe("dr", [(0, 0), (0.4, 0), (0.4, 0.3), (0.33, 0.4), (0, 0.4)], (0, c, 0.07), m["satin"], e, 48)
    ring("cb", (0, c, 0.24), 0.415, 0.09, m[col], e); tube_wall("ct", (0, c, 0.43), 0.3, 0.335, 0.06, m[col], e, 48); bolts_ring("bb", (0, c, 0.44), 0.36, 12, m, e, size=0.035)
    tube_wall("rm", (0, c, 0.44), 0.24, 0.31, 0.08, m["chrome"], e, 48); ring("sc", (0, c, 0.47), 0.25, 0.02, m["black"], e)
    glyph("gl", sym, (0, c, 0.485), 0.4, m["cyan"], e)
    if h == 2:
        for s in (-1, 1):
            ec.box(f"nb{s}", (0.7, 0.44, 0.26), (0, c + s * 0.96, 0.2), m["satin"], e, 0.05); ec.box(f"nc{s}", (0.58, 0.34, 0.05), (0, c + s * 0.96, 0.34), m[col], e, 0.012)
            ec.box(f"nd{s}", (0.71, 0.07, 0.265), (0, c + s * 0.8, 0.2), m[col], e, 0.04)
            posts(f"po{s}", c + s * 1.0, 0.35, m, e, 0.2)
            for x in (-0.24, 0.24):
                hose(f"ho{s}{x}", [(x, c + s * 0.76, 0.2), (x, c + s * 0.36, 0.2)], 0.05, m, e, mat=m["graph"])
    else:
        posts("po", c + 0.5, 0.1, m, e, 0.33)
    ring("ld", (0.3, c - 0.34, 0.4), 0.03, 0.05, m["green"], e, v=12)


def comb(fn, doc):
    def build(root, m):
        colors(m)
        for k, (n, sym, col) in enumerate(KINDS):
            fn(at(root, -2.25 + 1.5 * k, 0.0 if k < 3 else 0.5), m, 2 if k < 3 else 1, sym, col)
    build.__doc__ = doc
    return build


# ------------------------------------------------------------------ interruttore 2x2
def ps_base(root, m):
    colors(m); deck(root, m, 2, 2); dress(root, m, 2, 2)
    f, c, b = span(2)
    for s in (-1, 1):
        for j in range(3):
            ec.box(f"g{s}{j}", (0.5, 0.36, 0.03), (s * 0.38, f + 0.36 + j * 0.42, 0.07), m["iron"], root, 0.008)
    return f, c, b


def insul(n, x, y, z, h, m, root, r=0.13, k=5):
    cyl(n, r * 0.55, h, (x, y, z + h / 2), m["white"], root, v=20)
    for i in range(k):
        lathe(f"{n}d{i}", [(r * 0.5, 0), (r, 0.015), (r * 0.9, 0.05), (r * 0.5, 0.07)], (x, y, z + 0.03 + i * h / k), m["white"], root, 28)
    ring(n + "t", (x, y, z + h), r * 0.9, 0.06, m["chrome"], root, v=24)


def ps_a(root, m):
    """sezionatore a lama"""
    f, c, b = ps_base(root, m)
    y = c + 0.35
    for s in (-1, 1):
        ring(f"b{s}", (s * 0.6, y, 0.14), 0.24, 0.16, m["satin"], root); bolts_ring(f"bb{s}", (s * 0.6, y, 0.23), 0.2, 8, m, root, size=0.04)
        insul(f"i{s}", s * 0.6, y, 0.2, 0.72, m, root, 0.17, 6)
        ec.box(f"cl{s}", (0.2, 0.28, 0.2), (s * 0.6, y, 1.04), m["copper"], root, 0.02); sphere(f"cs{s}", 0.09, (s * 0.82, y, 1.04), m["chrome"], root)
        tube(f"ct{s}", (s * 0.6, y, 1.04), (s * 0.82, y, 1.04), 0.04, m["copper"], root, v=12)
    for o in (-0.06, 0.06):
        tube(f"bl{o}", (-0.6, y + o, 1.08), (0.6, y + o, 1.08), 0.04, m["chrome"], root, v=12)
    insul("ic", 0, y, 0.5, 0.5, m, root, 0.12, 4)
    ec.box("ac", (0.5, 0.6, 0.42), (0, y, 0.28), m["satin"], root, 0.03); ec.box("ao", (0.52, 0.07, 0.1), (0, y - 0.29, 0.42), m["orange"], root, 0.01)
    tube("le", (0.0, y - 0.32, 0.3), (0.28, y - 0.46, 0.62), 0.03, m["iron"], root, v=12); sphere("lk", 0.065, (0.28, y - 0.46, 0.62), m["red_p"], root)
    cabinet("cb", -0.35, f + 0.36, 0.06, 0.5, 0.28, 0.42, m, root, lamp=False); ring("ld", (0.5, f + 0.36, 0.28), 0.09, 0.06, m["green"], root, v=20)
    ec.box("lb", (0.36, 0.26, 0.2), (0.5, f + 0.36, 0.16), m["iron"], root, 0.02)
    for s in (-1, 1):
        pipe_round(f"bu{s}", [(s * 0.6, y - 0.2, 0.2), (s * 0.6, f + 0.85, 0.2), (s * 0.2, f + 0.85, 0.2), (s * 0.2, f + 0.6, 0.2)], 0.05, m, root, mat=m["copper"], bend=0.1)
    greeble("gr", -0.36, 0.36, f + 0.6, f + 1.15, m, root, None, 4, 0.36)


def ps_b(root, m):
    """camera d'arco"""
    f, c, b = ps_base(root, m)
    y = c + 0.3
    ec.box("bd", (1.5, 1.25, 0.5), (0, y, 0.32), m["satin"], root, 0.05)
    ec.box("bo", (1.52, 0.06, 0.1), (0, y - 0.62, 0.5), m["orange"], root, 0.01); rivets("br", (-0.7, y - 0.63, 0.14), (0.7, y - 0.63, 0.14), 12, m, root, 0.045)
    for k in range(3):
        x = -0.46 + k * 0.46
        ec.box(f"ar{k}", (0.36, 0.85, 0.34), (x, y + 0.05, 0.72), m["white"], root, 0.03)
        for j in range(6):
            ec.box(f"as{k}{j}", (0.3, 0.05, 0.05), (x, y - 0.26 + j * 0.125, 0.9), m["graph"], root, 0.004)
        ec.box(f"ac{k}", (0.24, 0.1, 0.12), (x, y + 0.56, 0.64), m["copper"], root, 0.01); ec.box(f"ad{k}", (0.24, 0.1, 0.12), (x, y - 0.46, 0.64), m["copper"], root, 0.01)
    for s in (-1, 1):
        insul(f"i{s}", s * 0.72, y + 0.5, 0.56, 0.5, m, root, 0.13, 4); sphere(f"cs{s}", 0.1, (s * 0.72, y + 0.5, 1.14), m["copper"], root)
    ring("lv", (0.35, y - 0.66, 0.3), 0.14, 0.08, m["iron"], root, "Y", 32); ec.box("lh", (0.07, 0.09, 0.34), (0.35, y - 0.74, 0.36), m["red_p"], root, 0.02)
    hmi_panel("h", (-0.3, y - 0.65, 0.32), 0.36, 0.18, m, root); ring("ld", (0.02, y - 0.66, 0.34), 0.06, 0.06, m["green"], root, "Y", 20)
    manifold("mf", 0, f + 0.3, 1.2, m, root, 5)


def ps_c(root, m):
    """contattore rotante"""
    f, c, b = ps_base(root, m)
    y = c + 0.25
    lathe("bs", [(0, 0), (0.72, 0), (0.72, 0.18), (0.6, 0.3), (0, 0.3)], (0, y, 0.06), m["satin"], root, 48); bolts_ring("bb", (0, y, 0.24), 0.68, 20, m, root, size=0.045)
    ring("or", (0, y, 0.4), 0.54, 0.1, m["orange"], root)
    for j in range(5):
        torus(f"co{j}", 0.42, 0.045, (0, y, 0.5 + j * 0.085), m["copper"], root)
    cyl("cc", 0.36, 0.5, (0, y, 0.66), m["graph"], root); ring("ct", (0, y, 0.94), 0.5, 0.08, m["satin"], root); bolts_ring("cb", (0, y, 0.99), 0.44, 12, m, root, size=0.04)
    ec.box("ro", (1.1, 0.15, 0.1), (0, y, 1.05), m["chrome"], root, 0.02, rotation=(0, 0, 0)); ring("rh", (0, y, 1.1), 0.16, 0.12, m["iron"], root); ring("rr", (0, y, 1.17), 0.1, 0.05, m["red_p"], root)
    for s in (-1, 1):
        insul(f"i{s}", s * 0.74, y, 0.14, 0.8, m, root, 0.14, 6); ec.box(f"ck{s}", (0.14, 0.26, 0.18), (s * 0.7, y, 1.03), m["copper"], root, 0.02); sphere(f"cs{s}", 0.09, (s * 0.84, y, 1.1), m["copper"], root)
    cabinet("cbn", 0, f + 0.3, 0.06, 0.5, 0.26, 0.38, m, root)
    for s in (-1, 1):
        jbox(f"j{s}", (s * 0.6, f + 0.36, 0.18), m, root, size=(0.3, 0.28, 0.22), mat=m["alu"])


# ------------------------------------------------------------------ altoparlante 1x1
def sp_foot(root, m):
    colors(m); f, c, b = span(1)
    ec.box("pl", (0.66, 0.78, 0.07), (0, c, 0.035), m["iron"], root, 0.02); bolts_ring("pb", (0, c, 0.09), 0.3, 8, m, root, size=0.05)
    return c


def horn(n, e, r, L, m, mat):
    """Tromba con asse +Z locale."""
    lathe(n, [(0.05, 0), (0.06, L * 0.4), (r * 0.45, L * 0.75), (r, L), (r * 0.94, L), (r * 0.38, L * 0.72), (0.03, L * 0.4)], (0, 0, 0), mat, e, 40, closed=True)
    torus(n + "e", r, 0.022, (0, 0, L), m["chrome"], e); ring(n + "d", (0, 0, L * 0.72), r * 0.3, 0.04, m["orange"], e, v=24)
    ring(n + "b", (0, 0, -0.06), 0.13, 0.2, m["iron"], e, v=24)


def sk_a(root, m):
    """trombe su palo"""
    c = sp_foot(root, m)
    cyl("po", 0.06, 1.75, (0, c, 0.92), m["satin"], root, v=20); ring("pf", (0, c, 0.12), 0.14, 0.1, m["plain"], root, v=24)
    for z in (0.7, 1.2):
        ring(f"pr{z}", (0, c, z), 0.08, 0.06, m["iron"], root, v=20)
    ring("po2", (0, c, 0.95), 0.07, 0.16, m["orange"], root, v=20)
    horn("h1", pivot(root, (-0.08, c - 0.05, 1.72), (math.radians(78), 0, math.radians(-42))), 0.27, 0.42, m, m["white"])
    horn("h2", pivot(root, (0.08, c - 0.05, 1.5), (math.radians(78), 0, math.radians(42))), 0.27, 0.42, m, m["alu"])
    ring("tp", (0, c, 1.84), 0.1, 0.1, m["iron"], root, v=20); sphere("tl", 0.085, (0, c, 1.93), m["red"], root)
    jbox("jb", (0, c - 0.12, 0.45), m, root, size=(0.26, 0.16, 0.34), mat=m["satin"]); cable("ca", [(0.08, c - 0.1, 0.6), (0.08, c - 0.1, 1.4)], m, root, 0.018)


def sk_b(root, m):
    """colonna sonora"""
    c = sp_foot(root, m)
    ec.box("bd", (0.46, 0.4, 1.5), (0, c, 0.82), m["satin"], root, 0.035)
    for s in (-1, 1):
        ec.box(f"ed{s}", (0.06, 0.43, 1.52), (s * 0.23, c, 0.82), m["iron"], root, 0.015)
    for k, (z, r) in enumerate(((0.42, 0.17), (0.84, 0.17), (1.2, 0.12))):
        ring(f"r{k}", (0, c - 0.2, z), r + 0.02, 0.05, m["chrome"], root, "Y", 32); ring(f"c{k}", (0, c - 0.225, z), r - 0.01, 0.02, m["graph"], root, "Y", 32); ring(f"d{k}", (0, c - 0.24, z), r * 0.4, 0.03, m["orange"], root, "Y", 24)
    hmi_panel("h", (0, c - 0.2, 1.42), 0.22, 0.09, m, root)
    ec.box("tp", (0.52, 0.46, 0.06), (0, c, 1.6), m["plain"], root, 0.015); ec.box("to", (0.53, 0.07, 0.065), (0, c - 0.2, 1.6), m["orange"], root, 0.01)
    ring("lb", (0, c, 1.66), 0.11, 0.08, m["iron"], root, v=24); cyl("ll", 0.085, 0.14, (0, c, 1.76), m["red"], root, v=24); ring("lt", (0, c, 1.85), 0.1, 0.04, m["chrome"], root, v=24)


def sk_c(root, m):
    """sirena a quattro vie"""
    c = sp_foot(root, m)
    lathe("ba", [(0, 0), (0.26, 0), (0.26, 0.1), (0.12, 0.3), (0.1, 1.0), (0, 1.0)], (0, c, 0.07), m["satin"], root, 32)
    ring("b1", (0, c, 0.6), 0.14, 0.1, m["orange"], root, v=28)
    ec.box("cr", (0.3, 0.3, 0.26), (0, c, 1.2), m["iron"], root, 0.04)
    for k in range(4):
        horn(f"h{k}", pivot(root, (0, c, 1.2), (math.radians(86), 0, PI / 4 + k * PI / 2)), 0.2, 0.42, m, m["white"] if k % 2 else m["alu"])
    ring("t1", (0, c, 1.38), 0.2, 0.06, m["satin"], root, v=28); cyl("tl", 0.11, 0.14, (0, c, 1.48), m["red"], root, v=24); lathe("tc", [(0.16, 0), (0.16, 0.03), (0, 0.1)], (0, c, 1.55), m["chrome"], root, 28)
    jbox("jb", (0, c - 0.2, 0.3), m, root, size=(0.24, 0.14, 0.26), mat=m["white"])


# ------------------------------------------------------------------ pannello 1x1
def screen(n, e, w, h, m, icon="!"):
    """Schermo con asse -Y: cornice, vetro acceso, simbolo."""
    ec.box(n + "f", (w + 0.1, 0.09, h + 0.1), (0, 0, 0), m["satin"], e, 0.025); ec.box(n + "b", (w + 0.02, 0.03, h + 0.02), (0, -0.04, 0), m["iron"], e, 0.008); ec.box(n + "s", (w - 0.04, 0.02, h - 0.04), (0, -0.055, 0), m["hmi"], e, 0.004)
    glyph(n + "g", icon, (0, -0.07, 0), h * 0.95, m["lit"], e, rot=(PI / 2, 0, 0))


def dp_a(root, m):
    """leggio"""
    c = sp_foot(root, m)
    prism_x("st", [(-0.16, 0), (0.22, 0), (0.22, 0.5), (0.06, 0.5)], 0.4, m["satin"], root, (0, c, 0.07)); ec.box("so", (0.42, 0.06, 0.1), (0, c - 0.12, 0.16), m["orange"], root, 0.008)
    e = pivot(root, (0, c - 0.02, 0.72), (math.radians(-38), 0, 0)); screen("s", e, 0.66, 0.5, m)
    for s in (-1, 1):
        ec.box(f"e{s}", (0.07, 0.12, 0.62), (s * 0.39, 0.0, 0), m["orange"], e, 0.02)
    ec.box("bk", (0.5, 0.12, 0.36), (0, 0.09, 0), m["iron"], e, 0.02); ring("ld", (0.28, -0.05, 0.28), 0.025, 0.03, m["green"], e, "Y", 12)


def dp_b(root, m):
    """totem"""
    c = sp_foot(root, m)
    ec.box("bd", (0.62, 0.3, 1.05), (0, c, 0.58), m["satin"], root, 0.04)
    for s in (-1, 1):
        ec.box(f"e{s}", (0.07, 0.34, 1.08), (s * 0.31, c, 0.58), m["iron"], root, 0.015)
    e = pivot(root, (0, c - 0.15, 0.76), (math.radians(-8), 0, 0)); screen("s", e, 0.5, 0.5, m)
    grille("g", (0, c - 0.16, 0.28), 0.42, 0.22, m, root, slats=4); ec.box("to", (0.7, 0.37, 0.07), (0, c, 1.13), m["plain"], root, 0.015); ec.box("tp", (0.71, 0.07, 0.075), (0, c - 0.16, 1.13), m["orange"], root, 0.01)
    ring("ld", (0.2, c, 1.19), 0.04, 0.05, m["green"], root, v=14)


def dp_c(root, m):
    """monitor su braccio"""
    c = sp_foot(root, m)
    ring("b0", (0, c + 0.08, 0.12), 0.2, 0.1, m["satin"], root); cyl("po", 0.065, 0.8, (0, c + 0.12, 0.5), m["chrome"], root, v=20); ring("p1", (0, c + 0.12, 0.5), 0.085, 0.14, m["orange"], root, v=20); ring("p2", (0, c + 0.12, 0.9), 0.1, 0.08, m["iron"], root, v=20)
    e = pivot(root, (0, c - 0.06, 0.92), (math.radians(-24), 0, 0)); screen("s", e, 0.72, 0.46, m)
    ec.box("vs", (0.78, 0.2, 0.05), (0, -0.06, 0.31), m["white"], e, 0.015)
    for s in (-1, 1):
        for k in range(2):
            ring(f"bt{s}{k}", (s * (0.18 + 0.1 * k), -0.06, -0.265), 0.025, 0.03, m["orange"] if k else m["green"], e, "Y", 12)
    cable("ca", [(0.12, c + 0.12, 0.1), (0.12, c + 0.14, 0.8)], m, root, 0.02); jbox("jb", (0, c - 0.16, 0.18), m, root, size=(0.26, 0.16, 0.2), mat=m["alu"])


V = {
    "combinators": ([("A", comb(cb_a, "centralina con leggio")), ("B", comb(cb_b, "scheda a vista")), ("C", comb(cb_c, "modulo blindato"))], (8, 5), (0.3, -0.2), 0.3),
    "power-switch": ([("A", ps_a), ("B", ps_b), ("C", ps_c)], (5, 5), (0.5, -0.4), 0.5),
    "programmable-speaker": ([("A", sk_a), ("B", sk_b), ("C", sk_c)], (5, 5), (0.8, -0.6), 0.2),
    "display-panel": ([("A", dp_a), ("B", dp_b), ("C", dp_c)], (4, 4), (0.4, -0.4), 0.4),
}
if __name__ == "__main__":
    vs, fr, sh, bh = V[ENT]
    run_metal(OUT, ENT, vs, fr, sh, bh, samples=96)
