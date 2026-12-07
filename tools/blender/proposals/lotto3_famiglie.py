"""Lotto 3, famiglie a livelli.  blender -b -P lotto3_famiglie.py -- OUT belts|inserters|assemblers|logistic-chests"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_a = sys.argv[sys.argv.index("--") + 1:]
OUT, ENT = _a[:2]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lotto3_circuiti.py")).read()
exec(src[:src.index("KINDS = (")].replace("OUT, ENT =", "_o, _e ="))


def poly(n, pts, z, t, mat, root):
    """Piastra piatta da un contorno (x, y)."""
    k = len(pts)
    return mesh_obj(n, [(x, y, z) for x, y in pts] + [(x, y, z + t) for x, y in pts], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], mat, root)


# ------------------------------------------------------------------ nastri (marcia verso est)
TIERS = ("yel", "red_p", "blue")
Yk = R2          # una casella in profondita


def chevron(n, x, z, w, t, mat, root, d=0.12):
    poly(n, [(x - d, -w), (x - d + t, -w), (x + t, 0), (x - d + t, w), (x - d, w), (x, 0)], z, 0.012, mat, root)


def belt_a(e, m, col, lv, i):
    """gomma, frecce verniciate, binari d'acciaio con filo colorato"""
    ec.box("gm", (1.0, 0.62 * Yk, 0.05), (0, 0, 0.03), m["rub"], e, 0)
    for k in range(8):
        ec.box(f"rb{k}", (0.035, 0.6 * Yk, 0.012), (-0.5 + (k + 0.5) / 8, 0, 0.058), m["graph"], e, 0)
    for k in range(2):
        for q in range(lv):
            chevron(f"cv{k}{q}", -0.22 + k * 0.5 + q * 0.1, 0.064, 0.2 * Yk, 0.06, m[col], e)
    for s in (-1, 1):
        y = s * 0.37 * Yk
        ec.box(f"rl{s}", (1.0, 0.1 * Yk, 0.12), (0, y, 0.06), m["plain"], e, 0.0); ec.box(f"rc{s}", (1.0, 0.035 * Yk, 0.02), (0, y, 0.125), m[col], e, 0)
        for x in (-0.25, 0.25):
            ec.box(f"rk{s}{x}", (0.12, 0.13 * Yk, 0.13), (x, y + s * 0.02, 0.065), m["iron"], e, 0.01); ec.box(f"rv{s}{x}", (0.045, 0.045, 0.03), (x, y, 0.14), m["steel"], e, 0.008)


def belt_b(e, m, col, lv, i):
    """piastre d'acciaio snodate con inserti colorati"""
    ec.box("gm", (1.0, 0.66 * Yk, 0.03), (0, 0, 0.02), m["black"], e, 0)
    for k in range(4):
        x = -0.5 + (k + 0.5) / 4
        ec.box(f"sl{k}", (0.215, 0.62 * Yk, 0.045), (x, 0, 0.05), m["plain"] if k % 2 else m["alu"], e, 0.012)
        for s in (-1, 1):
            ec.box(f"sb{k}{s}", (0.05, 0.05, 0.02), (x, s * 0.26 * Yk, 0.078), m["steel"], e, 0.008)
        if k % 2 == 0:
            for q in range(lv):
                chevron(f"cv{k}{q}", x + 0.02 + (q - (lv - 1) / 2) * 0.085, 0.074, 0.17 * Yk, 0.05, m[col], e, 0.1)
    for s in (-1, 1):
        y = s * 0.385 * Yk
        ec.box(f"rl{s}", (1.0, 0.09 * Yk, 0.1), (0, y, 0.05), m["iron"], e, 0); tube(f"rt{s}", (-0.5, y, 0.13), (0.5, y, 0.13), 0.03, m["chrome"], e, v=12)
        ec.box(f"rk{s}", (0.22, 0.11 * Yk, 0.14), (0, y, 0.08), m[col], e, 0.012)


def belt_c(e, m, col, lv, i):
    """rulli cromati, spalle verniciate"""
    ec.box("gm", (1.0, 0.72 * Yk, 0.03), (0, 0, 0.015), m["black"], e, 0)
    for k in range(6):
        x = -0.5 + (k + 0.5) / 6
        tube(f"ro{k}", (x, -0.33 * Yk, 0.075), (x, 0.33 * Yk, 0.075), 0.06, m["chrome"] if k % 3 else m["graph"], e, v=16)
        if k % 3 == 0:
            for q in range(lv):
                ring(f"rq{k}{q}", (x, (q - (lv - 1) / 2) * 0.2, 0.075), 0.064, 0.09, m[col], e, "Y", 16)
    for s in (-1, 1):
        y = s * 0.385 * Yk
        ec.box(f"rl{s}", (1.0, 0.1 * Yk, 0.14), (0, y, 0.07), m["satin"], e, 0); ec.box(f"rc{s}", (0.62, 0.11 * Yk, 0.1), (0, y, 0.1), m[col], e, 0.012)
        for k in (0, 5):
            ring(f"rb{s}{k}", (-0.5 + (k + 0.5) / 6, y, 0.145), 0.035, 0.02, m["steel"], e, v=8)


