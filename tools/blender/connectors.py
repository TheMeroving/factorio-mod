"""Connettori dei circuiti: centraline (piano, parete, tubo) e portale di lettura dei nastri.

    blender -b -P tools/blender/connectors.py -- build/connectors [campioni] [solo=prefisso]

Ogni pezzo rende colore, ombra e le due luci (stato e lettura); points.json ha gli agganci dei fili e i centri delle
luci in caselle dall'origine del pezzo. tools/sheets/connectors.py ne fa i fogli e graphics/connectors/sheets.lua.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "proposals")]
ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(ARGS[0])
SAMPLES = int(ARGS[1]) if len(ARGS) > 1 else 96
ONLY = ARGS[2].split("=")[1] if len(ARGS) > 2 else ""

import camera_rig  # noqa: E402
import electric_common as ec  # noqa: E402
import kit2  # noqa: E402
import lib  # noqa: E402

PI, R2 = math.pi, math.sqrt(2)
SIZE = 3                                     # tela in caselle


def lens(name, hexc):
    """Vetro quasi nero da spento: la luce sta negli sprite a parte."""
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*lib.style.srgb_to_linear(hexc), 1)
    b.inputs["Roughness"].default_value = 0.15
    return mat


def scene(stretch):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lib.CTX.body_h, lib.CTX.stretch = 0.0, 1.0
    rig = camera_rig.setup(SIZE, SIZE, depth_stretch=stretch, samples=SAMPLES)
    root = ec.root_empty(rig)
    m = kit2.more(lib.metal_mats())
    m["ceramic"] = lib.rich("c_cer", "#d9d6cd", 0.0, 0.3, seams=False, edge=0.1, cavity=0.6)
    m["w_red"] = lib.rich("c_red", "#c8261c", 0.0, 0.4, seams=False, edge=0.1, cavity=0.4)
    m["w_green"] = lib.rich("c_green", "#2f9a35", 0.0, 0.4, seams=False, edge=0.1, cavity=0.4)
    m["lens_s"], m["lens_b"] = lens("l_s", "#1d2420"), lens("l_b", "#16232b")
    return rig, root, m


def terminal(name, p, m, root, wire, k=1.0):
    """Isolatore di ceramica con cappuccio del colore del filo; restituisce il punto d'aggancio."""
    x, y, z = p
    lib.cyl(name + "_b", 0.052 * k, 0.03 * k, (x, y, z + 0.015 * k), m["iron"], root, v=20, bevel=0.006 * k)
    for i, r in enumerate((0.050, 0.044)):
        lib.cyl(f"{name}_d{i}", r * k, 0.026 * k, (x, y, z + (0.045 + i * 0.036) * k), m["ceramic"], root, v=20, bevel=0.008 * k)
    lib.cyl(name + "_s", 0.026 * k, 0.12 * k, (x, y, z + 0.06 * k), m["ceramic"], root, v=16, bevel=0)
    lib.cyl(name + "_c", 0.036 * k, 0.045 * k, (x, y, z + 0.125 * k), m["w_" + wire], root, v=20, bevel=0.012 * k)
    return (x, y, z + 0.14 * k)


def body(m, root, k, z0=0.0, y0=0.0):
    """Cassetta: telaio brunito, coperchio d'acciaio imbullonato, spia di stato e lettura davanti, coperchio arancio."""
    w, d, h = 0.36 * k, 0.20 * k, 0.25 * k
    f = y0 - d / 2
    ec.box("cas", (w, d, h), (0, y0, z0 + h / 2), m["iron"], root, 0.018 * k)
    ec.box("door", (w * 0.86, 0.022 * k, h * 0.80), (0, f - 0.008 * k, z0 + h * 0.47), m["alu"], root, 0.008 * k)
    ec.box("lid", (w + 0.03 * k, d + 0.035 * k, 0.028 * k), (0, y0, z0 + h + 0.012 * k), m["orange"], root, 0.008 * k)
    ec.box("tp", (w * 0.94, d * 0.62, 0.014 * k), (0, y0, z0 + h + 0.028 * k), m["iron"], root, 0.004 * k)
    for sx in (-1, 1):
        lib.cyl("gl", 0.03 * k, 0.05 * k, (sx * (w / 2 + 0.012 * k), y0, z0 + h * 0.35), m["steel"], root, axis="X", v=12, bevel=0.006 * k)
    a = (-0.075 * k, f - 0.022 * k, z0 + h * 0.50)
    b = (0.085 * k, f - 0.022 * k, z0 + h * 0.50)
    lib.cyl("bz", 0.066 * k, 0.02 * k, a, m["graph"], root, axis="Y", v=24, bevel=0.004 * k)
    lib.cyl("st", 0.048 * k, 0.034 * k, a, m["lens_s"], root, axis="Y", v=24, bevel=0.012 * k)
    ec.box("bb", (0.09 * k, 0.02 * k, 0.115 * k), b, m["graph"], root, 0.006 * k)
    ec.box("rd", (0.058 * k, 0.03 * k, 0.08 * k), b, m["lens_b"], root, 0.008 * k)
    top = z0 + h + 0.026 * k
    red = terminal("tr", (-0.092 * k, y0, top), m, root, "red", k)
    green = terminal("tg", (0.092 * k, y0, top), m, root, "green", k)
    return dict(red=red, green=green, status=a, read=b)


