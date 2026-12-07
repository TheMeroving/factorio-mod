"""Lotto 3: circuiti, casse logistiche, nastri, inseritori, assemblatori (con i livelli)."""
import json
import math
import os

import bpy
import metal_run as mr
import camera_rig
import icon
import passes
from kit2 import *  # noqa: F401,F403
from metal_lotto1 import casotto, DI

C = mr.load("lotto3_circuiti")
B = mr.load("lotto3_famiglie")
PREVIEW, OUT = mr.PREVIEW, mr.OUT
SMP = 24 if PREVIEW else 64


def write(name, **meta):
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump(dict(name=name, icon="icon.png", **meta), fh, indent=1)


# ---------------------------------------------------------------- combinatori
PTS = {}


def post(n, x, y, z, key, m, root):
    ring(n + "b", (x, y, z + 0.03), 0.09, 0.06, m["iron"], root, v=16)
    for k in range(2):
        ring(f"{n}i{k}", (x, y, z + 0.09 + k * 0.06), 0.075, 0.035, m["white"], root, v=16)
    cyl(n + "p", 0.03, 0.12, (x, y, z + 0.22), m["copper"], root, v=10)
    sphere(n + "c", 0.05, (x, y, z + 0.29), m[key], root)
    return (x, y, z + 0.3)


def combi(h, col, sym=None):
    """Modulo blindato (proposta C): tamburo con oblo al centro, morsettiere ai capi.
    Il capo con la freccia bianca e l'uscita."""
    def build(root, m, d):
        C["colors"](m)
        k = DI[d]
        lying = k % 2
        _, c, _ = span(1)
        G = lambda gx, gy: (lambda p: (p[0], c - p[1] * R2))(mr.rot_game((gx, gy), k))
        w, l = (0.86, h * R2 - 0.14) if not lying else (h - 0.14, 1.22)
        ec.box("pl", (w, l, 0.07), (0, c, 0.035), m["iron"], root, 0.02)
        for sx in (-1, 1):
            for sy in (-1, 1):
                ring(f"bo{sx}{sy}", (sx * (w / 2 - 0.07), c + sy * (l / 2 - 0.09), 0.09), 0.045, 0.05, m["steel"], root, v=6)
        lathe("dr", [(0, 0), (0.4, 0), (0.4, 0.3), (0.33, 0.4), (0, 0.4)], (0, c, 0.07), m["satin"], root, 48)
        ring("cb", (0, c, 0.24), 0.415, 0.09, m[col], root); tube_wall("ct", (0, c, 0.43), 0.3, 0.335, 0.06, m[col], root, 48)
        bolts_ring("bb", (0, c, 0.44), 0.36, 12, m, root, size=0.035)
        tube_wall("rm", (0, c, 0.44), 0.24, 0.31, 0.08, m["chrome"], root, 48); ring("sc", (0, c, 0.47), 0.25, 0.02, m["black"], root)
        if sym:
            C["glyph"]("gl", sym, (0, c, 0.485), 0.4, m["cyan"], root)
        PTS.clear()
        ends = (("output", -0.68), ("input", 0.68)) if h == 2 else (("wire", -0.36),)
        for role, gy in ends:
            x, y = G(0, gy)
            if h == 2:
                a, b = (0.7, 0.44) if not lying else (0.34, 0.98)
                ec.box(role, (a, b, 0.26), (x, y, 0.2), m["satin"], root, 0.05)
                ec.box(role + "c", (a - 0.1, b - 0.1, 0.05), (x, y, 0.34), m[col], root, 0.012)
                for s in (-1, 1):
                    p, q = G(s * 0.24, gy * 0.8), G(s * 0.24, gy * 0.42)
                    hose(f"ho{role}{s}", [(*p, 0.2), (*q, 0.2)], 0.05, m, root, mat=m["graph"])
                if role == "output":
                    e = pivot(root, (x, y, 0.368), (0, 0, -k * PI / 2))
                    t = 0.1
                    B["poly"]("arw", [(-t, -t * 0.7), (t, -t * 0.7), (0, t * 1.1)], 0, 0.012, m["lit"] if False else m["white"], e)
            for s, key in ((-1, "wr"), (1, "wg")):
                px, py = G(s * (0.24 if h == 2 else 0.33), gy)
                PTS[(role, "red" if s < 0 else "green")] = post(f"po{role}{s}", px, py, 0.35 if h == 2 else 0.1, key, m, root)
        ring("led", (0.3, c - 0.34, 0.4), 0.04, 0.06, m["green"], root, v=12)
    return build


