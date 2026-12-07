"""Lotto 4: monorotaia, segnali, fermata, locomotiva e vagoni.

Tutto poggia in uno spazio isotropo in caselle (`ground` di lotto4_treni): ruotando il modello la
direzione sullo schermo e quella della griglia del gioco, quindi nel Lua apply_projection = false.
BODY = quota del piano di corsa: la trave resta centrata sulla linea del binario."""
import json
import math
import os

import bpy
import metal_run as mr
import camera_rig
import icon
import passes
from kit2 import *  # noqa: F401,F403

T = mr.load("lotto4_treni")
PREVIEW, OUT = mr.PREVIEW, mr.OUT
BH = T["BH"]
COS = math.sqrt(0.5)


def write(name, **meta):
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump(dict(name=name, **meta), fh, indent=1)


def stage(frame, shift, build):
    """Scena vuota con rig e materiali; build(root, m) crea il modello."""
    os.makedirs(OUT, exist_ok=True)
    def b(root, m, d):
        T["colors"](m)
        build(root, m)
    return mr.scene({"build": b, "frame": frame, "shift": shift, "body_h": BH})


def solids():
    return [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT")]


def of_material(mat):
    return [o for o in solids() if any(s.material == mat for s in o.material_slots)]


def neutral(mat, name="tint_neutral"):
    """Le parti che prendono il colore scelto nel gioco diventano grigie: il gioco ci mette la
    tinta sopra (tint_as_overlay, grigio medio = tinta piena)."""
    grey = rich(name, "#a9a9a9", 0.0, 0.5, seams=False, edge=0.25, cavity=0.4)
    obs = of_material(mat)
    for o in obs:
        for s in o.material_slots:
            if s.material == mat:
                s.material = grey
    return obs


class camera_only:
    """Solo questi oggetti visibili alla camera; gli altri continuano a fare ombra e riflessi."""

    def __init__(self, keep):
        self.keep = set(keep)

    def __enter__(self):
        for o in solids():
            o.visible_camera = o in self.keep

    def __exit__(self, *a):
        for o in solids():
            o.visible_camera = True


# ---------------------------------------------------------------- monorotaia
# Capi misurati in gioco con tests/scenario/rail-ends: posizione (y in basso) e verso a 16 direzioni.
ENDS = {
    "straight-rail": {"north": ((0, 1, 8), (0, -1, 0)), "northeast": ((-1, 1, 10), (1, -1, 2)),
                      "east": ((-1, 0, 12), (1, 0, 4)), "southeast": ((-1, -1, 14), (1, 1, 6))},
    "half-diagonal-rail": {"north": ((1, 2, 7), (-1, -2, 15)), "northeast": ((-1, 2, 9), (1, -2, 1)),
                           "east": ((-2, 1, 11), (2, -1, 3)), "southeast": ((-2, -1, 13), (2, 1, 5))},
    "curved-rail-a": {"north": ((0, 2, 8), (-1, -3, 15)), "northeast": ((0, 2, 8), (1, -3, 1)),
                      "east": ((-2, 0, 12), (3, -1, 3)), "southeast": ((-2, 0, 12), (3, 1, 5)),
                      "south": ((0, -2, 0), (1, 3, 7)), "southwest": ((0, -2, 0), (-1, 3, 9)),
                      "west": ((2, 0, 4), (-3, 1, 11)), "northwest": ((2, 0, 4), (-3, -1, 13))},
    "curved-rail-b": {"north": ((1, 2, 7), (-2, -2, 14)), "northeast": ((-1, 2, 9), (2, -2, 2)),
                      "east": ((-2, 1, 11), (2, -2, 2)), "southeast": ((-2, -1, 13), (2, 2, 6)),
                      "south": ((-1, -2, 15), (2, 2, 6)), "southwest": ((1, -2, 1), (-2, 2, 10)),
                      "west": ((2, -1, 3), (-2, 2, 10)), "northwest": ((2, 1, 5), (-2, -2, 14))},
}
DIR16 = [(0, -1), (1, -2), (1, -1), (2, -1), (1, 0), (2, 1), (1, 1), (1, 2),
         (0, 1), (-1, 2), (-1, 1), (-2, 1), (-1, 0), (-2, -1), (-1, -1), (-1, -2)]
EXT = 1.6                                             # prolungamento oltre i capi: si rende e si taglia


def unit(d):
    x, y = DIR16[d]
    n = math.hypot(x, y)
    return x / n, -y / n                              # spazio del modello: y in alto


class Path:
    """Curva fra i due capi, campionata a passo d'arco costante; oltre i capi prosegue dritta."""

    def __init__(self, a, b, n=400):
        pa, pb = (a[0], -a[1]), (b[0], -b[1])
        ua, ub = unit(a[2]), unit(b[2])               # versi uscenti
        h = math.dist(pa, pb) / 3
        c1 = (pa[0] - ua[0] * h, pa[1] - ua[1] * h)
        c2 = (pb[0] - ub[0] * h, pb[1] - ub[1] * h)
        P = []
        for i in range(n + 1):
            t = i / n
            w = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3)
            P.append(tuple(sum(q * p[k] for q, p in zip(w, (pa, c1, c2, pb))) for k in (0, 1)))
        self.P, self.S = P, [0.0]
        for p, q in zip(P, P[1:]):
            self.S.append(self.S[-1] + math.dist(p, q))
        self.L, self.ua, self.ub = self.S[-1], ua, ub

    def at(self, s):
        """Punto e angolo della tangente alla distanza s dal primo capo."""
        if s <= 0:
            t = (-self.ua[0], -self.ua[1])
            return self.P[0][0] + t[0] * s, self.P[0][1] + t[1] * s, math.atan2(t[1], t[0])
        if s >= self.L:
            q = s - self.L
            return self.P[-1][0] + self.ub[0] * q, self.P[-1][1] + self.ub[1] * q, math.atan2(self.ub[1], self.ub[0])
        i = min(next(k for k, v in enumerate(self.S) if v >= s), len(self.P) - 1)
        i = max(i, 1)
        (x0, y0), (x1, y1) = self.P[i - 1], self.P[i]
        f = (s - self.S[i - 1]) / (self.S[i] - self.S[i - 1])
        return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, math.atan2(y1 - y0, x1 - x0)