def splitter(e, m, col, lv, st):
    """Portale a cavallo dei due nastri, marcia est: lungo Y (2 caselle)."""
    H = 0.44
    for y in (-0.94 * Yk, 0.94 * Yk):
        ec.box(f"py{y:.1f}", (0.46, 0.14, H), (0, y, H / 2), m["iron"], e, 0.02)
    ec.box("dv", (0.3, 0.24, H), (0, 0, H / 2), m["hz"], e, 0.02)
    if st == 0:
        ec.box("bm", (0.5, 2.0 * Yk, 0.14), (0, 0, H + 0.05), m["satin"], e, 0.03)
        for s in (-1, 1):
            ec.box(f"bc{s}", (0.06, 2.0 * Yk, 0.15), (s * 0.22, 0, H + 0.052), m[col], e, 0.01)
            y = s * 0.5 * Yk
            ring(f"ds{s}", (0, y, H + 0.15), 0.19, 0.06, m["chrome"], e); ring(f"dh{s}", (0, y, H + 0.2), 0.06, 0.06, m["iron"], e, v=20)
            for k in range(2 + lv):
                ec.box(f"dk{s}{k}", (0.13, 0.05, 0.03), (math.cos(k * 2 * PI / (2 + lv)) * 0.11, y + math.sin(k * 2 * PI / (2 + lv)) * 0.11, H + 0.19), m[col], e, 0.006, rotation=(0, 0, k * 2 * PI / (2 + lv)))
            rivets(f"rv{s}", (0, s * 0.8 * Yk, H + 0.13), (0, s * 0.95 * Yk, H + 0.13), 2, m, e, 0.06)
        ec.box("cb", (0.28, 0.34, 0.12), (0, 0, H + 0.17), m["iron"], e, 0.02); ring("ld", (0, 0, H + 0.25), 0.045, 0.04, m["green"], e, v=14)
    elif st == 1:
        ec.box("bm", (0.62, 2.0 * Yk, 0.2), (0, 0, H + 0.06), m["satin"], e, 0.05)
        for s in (-1, 1):
            y = s * 0.52 * Yk
            ec.box(f"wn{s}", (0.4, 0.62, 0.05), (0, y, H + 0.17), m[col], e, 0.02); grille(f"gr{s}", (0, y, H + 0.21), 0.3, 0.46, m, e, face="U", slats=2 + lv)
            ec.box(f"en{s}", (0.64, 0.12, 0.22), (0, s * 0.95 * Yk, H + 0.06), m["iron"], e, 0.02)
        poly("ar", [(-0.14, -0.16), (0.14, 0), (-0.14, 0.16)], H + 0.165, 0.02, m["white"], e)
    else:
        for x in (-0.18, 0.18):
            tube(f"bm{x}", (x, -0.98 * Yk, H + 0.05), (x, 0.98 * Yk, H + 0.05), 0.07, m["chrome"], e)
        for s in (-1, 1):
            y = s * 0.5 * Yk
            ring(f"mo{s}", (0, y, H + 0.1), 0.2, 0.5, m["satin"], e, "Y", 32)
            for k in range(lv):
                ring(f"mc{s}{k}", (0, y + (k - (lv - 1) / 2) * 0.15, H + 0.1), 0.21, 0.09, m[col], e, "Y", 32)
            ec.box(f"en{s}", (0.52, 0.16, 0.24), (0, s * 0.94 * Yk, H + 0.05), m["iron"], e, 0.03)
        ec.box("cb", (0.46, 0.34, 0.26), (0, 0, H + 0.06), m["satin"], e, 0.04); ring("ld", (0, 0, H + 0.21), 0.06, 0.05, m["green"], e, v=14)


def tunnel(e, m, col, lv, st):
    """Ingresso sotterraneo, marcia est: cassone nella meta est, bocca a ovest."""
    H = 0.36
    if st == 2:
        lathe_e = pivot(e, (0.25, 0, 0.02), (PI / 2, 0, PI / 2))
        n = 16
        pts = [(math.cos(PI * k / n) * 0.47 * Yk, math.sin(PI * k / n) * 0.42) for k in range(n + 1)]
        prism_x("bd", pts, 0.5, m["satin"], e, (0.25, 0, 0.02)); prism_x("mt", [(y * 1.06, z * 1.08) for y, z in pts], 0.09, m["iron"], e, (0.02, 0, 0.02)); prism_x("th", [(y * 0.82, z * 0.8) for y, z in pts], 0.03, m["black"], e, (-0.03, 0, 0.02))
        for k in range(lv):
            prism_x(f"cc{k}", [(y * 1.03, z * 1.04) for y, z in pts], 0.07, m[col], e, (0.16 + k * 0.12, 0, 0.02))
        return
    ec.box("bd", (0.54, 0.94 * Yk, H), (0.24, 0, H / 2), m["satin"] if st else m["iron"], e, 0.04); ec.box("ld", (0.46, 0.84 * Yk, 0.05), (0.25, 0, H + 0.015), m["iron"] if st else m["satin"], e, 0.015)
    ec.box("th", (0.04, 0.7 * Yk, H - 0.08), (-0.035, 0, (H - 0.08) / 2 + 0.02), m["black"], e, 0); ec.box("mt", (0.08, 0.96 * Yk, 0.09), (-0.03, 0, H - 0.02), m["hz"] if not st else m[col], e, 0.01)
    for s in (-1, 1):
        ec.box(f"ms{s}", (0.08, 0.1, H), (-0.03, s * 0.43 * Yk, H / 2), m["hz"] if not st else m[col], e, 0.01)
        for x in (0.1, 0.4):
            ec.box(f"bv{s}{x}", (0.05, 0.05, 0.03), (x, s * 0.36 * Yk, H + 0.05), m["steel"], e, 0.008)
    if st == 0:
        poly("ar", [(0.06, -0.09), (0.22, -0.09), (0.22, -0.24), (0.43, 0), (0.22, 0.24), (0.22, 0.09), (0.06, 0.09)], H + 0.04, 0.03, m[col], e)
    else:
        for k in range(lv):
            x = 0.25 + (k - (lv - 1) / 2) * 0.12
            poly(f"ar{k}", [(x - 0.08, -0.26), (x - 0.02, -0.26), (x + 0.08, 0), (x - 0.02, 0.26), (x - 0.08, 0.26), (x + 0.02, 0)], H + 0.04, 0.025, m[col], e)