def combi_icon(sym):
    def prep():
        _, c, _ = span(1)
        C["glyph"]("gl", sym, (0, c, 0.485), 0.4, emit("e_cyan", "#4fd8ff", 2.2), bpy.data.objects["pl"].parent)
    return prep


def combi_after(name):
    def after(rig, root, m, d, parts, extra):
        sh = SPECS[name]["shift"]
        o = bpy.data.objects.get("gl")
        if o and SPECS[name].get("prepare_icon"):
            bpy.data.objects.remove(o, do_unlink=True)
        led = mr.objs("led$")
        with mr.only(led):
            parts[d + "_led"] = mr.shot(d + "_led", rig, sh, ("glow",))
        pts = extra.setdefault("points", {}).setdefault(d, {})
        for (role, col), p in PTS.items():
            w = mr.project(rig, root.matrix_world @ Vector(p), sh)
            q = pts.setdefault(role, {"wire": {}, "shadow": {}})
            q["wire"][col] = w
            q["shadow"][col] = [round(w[0] + 0.45, 3), round(w[1] + 0.35, 3)]
    return after


SYMBOLS = {
    "plus": "+", "minus": "-", "multiply": "×", "divide": "/", "modulo": "%", "power": "^", "left_shift": "«", "right_shift": "»",
    "and": "&", "or": "|", "xor": "X", "greater": ">", "less": "<", "equal": "=", "not_equal": "≠", "less_or_equal": "≤", "greater_or_equal": "≥",
    "max": "↑", "min": "↓", "count": "#", "random": "?", "quality": "Q", "stack_size": "S", "rocket_capacity": "R", "time": "T"}


def run_symbols(name):
    """Simboli accesi dell'oblo: gli stessi per tutti i combinatori e tutti i versi."""
    sp = dict(build=lambda r, m, d: C["colors"](m), frame=(2, 2), shift=(0, 0), body_h=0.3)
    rig, root, m = mr.scene(sp)
    _, c, _ = span(1)
    parts = {}
    for k, s in SYMBOLS.items():
        o = C["glyph"]("gl", s, (0, c, 0.485), 0.42, m["cyan"], root)
        m["cyan"]["glow"] = True
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.convert(target="MESH")
        o = bpy.data.objects["gl"]                    # stesso ingombro per tutti, centrati nell'oblo
        xs, ys = [v.co.x for v in o.data.vertices], [v.co.y for v in o.data.vertices]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        q = min(0.32 / max(w, h), 2.2)
        for v in o.data.vertices:
            v.co.x, v.co.y = (v.co.x - (max(xs) + min(xs)) / 2) * q, (v.co.y - (max(ys) + min(ys)) / 2) * q
        parts[k] = mr.shot("s_" + k, rig, (0, 0), ("glow",))
        bpy.data.objects.remove(bpy.data.objects["gl"], do_unlink=True)
    ring("gl", (0, c, 0.4), 0.2, 0.1, m["cyan"], root)
    icon.render(os.path.join(OUT, "icon.png"), rig)
    write(name, parts=parts)


# ---------------------------------------------------------------- interruttore, altoparlante, pannello
def switch(root, m, d):
    C["ps_c"](root, m)
    f, c, b = span(2)
    ring("led", (0.6, f + 0.36, 0.33), 0.1, 0.09, m["green"], root, v=24); ring("ledr", (0.6, f + 0.36, 0.3), 0.14, 0.05, m["iron"], root, v=24)
    for s, key in ((-1, "wr"), (1, "wg")):
        post(f"po{s}", -0.6 + s * 0.09, f + 0.36, 0.28, key, m, root)