def sweep(n, path, sec, mat, root, s0, s1, step=0.12, smooth=30):
    """Sezione chiusa [(lato, z)] trascinata lungo il percorso."""
    k = max(1, round((s1 - s0) / step))
    v = []
    for i in range(k + 1):
        x, y, a = path.at(s0 + (s1 - s0) * i / k)
        v += [(x - math.sin(a) * q, y + math.cos(a) * q, z) for q, z in sec]
    m = len(sec)
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(k) for j in range(m)]
    f += [tuple(range(m)), tuple(range(k * m, (k + 1) * m))]
    return mesh_obj(n, v, f, mat, root, smooth=smooth)


def rect(y, z, w, h, b=0.0):
    a, c = w / 2, h / 2
    if not b:
        return [(y - a, z - c), (y + a, z - c), (y + a, z + c), (y - a, z + c)]
    return [(y - a, z - c), (y + a, z - c), (y + a, z + c - b), (y + a - b, z + c), (y - a + b, z + c), (y - a, z + c - b)]


def circle(y, z, r, n=10):
    return [(y + r * math.cos(2 * PI * i / n), z + r * math.sin(2 * PI * i / n)) for i in range(n)]


def tie_marks(path, ext):
    """Posizioni delle traverse: passo 0,5 dal primo capo, cosi negli scambi quelle della curva cadono
    su quelle del dritto; il resto si spalma sull'ultimo tratto. Prima e dopo, quelle dei vicini."""
    n = max(1, round(path.L * 2))
    rest = path.L - n * 0.5
    own = [0.25 + 0.5 * k + rest * max(0.0, (k + 1 - n / 2) / (n - n / 2)) * (n > 2) * (n - 0.5) / n for k in range(n)]
    if abs(rest) / n > 0.02:                          # diagonali: passo uniforme
        own = [(k + 0.5) * path.L / n for k in range(n)]
    more_ = math.ceil(ext * 2)
    return own, [-0.25 - 0.5 * k for k in range(more_)] + [path.L + 0.25 + 0.5 * k for k in range(more_)]


