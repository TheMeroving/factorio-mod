"""Lotto 2: macchine medie e grandi (forni, centrifuga, laboratorio, radar, trasmettitore,
lampada, roboport, silo, piazzola di atterraggio)."""
import math

import bpy
import metal_run as mr
import passes
from kit2 import *  # noqa: F401,F403

A = mr.load("lotto2_medie")
G = mr.load("lotto2_grandi")
PREVIEW = mr.PREVIEW
fixed = lambda ns, fn: (lambda root, m, d: ns[fn](root, m))


# ---------------------------------------------------------------- radar: base ferma, testa a 64 direzioni
def radar(root, m, d):
    A["rd_a"](root, m)
    _, c, _ = span(3)
    y = c + 0.25
    e = bpy.data.objects["bk"].parent
    e.rotation_euler = (math.radians(40), 0, 0)
    head = mr.regroup(root, mr.objs(r"f[kp]-?1") + [e], (0, y, 0))
    head.name = "head"


def under(e):
    return [o for o in bpy.data.objects if o.type == "MESH" and any(p == e for p in up(o))]


def up(o):
    while o.parent:
        o = o.parent
        yield o


def radar_after(rig, root, m, d, parts, extra):
    sh = SPECS["radar"]["shift"]
    head = bpy.data.objects["head"]
    hs = under(head)
    rest = [o for o in mr.objs(".*") if o not in hs]
    with mr.only(rest):
        parts["base"] = mr.shot("base", rig, sh, ("color", "shadow", "glow"))
    n = 4 if PREVIEW else 64
    col, sha = [], []
    with mr.only(hs):
        for k in range(n):
            head.rotation_euler.z = math.pi - 2 * math.pi * k / n
            r = mr.shot(f"head{k:02d}", rig, sh, ("color", "shadow"))
            col += r["color"]; sha += r["shadow"]
    parts["head"] = {"color": col, "shadow": sha, "frame_shift": list(sh)}


# ---------------------------------------------------------------- trasmettitore: moduli a parte, luce neutra da tingere
def neutral(fn, key, name, hexc, strength):
    """Costruttore con una luce di colore diverso (bianca, la tinge il gioco)."""
    g = fn.__globals__
    import kit2

    def build(root, m, d):
        real = kit2.more

        def tinted(mm):
            real(mm); mm[key] = emit(name, hexc, strength); mm[key]["lens"] = name == "e_lamp"
            return mm
        a, b = g["more"], kit2.start.__globals__["more"]
        g["more"] = kit2.start.__globals__["more"] = tinted
        try:
            fn(root, m)
        finally:
            g["more"], kit2.start.__globals__["more"] = a, real
    return build


def beacon_after(rig, root, m, d, parts, extra):
    sh = SPECS["beacon"]["shift"]
    mods = mr.objs(r"s[12]_[csl]")
    with mr.only([o for o in mr.objs(".*") if o not in mods]):
        parts["base"] = mr.shot("base", rig, sh, ("color", "shadow", "glow"), pulse=2 if PREVIEW else 24)
    for k in (1, 2):
        o = mr.objs(rf"s{k}_c")[0]
        hold = [q for q in mr.objs(".*") if q not in mods]
        with mr.only([o], hold):
            parts[f"card{k}"] = mr.shot(f"card{k}", rig, sh)


# ---------------------------------------------------------------- roboport: iride animata
def door_set(t):
    """Petali dell'iride: t = 0 chiusa, 1 aperta (i petali rientrano sotto la corona)."""
    _, c, _ = span(4)
    y, r = c + 0.45, 0.8
    for o in mr.objs(r"ir_p\d"):
        me = o.data
        if "xy" not in o:
            o["xy"] = [q for v in me.vertices for q in v.co]
        src = o["xy"]
        for i, v in enumerate(me.vertices):
            px, py, pz = src[3 * i:3 * i + 3]
            rho, a = math.hypot(px, py - y), math.atan2(py - y, px)
            rho = r - (r - rho) * (1 - t)
            a += 0.9 * t
            v.co = (math.cos(a) * rho, y + math.sin(a) * rho, pz)
        me.update()
        o.hide_render = t > 0.985
    for o in mr.objs("ir_c"):
        o.hide_render = t > 0.02