def belts(fn, st, doc):
    def build(root, m):
        colors(m); m["rub"] = rich("t_rub", "#2b2d30", 0.0, 0.8, seams=False, edge=0.1, cavity=0.5)
        for t, col in enumerate(TIERS):
            gy = -3 + 3 * t
            for x in range(-3, 3):
                for l in (-0.5, 0.5):
                    fn(at(root, x + 0.5, gy + l), m, col, t + 1, x)
            splitter(at(root, -0.5, gy), m, col, t + 1, st)
            for l in (-0.5, 0.5):
                tunnel(at(root, 2.5, gy + l), m, col, t + 1, st)
    build.__doc__ = doc
    return build


# ------------------------------------------------------------------ inseritori (da ovest a est, braccio sopra l'est)
INS = [("burner", -2, -1.2, 1, "graph"), ("base", 0, -1.2, 1, "yel"), ("fast", 2, -1.2, 1, "blue"), ("long", -1.5, 1.2, 2, "red_p"), ("bulk", 1.5, 1.2, 1, "grn")]


def ins_base(e, m, kind, col, st):
    c = 0.1
    ec.box("pl", (0.8, 0.94, 0.08), (0, c, 0.04), m["iron"], e, 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ring(f"b{sx}{sy}", (sx * 0.32, c + sy * 0.38, 0.1), 0.045, 0.04, m["steel"], e, v=6)
    ec.box("tg", (0.2, 0.3, 0.06), (-0.42, c, 0.05), m["hz"], e, 0.01)
    lathe("tt", [(0, 0), (0.32, 0), (0.32, 0.08), (0.24, 0.14), (0.24, 0.26), (0, 0.26)], (0, c, 0.08), m["satin"], e, 40); ring("tc", (0, c, 0.27), 0.25, 0.07, m[col], e); bolts_ring("tb", (0, c, 0.17), 0.285, 12, m, e, size=0.035)
    if kind == "burner":
        ec.box("fb", (0.4, 0.26, 0.3), (0.08, c - 0.42, 0.2), m["satin"], e, 0.03); ec.box("fg", (0.26, 0.03, 0.13), (0.08, c - 0.56, 0.19), m["glow"], e, 0.004)
        for k in range(3):
            ec.box(f"fk{k}", (0.025, 0.03, 0.15), (k * 0.08, c - 0.575, 0.19), m["graph"], e, 0.003)
        cyl("ch", 0.055, 0.4, (0.24, c - 0.36, 0.5), m["plain"], e, v=16); ring("ct", (0.24, c - 0.36, 0.7), 0.075, 0.04, m["iron"], e, v=16)
    else:
        jbox("mj", (0.0, c - 0.42, 0.17), m, e, size=(0.34, 0.16, 0.18), mat=m["white"]); ring("ml", (0.12, c - 0.42, 0.28), 0.03, 0.03, m["green"], e, v=12)
    return c


def ins_hand(e, p, m, kind, col, k=1.0):
    """Pinza: traversa, dita d'acciaio, polpastrelli colorati. Il bulk ha tre coppie di dita."""
    x, y, z = p
    n = 3 if kind == "bulk" else 1
    w = 0.5 if kind == "bulk" else 0.34
    ec.box("hw", (0.18, 0.2, 0.14), (x, y, z), m["iron"], e, 0.02); ec.box("hc", (0.12, w, 0.08), (x + 0.03, y, z - 0.06), m["satin"], e, 0.015)
    ys = [-w / 2 + 0.03, w / 2 - 0.03] if n == 1 else [-w / 2 + 0.03, -0.08, 0.08, w / 2 - 0.03]
    for i, yy in enumerate(ys):
        ec.box(f"hf{i}", (0.09, 0.055, 0.22), (x + 0.04, y + yy, z - 0.19), m["chrome"], e, 0.01); ec.box(f"ht{i}", (0.1, 0.065, 0.07), (x + 0.04, y + yy, z - 0.3), m[col] if kind != "burner" else m["orange"], e, 0.01)


def ins_pts(c, dx):
    return (0, c, 0.42), (dx * 0.4, c, 1.08 + 0.12 * (dx - 1)), (dx * 0.96, c, 0.62)


def joint(n, p, r, w, m, e, mat):
    ring(n, p, r, w, m["plain"], e, "Y", 28); ring(n + "c", (p[0], p[1] - w * 0.52, p[2]), r * 0.62, 0.03, mat, e, "Y", 24); ring(n + "p", (p[0], p[1] - w * 0.56, p[2]), r * 0.25, 0.04, m["iron"], e, "Y", 12)


def ins_a(e, m, kind, dx, col):
    """doppia piastra con pistone"""
    c = ins_base(e, m, kind, col, 0); P = [Vector(p) for p in ins_pts(c, dx)]
    f = 1.35 if kind == "bulk" else 1.0
    for i in (0, 1):
        a, b = P[i], P[i + 1]; d = (b - a).normalized(); nn = Vector((-d.z, 0, d.x))
        for s in (-1, 1):
            q = pivot(e, tuple((a + b) / 2 + Vector((0, s * 0.085 * f, 0))), (0, -math.atan2(d.z, d.x), 0))
            ec.box(f"p{i}{s}", ((b - a).length, 0.045, 0.17 * f), (0, 0, 0), m["satin"], q, 0.01)
            ec.box(f"o{i}{s}", ((b - a).length * 0.62, 0.052, 0.085 * f), (0, 0, 0.02), m[col], q, 0.008)
        tube(f"h{i}", tuple(a.lerp(b, 0.12) + nn * 0.1), tuple(a.lerp(b, 0.58) + nn * 0.1), 0.045, m["graph"], e, v=12); tube(f"k{i}", tuple(a.lerp(b, 0.55) + nn * 0.1), tuple(a.lerp(b, 0.9) + nn * 0.08), 0.025, m["chrome"], e, v=10)
    for i, p in enumerate(P):
        joint(f"j{i}", tuple(p), (0.14, 0.13, 0.09)[i] * (1.1 if f > 1 else 1), 0.26 * f, m, e, m[col])
    ins_hand(e, tuple(P[2] + Vector((0, 0, -0.08))), m, kind, col)


def ins_b(e, m, kind, dx, col):
    """bracci tubolari cromati"""
    c = ins_base(e, m, kind, col, 1); P = [Vector(p) for p in ins_pts(c, dx)]
    f = 1.3 if kind == "bulk" else 1.0
    for i in (0, 1):
        a, b = P[i], P[i + 1]
        tube(f"t{i}", tuple(a), tuple(b), 0.085 * f, m["chrome"] if i else m["satin"], e); tube(f"s{i}", tuple(a.lerp(b, 0.2)), tuple(a.lerp(b, 0.62)), 0.105 * f, m[col], e)
        for t in (0.18, 0.64):
            q = a.lerp(b, t); d = (b - a).normalized() * 0.025; tube(f"r{i}{t}", tuple(q - d), tuple(q + d), 0.125 * f, m["iron"], e)
        cable(f"c{i}", [tuple(a + Vector((0, -0.13 * f, 0.04))), tuple(b + Vector((0, -0.13 * f, 0.04)))], m, e, 0.022)
    for i, p in enumerate(P):
        sphere(f"j{i}", (0.17, 0.16, 0.1)[i] * (1.1 if f > 1 else 1), tuple(p), m["satin"], e); ring(f"jr{i}", tuple(p), (0.175, 0.165, 0.105)[i] * (1.1 if f > 1 else 1), 0.06, m["iron"], e, "Y", 28)
    ins_hand(e, tuple(P[2] + Vector((0, 0, -0.08))), m, kind, col)


def ins_c(e, m, kind, dx, col):
    """trave scatolata alleggerita"""
    c = ins_base(e, m, kind, col, 2); P = [Vector(p) for p in ins_pts(c, dx)]
    f = 1.3 if kind == "bulk" else 1.0
    for i in (0, 1):
        a, b = P[i], P[i + 1]; d = (b - a).normalized(); L = (b - a).length
        q = pivot(e, tuple((a + b) / 2), (0, -math.atan2(d.z, d.x), 0))
        ec.box(f"b{i}", (L, 0.24 * f, 0.16), (0, 0, 0), m[col], q, 0.03)
        ec.box(f"e{i}", (L * 0.96, 0.26 * f, 0.05), (0, 0, -0.06), m["satin"], q, 0.012)
        n = max(2, int(L / 0.2))
        for k in range(n):
            x = -L / 2 + (k + 0.5) * L / n
            ring(f"h{i}{k}", (x, 0, 0.078), 0.06, 0.02, m["plain"], q, v=20); ring(f"hk{i}{k}", (x, 0, 0.086), 0.042, 0.02, m["black"], q, v=20)
            ring(f"g{i}{k}", (x, -0.12 * f, 0.0), 0.042, 0.02, m["black"], q, "Y", 16)
    for i, p in enumerate(P):
        joint(f"j{i}", tuple(p), (0.16, 0.16, 0.1)[i], 0.32 * f, m, e, m["white"])
    ins_hand(e, tuple(P[2] + Vector((0, 0, -0.08))), m, kind, col)


def inserters(fn, doc):
    def build(root, m):
        colors(m)
        for kind, gx, gy, dx, col in INS:
            fn(at(root, gx, gy), m, kind, dx, col)
    build.__doc__ = doc
    return build


# ------------------------------------------------------------------ assemblatori 3x3
ACOL = ("orange", "blue", "grn")


def gear(n, loc, r, t, teeth, mat, m, root, hub=None, axis="Z", a0=0.0):
    e = pivot(root, loc, {"Z": (0, 0, a0), "Y": (PI / 2, a0, 0)}[axis])
    tube_wall(n + "w", (0, 0, -t / 2), r * 0.62, r, t, mat, e, 48); ring(n + "h", (0, 0, 0), r * 0.26, t * 1.3, hub or m["iron"], e, v=28)
    for k in range(teeth):
        a = 2 * PI * k / teeth; ec.box(f"{n}t{k}", (r * 0.2, 2 * PI * r / teeth * 0.5, t), (math.cos(a) * r * 1.06, math.sin(a) * r * 1.06, 0), mat, e, 0.008, rotation=(0, 0, a))
    for k in range(5):
        a = 2 * PI * k / 5; ec.box(f"{n}s{k}", (r * 0.5, r * 0.14, t * 0.7), (math.cos(a) * r * 0.45, math.sin(a) * r * 0.45, 0), mat, e, 0.006, rotation=(0, 0, a))


def as_front(e, m, f, lv, col, y):
    cabinet("cb", -0.85, f + 0.4, 0.06, 0.56, 0.3, 0.5, m, e)
    for k in range(lv):
        ring(f"lv{k}", (-1.02 + k * 0.17, f + 0.4, 0.62), 0.05, 0.04, m[col], e, v=14)
    skid("sk", 0.85, f + 0.42, 1, m, e, 0.95)
    manifold("mf", 0.0, f + 0.34, 0.7, m, e, 1 + lv)


def as_a(e, m, lv):
    """isola robotizzata: cella aperta con tavola rotante e bracci"""
    col = ACOL[lv - 1]; deck(e, m, 3, 3); dress(e, m, 3, 3); f, c, b = span(3)
    y = c + 0.35
    ec.box("bd", (2.7, 2.9, 0.42), (0, y, 0.27), m["satin"], e, 0.04); ec.box("bo", (2.72, 0.06, 0.12), (0, y - 1.45, 0.4), m[col], e, 0.01); ec.box("bt", (2.5, 2.7, 0.04), (0, y, 0.49), m["iron"], e, 0.01)
    rivets("br", (-1.25, y - 1.46, 0.16), (1.25, y - 1.46, 0.16), 20, m, e, 0.05)
    ring("t0", (0, y - 0.15, 0.55), 0.72, 0.1, m["plain"], e); bolts_ring("tb", (0, y - 0.15, 0.61), 0.66, 20, m, e, size=0.05); ring("t1", (0, y - 0.15, 0.63), 0.5, 0.08, m["deck"], e); gear("wg", (0, y - 0.15, 0.74), 0.27, 0.1, 12, m["chrome"], m, e, m[col])
    A = [((-0.95, y + 0.75), -38), ((0.95, y + 0.75), 218), ((0.98, y - 0.95), 140)][:lv]
    for k, ((ax_, ay), yaw) in enumerate(A):
        arm(f"a{k}", (ax_, ay, 0.5), math.radians(yaw), [(0, 0.32), (-0.1, 0.95), (0.62, 1.2), (0.95, 0.75)], m, e, 1.0, mat=m[col])
    for sx in (-1, 1):
        for yy in (y - 1.3, y + 1.35):
            ec.box(f"ps{sx}{yy:.1f}", (0.12, 0.12, 0.8), (sx * 1.25, yy, 0.88), m["iron"], e, 0.015)
        tube(f"rs{sx}", (sx * 1.25, y - 1.3, 1.26), (sx * 1.25, y + 1.35, 1.26), 0.045, m["yellow"], e, v=10); ec.box(f"gs{sx}", (0.02, 2.5, 0.5), (sx * 1.25, y, 0.95), m["clear"], e, 0)
    ec.box("bk", (2.6, 0.3, 0.75), (0, y + 1.32, 0.86), m["satin"], e, 0.03); ec.box("bh", (1.0, 0.04, 0.3), (0, y + 1.16, 0.95), m["hmi"], e, 0.005)
    ec.box("bkt", (2.66, 0.36, 0.06), (0, y + 1.32, 1.26), m["plain"], e, 0.015); ec.box("bko", (2.67, 0.08, 0.065), (0, y + 1.18, 1.26), m[col], e, 0.01)
    for k in range(lv):
        fan(f"fa{k}", ((k - (lv - 1) / 2) * 0.6, y + 1.36, 1.33), 0.15, m, e)
    g = pivot(e, (0, 0, 0.44))
    greeble("gf", -1.17, 1.17, y - 1.25, y + 1.1, m, g, off(circles=[(0, y - 0.15, 0.86)] + [(p[0], p[1], 0.42) for p, _ in A], rects=[(-1.2, -0.45, y - 1.25, y - 0.8)] + ([(0.7, 1.2, y - 1.25, y - 0.7)] if lv < 3 else [])), seed=3 + lv, cell=0.36)
    if lv < 3:
        crate_ = ec.box("cr", (0.4, 0.45, 0.28), (0.95, y - 0.95, 0.65), m["alu"], e, 0.03)
    for k in range(3):
        ec.box(f"pt{k}", (0.17, 0.2, 0.12), (-1.05 + k * 0.24, y - 1.0, 0.57), (m["copper"], m["chrome"], m[col])[k], e, 0.015)
    as_front(e, m, f, lv, col, y)


def as_b(e, m, lv):
    """macchina a ingranaggi: carter chiuso con treno di ingranaggi a vista sul tetto"""
    col = ACOL[lv - 1]; deck(e, m, 3, 3); dress(e, m, 3, 3); f, c, b = span(3)
    y = c + 0.35; H = 0.85
    paneled_box("bx", (2.6, 2.8, H), (0, y, H / 2 + 0.06), m, e, mat=m["satin"], cols=5, rows=2)
    z = H + 0.07
    ec.box("rt", (2.68, 2.88, 0.07), (0, y, z), m["iron"], e, 0.02); ec.box("ro", (2.69, 0.1, 0.075), (0, y - 1.4, z), m[col], e, 0.01)
    tube_wall("w0", (0, y + 0.1, z), 0.98, 1.12, 0.16, m["plain"], e); tube_wall("w1", (0, y + 0.1, z + 0.12), 1.0, 1.06, 0.06, m[col], e); ring("wb", (0, y + 0.1, z + 0.04), 0.98, 0.02, m["graph"], e); bolts_ring("wq", (0, y + 0.1, z + 0.17), 1.09, 26, m, e, size=0.05)
    G = [((-0.22, 0.12), 0.52, 18), ((0.52, -0.2), 0.26, 10), ((0.42, 0.52), 0.2, 8), ((-0.35, -0.62), 0.2, 8)][:1 + lv]
    for k, ((gx, gy), r, t) in enumerate(G):
        gear(f"g{k}", (gx, y + 0.1 + gy, z + 0.12 + 0.02 * k), r, 0.1, t, (m["chrome"], m["copper"], m["alu"], m["copper"])[k], m, e, m[col], a0=0.2 * k)
    motor("mo", (0.95, y + 1.1, z + 0.26), 0.2, 0.46, m, e, "X", 1, mat=m[col]); motor("mp", (-0.95, y + 1.1, z + 0.26), 0.2, 0.46, m, e, "X", -1, mat=m[col]) if lv > 1 else fan("fa", (-0.95, y + 1.1, z + 0.12), 0.24, m, e)
    g = pivot(e, (0, 0, z - 0.04))
    greeble("gr", -1.02, 1.02, y - 1.3, y + 1.35, m, g, off(circles=[(0, y + 0.1, 1.2)], rects=[(-1.3, -0.6, y + 0.8, y + 1.4), (0.6, 1.3, y + 0.8, y + 1.4)] + ([(-0.65, 0.65, y + 0.9, y + 1.4)] if lv > 2 else [])), seed=8 + lv, cell=0.3)
    for k in range(9):
        a = k * 2 * PI / 9; ec.box(f"wr{k}", (0.22, 0.05, 0.02), (math.cos(a) * 0.86, y + 0.1 + math.sin(a) * 0.86, z + 0.06), m["satin"], e, 0.005, rotation=(0, 0, a))
    for s in (-1, 1):
        pipe_round(f"hp{s}", [(s * 1.12, y - 1.0, z), (s * 1.12, y - 1.0, z + 0.22), (s * 1.12, y + 0.7, z + 0.22), (s * 1.12, y + 0.7, z)], 0.055, m, e, mat=m["chrome"] if s > 0 else m["copper"])
        if lv > 2:
            stack(f"st{s}", s * 0.45, y + 1.15, z, 0.1, 0.5, m, e)
    ec.box("wf", (1.1, 0.05, 0.36), (0.1, y - 1.42, 0.5), m["iron"], e, 0.015); ec.box("wg", (0.98, 0.04, 0.26), (0.1, y - 1.44, 0.5), m["hmi"], e, 0.004)
    for k in range(3):
        ec.box(f"wk{k}", (0.04, 0.04, 0.28), (-0.2 + k * 0.3, y - 1.46, 0.5), m["iron"], e, 0.004)
    as_front(e, m, f, lv, col, y)


def as_c(e, m, lv):
    """pressa a colonne: tavola, quattro colonne cromate e testa mobile"""
    col = ACOL[lv - 1]; deck(e, m, 3, 3); dress(e, m, 3, 3); f, c, b = span(3)
    y = c + 0.4
    paneled_box("bx", (2.6, 2.5, 0.5), (0, y, 0.31), m, e, mat=m["satin"], cols=5, rows=1); ec.box("bt", (2.66, 2.56, 0.06), (0, y, 0.58), m["iron"], e, 0.015)
    ec.box("bo", (2.67, 0.08, 0.065), (0, y - 1.25, 0.58), m[col], e, 0.01); ec.box("tv", (1.4, 1.2, 0.12), (0, y, 0.66), m["plain"], e, 0.02); gear("wg", (0, y - 0.3, 0.76), 0.26, 0.08, 12, m["copper"], m, e)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f"cl{sx}{sy}", 0.1, 1.1, (sx * 0.98, y + sy * 0.85, 1.15), m["chrome"], e, v=24); ring(f"cf{sx}{sy}", (sx * 0.98, y + sy * 0.85, 0.66), 0.18, 0.1, m["iron"], e, v=24); ring(f"cn{sx}{sy}", (sx * 0.98, y + sy * 0.85, 1.83), 0.14, 0.1, m["steel"], e, v=6)
    ec.box("hd", (2.4, 1.95, 0.32), (0, y, 1.6), m["satin"], e, 0.05); ec.box("ho", (2.42, 0.06, 0.13), (0, y - 0.97, 1.64), m[col], e, 0.01); ec.box("ht", (1.6, 1.5, 0.05), (0, y, 1.78), m["iron"], e, 0.012)
    rivets("hr", (-1.1, y - 0.98, 1.5), (1.1, y - 0.98, 1.5), 18, m, e, 0.045)
    for k in range(lv):
        x = (k - (lv - 1) / 2) * 0.52
        cyl(f"cy{k}", 0.2, 0.5, (x, y, 2.02), m[col], e, v=32); ring(f"ca{k}", (x, y, 2.28), 0.23, 0.08, m["iron"], e, v=32); ring(f"cb{k}", (x, y, 2.34), 0.1, 0.06, m["chrome"], e, v=20); cyl(f"pr{k}", 0.1, 0.5, (x, y - 0.3, 1.2), m["chrome"], e, v=20); ring(f"pp{k}", (x, y - 0.3, 0.98), 0.2, 0.1, m["iron"], e, v=24)
        pipe_round(f"hy{k}", [(x, y + 0.2, 2.2), (x, y + 0.6, 2.2), (x, y + 0.6, 1.8)], 0.045, m, e, mat=m["copper"])
    w_ = 0.26 * lv + 0.05
    g = pivot(e, (0, 0, 1.74)); greeble("gh", -0.8, 0.8, y - 0.78, y + 0.78, m, g, off(rects=[(-w_, w_, y - 0.3, y + 0.7)]), seed=12 + lv, cell=0.32)
    g = pivot(e, (0, 0, 0.55)); greeble("gt", -0.8, 0.8, y - 1.2, y - 0.75, m, g, None, seed=21 + lv, cell=0.36)
    for s in (-1, 1):
        ec.box(f"hl{s}", (0.07, 1.2, 0.05), (s * 1.0, y, 1.79), m["chrome"], e, 0.01); pipe_round(f"hh{s}", [(s * 1.1, y - 0.5, 1.76), (s * 1.1, y - 0.5, 1.9), (s * 1.1, y + 0.5, 1.9), (s * 1.1, y + 0.5, 1.76)], 0.04, m, e, bend=0.08, mat=m["copper"])
    for s in (-1, 1):
        ring(f"lm{s}", (s * 1.2, y - 1.1, 0.65), 0.07, 0.08, m["cyan"], e, v=14)
    as_front(e, m, f, lv, col, y)