def switch_anim(t):
    k = round(t * mr_frames()) / (mr_frames() - 1)
    o = bpy.data.objects["ro"]
    o.rotation_euler.z = math.pi / 2 * (1 - k)
    return [o]


def mr_frames():
    return 2 if PREVIEW else SPECS["power-switch"]["frames"]


def switch_after(rig, root, m, d, parts, extra):
    sh = SPECS["power-switch"]["shift"]
    led = mr.objs("led$")
    with mr.only(led):
        parts["led_on"] = mr.shot("led_on", rig, sh, ("glow",))
        led[0].data.materials[0] = m["red"]
        parts["led_off"] = mr.shot("led_off", rig, sh, ("glow",))
    f, c, b = span(2)
    W = lambda *p: mr.project(rig, root.matrix_world @ Vector(p), sh)
    y = c + 0.25
    extra["copper"] = [W(-0.84, y, 1.15), W(0.84, y, 1.15)]
    extra["circuit"] = [W(-0.69, f + 0.36, 0.58), W(-0.51, f + 0.36, 0.58)]


def panel(root, m, d):
    C["dp_c"](root, m)
    for o in mr.objs("sg$"):
        bpy.data.objects.remove(o, do_unlink=True)
    f, c, b = span(1)
    for s, key in ((-1, "wr"), (1, "wg")):
        post(f"po{s}", s * 0.24, f + 0.16, 0.06, key, m, root)


def panel_after(rig, root, m, d, parts, extra):
    sh = SPECS["display-panel"]["shift"]
    f, c, b = span(1)
    W = lambda *p: mr.project(rig, root.matrix_world @ Vector(p), sh)
    extra["circuit"] = [W(-0.24, f + 0.16, 0.36), W(0.24, f + 0.16, 0.36)]
    bpy.context.view_layer.update()
    extra["screen"] = mr.project(rig, bpy.data.objects["ss"].matrix_world.translation, sh)


# ---------------------------------------------------------------- casse logistiche: iride che si apre
def iris_set(obs, cap, centre, r, t, twist=0.9):
    for o in obs:
        me = o.data
        if "xy" not in o:
            o["xy"] = [q for v in me.vertices for q in v.co]
        src = list(o["xy"])
        for i, v in enumerate(me.vertices):
            px, py, pz = src[3 * i:3 * i + 3]
            dx, dy = px - centre[0], py - centre[1]
            rho, a = math.hypot(dx, dy), math.atan2(dy, dx) + twist * t
            rho = r - (r - rho) * (1 - t)
            v.co = (centre[0] + math.cos(a) * rho, centre[1] + math.sin(a) * rho, pz)
        me.update()
        o.hide_render = t > 0.98
    for o in cap:
        o.hide_render = t > 0.02


def chest(col):
    def build(root, m, d):
        C["colors"](m)
        B["lc_b"](pivot(root, (0, span(1)[1] - 0.2, 0)), m, col)      # il modello ha il centro in y = 0,2
    return build


def chest_anim(t):
    n = 2 if PREVIEW else 7
    k = round(t * n) / (n - 1)
    ps = mr.objs(r"ip\d")
    iris_set(ps, mr.objs("ic$"), (0, 0.2), 0.27, k)
    return mr.objs(r"ip\d|ic$|ir$")


# ---------------------------------------------------------------- nastri
T = mr.load("../entities/transport_belt")
TIER = {"transport-belt": ("yel", 1), "fast-transport-belt": ("red_p", 2), "express-transport-belt": ("blue", 3),
        "underground-belt": ("yel", 1), "fast-underground-belt": ("red_p", 2), "express-underground-belt": ("blue", 3),
        "splitter": ("yel", 1), "fast-splitter": ("red_p", 2), "express-splitter": ("blue", 3)}