def roboport_after(rig, root, m, d, parts, extra):
    sh = SPECS["roboport"]["shift"]
    _, c, _ = span(4)
    y = c + 0.45
    door_set(1.0)
    parts["base"] = mr.shot("base", rig, sh, ("color", "shadow", "glow"), pulse=2 if PREVIEW else 16)
    files = []
    door_set(0.0)
    mr.border(rig, mr.objs("ir_w"), SPECS["roboport"]["frame"])
    n = 3 if PREVIEW else 16
    for k in range(n):
        door_set(k / (n - 1))
        files += mr.shot(f"door{k:02d}", rig, sh)["color"]
    bpy.context.scene.render.use_border = False
    parts["door"] = {"color": files, "frame_shift": list(sh), "patch_of": parts["base"]["color"][0]}
    extra["station"] = mr.project(rig, root.matrix_world @ Vector((0, y, 1.5)), sh)
    ch = []
    for k in (0, 3, 2, 1):
        q = [o.matrix_world.translation for o in mr.objs(rf"ch{k}_g")]
        ch.append(mr.project(rig, sum(q, Vector()) / len(q), sh))
    extra["charge"] = ch


# ---------------------------------------------------------------- silo: pozzo, porte, bracci, luci
def silo(root, m, d):
    G["si_a"](root, m)
    _, c, _ = span(9)
    # camino del pozzo, visibile solo a porte aperte
    r = G["R"]
    lathe("hl_w", [(r + 0.05, -5.2), (r + 0.05, 0.33)], (0, c, 0), m["iron"], root, 96)
    ring("hl_f", (0, c, -5.15), r + 0.05, 0.06, m["black"], root, v=96)
    for k in range(5):
        torus(f"hl_t{k}", r, 0.07, (0, c, -0.35 - k * 0.8), m["plain"] if k % 2 else m["copper"], root)
    for k in range(20):
        px, py, a = seg(k, 20, r - 0.03, 0, c)
        ec.box(f"hl_r{k}", (0.12, 0.2, 5.2), (px, py, -2.4), m["satin"], root, 0.02, rotation=(0, 0, a))
        for j in range(3):
            qx, qy, b = seg(k + 0.5, 20, r - 0.02, 0, c)
            ec.box(f"hl_l{k}{j}", (0.05, 0.34, 0.1), (qx, qy, -0.75 - j * 1.6), m["warm"] if (k + j) % 2 else m["orange"], root, 0, rotation=(0, 0, b))
    for o in mr.objs("hl_"):
        o.hide_render = True