def beam(e, m, path, ext=EXT):
    """Trave d'acciaio della proposta A lungo il percorso, divisa negli strati del gioco perche negli
    scambi l'ordine fra i rami non conti: T_ traverse e cavi, P_ anima, F_ ala, O_ fili arancio e bulloni,
    M_ guida. Ala e guida hanno una tinta piatta: sovrapposte si fondono. X_ fa solo ombra."""
    own, near = tie_marks(path, ext)
    # opachi: in certe direzioni il metallo lucido rifletterebbe il sole e verrebbe bianco
    gusset = rich("rail_gusset", "#878d96", 0.35, 0.7, seams=False, edge=0.25, cavity=0.4)
    cable = rich("rail_cable", "#b5673a", 0.3, 0.7, seams=False, edge=0.0, cavity=0.0)
    for t, marks in (("T_", own), ("X_", near)):
        for mark in marks:
            x, y, a = path.at(mark)
            q = pivot(e, (x, y, 0), (0, 0, a))
            ec.box(t + "tv", (0.17, 1.5, 0.07), (0, 0, 0.035), m["iron"], q, 0.012)
            for s in (-1, 1):
                ec.box(t + "ft", (0.26, 0.24, 0.05), (0, s * 0.68, 0.03), m["plain"], q, 0.012)
                ring(t + "fb", (0, s * 0.68, 0.08), 0.05, 0.05, m["steel"], q, v=6)
                prism_x(t + "pu", [(s * 0.2, 0), (s * 0.46, 0), (s * 0.2, 0.22)], 0.06, gusset, q, (0, 0, 0.06))
                ec.box(t + "cl", (0.09, 0.12, 0.1), (0, s * 0.54, 0.1), m["satin"], q, 0.01)
    s0, s1 = -ext, path.L + ext
    sw = lambda nm, sec, mt: sweep(nm, path, sec, mt, e, s0, s1)
    flat = lambda n, c, r: rich(n, c, 0.35, r, seams=False, edge=0.0, cavity=0.0)
    for s in (-1, 1):
        sw("T_cv", circle(s * 0.54, 0.1, 0.03), cable if s > 0 else m["graph"])
    sw("P_b0", rect(0, 0.09, 0.46, 0.05), m["iron"]); sw("P_b1", rect(0, 0.19, 0.2, 0.22), m["iron"])
    sw("P_b2", rect(0, BH - 0.045, 0.5, 0.06), m["satin"])
    sw("F_b2", rect(0, BH - 0.012, 0.5, 0.004), flat("rail_flange", "#6f757e", 0.5))
    sw("M_b3", rect(0, BH, 0.2, 0.008), flat("rail_guide", "#b4bac2", 0.4))
    for s in (-1, 1):
        sw(f"O_cb{s}", rect(s * 0.135, BH - 0.004, 0.07, 0.008), m["orange"])
    for k in range(2 * max(1, round(path.L))):        # bulloni sul bordo dell'ala
        x, y, a = path.at((k + 0.5) * path.L / (2 * max(1, round(path.L))))
        q = pivot(e, (x, y, 0), (0, 0, a))
        for s in (-1, 1):
            ring("O_gb", (0, s * 0.21, BH), 0.024, 0.02, m["steel"], q, v=8)


def rail_run(piece):
    def run(name):
        parts = {}
        dirs = ENDS[piece]
        half = max(max(abs(v) for p in e for v in p[:2]) for e in dirs.values())
        size = 2 * half + 2.6
        for d, (a, b) in dirs.items():
            path = Path(a, b)
            rig, root, m = stage((size, size), (0.2, 0), lambda root, m: beam(T["ground"](root, 0, 0), m, path))
            def cuts(z, eps):
                # tagli ai capi sul piano a quota z: retta per il capo, normale alla marcia
                up = (z - BH / 2) * COS
                return [[p[0], p[1] - up, unit(p[2])[0], -unit(p[2])[1], eps] for p in (a, b)]
            px = 1 / 64
            sh = passes.render_all(os.path.join(OUT, d), rig, kinds=("shadow",))["shadow"]
            with camera_only(mr.objs("T_")):
                parts[d + "_ties"] = mr.shot(d + "_ties", rig, (0.2, 0), cut=cuts(0.1, px), ground=os.path.basename(sh), ground_cut=cuts(0, 0))
            with camera_only(mr.objs("P_")):
                parts[d + "_web"] = mr.shot(d + "_web", rig, (0.2, 0), cut=cuts(BH, px))
            for tag, rx in (("flange", "F_"), ("lines", "O_"), ("guide", "M_")):
                with mr.only(mr.objs(rx)):
                    parts[f"{d}_{tag}"] = mr.shot(f"{d}_{tag}", rig, (0.2, 0), cut=cuts(BH, px))
            print("BINARIO", name, d)
            if PREVIEW and d == "northeast":
                break
        write(name, parts=parts)
    return run


