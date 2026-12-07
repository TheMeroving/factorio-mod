"""Lotto 1: energia e fluidi (pannello, accumulatore, turbina, scambiatore, tubo di calore,
reattore, pompa, pompa petrolio, raffineria, impianto chimico)."""
import math

import bpy
import metal_run as mr
from kit2 import *  # noqa: F401,F403

E = mr.load("lotto1_energia")
F = mr.load("lotto1_fluidi")
RV = mr.load("lotto1_revisioni")
Z = pc.Z
DI = {"north": 0, "east": 1, "south": 2, "west": 3, "body": 0}


def quiet(ns, *names):
    """Versioni senza effetto di basamento e attacchi: il corpo si gira, la base si rifa a parte."""
    old = {n: ns[n] for n in names}
    for n in names:
        ns[n] = lambda *a, **k: None
    return old


# ---------------------------------------------------------------- turbina e pompa (corpo lungo, 2 e 4 versi)
def casotto(n, p, d, m, root, w=0.5, h=0.62):
    """Casotto arancio con volantino sull'attacco di un tubo: p = casella interna, d = verso."""
    dx, dy = DIRV[d]
    x, y = p[0] + dx * 0.12, my(p[1] + dy * 0.12, Z)
    sx, sy = (w * 0.85, w) if dx else (w, w * 0.85)
    ec.box(n, (sx, sy, h), (x, y, h / 2 + 0.03), m["orange"], root, 0.04)
    ec.box(n + "_h", (sx + 0.01, sy + 0.01, 0.07), (x, y, 0.11), m["hz"], root, 0.004)
    ec.box(n + "_t", (sx * 0.8, sy * 0.8, 0.03), (x, y, h + 0.04), m["iron"], root, 0.01)
    wheel(n + "_w", (x, y, h + 0.03), m, root, r=0.13)


def turbine(root, m, d):
    k = DI[d]
    conns = mr.rot_conns(E["TC"], k)
    w, h = (3, 5) if k % 2 == 0 else (5, 3)
    deck(root, m, w, h); dress(root, m, w, h); stubs(root, m, conns)
    for i, (p, v) in enumerate(conns):
        casotto(f"cs{i}", p, v, m, root)
    f5, c, _ = span(5)
    if k % 2:                                          # di traverso il fronte resta scoperto: pompe dell'olio e quadri
        f, _, b = span(3)
        greeble("gf", -1.9, 1.9, f + 0.3, f + 1.15, m, root, None, 4, 0.5)
        greeble("gb", 1.0, 1.95, b - 0.9, b - 0.2, m, root, None, 6, 0.46)
    body = mr.turned(root, k, c)
    old = E["turb_base"]
    E["turb_base"] = lambda r, mm: span(5)
    E["turb_c"](body, m)
    E["turb_base"] = old


def pump(root, m, d):
    k = DI[d]
    conns = mr.rot_conns(F["PC"], k)
    w, h = (1, 2) if k % 2 == 0 else (2, 1)
    plinth(root, m, w, h, hz_front=False, mat=m["deck"]); stubs(root, m, conns)
    f, c, b = span(h)
    for s in (-1, 1):
        if k % 2 == 0:
            ec.box(f"cu{s}", (0.06, b - f - 0.2, 0.1), (s * 0.43, c, 0.09), m["iron"], root, 0.01); rivets(f"cr{s}", (s * 0.43, f + 0.15, 0.145), (s * 0.43, b - 0.15, 0.145), 9, m, root, 0.04)
        else:
            y = c + s * (b - f) * 0.43
            ec.box(f"cu{s}", (1.84, 0.07, 0.1), (0, y, 0.09), m["iron"], root, 0.01); rivets(f"cr{s}", (-0.86, y, 0.145), (0.86, y, 0.145), 9, m, root, 0.04)
    body = mr.turned(root, k, c)
    old = F["pump_base"]

    def base(r, mm):                                   # tubo passante e flange, sull'asse dei tubi
        tube("thru", (0, c - 0.85, Z), (0, c + 0.85, Z), 0.19, mm["pipe"], r)
        for y in (c - 0.72, c + 0.72):
            ring(f"tf{y:.1f}", (0, y, Z), 0.29, 0.07, mm["iron"], r, "Y", 32); bolts_ring(f"tb{y:.1f}", (0, y - 0.045, Z), 0.24, 8, mm, r, axis="Y", size=0.05)
        return span(2)
    F["pump_base"] = base
    F["pump_c"](body, m)
    F["pump_base"] = old
    for s in (-1, 1):                                  # ventole dei motori, in coda alla pompa
        fan(f"pf{s}", (s * 0.36, c - 0.52, 0.42), 0.1, m, body, blades=4)