def piano(m, root, k):
    ec.box("plate", (0.46 * k, 0.30 * k, 0.035 * k), (0, 0, 0.017 * k), m["iron"], root, 0.008 * k)
    for sx in (-1, 1):
        for sy in (-1, 1):
            lib.cyl("bo", 0.02 * k, 0.025 * k, (sx * 0.2 * k, sy * 0.12 * k, 0.045 * k), m["steel"], root, v=6, bevel=0.003 * k)
    return body(m, root, k, 0.035 * k)


def parete(m, root, k):
    """Appesa a una parete rivolta a sud: l'origine e il piede della cassetta sul filo del muro."""
    ec.box("plate", (0.44 * k, 0.03 * k, 0.30 * k), (0, -0.015 * k, 0.12 * k), m["iron"], root, 0.008 * k)
    for sx in (-1, 1):
        lib.cyl("bo", 0.018 * k, 0.02 * k, (sx * 0.2 * k, -0.035 * k, 0.03 * k), m["steel"], root, axis="Y", v=6, bevel=0.003 * k)
    return body(m, root, k, 0.0, -0.13 * k)


def strap(name, r, w, axis, m, root, at=0.0, a0=-0.15 * PI, a1=1.15 * PI):
    """Fascetta attorno a un tubo nell'origine (asse X o Y)."""
    n, v, f = 24, [], []
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        for rr in (r, r + 0.022):
            for s in (-w / 2, w / 2):
                c, z = rr * math.cos(a), rr * math.sin(a)
                v.append((at + s, c, z) if axis == "X" else (c, at + s, z))
    for i in range(n):
        p = i * 4
        for a, b in ((0, 1), (1, 3), (3, 2), (2, 0)):
            f.append((p + a, p + b, p + 4 + b, p + 4 + a))
    return kit2.mesh_obj(name, v, f, m["steel"], root)


def tubo(axis, r):
    """A cavallo di un tubo con asse nell'origine (x: da ovest a est; y: da nord a sud)."""
    def build(m, root, k):
        for at in (-0.13, 0.13) if axis == "X" else (-0.07, 0.07):
            strap("fs", r, 0.05, axis, m, root, at)
        ec.box("sella", (0.34 * k, 0.2 * k, 0.05), (0, 0, r + 0.02), m["iron"], root, 0.01)
        return body(m, root, k, r + 0.04)
    return build


PIECES = {
    "piano": (piano, 1.0), "parete": (parete, 1.0),
    "piano_s": (piano, 0.78), "parete_s": (parete, 0.78),
    "tubo_x": (tubo("X", 0.20), 0.80), "tubo_y": (tubo("Y", 0.20), 0.80),
    "caldo_x": (tubo("X", 0.14), 0.74), "caldo_y": (tubo("Y", 0.14), 0.74),
}


# --- portale dei nastri (coordinate piatte: la profondita la allunga il rig) ---------------------------------------
H = 0.40                                     # altezza della trave
# variante del gioco -> estremi del portale in caselle (y verso nord); X = quadro sopra un nastro con immissioni laterali
E_ = 0.455
IN, EX = 0.055 / R2, 0.945 / R2
GATES = [
    ("X", None), ("H", ((0, E_), (0, -E_))), ("V", ((-E_, 0), (E_, 0))),
    ("SE", ((0.5 - EX, -0.5 + EX), (0.5 - IN, -0.5 + IN))), ("SW", ((-0.5 + IN, -0.5 + IN), (-0.5 + EX, -0.5 + EX))),
    ("NE", ((0.5 - EX, 0.5 - EX), (0.5 - IN, 0.5 - IN))), ("NW", ((-0.5 + IN, 0.5 - IN), (-0.5 + EX, 0.5 - EX))),
]


def post(p, m, root):
    ec.box("foot", (0.15, 0.15 / R2, 0.03), (p[0], p[1], 0.015), m["iron"], root, 0.008)
    ec.box("post", (0.085, 0.085 / R2, H), (p[0], p[1], H / 2), m["plain"], root, 0.012)


def beam(p, q, w, m, root, hood=True):
    """Trave a cassone orientata sullo schermo: la sezione si compensa per l'allungamento della profondita."""
    a, b = Vector((p[0], p[1] * R2)), Vector((q[0], q[1] * R2))
    d = (b - a).normalized(); n = Vector((-d.y, d.x)); e = d * 0.05
    a, b = a - e, b + e

    def slab(name, hw, z0, z1, mat, bev):
        v = [(*(c + n * s * hw), z) for z in (z0, z1) for c, s in ((a, -1), (b, -1), (b, 1), (a, 1))]
        v = [(x, y / R2, z) for x, y, z in v]
        o = kit2.mesh_obj(name, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat, root)
        md = o.modifiers.new("b", "BEVEL"); md.width = bev; md.segments = 2
        return o
    slab("trave", w / 2, H, H + 0.075, m["iron"], 0.012)
    if hood:
        slab("line", w * 0.42, H + 0.07, H + 0.082, m["orange"], 0.002)
        slab("cover", w * 0.30, H + 0.07, H + 0.095, m["plain"], 0.008)
    return d, n