def assemblers(fn, doc):
    def build(root, m):
        colors(m)
        for lv in (1, 2, 3):
            fn(at(root, -3.5 + 3.5 * (lv - 1), 0), m, lv)
    build.__doc__ = doc
    return build


# ------------------------------------------------------------------ casse logistiche 1x1
LOG = [("passive", -2, -0.9, "red_p"), ("active", 0, -0.9, "violet"), ("storage", 2, -0.9, "yel"), ("buffer", -1, 1.1, "grn"), ("requester", 1, 1.1, "blue")]


def lc_shell(e, m, W=0.84, D=1.1, H=0.5, c=0.2):
    ec.box("sk", (W + 0.06, D + 0.06, 0.06), (0, c, 0.03), m["iron"], e, 0.01); ec.box("bd", (W, D, H), (0, c, H / 2 + 0.05), m["satin"], e, 0.03)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ec.box(f"co{sx}{sy}", (0.1, 0.1, H + 0.05), (sx * (W / 2 - 0.02), c + sy * (D / 2 - 0.02), H / 2 + 0.06), m["iron"], e, 0.015)
    for k in range(5):
        ec.box(f"ri{k}", (0.045, 0.04, H - 0.16), (-0.26 + k * 0.13, c - D / 2 - 0.01, H / 2 + 0.05), m["alu"], e, 0.008)
    return c, H + 0.05