HEX = {"yel": "#e0aa2c", "red_p": "#b8322a", "blue": "#2f7fc4"}


def flat_scene(w, h):
    """Scena per i pezzi piatti: profondita allungata dal rig, il modello resta in caselle."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lib_ctx(0.0)
    rig = camera_rig.setup(w, h, depth_stretch=math.sqrt(2), samples=SMP)
    root = ec.root_empty(rig)
    m = more(mr.lib.metal_mats())
    C["colors"](m)
    m["rub"] = rich("t_rub", "#2b2d30", 0.0, 0.8, seams=False, edge=0.1, cavity=0.5)
    return rig, root, m


def lib_ctx(h):
    mr.lib.CTX.body_h, mr.lib.CTX.stretch = h, 1.0


def rubber(col, lv):
    """Gomma scura con nervature e lv frecce ravvicinate ogni mezza casella."""
    mat = bpy.data.materials.new("belt"); mat.use_nodes = True
    nt = mat.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.7
    uv = nt.nodes.new("ShaderNodeUVMap"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    scroll = nt.nodes.new("ShaderNodeValue")
    nt.links.new(uv.outputs["UV"], sep.inputs["Vector"])

    def mt(op, *a):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate(a):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    P = T["PERIOD"]
    v = mt("SUBTRACT", sep.outputs["Y"], scroll.outputs[0]); u = mt("ABSOLUTE", sep.outputs["X"])
    rib = mt("LESS_THAN", mt("FRACT", mt("DIVIDE", v, P / 4)), 0.28)
    ch = None
    for q in range(lv):
        f = mt("FRACT", mt("SUBTRACT", mt("DIVIDE", mt("ADD", v, mt("MULTIPLY", u, 0.6)), P), q * 0.21 + 0.05))
        one = mt("LESS_THAN", f, 0.13)
        ch = one if ch is None else mt("MAXIMUM", ch, one)
    ch = mt("MULTIPLY", ch, mt("LESS_THAN", u, 0.22))
    lin = lambda h: (*mr.lib.style.srgb_to_linear(h), 1)

    def mix(fac, a, c):
        n = nt.nodes.new("ShaderNodeMix"); n.data_type = "RGBA"
        nt.links.new(fac, n.inputs["Factor"])
        for s, x in (("A", a), ("B", c)):
            if isinstance(x, tuple):
                n.inputs[s].default_value = x
            else:
                nt.links.new(x, n.inputs[s])
        return n.outputs["Result"]
    edge = mt("GREATER_THAN", u, 0.275)
    base = mix(edge, mix(rib, lin("#26282b"), lin("#3d4045")), lin("#1c1d20"))
    nt.links.new(mix(ch, base, lin(HEX[col])), b.inputs["Base Color"])
    return mat, scroll


def belt_piece(kind, arg, root, m, col, mat):
    s = T["path"](kind, arg)
    obs = [T["strip"]("belt", s, -0.32, 0.32, 0.055, mat)]
    for sd in (-1, 1):
        for n, (a, b), z, t, mt_ in (("rl", (0.32, 0.425), 0, 0.12, "plain"), ("rc", (0.35, 0.385), 0.12, 0.012, col)):
            o = T["strip"](n, s, sd * a, sd * b, z, m[mt_])
            md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = t; md.offset = 1
            if n == "rl":
                bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.012; bv.segments = 2
            obs.append(o)
        if kind in ("straight", "curve"):
            for q in (0.25, 0.75):
                p, t, _ = s[round(q * (len(s) - 1))]
                left = Vector((-t.y, t.x)) * sd
                a = math.atan2(t.y, t.x)
                c = p + left * 0.39
                obs.append(ec.box("rk", (0.12, 0.13, 0.13), (c.x, c.y, 0.066), m["iron"], root, 0.01, rotation=(0, 0, a)))
                c = p + left * 0.37
                obs.append(ec.box("rv", (0.05, 0.05, 0.04), (c.x, c.y, 0.14), m["steel"], root, 0.008, rotation=(0, 0, a)))
    if kind in ("start", "end"):
        p, t, _ = s[0] if kind == "start" else s[-1]
        n = Vector((-t.y, t.x))
        for r, w, mt_ in ((0.07, 0.36, "chrome"), (0.085, 0.43, "iron")):
            a, b = p + n * w, p - n * w
            if mt_ == "chrome":
                tube("ro", (a.x, a.y, 0.06), (b.x, b.y, 0.06), r, m[mt_], root); obs.append(bpy.context.active_object)
            else:
                for e in (a, b):
                    f = e + (p - e).normalized() * 0.1
                    tube("rq", (e.x, e.y, 0.06), (f.x, f.y, 0.06), r, m[mt_], root); obs.append(bpy.context.active_object)
    for o in obs:
        o.parent = root
    return obs


def run_belt(name):
    col, lv = TIER[name]
    rig, root, m = flat_scene(2, 2)
    mat, scroll = rubber(col, lv)
    vs = T["VARIANTS"] if not PREVIEW else [T["VARIANTS"][i] for i in (0, 2, 4, 9, 12, 13, 18, 19)]
    n = 1 if PREVIEW else T["FRAMES"]
    files = []
    for v, kind, arg in vs:
        obs = belt_piece(kind, arg, root, m, col, mat)
        for f in range(n):
            scroll.outputs[0].default_value = T["PERIOD"] * f / T["FRAMES"]
            files += mr.shot(f"{v}_{f:02d}", rig, (0, 0))["color"]
        for o in obs:
            bpy.data.objects.remove(o, do_unlink=True)
    scroll.outputs[0].default_value = 0.1
    belt_piece("straight", T["E"], root, m, col, mat)
    icon.render(os.path.join(OUT, "icon.png"), rig)
    write(name, belt={"files": files, "variants": [v[0] for v in vs], "frames": n, "size": 128})


QUARTERS = {"north": PI / 2, "east": 0.0, "south": -PI / 2, "west": PI}      # i modelli marciano verso est


def run_splitter(name):
    col, lv = TIER[name]
    rig, root, m = flat_scene(3, 3)
    B["Yk"] = 1.0
    B["splitter"](root, m, col, lv, 0)
    mr.mark_glow()
    spin = []
    for s in (-1, 1):
        spin.append((mr.regroup(root, mr.objs(rf"dk{s}\d"), (0, s * 0.5, 0)), s))
    blades = mr.objs(r"dk-?1\d")
    parts, n = {}, 2 if PREVIEW else 16
    for d, rot in QUARTERS.items():
        root.rotation_euler.z = rot

        def turn(t):
            for e, s in spin:
                e.rotation_euler.z = s * t * 2 * PI / (2 + lv)
        turn(0)
        parts[d] = mr.shot(d, rig, (0, 0), ("color", "shadow"))
        mr.border(rig, mr.objs(r"ds-?1$"), (3, 3))
        files = []
        for k in range(n):
            turn(k / n)
            files += mr.shot(f"{d}_a{k:02d}", rig, (0, 0))["color"]
        bpy.context.scene.render.use_border = False
        parts[d + "_anim"] = {"color": files, "frame_shift": [0, 0], "patch_of": parts[d]["color"][0]}
    root.rotation_euler.z = PI / 2
    icon.render(os.path.join(OUT, "icon.png"), rig)
    write(name, parts=parts)


def run_tunnel(name):
    col, lv = TIER[name]
    rig, root, m = flat_scene(3, 3)
    B["Yk"] = 1.0
    B["tunnel"](root, m, col, lv, 0)
    ar = bpy.data.objects["ar"]
    for k in range(lv):                                     # tacche del livello accanto alla freccia
        ec.box(f"lv{k}", (0.07, 0.12, 0.03), (0.13 + k * 0.12, 0.33, 0.43), m[col], root, 0.006)
        ec.box(f"lw{k}", (0.07, 0.12, 0.03), (0.13 + k * 0.12, -0.33, 0.43), m[col], root, 0.006)
    color, shadow = [], []
    flip = [v.co.copy() for v in ar.data.vertices]
    for row in ("out", "in", "out_side", "in_side"):
        for v, p in zip(ar.data.vertices, flip):
            v.co.x = p.x if row.startswith("in") else 0.49 - p.x
        ar.data.update()
        if PREVIEW and row.endswith("side"):
            continue
        for d in ("north", "east", "south", "west"):
            root.rotation_euler.z = QUARTERS[d]
            o = mr.shot(f"{row}_{d}", rig, (0, 0), ("color", "shadow"))
            color += o["color"]; shadow += o["shadow"]
    root.rotation_euler.z = PI / 2
    icon.render(os.path.join(OUT, "icon.png"), rig)
    write(name, grid={"rows": ["out", "in", "out_side", "in_side"], "cols": 4, "size": 192, "color": color, "shadow": shadow})


# ---------------------------------------------------------------- inseritori
INS = {"burner-inserter": ("burner", "graph"), "inserter": ("base", "yel"), "fast-inserter": ("fast", "blue"),
       "long-handed-inserter": ("long", "red_p"), "bulk-inserter": ("bulk", "grn")}


def ins_platform(root, m, kind, col):
    """Base girevole; la lingua a strisce sta a sud del modello (lato di presa, vedi entities/inserter.py)."""
    ec.box("pl", (0.74, 0.74, 0.07), (0, 0, 0.035), m["iron"], root, 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ring(f"b{sx}{sy}", (sx * 0.31, sy * 0.31, 0.09), 0.045, 0.04, m["steel"], root, v=6)
    ec.box("tg", (0.24, 0.2, 0.06), (0, -0.4, 0.04), m["hz"], root, 0.01)
    lathe("tt", [(0, 0), (0.3, 0), (0.3, 0.06), (0.24, 0.1), (0.24, 0.19), (0, 0.19)], (0, 0, 0.075), m["satin"], root, 48)
    ring("tc", (0, 0, 0.22), 0.25, 0.06, m[col] if kind != "burner" else m["orange"], root)
    bolts_ring("tb", (0, 0, 0.145), 0.27, 12, m, root, size=0.035)
    if kind == "burner":
        ec.box("fb", (0.2, 0.34, 0.24), (0.36, 0.0, 0.16), m["satin"], root, 0.03); ec.box("fg", (0.03, 0.2, 0.1), (0.465, 0.0, 0.15), m["glow"], root, 0.004)
        cyl("ch", 0.05, 0.34, (0.36, 0.1, 0.4), m["plain"], root, v=16); ring("ct", (0.36, 0.1, 0.57), 0.07, 0.04, m["iron"], root, v=16)
    else:
        jbox("mj", (0.37, 0, 0.14), m, root, size=(0.14, 0.32, 0.15), mat=m["white"]); ring("ml", (0.37, 0.09, 0.23), 0.03, 0.03, m["green"], root, v=12)


def plates(n, y0, y1, m, root, col, f, w=0.2):
    """Due piastre d'acciaio con inserto colorato e pistone cromato al centro, viste dall'alto."""
    L, c = y1 - y0, (y0 + y1) / 2
    ec.box(n + "k", (w * f - 0.03, L, 0.04), (0, c, 0.02), m["iron"], root, 0)
    for s in (-1, 1):
        ec.box(f"{n}p{s}", (0.1 * f, L, 0.1), (s * w * f / 2, c, 0.06), m["satin"], root, 0.008)
        ec.box(f"{n}o{s}", (0.076 * f, L * 0.74, 0.03), (s * w * f / 2, c, 0.11), m[col], root, 0.004)
    tube(n + "h", (0, y0 + L * 0.1, 0.08), (0, y0 + L * 0.58, 0.08), 0.04 * f, m["graph"], root, v=16)
    tube(n + "r", (0, y0 + L * 0.5, 0.08), (0, y0 + L * 0.92, 0.08), 0.022 * f, m["chrome"], root, v=12)


def pin(n, y, r, m, root, col):
    ring(n, (0, y, 0.09), r, 0.14, m["plain"], root, v=40); ring(n + "c", (0, y, 0.17), r * 0.66, 0.03, m[col], root, v=32); ring(n + "p", (0, y, 0.195), r * 0.3, 0.03, m["chrome"], root, v=16)


def hands(kind, col, what):
    bulk = kind == "bulk"
    f = 1.3 if bulk else 1.0
    px = (56 if bulk else 48, 136) if what == "hand_base" else (130 if bulk else 88, 164)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lib_ctx(0.0)
    w, h = px[0] / 128, px[1] / 128
    rig = camera_rig.setup(w, h, elevation=90, samples=SMP, px_per_tile=128)
    root = ec.root_empty(rig)
    m = more(mr.lib.metal_mats()); C["colors"](m)
    acc = "orange" if kind == "burner" else col
    r = 0.15 * (1.1 if bulk else 1)
    if what == "hand_base":                                 # bordo inferiore = spalla, superiore = gomito
        plates("a", -h / 2 - 0.02, h / 2 + 0.02, m, root, col, f)
        pin("e", h / 2, r, m, root, acc); pin("s", -h / 2, r * 0.95, m, root, acc)
    else:
        y0 = -h / 2
        plates("a", y0, y0 + 0.88, m, root, col, f)
        pin("e", y0, r, m, root, acc)
        ec.box("hw", (0.26 * f, 0.15, 0.12), (0, y0 + 0.92, 0.08), m["iron"], root, 0.02)
        W = 0.94 if bulk else 0.6
        ec.box("hc", (W, 0.1, 0.09), (0, y0 + 1.02, 0.07), m["satin"], root, 0.02); rivets("hr", (-W * 0.42, y0 + 1.02, 0.12), (W * 0.42, y0 + 1.02, 0.12), 6, m, root, 0.03)
        opened = what == "hand_open"
        xs = ((-0.42, -0.15, 0.15, 0.42) if opened else (-0.31, -0.1, 0.1, 0.31)) if bulk else ((-0.25, 0.25) if opened else (-0.11, 0.11))
        for i, x in enumerate(xs):
            ec.box(f"hf{i}", (0.075, 0.24, 0.08), (x, y0 + 1.15, 0.06), m["chrome"], root, 0.012); ec.box(f"ht{i}", (0.085, 0.07, 0.09), (x, y0 + 1.24, 0.06), m[acc], root, 0.01)
    out = mr.shot(what, rig, (0, 0), px_per_tile=128, crop=False, shadow_from_color=True)
    out.pop("frame_shift")
    return out


def run_inserter(name):
    kind, col = INS[name]
    lib_ctx(0.57)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fr, sh = (1.8, 1.6), (0.25, 0.0)
    rig = camera_rig.setup(*fr, center_shift=sh, body_height=0.57, samples=SMP)
    root = ec.root_empty(rig)
    m = more(mr.lib.metal_mats()); C["colors"](m)
    ins_platform(root, m, kind, col)
    mr.mark_glow(0.4)
    pl = {"color": [], "shadow": [], "frame_shift": list(sh)}
    for d in range(4):
        root.rotation_euler.z = -PI / 2 * d
        o = mr.shot(f"platform_{d}", rig, sh, ("color", "shadow"))
        pl["color"] += o["color"]; pl["shadow"] += o["shadow"]
    parts = {"platform": pl}
    for w in ("hand_base", "hand_open", "hand_closed"):
        parts[w] = hands(kind, col, w)
    sp = dict(build=lambda r, mm, d: (C["colors"](mm), B["ins_a"](r, mm, kind, 2 if kind == "long" else 1, col)), frame=(4, 4), shift=(0, 0), body_h=0.3)
    rig, root, m = mr.scene(sp)
    icon.render(os.path.join(OUT, "icon.png"), rig)
    write(name, parts=parts)


# ---------------------------------------------------------------- assemblatori
def assembler(lv):
    def build(root, m, d):
        C["colors"](m)
        B["as_a"](root, m, lv)
        arms = []
        for k in range(lv):
            obs = mr.objs(rf"a{k}_")
            p = obs[0].location.copy()
            arms.append(mr.regroup(root, obs, (p.x, p.y, 0)))
        for k, e in enumerate(arms):
            e.name = f"armpivot{k}"
    return build


def as_anim(t):
    mv = mr.spin_fans(t)
    g = [o for o in bpy.data.objects if o.name.startswith("wgw")][0].parent
    if "z0" not in g:
        g["z0"] = g.rotation_euler.z
    g.rotation_euler.z = g["z0"] + t * 2 * PI / 12 * 5
    obs = [o for o in bpy.data.objects if o.parent == g]
    for k in range(3):
        e = bpy.data.objects.get(f"armpivot{k}")
        if e:
            e.rotation_euler.z = 0.32 * math.sin(2 * PI * (t + k / 3))
            obs += [o for o in bpy.data.objects if o.parent == e]
    return mv + [o for o in obs if o.type == "MESH"]


def run_ports(name):
    """Prese dei fluidi degli assemblatori: casotto e tubo, viste dalla casella esterna."""
    parts = {}
    for d, (p, v) in {"north": ((0, 1), "N"), "east": ((-1, 0), "E"), "south": ((0, -1), "S"), "west": ((1, 0), "W")}.items():
        def build(root, m, _):
            stubs(root, m, [(p, v)]); casotto("cs", p, v, m, root, w=0.42, h=0.56)
        sp = dict(build=build, frame=(5, 5), shift=(0.3, 0.0), body_h=0.8)
        rig, root, m = mr.scene(sp)
        parts[d] = mr.shot(d, rig, sp["shift"], ("color", "shadow"))
        if d == "south":
            icon.render(os.path.join(OUT, "icon.png"), rig)
    write(name, parts=parts)


SPECS = {
    "power-switch": dict(build=switch, frame=(5, 5), shift=(0.5, -0.4), body_h=0.5, frames=6, anim=switch_anim, glow=False, after=switch_after),
    "programmable-speaker": dict(build=lambda r, m, d: C["sk_c"](r, m), frame=(5, 5), shift=(0.8, -0.6), body_h=0.2),
    "display-panel": dict(build=panel, frame=(4, 4), shift=(0.4, -0.4), body_h=0.4, after=panel_after),
    "combinator-symbols": dict(run=run_symbols),
    "assembler-ports": dict(run=run_ports),
}
for _n, _h, _c, _s in (("arithmetic-combinator", 2, "orange", "+"), ("decider-combinator", 2, "blue", ">"), ("selector-combinator", 2, "grn", "#"), ("constant-combinator", 1, "red_p", "1")):
    SPECS[_n] = dict(build=combi(_h, _c, _s if _h == 1 else None), frame=(4, 4), shift=(0.3, -0.1), body_h=0.3, dirs=mr.DIRS, glow=False, preview_all=True, after=combi_after(_n))
    if _h == 2:
        SPECS[_n]["prepare_icon"] = combi_icon(_s)
for _n, _c in (("passive-provider-chest", "red_p"), ("active-provider-chest", "violet"), ("storage-chest", "yel"), ("buffer-chest", "grn"), ("requester-chest", "blue")):
    SPECS[_n] = dict(build=chest(_c), frame=(3, 3), shift=(0.3, -0.2), body_h=0.4, frames=7, anim=chest_anim, glow=False)
for _n in TIER:
    SPECS[_n] = dict(run=run_tunnel if "underground" in _n else run_splitter if "splitter" in _n else run_belt)
for _n in INS:
    SPECS[_n] = dict(run=run_inserter)
for _l in (1, 2, 3):
    SPECS[f"assembling-machine-{_l}"] = dict(build=assembler(_l), frame=(6, 7), shift=(0.6, -0.6), body_h=0.7, frames=16, anim=as_anim)