def ending(e, m):
    """Paraurti in fondo alla trave (x = oltre il capo)."""
    ec.box("pl", (0.5, 1.0, 0.06), (0.1, 0, 0.03), m["iron"], e, 0.015)
    ec.box("bk", (0.16, 0.78, 0.46), (0.08, 0, 0.26), m["satin"], e, 0.03)
    ec.box("bf", (0.05, 0.66, 0.2), (0.17, 0, 0.3), m["iron"], e, 0.01)
    ec.box("bt", (0.1, 0.8, 0.05), (0.08, 0, 0.49), m["hzb"], e, 0.01)
    for s in (-1, 1):
        prism(f"gu{s}", [(0.14, 0), (0.36, 0), (0.14, 0.34)], 0.06, m["satin"], e, (0, s * 0.3, 0.06))
        cyl(f"ac{s}", 0.07, 0.2, (-0.08, s * 0.28, 0.4), m["graph"], e, axis="X", v=20)
        ring(f"ad{s}", (-0.2, s * 0.28, 0.4), 0.085, 0.05, m["chrome"], e, "X", 20)
        for x in (-0.08, 0.28):
            ring(f"bo{s}{x}", (x, s * 0.43, 0.08), 0.04, 0.05, m["steel"], e, v=6)
        ring(f"lm{s}", (0.08, s * 0.31, 0.54), 0.05, 0.06, m["red"], e, v=14)


def endings_run(name):
    H = {}
    def build(root, m):
        H["e"] = T["ground"](root, 0, 0)
        ending(H["e"], m)
    rig, root, m = stage((3, 3), (0.2, 0), build)
    files = {"color": [], "shadow": []}
    for d in range(16):
        u = unit(d)
        H["e"].rotation_euler.z = math.atan2(u[1], u[0])
        for k, f in passes.render_all(os.path.join(OUT, f"d{d:02d}"), rig, kinds=("color", "shadow")).items():
            files[k].append(os.path.basename(f))
    def both(root, m):
        e = T["ground"](root, 0, 0, PI / 4)
        beam(e, m, Path((-1.5, 0, 12), (1.5, 0, 4)), 0.02)
    rig, root, m = stage((5, 5), (0, 0), both)
    icon.render(os.path.join(OUT, "icon.png"), rig)
    write(name, parts={"end": dict(files, frame_shift=[0.2, 0], line=16)}, icon="icon.png")


# ---------------------------------------------------------------- segnali
def signal_run(states, chain):
    def run(name):
        H, sh = {}, (0.3, -0.25)
        def build(root, m):
            H["e"] = e = T["ground"](root, 0, 0)
            T["sg_c"](e, m, states[0], chain)
            # verso di marcia controllato: freccia sulla piastra
            q = H["a"] = pivot(e, (0, 0, 0))
            ec.box("tg", (0.3, 0.5, 0.05), (0.36, 0, 0.03), m["iron"], q, 0.015)
            mesh_obj("ar", [(0.3, -0.16, 0.06), (0.3, 0.16, 0.06), (0.48, 0, 0.06), (0.3, -0.16, 0.085), (0.3, 0.16, 0.085), (0.48, 0, 0.085)],
                     [(0, 1, 2), (3, 4, 5), (0, 1, 4, 3), (1, 2, 5, 4), (2, 0, 3, 5)], m["white"], q)
        rig, root, m = stage((2.6, 2.4), sh, build)
        # una lampada per stato; le spente restano di vetro scuro
        glass = {}
        if chain:
            glass = {"dm": None}
        else:
            glass = {f"lm{k}": c for k, c in enumerate("gyr")}
        def set_state(st):
            for n, c in glass.items():
                o = mr.objs(n + r"(\.\d+)?$")[0]
                o.data.materials[0] = T["lamp"](c or st, c is None or c == st)
            mr.mark_glow(0.45)
        files = {"color": [], "shadow": [], "glow": []}
        dirs = range(0, 16, 5) if PREVIEW else range(16)
        for d in dirs:
            u = unit((d + 8) % 16)                    # il segnale guarda il treno che arriva
            H["a"].rotation_euler.z = math.atan2(u[1], u[0])
            for i, st in enumerate(states):
                set_state(st)
                r = passes.render_all(os.path.join(OUT, f"d{d:02d}{st}"), rig, kinds=("color", "glow", "shadow") if i == 0 else ("color", "glow"))
                for k, f in r.items():
                    files[k].append(os.path.basename(f))
                if d == 0 and i == 0:
                    first = st
            files["shadow"] += [files["shadow"][-1]] * (len(states) - 1)
        H["a"].rotation_euler.z = 0
        set_state("g" if not chain else "b")
        icon.render(os.path.join(OUT, "icon.png"), rig)
        write(name, parts={"body": dict(files, frame_shift=list(sh), line=len(states))}, icon="icon.png")
    return run