def lc_a(e, m, col):
    """portelli scorrevoli colorati"""
    c, z = lc_shell(e, m)
    ec.box("fr", (0.8, 1.04, 0.06), (0, c, z + 0.01), m["plain"], e, 0.02)
    for s in (-1, 1):
        ec.box(f"dr{s}", (0.3, 0.82, 0.05), (s * 0.155, c, z + 0.05), m[col], e, 0.012)
        for k in range(4):
            ec.box(f"dk{s}{k}", (0.22, 0.045, 0.03), (s * 0.155, c - 0.3 + k * 0.2, z + 0.08), m["satin"], e, 0.006)
        ec.box(f"tr{s}", (0.04, 0.96, 0.05), (s * 0.35, c, z + 0.06), m["chrome"], e, 0.008)
    ec.box("fl", (0.5, 0.03, 0.1), (0, c - 0.58, z - 0.1), m[col], e, 0.006); antenna_("an", 0.32, c + 0.48, z, m, e)


def antenna_(n, x, y, z, m, e):
    cyl(n, 0.018, 0.26, (x, y, z + 0.13), m["chrome"], e, v=8); sphere(n + "t", 0.04, (x, y, z + 0.28), m["cyan"], e)


def lc_b(e, m, col):
    """telaio colorato con portello a iride"""
    c, z = lc_shell(e, m)
    ec.box("fr", (0.86, 1.12, 0.07), (0, c, z + 0.01), m[col], e, 0.025); ec.box("fi", (0.7, 0.94, 0.04), (0, c, z + 0.04), m["iron"], e, 0.012)
    tube_wall("ir", (0, c, z + 0.05), 0.27, 0.34, 0.07, m["chrome"], e, 40); ring("ib", (0, c, z + 0.07), 0.27, 0.02, m["graph"], e)
    for k in range(6):
        a = k * PI / 3
        poly(f"ip{k}", [(math.cos(a) * 0.03, c + math.sin(a) * 0.03), (math.cos(a) * 0.26, c + math.sin(a) * 0.26), (math.cos(a + 0.9) * 0.26, c + math.sin(a + 0.9) * 0.26)], z + 0.08, 0.015 + 0.004 * (k % 2), m["alu"] if k % 2 else m["satin"], e)
    ring("ic", (0, c, z + 0.1), 0.06, 0.03, m[col], e, v=16)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ring(f"bo{sx}{sy}", (sx * 0.28, c + sy * 0.4, z + 0.07), 0.035, 0.03, m["steel"], e, v=6)
    ec.box("fl", (0.6, 0.03, 0.12), (0, c - 0.58, z - 0.12), m[col], e, 0.006)