def silo_after(rig, root, m, d, parts, extra):
    sp = SPECS["rocket-silo"]
    sh = sp["shift"]
    _, c, _ = span(9)
    r = G["R"]
    hole = mr.objs("hl_")
    doors = {"door_back": mr.objs(r"d1(_|$)"), "door_front": mr.objs(r"d2(_|$)")}
    arms = {f"arm{k}": mr.objs(rf"a{k}_") for k in (1, 2, 3)}
    moving = sum(doors.values(), []) + sum(arms.values(), []) + hole + mr.objs("wk$")
    ring("zz_cap", (0, c, 0.3), r, 0.02, m["void"], root, v=96)
    tube_wall("zz_out", (0, c, 0.28), r + 0.12, 14, 0.02, m["void"], root, v=96)
    cap, out = mr.objs("zz_cap"), mr.objs("zz_out")
    base = [o for o in mr.objs(".*") if o not in moving and o not in cap + out]
    red = mr.objs(r"wq\d")
    with mr.only(base, cap):
        parts["base"] = mr.shot("base", rig, sh)
        yc = mr.project(rig, root.matrix_world @ Vector((0, c, 0.45)), sh)[1]
        parts["front"] = dict(parts["base"], from_y=yc)
        fans = mr.spin_fans(0.0)
        fans = [o for o in fans if not o.name.startswith("hl_")]
        n = 2 if PREVIEW else 8
        files = []
        for k in range(n):
            mr.spin_fans(k / n)
            files += mr.shot(f"fans{k}", rig, sh)["color"]
        mr.spin_fans(0.0)
        parts["fans"] = {"color": files, "frame_shift": list(sh), "patch_of": parts["base"]["color"][0]}
    for o in red:                                             # luci di lancio a parte
        o.material_slots[0].material["glow"] = False
    with mr.only(base + sum(arms.values(), [])):
        parts["lights"] = mr.shot("lights", rig, sh, ("glow",))
    for o in red:
        o.material_slots[0].material["glow"] = True
    others = [o for o in mr.objs(".*") if o not in red and o not in hole and o not in cap + out]
    with mr.only(red, others):
        # render_all azzera gli holdout nella passata luci: gli altri oggetti non emettono comunque
        g = mr.shot("red", rig, sh, ("glow",))
    parts["red_back"] = dict(g, to_y=yc)
    parts["red_front"] = dict(g, from_y=yc)
    for o in hole:
        o.hide_render = False
    with mr.only(hole, out):
        parts["hole"] = mr.shot("hole", rig, sh, ("color", "glow"))
    for n, obs in doors.items():
        with mr.only(obs):
            parts[n] = mr.shot(n, rig, sh)
    n = 2 if PREVIEW else 24
    for j, (name, obs) in enumerate(arms.items()):
        bx = obs[0].location.copy()
        e = mr.regroup(root, obs, (bx.x, bx.y, 0))
        with mr.only(obs):
            mr.border(rig, obs, sp["frame"])
            s = bpy.context.scene.render
            s.border_min_x, s.border_min_y = max(0, s.border_min_x - 0.08), max(0, s.border_min_y - 0.08)
            s.border_max_x, s.border_max_y = min(1, s.border_max_x + 0.08), min(1, s.border_max_y + 0.08)
            files = []
            for k in range(n):
                e.rotation_euler.z = (0.35, -0.3, 0.4)[j] * math.sin(2 * math.pi * k / n)
                files += mr.shot(f"{name}_{k:02d}", rig, sh)["color"]
            s.use_border = False
        parts[name] = {"color": files, "frame_shift": list(sh)}
    P = lambda y, z: mr.project(rig, root.matrix_world @ Vector((0, y, z)), sh)[1]
    extra["hole_y"] = [P(c + r, 0.3), P(c - r, 0.3)]
    extra["hole_r"] = r


SPECS = {
    "steel-furnace": dict(build=fixed(A, "sf_c"), frame=(5, 6), shift=(0.6, -0.7), body_h=0.9, idle=0.0),
    "electric-furnace": dict(build=fixed(A, "ef_a"), frame=(6, 7), shift=(0.7, -0.7), body_h=0.9, idle=0.0, frames=8),
    "centrifuge": dict(build=fixed(A, "cf_a"), frame=(6, 8), shift=(0.7, -0.9), body_h=1.0, pulse=16),
    "lab": dict(build=fixed(A, "lab_a"), frame=(6, 7), shift=(0.7, -0.7), body_h=0.8, frames=8, pulse=8),
    "radar": dict(build=radar, frame=(7, 8), shift=(0.9, -1.0), body_h=1.0, after=radar_after, glow=False),
    "beacon": dict(build=neutral(A["bc_c"], "cyan", "e_white", "#f2f6ff", 2.0), frame=(7, 8), shift=(0.9, -1.0), body_h=0.8, after=beacon_after, idle=0.1),
    "small-lamp": dict(build=neutral(A["lp_c"], "warm", "e_lamp", "#ffffff", 2.0), frame=(3, 3), shift=(0.3, -0.2), body_h=0.3, idle=0.0),
    "roboport": dict(build=fixed(G, "rp_a"), frame=(8, 9), shift=(0.9, -0.9), body_h=1.1, after=roboport_after),
    "rocket-silo": dict(build=silo, frame=(13, 16), shift=(1.0, -1.5), body_h=0.6, after=silo_after, glow=False,
                        lights=[{"name": "rocket-silo-fire", "radius": 4.5, "color": [255, 170, 90], "shift": [0, 0.4]}]),
    "cargo-landing-pad": dict(build=fixed(G, "pd_a"), frame=(12, 15), shift=(1.0, -1.5), body_h=0.6, frames=8),
}