# ---------------------------------------------------------------- scambiatore 3x2, quattro versi
def exchanger(root, m, d):
    k = DI[d]
    w, h = (3, 2) if k % 2 == 0 else (2, 3)
    deck(root, m, w, h, curb=False); dress(root, m, w, h)
    conns = mr.rot_conns(E["HC"], k)
    stubs(root, m, conns)
    for i, (p, v) in enumerate(conns):
        casotto(f"cs{i}", p, v, m, root, w=0.44 if i < 2 else 0.5, h=0.6)
    P = lambda x, y: mr.rot_game((x, y), k)            # casella del verso nord -> verso d
    # presa del calore
    hx, hy = P(0, 0.72)
    y = my(hy, 0.2)
    ec.box("hp", (0.5, 0.5, 0.36), (hx, y, 0.2), m["iron"], root, 0.03); ec.box("hpg", (0.28, 0.32, 0.03), (hx, y, 0.39), m["glow"], root, 0.004)
    for s in (-1, 1):
        sx, sy = (s * 0.23, 0) if k % 2 == 0 else (0, s * 0.27)
        ec.box(f"hpc{s}", (0.09, 0.54, 0.44) if k % 2 == 0 else (0.5, 0.09, 0.44), (hx + sx, y + sy, 0.24), m["plain"], root, 0.015)
    # due colonne e nucleo incandescente
    tops = []
    for i, gx in enumerate((-0.72, 0.72)):
        vx, vy = P(gx, -0.18)
        yy = my(vy, 0.55)
        vessel(f"v{i}", vx, yy, 0.06, 0.48, 0.95, m, root, top="nozzle", bands=2)
        tops.append((vx, yy))
    (x0, y0), (x1, y1) = tops
    pipe_round("hd", [(x0, y0, 1.3), (x0, y0, 1.62), (x1, y1, 1.62), (x1, y1, 1.3)], 0.12, m, root, bend=0.2, mat=m["chrome"])
    mx, myy = (x0 + x1) / 2, (y0 + y1) / 2
    sx, sy = P(0, -0.62)
    sy = my(sy, Z)
    pipe_round("st", [(mx, myy, 1.62), (sx, sy, 1.62), (sx, sy, 0.6)], 0.13, m, root, bend=0.2)
    cx, cy = mx, myy
    cw, cd = (0.36, 0.7) if k % 2 == 0 else (0.7, 0.5)
    ec.box("core", (cw, cd, 0.9), (cx, cy, 0.5), m["iron"], root, 0.03); ec.box("ct", (cw + 0.04, cd + 0.04, 0.05), (cx, cy, 0.98), m["satin"], root, 0.015); ec.box("cto", (cw + 0.05, 0.05, 0.055), (cx, cy - cd / 2, 0.98), m["orange"], root, 0.01)
    for j in range(4):
        ec.box(f"cg{j}", (cw * 0.76, 0.03, 0.08), (cx, cy - cd / 2 - 0.01, 0.3 + j * 0.17), m["glow"], root, 0.003)
    for j in range(3):
        ec.box(f"cu{j}", (cw * 0.7, 0.05, 0.02), (cx, cy - cd * 0.22 + j * cd * 0.2, 1.01), m["glow"], root, 0.003)
    qx, qy = P(0, 0.3)
    pipe_round("hl", [(hx, y, 0.3), (cx, cy, 0.3)] if k % 2 == 0 else [(hx, y, 0.3), (cx, y, 0.3), (cx, cy, 0.3)], 0.08, m, root, mat=m["copper"])