def lc_c(e, m, col):
    """coperchio a doppia falda con banda luminosa"""
    c, z = lc_shell(e, m)
    lt = {"red_p": "#ff4a3a", "violet": "#b76bff", "yel": "#ffd040", "grn": "#5dff6a", "blue": "#4aa8ff"}[col]
    g = emit("lg_" + col, lt, 1.8)
    ec.box("gl", (0.87, 1.13, 0.05), (0, c, z - 0.04), g, e, 0.01)
    prism("ld", [(-0.43, 0), (0.43, 0), (0.43, 0.06), (0.14, 0.2), (-0.14, 0.2), (-0.43, 0.06)], 1.1, m["satin"], e, (0, c, z))
    for y in (c - 0.42, c, c + 0.42):
        prism(f"lb{y:.1f}", [(-0.445, 0), (0.445, 0), (0.445, 0.075), (0.15, 0.22), (-0.15, 0.22), (-0.445, 0.075)], 0.1, m[col], e, (0, y, z))
    for y in (c - 0.21, c + 0.21):
        grille(f"gr{y:.1f}", (0, y, z + 0.205), 0.22, 0.2, m, e, face="U", slats=3)
    ec.box("hn", (0.3, 0.05, 0.06), (0, c - 0.6, z - 0.16), m["chrome"], e, 0.012)