# ---------------------------------------------------------------- fermata
STOP_U = {"north": (-1, 0), "east": (0, 1), "south": (1, 0), "west": (0, -1)}     # dal piede verso il binario (y in alto)


def stop_model(root, m, d):
    ux, uy = STOP_U[d]
    q = T["ground"](root, 0, 0)
    deck(root, m, 2, 2); dress(root, m, 2, 2)
    cx, cy = (-0.2 * ux, 0.2) if ux else (0.15, 0.25)
    ring("b0", (cx, cy, 0.14), 0.42, 0.16, m["satin"], q); bolts_ring("bb", (cx, cy, 0.23), 0.36, 12, m, q, size=0.05)
    lattice("la", cx, cy, 0.2, 2.7, 0.42, m, q, mat=m["satin"], n=5)
    cabinet("cb", -0.4, -0.75, 0.06, 0.6, 0.3, 0.5, m, q); jbox("jb", (0.65, -0.5, 0.28), m, q, size=(0.4, 0.34, 0.4), mat=m["alu"])
    greeble("gr", -0.75, 0.75, -1.0, 1.15, m, root, off(circles=[(cx, cy * R2, 0.62)], rects=[(-0.8, 0.0, -1.4, -0.75), (0.4, 0.9, -1.1, -0.4)]), 5, 0.36)
    for s in (-1, 1):
        pipe_round(f"ca{s}", [(cx + s * 0.1, cy - 0.3, 0.1), (cx + s * 0.1, cy - 0.3, 0.5), (cx + s * 0.1, cy - 0.18, 2.6)], 0.03, m, q, bend=0.05, mat=m["copper"])
    # sensori a bordo trave (strato del binario)
    for k in range(3):
        t = -0.7 + k * 0.7
        x, y = ux * 1.2 + uy * t, uy * 1.2 + ux * t
        a, b = (0.22, 0.34) if ux else (0.34, 0.22)
        ec.box(f"R_se{k}", (a, b, 0.16), (x, y, 0.1), m["satin"], q, 0.02); ring(f"R_sl{k}", (x, y, 0.2), 0.06, 0.04, m["cyan"], q, v=14)
    # testa, mensola e cartello: sopra i treni e nel colore della fermata
    ec.box("H_hd", (0.6, 0.6, 0.34), (cx, cy, 2.8), m["iron"], q, 0.04); ec.box("H_ho", (0.62, 0.62, 0.07), (cx, cy, 2.92), m["red_p"], q, 0.012)
    arm = lambda a, b: (a, b) if ux else (b, a)
    ec.box("H_ar", (*arm(2.5, 0.28), 0.22), (cx + ux * 1.3, cy + uy * 1.3, 2.8), m["satin"], q, 0.03)
    for k in range(7):
        t = 0.43 + k * 0.32
        ec.box(f"H_an{k}", (*arm(0.12, 0.3), 0.24), (cx + ux * t, cy + uy * t, 2.8), m["iron"], q, 0.02)
        ec.box(f"H_as{k}", (*arm(0.1, 0.16), 0.03), (cx + ux * (t + 0.16), cy + uy * (t + 0.16), 2.92), m["red_p"], q, 0.005)
    px, py = (cx + ux * 1.7, cy - 0.18) if ux else (cx, cy + uy * 2.3 - 0.2)
    pz = 3.3 if uy > 0 else 2.55                      # verso nord il cartello sta sopra la mensola, che lo coprirebbe
    if uy > 0:
        for s in (-1, 1):
            ec.box(f"H_ps{s}", (0.08, 0.08, 0.5), (px + s * 0.1, py + 0.1, 3.05), m["iron"], q, 0.01)
    ring("H_tp", (cx, cy, 2.99), 0.22, 0.06, m["satin"], q); ring("H_tr", (cx, cy, 3.02), 0.17, 0.05, m["red_p"], q)
    bolts_ring("H_tb", (cx, cy, 2.98), 0.26, 8, m, q, size=0.04); ring("H_tl", (cx, cy, 3.07), 0.07, 0.08, m["chrome"], q, v=20)
    ec.box("H_pn", (1.5, 0.12, 0.55), (px, py, pz), m["iron"], q, 0.03); ec.box("H_pr", (1.4, 0.04, 0.42), (px, py - 0.07, pz), m["red_p"], q, 0.01)
    T["glyph"]("H_gl", "STOP", (px, py - 0.1, pz), 0.42, m["lit"], q, rot=(PI / 2, 0, 0))
    for k, s in ((1, -1), (2, 1)):
        ec.box(f"H_lb{k}", (0.3, 0.16, 0.08), (px + s * 0.5, py, pz + 0.31), m["iron"], q, 0.015)
        ec.box(f"L{k}_on", (0.24, 0.12, 0.05), (px + s * 0.5, py, pz + 0.37), m["green"], q, 0.015)