# ---------------------------------------------------------------- corpi fissi con attacchi che girano
def ports(root, m, conns, w=0.42, h=0.55):
    stubs(root, m, conns)
    for i, (p, v) in enumerate(conns):
        casotto(f"cs{i}", p, v, m, root, w=w, h=h)


def refinery(root, m, d):
    old = F["rf_base"]

    def base(r, mm):
        deck(r, mm, 5, 5); dress(r, mm, 5, 5); ports(r, mm, mr.rot_conns(F["FC"], DI[d]))
        for x in (-1, 1):                              # piedi fissi dei tubi d'ingresso
            jbox(f"pf{x}", (x, my(1.55, Z) + 0.2, 0.34), mm, r, size=(0.34, 0.34, 0.56), mat=mm["satin"])
        return span(5)
    F["rf_base"] = base
    F["rf_b"](root, m)
    F["rf_base"] = old
    f, c, _ = span(5)
    greeble("gm", -1.95, 1.95, f + 1.25, c - 0.1, m, root,       # impianti minuti tra gli scambiatori
            off([], [(-1.9 + k * 1.45, -1.0 + k * 1.45, c - 1.6, c) for k in range(3)] + [(-1.2, -0.5, f, c), (0.5, 1.2, f, c), (-0.45, 0.45, f, f + 1.4)]), 5, 0.42)
    greeble("gn", -0.45, 0.6, c + 0.55, c + 2.2, m, root, None, 9, 0.5)
    for k in range(3):                                 # aerotermi sopra gli scambiatori
        x = -1.45 + k * 1.45
        ec.box(f"ae{k}", (0.74, 0.8, 0.1), (x, c - 0.75, 1.34), m["satin"], root, 0.02); fan(f"af{k}", (x, c - 0.75, 1.42), 0.28, m, root, blades=6)


def chemical(root, m, d):
    old = F["cp_base"]

    def base(r, mm):
        deck(r, mm, 3, 3); dress(r, mm, 3, 3); ports(r, mm, mr.rot_conns(F["CC"], DI[d]), w=0.4, h=0.5)
        return span(3)
    F["cp_base"] = base
    F["cp_a"](root, m)
    F["cp_base"] = old
    for k, x in enumerate((-0.68, 0.68)):              # ventole degli agitatori
        t = 0.1 + 1.25 + 0.64 * 0.36
        ring(f"ab{k}", (x, 1.45, t + 0.56), 0.2, 0.06, m["iron"], root); fan(f"af{k}", (x, 1.45, t + 0.63), 0.17, m, root, blades=4)


def jack(root, m, d):
    flip = d.endswith("_flipped")
    conns = mr.rot_conns([((-1 if flip else 1, -1), "N")], DI[d.split("_")[0]])
    old, keep = F["stubs"], F["port"]
    F["stubs"] = lambda *a, **k: None
    F["port"] = lambda name, x, gy, mm, r, inward, **k: (my(gy, Z) - 0.15, 0.62)
    F["pj_c"](root, m)
    F["stubs"], F["port"] = old, keep
    dress(root, m, 3, 3); ports(root, m, conns, w=0.44, h=0.58)
    if conns[0][0] != (1, -1):                         # fine della linea quando la presa e altrove
        jbox("le", (0.95, my(-1, Z) - 0.25, 0.3), m, root, size=(0.4, 0.36, 0.5), mat=m["satin"])
    f, c, b = span(3)
    greeble("gj", -1.05, -0.05, f + 0.95, c - 0.35, m, root, off([], [(-0.55, 0.2, f, c)]), 3, 0.42)
    greeble("gk", -0.45, 0.85, b - 0.55, b - 0.1, m, root, None, 8, 0.44)
    # asta della pompa in cima alla testa di pozzo, con il martinetto
    for s in (-1, 1):
        tube(f"gd{s}", (-0.95 + s * 0.2, 0.6, 1.75), (-0.95 + s * 0.2, 0.6, 2.55), 0.035, m["plain"], root, v=12)
    ec.box("gt", (0.56, 0.2, 0.1), (-0.95, 0.6, 2.58), m["iron"], root, 0.02); ec.box("go", (0.57, 0.06, 0.105), (-0.95, 0.5, 2.58), m["orange"], root, 0.01)
    cyl("mv_rod", 0.05, 0.7, (-0.95, 0.6, 1.95), m["chrome"], root, v=16); ec.box("mv_head", (0.46, 0.24, 0.14), (-0.95, 0.6, 2.1), m["alu"], root, 0.03); ec.box("mv_band", (0.47, 0.06, 0.06), (-0.95, 0.49, 2.1), m["orange"], root, 0.01)