def chests(fn, doc):
    def build(root, m):
        colors(m)
        for n, gx, gy, col in LOG:
            fn(at(root, gx, gy), m, col)
    build.__doc__ = doc
    return build


V = {
    "belts": ([("A", belts(belt_a, 0, "gomma e frecce")), ("B", belts(belt_b, 1, "piastre d'acciaio")), ("C", belts(belt_c, 2, "rulli cromati"))], (9, 11), (0.4, -0.2), 0.0),
    "inserters": ([("A", inserters(ins_a, "doppia piastra e pistoni")), ("B", inserters(ins_b, "bracci tubolari")), ("C", inserters(ins_c, "trave scatolata"))], (9, 8), (0.4, -0.2), 0.3),
    "assemblers": ([("A", assemblers(as_a, "isola robotizzata")), ("B", assemblers(as_b, "macchina a ingranaggi")), ("C", assemblers(as_c, "pressa a colonne"))], (13, 8), (0.6, -0.6), 0.7),
    "logistic-chests": ([("A", chests(lc_a, "portelli scorrevoli")), ("B", chests(lc_b, "telaio e iride")), ("C", chests(lc_c, "banda luminosa"))], (8, 6), (0.3, -0.2), 0.4),
}
if __name__ == "__main__":
    vs, fr, sh, bh = V[ENT]
    run_metal(OUT, ENT, vs, fr, sh, bh, samples=64)