def stop_run(name):
    frame, sh = (8.6, 9.6), (0.8, -1.3)
    parts = {}
    red = None
    for d in STOP_U:
        rig, root, m = stage(frame, sh, lambda root, m: stop_model(root, m, d))
        if d == "north":
            icon.render(os.path.join(OUT, "icon.png"), rig)
        tint_obs = neutral(m["red_p"])
        top, rail = mr.objs("H_|L\\d_"), mr.objs("R_")
        rest = [o for o in solids() if o not in top and o not in rail]
        with mr.only(rest + top):
            full = passes.render_all(os.path.join(OUT, d), rig, kinds=("shadow",))
        with camera_only(rest):
            parts[d] = mr.shot(d + "_base", rig, sh)
        parts[d]["shadow"] = [os.path.basename(full["shadow"])]
        with mr.only(rail):
            parts[d + "_rail"] = mr.shot(d + "_rail", rig, sh)
        with mr.only(top):
            parts[d + "_top"] = mr.shot(d + "_top", rig, sh)
        with mr.only(tint_obs, [o for o in top if o not in tint_obs]):
            parts[d + "_mask"] = mr.shot(d + "_mask", rig, sh)
        for k in (1, 2):
            o = bpy.data.objects[f"L{k}_on"]
            for tag, mat in (("on", m["green"]), ("red", m["red"])):
                o.data.materials[0] = mat
                with mr.only([o]):
                    parts[f"{d}_{tag}{k}"] = mr.shot(f"{d}_{tag}{k}", rig, sh, ("glow",))
        if PREVIEW and d == "east":
            break
    write(name, parts=parts, icon="icon.png")


# ---------------------------------------------------------------- treni
TRAIN_FRAME, TRAIN_SHIFT = (9.6, 9.2), (1.1, -0.3)
BOGIE = r"(bg|bk|bp|bw|bh)-?1[01]"


def train_stage(fn, frame=TRAIN_FRAME, shift=TRAIN_SHIFT):
    H = {}
    def build(root, m):
        H["e"] = T["ground"](root, 0, 0)
        fn(H["e"], m)
    rig, root, m = stage(frame, shift, build)
    bpy.context.scene.render.use_persistent_data = True
    return H["e"], rig, m


def symmetric(*names):
    """I vagoni usano 128 versi (retro = fronte): i dettagli del fianco sud diventano la rotazione
    di mezzo giro di quelli del fianco nord."""
    for o in mr.objs("|".join(names)):
        o.location.x = -o.location.x
        o.rotation_euler.z = -o.rotation_euler.z