def jack_anim(t):
    mv = mr.objs(r"mv_")
    for o in mv:
        if "z0" not in o:
            o["z0"] = o.location.z
        o.location.z = o["z0"] + 0.16 * (1 - math.cos(2 * math.pi * t)) 
    return mv


def accumulator(root, m, d):
    E["acc_c"](root, m)


def reactor(root, m, d):
    E["reactor_a"](root, m)


def solar(root, m, d):
    RV["tilted_columns"](4, 45, 0.82)(root, m)


SPECS = {
    "solar-panel": dict(build=solar, frame=(6, 6), shift=(0.6, -0.4), body_h=0.5, glow=False),
    "accumulator": dict(build=accumulator, frame=(5, 6), shift=(0.8, -0.8), body_h=1.5),
    "steam-turbine": dict(preview_all=True, build=turbine, frame=(8, 8), shift=(0.8, -0.5), body_h=1.3, dirs=("north", "east"), frames=8, anim_dirs="all"),
    "heat-exchanger": dict(preview_all=True, build=exchanger, frame=(6, 6), shift=(0.6, -0.5), body_h=1.1, dirs=mr.DIRS, idle=0.0),
    "nuclear-reactor": dict(build=reactor, frame=(9, 9), shift=(0.8, -0.8), body_h=1.7, idle=0.0),
    "pump": dict(preview_all=True, build=pump, frame=(4, 4), shift=(0.4, -0.2), body_h=0.7, dirs=mr.DIRS, frames=8, anim_dirs="all", glow=False),
    "pumpjack": dict(preview_all=True, build=jack, frame=(6, 7), shift=(0.6, -0.9), body_h=1.2, dirs=mr.DIRS + tuple(x + "_flipped" for x in mr.DIRS),
                     frames=24, anim=jack_anim),
    "oil-refinery": dict(preview_all=True, build=refinery, frame=(9, 11), shift=(1.0, -1.6), body_h=1.9, dirs=mr.DIRS, frames=8),
    "chemical-plant": dict(preview_all=True, build=chemical, frame=(6, 8), shift=(0.6, -1.2), body_h=1.6, dirs=mr.DIRS, frames=8),
}


# ---------------------------------------------------------------- tubo di calore: una tela per giunzione
HEAT = {
    "single": "", "straight_vertical": "NS", "straight_horizontal": "EW",
    "corner_right_up": "NE", "corner_left_up": "NW", "corner_right_down": "SE", "corner_left_down": "SW",
    "t_up": "NEW", "t_down": "SEW", "t_right": "NSE", "t_left": "NSW", "cross": "NESW",
    "ending_up": "N", "ending_down": "S", "ending_right": "E", "ending_left": "W",
}


def heat_pipe(root, m, d):
    conns = HEAT[d]
    RV["hp"]((0.4,))(conns)(root, m)
    if len(conns) < 3 and conns not in ("NS", "EW"):       # curve, capi e pezzo singolo: nodo al centro
        ring("hub", (0, 0, 0.2), 0.21, 0.34, m["satin"], root); ring("hubf", (0, 0, 0.375), 0.235, 0.04, m["iron"], root)
        ring("hubg", (0, 0, 0.4), 0.1, 0.02, m["glow"], root); bolts_ring("hb", (0, 0, 0.4), 0.17, 6, m, root, size=0.045)


SPECS["heat-pipe"] = dict(build=heat_pipe, frame=(2, 2), shift=(0, 0), body_h=0.0, dirs=tuple(HEAT), idle=0.0, icon_dir="cross", preview_all=True)