def wire(pts, mat, root, r=0.011):
    for a, b in zip(pts, pts[1:]):
        lib.tube("w", a, b, r, mat, root, v=8)


def gate(kind, ends, frame, m, root):
    if ends is None:
        c = 0.455
        for x in (-c, c):
            for y in (-c, c):
                post((x, y), m, root)
        for y in (c, -c):
            beam((-c, y), (c, y), 0.10, m, root)
        for x in (-c, c):
            beam((x, -c), (x, c), 0.10, m, root)
        p, q = (-c, c), (c, c)
        head, stat = (0, c), (c, -c)
    else:
        p, q = ends
        for e in ends:
            post(e, m, root)
        beam(p, q, 0.17, m, root)
        head = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
        stat = min(ends, key=lambda e: e[1]) if abs(p[1] - q[1]) > 0.1 else q
    top = H + 0.095
    # testa di lettura al centro della trave, con la sua luce
    ec.box("head", (0.20, 0.15 / R2, 0.07), (head[0], head[1], top + 0.03), m["alu"], root, 0.012)
    ec.box("hb", (0.11, 0.07 / R2, 0.02), (head[0], head[1], top + 0.07), m["graph"], root, 0.004)
    ec.box("hl", (0.08, 0.045 / R2, 0.02), (head[0], head[1], top + 0.078), m["lens_b"], root, 0.004)
    read = (head[0], head[1], top + 0.088)
    # spia di stato sul montante piu vicino a chi guarda
    sy = stat[1] - 0.075 / R2
    ec.box("sb", (0.15, 0.05 / R2, 0.15), (stat[0], sy, H * 0.62), m["iron"], root, 0.01)
    lib.cyl("sl", 0.048, 0.03, (stat[0], sy - 0.03, H * 0.62), m["lens_s"], root, axis="Y", v=20, bevel=0.01)
    status = (stat[0], sy - 0.045, H * 0.62)
    # isolatori: sul capo alto della trave, affiancati sullo schermo
    far = max((p, q), key=lambda e: (e[1], e[0]))
    if kind in ("X", "V"):
        far = q
    pts = [(far[0] - 0.06, far[1]), (far[0] + 0.06, far[1])]
    ec.box("tb", (0.25, 0.12 / R2, 0.03), (far[0], far[1], top + 0.005), m["iron"], root, 0.006)
    red = terminal("tr", (*pts[0], top + 0.02), m, root, "red", 0.95)
    green = terminal("tg", (*pts[1], top + 0.02), m, root, "green", 0.95)
    # fili interni: bit 0 verso la spia, bit 1 verso la testa
    for bit, to in ((1, (status[0], status[1] + 0.07, H + 0.02)), (2, (head[0], head[1], top + 0.05))):
        if frame & bit:
            for c, o, s in ((m["w_red"], pts[0], -0.022), (m["w_green"], pts[1], 0.022)):
                a = Vector((o[0], o[1] - 0.03, top + 0.03)); b = Vector((to[0] + s, to[1] + s, to[2]))
                mid = (a + b) / 2 + Vector((s, s, 0.03))
                wire([a, mid, b], c, root)
    return dict(red=red, green=green, status=status, read=read)


def project(p, stretch):
    return [round(p[0], 4), round(-(p[1] * stretch + p[2]) / R2, 4)]


def shadow_point(p, stretch):
    az, se = math.radians(camera_rig.SUN_AZIMUTH), math.radians(camera_rig.SUN_ELEVATION)
    s = Vector((-math.cos(se) * math.cos(az), math.cos(se) * math.sin(az), math.sin(se)))
    q = Vector((p[0], p[1] * stretch, p[2])); q = q - s * (max(q.z, 0) / s.z)
    return [round(q.x, 4), round(-(q.y + q.z) / R2, 4)]


def lit(name, rig):
    import passes
    r = passes.render_all(os.path.join(OUT, name), rig, kinds=("color", "shadow"))
    return {k: os.path.basename(v) for k, v in r.items()}


def main():
    os.makedirs(OUT, exist_ok=True)
    pj = os.path.join(OUT, "points.json")
    data = json.load(open(pj)) if ONLY and os.path.exists(pj) else {}

    def add(name, stretch, build):
        if not name.startswith(ONLY):
            return
        rig, root, m = scene(stretch)
        pt = build(m, root)
        data[name] = dict(lit(name, rig), **{k: project(v, stretch) for k, v in pt.items()},
                          red_shadow=shadow_point(pt["red"], stretch), green_shadow=shadow_point(pt["green"], stretch))
        print("PEZZO", name)
    for n, (fn, k) in PIECES.items():
        add(n, 1.0, lambda m, root: fn(m, root, k))
    for i, (kind, ends) in enumerate(GATES):
        for fr in range(4):
            add(f"belt_{i}_{fr}", R2, lambda m, root: gate(kind, ends, fr, m, root))
    json.dump(data, open(pj, "w"), indent=1)


main()