def sweep_dirs(tag, e, rig, n, kinds, masked=None, tags=None):
    """Un render per verso (0 = nord, in senso orario), una passata alla volta: la scena si prepara una
    volta per passata e fra un verso e l'altro gira solo il perno. masked: oggetti della maschera di tinta.
    L'ombra si fa per ultima, con tutto il modello fuso in un solo oggetto: dopo, la scena non serve piu."""
    sc = bpy.context.scene
    bg = sc.world.node_tree.nodes["Background"].inputs["Strength"]
    steps = [round(i * n / 5) for i in range(5)] if PREVIEW else range(n)
    files = {}

    def turn(kind, samples):
        sc.cycles.samples = samples
        files[kind] = []
        for k in steps:
            e.rotation_euler.z = PI / 2 - 2 * PI * k / (tags or n)
            name = f"{tag}{k:03d}_{kind}.png"
            sc.render.filepath = os.path.join(OUT, name)
            bpy.ops.render.render(write_still=True)
            files[kind].append(name)
        print("PASSATA", tag, kind, flush=True)

    glow = [o for o in solids() if any(q.material and q.material.get("glow") for q in o.material_slots)]
    socks = {q.material.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"] for o in glow for q in o.material_slots if q.material.get("glow")}
    full = {q: q.default_value for q in socks}
    for q in socks:
        q.default_value = full[q] * passes.COLOR_PASS_EMISSION
    turn("color", mr.SAMPLES)
    if masked:
        keep = set(masked)
        with mr.only(keep, [o for o in solids() if o not in keep]):
            turn("mask", mr.SAMPLES // 2)
    for q in socks:
        q.default_value = full[q]
    sun, amb = rig.sun.data.energy, bg.default_value
    if "glow" in kinds:
        rig.sun.data.energy = bg.default_value = 0.0
        with mr.only(glow, [o for o in solids() if o not in glow]):
            turn("glow", 16)
        rig.sun.data.energy = sun
    if "shadow" in kinds:
        bpy.ops.object.select_all(action="DESELECT")
        obs = solids()
        for o in obs:
            o.hide_render = False
            o.select_set(True)
        bpy.context.view_layer.objects.active = next(o for o in obs if o.type == "MESH")
        bpy.ops.object.convert(target="MESH")
        bpy.ops.object.join()
        one = bpy.context.view_layer.objects.active
        one.data.materials.clear()
        one.data.materials.append(bpy.data.materials.new("ombra"))
        one.visible_camera = False
        passes._ground()
        bg.default_value = 0.0
        turn("shadow", 32)
    bg.default_value = amb
    return files


def train_icon(e, rig):
    e.rotation_euler.z = -PI / 5
    icon.render(os.path.join(OUT, "icon.png"), rig)


def train_parts(files, shift):
    common = dict(frame_shift=list(shift), lines_per_file=8)
    parts = {"body": dict(common, **{k: v for k, v in files.items() if k in ("color", "shadow")})}
    if files.get("mask"):
        parts["mask"] = dict(common, color=files["mask"])
    if files.get("glow"):
        parts["light"] = dict(common, glow=files["glow"])
    return parts


def drop_bogies():
    for o in mr.objs(BOGIE):
        bpy.data.objects.remove(o, do_unlink=True)


def loco_run(name):
    e, rig, m = train_stage(T["lo_c"])
    train_icon(e, rig)
    drop_bogies()
    tint_obs = neutral(m["orange"])
    files = sweep_dirs("d", e, rig, 256, ("color", "shadow", "glow"), tint_obs)
    write(name, parts=train_parts(files, TRAIN_SHIFT), icon="icon.png")


def door_panels(m, e, h, t):
    """Tetto del carro merci aperto di t (0 chiuso, 1 aperto): due mezzi pannelli per vano che
    scorrono lungo la cassa verso i fianchi; sotto, il vano con il carico."""
    for o in mr.objs("D_"):
        bpy.data.objects.remove(o, do_unlink=True)
    turn = 47 * t
    for o in mr.objs(r"(vn|cs|ct)\d"):
        o.hide_render = t == 0
    for k in range(3):
        x = -2 + k * 2
        for s, (a0, a1) in ((1, (36, 90)), (-1, (90, 144))):
            a0, a1 = a0 - s * turn, a1 - s * turn
            h.strip(f"D_k{k}{s}", [x - 0.88, x + 0.88], a0, a1, m["satin"], e, off=0.03 + 0.04 * min(1, t * 6), v=18, t=0.05)
            for j in range(6):
                jx = -0.68 + j * 0.272
                h.strip(f"D_r{k}{s}{j}", [x + jx - 0.04, x + jx + 0.04], a0 + 4, a1 - 4, m["graph"], e, off=0.05 + 0.04 * min(1, t * 6), v=18)
            edge = 90 - s * (turn + 0.6)
            h.strip(f"D_s{k}{s}", [x - 0.88, x + 0.88], edge - 0.6, edge + 0.6, m["iron"], e, off=0.065 + 0.04 * min(1, t * 6), v=4)
            y, z = h.pt(x, math.radians(90 - s * (14 + turn)), 0.07 + 0.04 * min(1, t * 6))
            q = pivot(e, (x, y, z), (math.radians(-s * min(80, turn * 1.2)), 0, 0))
            ec.box(f"D_h{k}{s}", (0.9, 0.09, 0.05), (0, 0, 0), m["grip"], q, 0.01)


def cargo_run(name):
    H = {}
    def model(e, m):
        T["cw_a"](e, m)
        for o in mr.objs(r"(dk|dr|dh)\d"):
            bpy.data.objects.remove(o, do_unlink=True)
        symmetric(r"(sh|sg)\d-1", r"ub-1\d")
        H["h"] = h = T["Hull"](lambda x: (1.62, 0.5, 1.7), 5.0)
        for k in range(3):                            # vano: fondo scuro, bordo e casse
            x = -2 + k * 2
            h.strip(f"vn{k}", [x - 0.84, x + 0.84], 42, 138, m["black"], e, off=0.006, v=24)
            for i, (dx, w, mt) in enumerate(((-0.55, 0.42, "copper"), (-0.05, 0.46, "satin"), (0.48, 0.5, "yel"))):
                for s in (-1, 1):
                    ec.box(f"cs{k}{i}{s}", (w * 0.9, 0.44, 0.03), (x + s * dx, s * 0.25, 1.712), m[mt], e, 0.01)
                    ec.box(f"ct{k}{i}{s}", (w * 0.5, 0.06, 0.035), (x + s * dx, s * 0.25, 1.715), m["graph"], e, 0.004)
        for s in (-1, 1):                             # fasce nel colore del treno
            h.strip(f"fa{s}", [s * 2.94 - 0.07, s * 2.94 + 0.07], -35, 215, m["orange"], e, off=0.03, v=40, t=0.04)
            for x in (-1, 1):
                h.strip(f"fb{s}{x}", [x - 0.03, x + 0.03], 90 + s * 25, 90 + s * 120, m["orange"], e, off=0.02, v=24)
        m["grip"] = m["orange"]
        door_panels(m, e, h, 0.0)
    e, rig, m = train_stage(model)
    train_icon(e, rig)
    drop_bogies()
    tint_obs = neutral(m["orange"])
    m["grip"] = bpy.data.materials["tint_neutral"]
    parts = {}
    # porte alla fermata: i pixel che cambiano rispetto al vagone chiuso
    nf = 2 if PREVIEW else 8
    for tag, yaw in (("horizontal", 0.0), ("vertical", PI / 2)):
        e.rotation_euler.z = yaw
        files, masks = [], []
        for k in range(nf):
            door_panels(m, e, H["h"], k / (nf - 1))
            p = os.path.join(OUT, f"{tag}{k}")
            files.append(os.path.basename(passes.render_all(p, rig, kinds=("color",))["color"]))
            keep = set(of_material(m["grip"]))
            with mr.only(keep, [o for o in solids() if o not in keep]):
                masks.append(os.path.basename(passes.render_all(p + "_m", rig, kinds=("color",))["color"]))
        parts[tag] = {"color": files, "frame_shift": list(TRAIN_SHIFT), "patch_of": files[0]}
        parts[tag + "_mask"] = {"color": masks, "frame_shift": list(TRAIN_SHIFT)}
    door_panels(m, e, H["h"], 0.0)
    tint_obs = of_material(m["grip"])
    parts.update(train_parts(sweep_dirs("d", e, rig, 128, ("color", "shadow"), tint_obs, 256), TRAIN_SHIFT))
    write(name, parts=parts, icon="icon.png")


def fluid_run(name):
    e, rig, m = train_stage(T["fw_b"])
    train_icon(e, rig)
    drop_bogies()
    symmetric(r"ub-1\d")
    write(name, parts=train_parts(sweep_dirs("d", e, rig, 128, ("color", "shadow"), None, 256), TRAIN_SHIFT), icon="icon.png")


def wheels_run(name):
    """Carrello a cavallo della trave: il gioco lo orienta da solo in curva."""
    def model(e, m):
        T["chassis"](e, m)
        for o in solids():
            if not __import__("re").match(r"(bg|bk|bp|bw|bh)-?11", o.name):
                bpy.data.objects.remove(o, do_unlink=True)
            else:
                o.location.x -= 2
        ec.box("tr", (0.5, 1.1, 0.1), (0, 0, 0.45), m["iron"], e, 0.02)
    e, rig, m = train_stage(model, (3.2, 3.0), (0, 0))
    files = sweep_dirs("d", e, rig, 128, ("color",), None, 256)
    write(name, parts={"body": dict(files, frame_shift=[0, 0], lines_per_file=16)})


SPECS = {
    "straight-rail": {"run": rail_run("straight-rail")},
    "half-diagonal-rail": {"run": rail_run("half-diagonal-rail")},
    "curved-rail-a": {"run": rail_run("curved-rail-a")},
    "curved-rail-b": {"run": rail_run("curved-rail-b")},
    "rail": {"run": endings_run},
    "rail-signal": {"run": signal_run("gyr", False)},
    "rail-chain-signal": {"run": signal_run("rygb", True)},
    "train-stop": {"run": stop_run},
    "train-wheels": {"run": wheels_run},
    "locomotive": {"run": loco_run},
    "cargo-wagon": {"run": cargo_run},
    "fluid-wagon": {"run": fluid_run},
}
