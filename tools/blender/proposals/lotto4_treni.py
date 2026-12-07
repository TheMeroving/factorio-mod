"""Lotto 4, monorotaia e treni moderni.
blender -b -P lotto4_treni.py -- OUT rails|rail-signals|train-stop|locomotive|cargo-wagon|fluid-wagon"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_a = sys.argv[sys.argv.index("--") + 1:]
OUT, ENT = _a[:2]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lotto3_circuiti.py")).read()
exec(src[:src.index("KINDS = (")].replace("OUT, ENT =", "_o, _e ="))

BH = 0.34            # quota del piano di corsa della trave


def ground(root, gx, gy, yaw=0.0):
    """Spazio isotropo in caselle (x lungo la marcia) posato a terra in (gx, gy): la profondita si allunga di radice di 2."""
    o = pivot(root, (gx, -gy * R2, 0)); o.scale = (1, R2, 1)
    return pivot(o, (0, 0, 0), (0, 0, yaw))


def loft(n, secs, mat, root, cap=True, smooth=38):
    """Superficie per sezioni [(x, [(y, z)...])] chiuse."""
    k = len(secs[0][1])
    v = [(x, y, z) for x, s in secs for y, z in s]
    f = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(len(secs) - 1) for j in range(k)]
    if cap:
        f += [tuple(range(k)), tuple(range((len(secs) - 1) * k, len(secs) * k))]
    return mesh_obj(n, v, f, mat, root, smooth=smooth)


class Hull:
    """Cassa a sezione superellittica: P(x) = (larghezza, z0, z1); p = esponente (2 tondo, 8 squadrato)."""
    def __init__(self, P, p=4.0):
        self.P, self.p = P, p

    def pt(self, x, a, off=0.0):
        w, z0, z1 = self.P(x); c, s = math.cos(a), math.sin(a); q = 2 / self.p
        return (math.copysign(abs(c) ** q, c) * (w / 2 + off), (z0 + z1) / 2 + math.copysign(abs(s) ** q, s) * ((z1 - z0) / 2 + off))

    def body(self, n, xs, mat, root, off=0.0, v=56):
        return loft(n, [(x, [self.pt(x, 2 * PI * i / v, off) for i in range(v)]) for x in xs], mat, root)

    def strip(self, n, xs, a0, a1, mat, root, off=0.012, v=14, t=0.03):
        """Fascia aderente alla cassa fra gli angoli a0 e a1 (gradi; 90 = colmo, 0 = fianco sinistro y+)."""
        A = [math.radians(a0 + (a1 - a0) * i / v) for i in range(v + 1)]
        return loft(n, [(x, [self.pt(x, a, off) for a in A] + [self.pt(x, a, off - t) for a in reversed(A)]) for x in xs], mat, root)


def lin(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


# ------------------------------------------------------------------ monorotaia
def tr_a(e, m, L):
    """trave d'acciaio"""
    n = int(L * 2)
    for k in range(n):
        x = -L / 2 + (k + 0.5) * L / n
        ec.box(f"tv{k}", (0.17, 1.5, 0.07), (x, 0, 0.035), m["iron"], e, 0.012)
        for s in (-1, 1):
            ec.box(f"ft{k}{s}", (0.26, 0.24, 0.05), (x, s * 0.68, 0.03), m["plain"], e, 0.012); ring(f"fb{k}{s}", (x, s * 0.68, 0.08), 0.05, 0.05, m["steel"], e, v=6)
            prism_x(f"pu{k}{s}", [(s * 0.2, 0), (s * 0.46, 0), (s * 0.2, 0.22)], 0.06, m["satin"], e, (x, 0, 0.06))
    ec.box("b0", (L, 0.46, 0.05), (0, 0, 0.09), m["iron"], e, 0.006); ec.box("b1", (L, 0.2, 0.22), (0, 0, 0.19), m["iron"], e, 0.004); ec.box("b2", (L, 0.5, 0.06), (0, 0, BH - 0.04), m["satin"], e, 0.01)
    ec.box("b3", (L, 0.2, 0.025), (0, 0, BH), m["chrome"], e, 0.006)
    for s in (-1, 1):
        ec.box(f"cb{s}", (L, 0.035, 0.03), (0, s * 0.2, BH), m["orange"], e, 0.004)
        tube(f"cv{s}", (-L / 2, s * 0.54, 0.1), (L / 2, s * 0.54, 0.1), 0.03, m["copper" if s > 0 else "graph"], e, v=10)
    for k in range(int(L / 2)):
        x = -L / 2 + 1 + 2 * k
        ec.box(f"gi{k}", (0.3, 0.54, 0.03), (x, 0, BH - 0.005), m["plain"], e, 0.006)
        for s in (-1, 1):
            for q in (-0.09, 0.09):
                ring(f"gb{k}{s}{q}", (x + q, s * 0.2, BH + 0.02), 0.026, 0.03, m["steel"], e, v=6)


def tr_b(e, m, L):
    """trave in cemento"""
    ec.box("bd", (L, 1.6, 0.05), (0, 0, 0.025), m["concrete"], e, 0.01)
    for s in (-1, 1):
        ec.box(f"cd{s}", (L, 0.1, 0.12), (0, s * 0.78, 0.06), m["concrete"], e, 0.015); ec.box(f"cg{s}", (L, 0.24, 0.03), (0, s * 0.52, 0.06), m["iron"], e, 0.004)
        for k in range(int(L * 5)):
            ec.box(f"cs{s}{k}", (0.05, 0.22, 0.02), (-L / 2 + 0.1 + k * 0.2, s * 0.52, 0.08), m["graph"], e, 0.003)
    prism_x("bm", [(-0.34, 0), (0.34, 0), (0.27, BH - 0.04), (-0.27, BH - 0.04)], L, m["concrete"], e, (0, 0, 0.04))
    for s in (-1, 1):
        ec.box(f"ra{s}", (L, 0.09, 0.05), (0, s * 0.19, BH), m["chrome"], e, 0.01); ec.box(f"rc{s}", (L, 0.03, 0.07), (0, s * 0.33, 0.22), m["copper"], e, 0.004)
    ec.box("rm", (L, 0.12, 0.03), (0, 0, BH), m["graph"], e, 0.004)
    for k in range(int(L)):
        x = -L / 2 + 0.5 + k
        ec.box(f"jn{k}", (0.12, 0.62, 0.05), (x, 0, BH - 0.01), m["satin"], e, 0.008)
        for s in (-1, 1):
            ring(f"jb{k}{s}", (x, s * 0.26, BH + 0.03), 0.03, 0.03, m["steel"], e, v=6); ec.box(f"js{k}{s}", (0.14, 0.14, 0.2), (x, s * 0.36, 0.14), m["satin"], e, 0.01)
        ec.box(f"jo{k}", (0.22, 0.06, 0.012), (x + 0.25, 0, BH + 0.02), m["orange"], e, 0.002)


def tr_c(e, m, L):
    """guida magnetica"""
    ec.box("bd", (L, 1.5, 0.06), (0, 0, 0.03), m["deck"], e, 0.01)
    for s in (-1, 1):
        prism_x(f"sp{s}", [(s * 0.6, 0), (s * 0.78, 0), (s * 0.72, 0.2), (s * 0.6, 0.2)], L, m["satin"], e, (0, 0, 0.03)); ec.box(f"sl{s}", (L, 0.025, 0.02), (0, s * 0.66, 0.235), m["cyan"], e, 0.003)
    n = int(L * 3)
    for k in range(n):
        x = -L / 2 + (k + 0.5) * L / n
        for s in (-1, 1):
            ec.box(f"co{k}{s}", (0.25, 0.27, 0.1), (x, s * 0.42, 0.1), m["copper"], e, 0.035); ec.box(f"cn{k}{s}", (0.11, 0.14, 0.03), (x, s * 0.42, 0.15), m["graph"], e, 0.01)
    ec.box("bm", (L, 0.4, BH - 0.08), (0, 0, (BH - 0.08) / 2 + 0.04), m["iron"], e, 0.02); ec.box("bt", (L, 0.44, 0.05), (0, 0, BH - 0.02), m["plain"], e, 0.012); ec.box("bs", (L, 0.07, 0.02), (0, 0, BH + 0.01), m["graph"], e, 0.003)
    for k in range(int(L)):
        x = -L / 2 + 0.5 + k
        ec.box(f"fr{k}", (0.1, 1.46, 0.05), (x + 0.5 if k < int(L) - 1 else x, 0, 0.1), m["iron"], e, 0.008)
        for s in (-1, 1):
            ring(f"bb{k}{s}", (x, s * 0.15, BH + 0.015), 0.028, 0.03, m["steel"], e, v=6)


def rails(fn):
    def build(root, m):
        colors(m)
        fn(ground(root, -1, 0), m, 6); fn(ground(root, 3.25, 0, PI / 2), m, 6)
    build.__doc__ = fn.__doc__
    return build


# ------------------------------------------------------------------ parti comuni dei convogli
def chassis(e, m, L=6.2, col="orange", light=False):
    """Telaio a cavallo della trave, due carrelli carenati con rulli di guida, ganci."""
    ec.box("ch", (L, 1.2, 0.12), (0, 0, 0.52), m["iron"], e, 0.02)
    for s in (-1, 1):
        ec.box(f"cl{s}", (L, 0.08, 0.16), (0, s * 0.64, 0.52), m["satin"], e, 0.015); rivets(f"cr{s}", (-L / 2 + 0.15, s * 0.685, 0.52), (L / 2 - 0.15, s * 0.685, 0.52), 26, m, e, 0.04)
        for k, x in enumerate((-2, 2)):
            prism(f"bg{s}{k}", [(-0.85, 0.16), (0.85, 0.16), (0.68, 0.0), (-0.68, 0.0)][::-1] + [(-0.85, 0.36), (0.85, 0.36)][:0], 0.02, m["iron"], e, (x, s * 0.6, 0.1))
            ec.box(f"bk{s}{k}", (1.7, 0.2, 0.34), (x, s * 0.56, 0.3), m["iron"], e, 0.05); ec.box(f"bp{s}{k}", (1.5, 0.04, 0.2), (x, s * 0.67, 0.3), m["satin"], e, 0.015)
            for q in (-0.5, 0, 0.5):
                ring(f"bw{s}{k}{q}", (x + q, s * 0.69, 0.3), 0.14 if q else 0.1, 0.05, m["graph"] if q else m[col], e, "Y", 28); ring(f"bh{s}{k}{q}", (x + q, s * 0.72, 0.3), 0.06, 0.04, m["chrome"], e, "Y", 20)
        for j, x in enumerate((-0.75, -0.25, 0.25, 0.75)):
            ec.box(f"ub{s}{j}", (0.42, 0.22, 0.26), (x, s * 0.5, 0.32), m["satin" if j % 2 else "graph"], e, 0.03)
        tube(f"up{s}", (-1.1, s * 0.66, 0.4), (1.1, s * 0.66, 0.4), 0.035, m["copper"], e, v=10)
    for s in (-1, 1):
        ec.box(f"gk{s}", (0.36, 0.24, 0.16), (s * (L / 2 + 0.12), 0, 0.5), m["graph"], e, 0.03); ring(f"gr{s}", (s * (L / 2 + 0.28), 0, 0.5), 0.1, 0.14, m["chrome"], e, v=20)
        for q in (-1, 1):
            ring(f"bf{s}{q}", (s * (L / 2 + 0.06), q * 0.42, 0.54), 0.1, 0.16, m["satin"], e, "X", 20)


def lights(e, m, pts, r=0.07, mat="lit", axis="X"):
    for k, p in enumerate(pts):
        ring(f"lh{k}", p, r * 1.35, 0.05, m["chrome"], e, axis, 24); ring(f"ll{k}", (p[0] + (0.02 if axis == "X" else 0), p[1], p[2] + (0.02 if axis == "Z" else 0)), r, 0.05, m[mat], e, axis, 24)


def roof_unit(n, x, z, m, e, w=0.9, d=0.8, fans=1, col=None):
    """Condizionatore da tetto: cassa, alette, ventole."""
    ec.box(n, (w, d, 0.14), (x, 0, z), m["satin"], e, 0.03); ec.box(n + "t", (w * 0.94, d * 0.92, 0.02), (x, 0, z + 0.075), m["iron"], e, 0.005)
    for k in range(fans):
        fan(f"{n}f{k}", (x + (k - (fans - 1) / 2) * w / max(1, fans) , 0, z + 0.11), min(d * 0.34, w / fans * 0.36), m, e, blades=5)
    for s in (-1, 1):
        for k in range(6):
            ec.box(f"{n}s{s}{k}", (w * 0.1, 0.05, 0.1), (x - w * 0.4 + k * w * 0.16, s * d * 0.5, z), m["graph"], e, 0.005)
    if col:
        ec.box(n + "c", (0.05, d * 1.01, 0.145), (x - w * 0.47, 0, z), m[col], e, 0.006)


def seams(h, m, e, xs, a0=-20, a1=200, mat="graph", w=0.02):
    for k, x in enumerate(xs):
        h.strip(f"sm{k}", [x - w, x + w], a0, a1, m[mat], e, off=0.006, v=30, t=0.02)


# ------------------------------------------------------------------ locomotive
def lo_a(e, m):
    """muso aerodinamico"""
    chassis(e, m, 5.9)
    def P(x):
        k = max(0.0, (x - 0.9) / 2.55)
        return 1.62 * (1 - 0.5 * k ** 3), 0.42 - 0.2 * k, 1.72 - 1.1 * k ** 2.1
    h = Hull(P, 4.2)
    h.body("hu", lin(-3.05, 0.9, 8) + lin(0.9, 3.4, 22)[1:] + [3.45], m["alu"], e)
    h.strip("ba", lin(-3.0, 3.1, 40), -0.3, 1.2, m["orange"], e); h.strip("bb", lin(-3.0, 3.1, 40), 178.8, 180.3, m["orange"], e)
    h.strip("sk", lin(-3.0, 3.3, 40), -40, -12, m["iron"], e, off=0.02); h.strip("sl", lin(-3.0, 3.3, 40), 192, 220, m["iron"], e, off=0.02)
    h.strip("ws", lin(1.55, 2.35, 12), 48, 132, m["black"], e, off=0.014); h.strip("wc", lin(1.5, 2.4, 12), 89.9, 90.1, m["iron"], e, off=0.03)
    for a0, a1 in ((18, 36), (144, 162)):
        h.strip(f"wi{a0}", lin(1.25, 2.1, 12), a0, a1, m["black"], e, off=0.014)
        for k in range(4):
            h.strip(f"vg{a0}{k}", [-2.7 + k * 0.42, -2.4 + k * 0.42], a0, a1, m["graph"], e, off=0.012)
            for j in range(3):
                h.strip(f"vs{a0}{k}{j}", [-2.66 + k * 0.42 + j * 0.09, -2.62 + k * 0.42 + j * 0.09], a0, a1, m["satin"], e, off=0.03)
        h.strip(f"dr{a0}", [0.1, 0.55], a0 - 14 if a0 < 90 else a0, a1 if a0 < 90 else a1 + 14, m["satin"], e, off=0.02)
    h.strip("no", lin(2.75, 3.3, 8), 60, 120, m["iron"], e, off=0.012)
    seams(h, m, e, (-2.95, -1.0, -0.05, 0.75))
    roof_unit("r1", -2.1, 1.76, m, e, 1.5, 0.95, 2, "orange"); roof_unit("r2", -0.5, 1.75, m, e, 0.8, 0.8, 1)
    for s in (-1, 1):
        tube(f"rp{s}", (-2.9, s * 0.58, 1.72), (0.7, s * 0.58, 1.72), 0.03, m["copper"], e, v=10)
        for k in range(5):
            ec.box(f"rc{s}{k}", (0.07, 0.11, 0.06), (-2.7 + k * 0.8, s * 0.58, 1.72), m["iron"], e, 0.01)
    hatch("ht", (0.35, 0, 1.73), 0.26, m, e)
    lights(e, m, [(3.25, s * 0.34, 0.6) for s in (-1, 1)], 0.085); lights(e, m, [(1.5, s * 0.16, 1.72) for s in (-1, 1)], 0.05, axis="Z")
    ec.box("sp", (0.5, 1.1, 0.14), (3.1, 0, 0.25), m["graph"], e, 0.05)


def oct_(w, z0, z1, c0=0.14, c1=0.4):
    """Sezione smussata: spigoli bassi c0, alti c1."""
    a = w / 2
    return [(-a + c0, z0), (a - c0, z0), (a, z0 + c0), (a, z1 - c1), (a - c1, z1), (-a + c1, z1), (-a, z1 - c1), (-a, z0 + c0)]


def lo_b(e, m):
    """motrice con motori a vista"""
    chassis(e, m, 5.9)
    loft("cab", [(1.0, oct_(1.66, 0.45, 1.78)), (1.95, oct_(1.66, 0.45, 1.78)), (2.75, oct_(1.58, 0.4, 1.18, 0.14, 0.3)), (3.25, oct_(1.4, 0.35, 0.95, 0.14, 0.22))], m["satin"], e, smooth=20)
    q = pivot(e, (2.35, 0, 1.49), (0, math.atan2(0.6, 0.8), 0))
    ec.box("wf", (0.86, 1.0, 0.04), (0, 0, 0.0), m["iron"], q, 0.015); ec.box("wg", (0.76, 0.9, 0.04), (0, 0, 0.02), m["black"], q, 0.01); ec.box("wm", (0.78, 0.04, 0.05), (0, 0, 0.03), m["satin"], q, 0.006)
    for s in (-1, 1):
        ec.box(f"cw{s}", (0.62, 0.03, 0.34), (1.5, s * 0.835, 1.12), m["black"], e, 0.01); ec.box(f"cf{s}", (0.7, 0.02, 0.42), (1.5, s * 0.83, 1.12), m["iron"], e, 0.01); ec.box(f"co{s}", (1.75, 0.03, 0.12), (1.9, s * 0.825, 0.75), m["orange"], e, 0.008)
    ec.box("ct", (0.9, 0.86, 0.05), (1.45, 0, 1.8), m["iron"], e, 0.015); fan("cfn", (1.65, 0, 1.87), 0.2, m, e); hatch("chh", (1.2, 0, 1.82), 0.17, m, e)
    ec.box("co3", (0.07, 1.68, 0.1), (1.02, 0, 1.3), m["orange"], e, 0.01)
    # vano motori aperto con due turbine e scambiatori
    ec.box("eb", (3.9, 1.5, 0.28), (-1.0, 0, 0.7), m["iron"], e, 0.03)
    for s in (-1, 1):
        cyl(f"tu{s}", 0.31, 2.3, (-0.5, s * 0.38, 1.16), m["satin"], e, axis="X", v=40)
        for k in range(8):
            ring(f"tr{s}{k}", (-1.5 + k * 0.28, s * 0.38, 1.16), 0.35, 0.07, m["iron" if k % 3 else "orange"], e, "X", 40)
        ring(f"tc{s}", (0.72, s * 0.38, 1.16), 0.36, 0.12, m["chrome"], e, "X", 40)
        for x in (-0.9, 0.3):
            pipe_round(f"pi{s}{x}", [(x, s * 0.38, 1.4), (x, s * 0.38, 1.62), (x - 0.5, s * 0.1, 1.62), (x - 0.5, s * 0.1, 1.2)], 0.05, m, e, bend=0.1, mat=m["copper"])
        tube(f"rl{s}", (-2.9, s * 0.76, 1.1), (0.95, s * 0.76, 1.1), 0.03, m["yellow"], e, v=10)
        for k in range(6):
            tube(f"rq{s}{k}", (-2.85 + k * 0.74, s * 0.76, 0.82), (-2.85 + k * 0.74, s * 0.76, 1.1), 0.022, m["yellow"], e, v=8)
        ec.box(f"se{s}", (3.9, 0.04, 0.1), (-1.0, s * 0.76, 0.78), m["orange"], e, 0.008)
    paneled_box("rd", (1.1, 1.5, 0.86), (-2.4, 0, 1.2), m, e, mat=m["satin"], cols=3, rows=2)
    ec.box("rt", (1.14, 1.54, 0.05), (-2.4, 0, 1.65), m["iron"], e, 0.015); ec.box("ro", (0.07, 1.55, 0.055), (-1.86, 0, 1.65), m["orange"], e, 0.008)
    for y in (-0.36, 0.36):
        fan(f"rf{y}", (-2.4, y, 1.73), 0.28, m, e, blades=6)
    valve("v1", (-1.6, 0, 1.5), m, e); jbox("j1", (0.6, 0, 1.45), m, e, size=(0.4, 0.3, 0.3), mat=m["alu"])
    lights(e, m, [(3.24, s * 0.45, 0.66) for s in (-1, 1)], 0.09); ec.box("lb", (0.04, 0.5, 0.06), (3.26, 0, 0.8), m["lit"], e, 0.005)
    prism("pl", [(0, 0), (0.45, 0), (0.2, 0.32), (0, 0.32)], 1.3, m["iron"], e, (3.05, 0, 0.1)); ec.box("ph", (0.05, 1.32, 0.07), (3.3, 0, 0.36), m["hzb"], e, 0.006)


def lo_c(e, m):
    """capsula a turbina"""
    chassis(e, m, 5.9)
    def P(x):
        k = max(0.0, (x - 1.2) / 2.1); j = max(0.0, (-2.3 - x) / 0.9)
        w = 1.5 * math.sqrt(max(0.0, 1 - min(1, k) ** 2.6)) * (1 - 0.25 * j) + 0.02
        return w, 1.07 - w * 0.43, 1.07 + w * 0.46
    h = Hull(P, 2.2)
    h.body("hu", lin(-3.0, 1.2, 14) + [1.2 + 2.1 * math.sin(i / 20 * PI / 2) for i in range(1, 21)], m["satin"], e)
    xs = [1.35 + 1.75 * i / 16 for i in range(17)]
    h.strip("gl", xs, 12, 168, m["black"], e, off=0.02, v=30)
    for a in (40, 90, 140):
        h.strip(f"gr{a}", xs, a - 2, a + 2, m["chrome"], e, off=0.04, v=4)
    for x, mt, w in ((1.3, "chrome", 0.06), (2.3, "chrome", 0.03), (0.95, "orange", 0.11), (-0.2, "iron", 0.06), (-1.2, "iron", 0.06)):
        h.strip(f"hp{x}", [x - w, x + w], -60, 240, m[mt], e, off=0.035, v=40, t=0.05)
    # turbina posteriore: corona di palette
    tw = pivot(e, (-2.2, 0, 1.08), (0, PI / 2, 0))
    tube_wall("tn", (0, 0, -0.55), 0.8, 0.9, 1.1, m["alu"], tw, 56)
    for z in (-0.5, 0.42):
        tube_wall(f"tq{z}", (0, 0, z), 0.88, 0.94, 0.12, m["orange"], tw, 56)
    for k in range(28):
        a = k * 2 * PI / 28; ec.box(f"tb{k}", (0.05, 0.03, 0.7), (math.cos(a) * 0.92, math.sin(a) * 0.92, 0), m["graph"], tw, 0.004, rotation=(0, 0, a))
    for s in (-1, 1):
        cyl(f"na{s}", 0.17, 2.2, (-0.3, s * 0.78, 0.82), m["alu"], e, axis="X", v=28); sphere(f"nb{s}", 0.17, (0.8, s * 0.78, 0.82), m["chrome"], e); ring(f"nc{s}", (0.4, s * 0.78, 0.82), 0.18, 0.12, m["orange"], e, "X", 28)
        for k in range(5):
            ring(f"nd{s}{k}", (-1.2 + k * 0.28, s * 0.78, 0.82), 0.19, 0.05, m["iron"], e, "X", 28)
        hose(f"hs{s}", [(-1.0, s * 0.62, 1.1), (-1.0, s * 0.35, 1.78), (0.2, s * 0.35, 1.78), (0.2, s * 0.5, 1.5)], 0.055, m, e, bend=0.16, mat=m["copper"])
    ec.box("rs", (1.9, 0.4, 0.12), (-0.35, 0, 1.78), m["iron"], e, 0.03)
    for k in range(3):
        fan(f"rf{k}", (-1.0 + k * 0.62, 0, 1.88), 0.16, m, e)
    lights(e, m, [(2.85, s * 0.4, 0.66) for s in (-1, 1)], 0.09); ec.box("bp", (0.4, 1.1, 0.16), (2.85, 0, 0.42), m["iron"], e, 0.05)


# ------------------------------------------------------------------ vagoni merci
def cw_a(e, m):
    """carenato con tetto scorrevole"""
    chassis(e, m)
    h = Hull(lambda x: (1.62, 0.5, 1.7), 5.0)
    h.body("hu", [-3.1, -3.05, 3.05, 3.1], m["alu"], e)
    for a0, a1 in ((-0.6, 0.02), (179.98, 180.6)):
        h.strip(f"ba{a0}", [-3.05, 3.05], a0, a1, m["orange"], e)
    for k in range(3):
        x = -2 + k * 2
        h.strip(f"dk{k}", [x - 0.88, x + 0.88], 36, 144, m["satin"], e, off=0.03, v=24, t=0.05)
        for j in range(6):
            h.strip(f"dr{k}{j}", [x - 0.72 + j * 0.28, x - 0.64 + j * 0.28], 40, 140, m["iron"], e, off=0.055, v=24)
        for s in (-1, 1):
            ec.box(f"dh{k}{s}", (0.5, 0.05, 0.06), (x, s * 0.4, 1.77), m["orange"], e, 0.01)
            ec.box(f"sp{k}{s}", (1.3, 0.03, 0.36), (x, s * 0.815, 1.22), m["satin"], e, 0.02); ec.box(f"sh{k}{s}", (0.26, 0.04, 0.05), (x + 0.4, s * 0.84, 1.1), m["chrome"], e, 0.01)
            for j in range(4):
                ec.box(f"sg{k}{s}{j}", (0.05, 0.02, 0.28), (x - 0.5 + j * 0.16, s * 0.835, 1.22), m["graph"], e, 0.003)
    seams(h, m, e, (-3.0, -1, 1, 3.0), w=0.05, mat="iron")
    for s in (-1, 1):
        ec.box(f"ed{s}", (0.1, 1.2, 0.8), (s * 3.12, 0, 1.08), m["iron"], e, 0.03); lights(e, m, [(s * 3.17, y, 1.3) for y in (-0.45, 0.45)], 0.05, "red")
        tube(f"gu{s}", (-2.95, s * 0.6, 1.72), (2.95, s * 0.6, 1.72), 0.028, m["chrome"], e, v=10)


def cw_b(e, m):
    """tre container"""
    chassis(e, m)
    for k in range(3):
        x = -2.03 + k * 2.03; c = pivot(e, (x, 0, 0.62)); W, D, H = 1.86, 1.5, 1.06; mt = m[("satin", "alu", "satin")[k]]
        ec.box("bx", (W, D, H), (0, 0, H / 2), mt, c, 0.02)
        for s in (-1, 1):
            for j in range(9):
                ec.box(f"cg{s}{j}", (0.1, 0.05, H - 0.24), (-0.72 + j * 0.18, s * D / 2, H / 2), m["plain"], c, 0.012)
            for z in (0.05, H - 0.04):
                ec.box(f"rl{s}{z:.1f}", (W + 0.02, 0.08, 0.1), (0, s * (D / 2), z), m["iron"], c, 0.012)
            for q in (-1, 1):
                ec.box(f"po{s}{q}", (0.11, 0.11, H), (q * (W / 2 - 0.03), s * (D / 2 - 0.01), H / 2), m["iron"], c, 0.012); ec.box(f"cc{s}{q}", (0.18, 0.17, 0.12), (q * (W / 2 - 0.06), s * (D / 2 - 0.06), H), m["orange"], c, 0.015)
        for j in range(7):
            ec.box(f"tp{j}", (0.1, D - 0.3, 0.04), (-0.6 + j * 0.2, 0, H + 0.01), m["plain"], c, 0.01)
        for q in (-1, 1):
            ec.box(f"te{q}", (0.08, D, 0.08), (q * (W / 2 - 0.02), 0, H), m["iron"], c, 0.01)
        ec.box("lg", (0.5, 0.34, 0.03), (0, 0, H + 0.035), m["orange"], c, 0.01); ec.box("lh", (0.2, 0.2, 0.05), (0, 0, H + 0.04), m["iron"], c, 0.01)
    for s in (-1, 1):
        for k in range(4):
            ec.box(f"tl{s}{k}", (0.16, 0.12, 0.2), (-3.03 + k * 2.02, s * 0.74, 0.64), m["yellow"], e, 0.02)
        lights(e, m, [(s * 3.12, y, 0.56) for y in (-0.5, 0.5)], 0.05, "red")


def cw_c(e, m):
    """portelli a conchiglia"""
    chassis(e, m)
    S = lambda w, z1: oct_(w, 0.58, z1, 0.22, 0.42)
    loft("hu", [(-3.1, S(1.2, 1.3)), (-2.75, S(1.64, 1.6)), (2.75, S(1.64, 1.6)), (3.1, S(1.2, 1.3))], m["iron"], e, smooth=20)
    for k in range(4):
        x = -2.06 + k * 1.373
        for s in (-1, 1):
            q = pivot(e, (x, s * 0.42, 1.6), (0, 0, 0))
            ec.box(f"do{k}{s}", (1.2, 0.72, 0.09), (0, -s * 0.03, 0.02), m["satin"], q, 0.03); ec.box(f"di{k}{s}", (0.86, 0.42, 0.04), (0, -s * 0.03, 0.07), m["alu"], q, 0.015); ec.box(f"dz{k}{s}", (1.2, 0.07, 0.095), (0, -s * 0.34, 0.022), m["orange"], q, 0.01)
            for j in (-0.4, 0.4):
                tube(f"dp{k}{s}{j}", (j, s * 0.46, -0.3), (j, s * 0.28, 0.1), 0.035, m["chrome"], q, v=12); ring(f"dj{k}{s}{j}", (j, s * 0.3, 0.09), 0.07, 0.07, m["iron"], q, "X", 16)
            ec.box(f"sp{k}{s}", (1.1, 0.04, 0.42), (x, s * 0.82, 0.97), m["satin"], e, 0.03); bolts = [(x + a, s * 0.845, 0.97 + b) for a in (-0.46, 0.46) for b in (-0.14, 0.14)]
            for i, p in enumerate(bolts):
                ring(f"sb{k}{s}{i}", p, 0.03, 0.03, m["steel"], e, "Y", 6)
            ec.box(f"sv{k}{s}", (0.6, 0.03, 0.06), (x, s * 0.85, 1.05), m["cyan"], e, 0.005); grille(f"sg{k}{s}", (x, s * 0.845, 0.9), 0.6, 0.14, m, e, slats=3)
    ec.box("sl", (5.4, 0.05, 0.05), (0, 0, 1.63), m["cyan"], e, 0.006)
    for s in (-1, 1):
        ec.box(f"en{s}", (0.2, 0.7, 0.5), (s * 3.08, 0, 0.95), m["satin"], e, 0.04); lights(e, m, [(s * 3.19, y, 1.02) for y in (-0.2, 0.2)], 0.06, "red")
        ec.box(f"eo{s}", (0.1, 1.5, 0.06), (s * 2.76, 0, 1.61), m["orange"], e, 0.01)


# ------------------------------------------------------------------ vagoni cisterna
def dome_tank(n, x, r, z0, h, m, e, mat, col="orange"):
    lathe(n, [(0, 0), (r * 0.7, 0), (r, 0.16), (r, h * 0.62)] + [(r * math.cos(t), h * 0.62 + h * 0.38 * math.sin(t)) for t in [k / 8 * PI / 2 for k in range(1, 9)]], (x, 0, z0), mat, e, 56)
    ring(n + "b", (x, 0, z0 + h * 0.55), r * 1.02, 0.08, m[col], e, v=56); ring(n + "i", (x, 0, z0 + h * 0.25), r * 1.02, 0.06, m["iron"], e, v=56)
    z = z0 + h
    ring(n + "f", (x, 0, z + 0.01), r * 0.36, 0.08, m["iron"], e); bolts_ring(n + "q", (x, 0, z + 0.06), r * 0.3, 10, m, e, size=0.045); ring(n + "g", (x, 0, z + 0.07), r * 0.19, 0.08, m["chrome"], e); wheel(n + "w", (x, 0, z + 0.06), m, e, r=0.11)


def fw_a(e, m):
    """cisterna unica carenata"""
    chassis(e, m)
    t = pivot(e, (0, 0, 1.14), (0, PI / 2, 0)); r = 0.62; L = 2.55
    lathe("tk", [(0, -L - 0.4)] + [(r * math.sin(a), -L - 0.4 * math.cos(a)) for a in [k / 8 * PI / 2 for k in range(1, 9)]] + [(r * math.cos(a), L + 0.4 * math.sin(a)) for a in [k / 8 * PI / 2 for k in range(0, 8)]] + [(0, L + 0.4)], (0, 0, 0), m["chrome"], t, 64)
    for k in range(7):
        x = -2.4 + k * 0.8; ring(f"bn{k}", (x, 0, 1.14), r * 1.03, 0.09, m["iron" if k % 3 else "orange"], e, "X", 64)
    h = Hull(lambda x: (1.64, 0.5, 1.66), 4.5)
    for a0, a1 in ((-40, 9), (171, 220)):
        h.strip(f"fa{a0}", [-3.1, 3.1], a0, a1, m["alu"], e, off=0.0, v=20, t=0.05)
    for a0, a1 in ((8, 9.5), (170.5, 172)):
        h.strip(f"fo{a0}", [-3.1, 3.1], a0, a1, m["orange"], e, off=0.02, v=4, t=0.06)
    for s in (-1, 1):
        for k in range(6):
            ec.box(f"fs{s}{k}", (0.7, 0.03, 0.22), (-2.5 + k, s * 0.825, 0.86), m["satin"], e, 0.015)
    ec.box("wk", (4.6, 0.36, 0.04), (0, 0, 1.79), m["graph"], e, 0.006)
    for k in range(24):
        ec.box(f"wg{k}", (0.04, 0.34, 0.03), (-2.25 + k * 0.195, 0, 1.81), m["satin"], e, 0.003)
    for x in (-1.6, 0, 1.6):
        ring(f"mh{x}", (x, 0, 1.84), 0.25, 0.12, m["iron"], e); bolts_ring(f"mb{x}", (x, 0, 1.91), 0.21, 10, m, e, size=0.04); wheel(f"mw{x}", (x, 0, 1.88), m, e, r=0.12)
    for s in (-1, 1):
        tube(f"pp{s}", (-2.5, s * 0.34, 1.74), (2.5, s * 0.34, 1.74), 0.04, m["copper"], e, v=12); lights(e, m, [(s * 3.12, y, 0.7) for y in (-0.5, 0.5)], 0.05, "red")


def fw_b(e, m):
    """tre serbatoi a cupola"""
    chassis(e, m)
    ec.box("bd", (6.0, 1.45, 0.1), (0, 0, 0.64), m["deck"], e, 0.02)
    for k, x in enumerate((-2, 0, 2)):
        dome_tank(f"t{k}", x, 0.76, 0.68, 1.08, m, e, m["plain"] if k != 1 else m["alu"])
    for x in (-1, 1):
        pipe_round(f"cp{x}", [(x - 0.5, 0, 1.5), (x - 0.2, 0, 1.66), (x + 0.2, 0, 1.66), (x + 0.5, 0, 1.5)], 0.075, m, e, bend=0.12, mat=m["copper"]); valve(f"cv{x}", (x, 0, 1.68), m, e, r=0.13)
        for s in (-1, 1):
            jbox(f"jb{x}{s}", (x, s * 0.52, 0.86), m, e, size=(0.36, 0.3, 0.36), mat=m["satin"]); gauge(f"ga{x}{s}", (x, s * 0.7, 0.92), m, e, r=0.09)
    for s in (-1, 1):
        for x in (-3.0, -1, 1, 3.0):
            ec.box(f"po{s}{x}", (0.1, 0.09, 0.8), (x, s * 0.76, 1.04), m["iron"], e, 0.015)
        ec.box(f"rl{s}", (6.1, 0.09, 0.1), (0, s * 0.76, 1.42), m["satin"], e, 0.02)
        for x in (-3.0, 3.0):
            ec.box(f"ro{s}{x}", (0.26, 0.11, 0.12), (x * 0.97, s * 0.76, 1.42), m["orange"], e, 0.015)
        ec.box(f"re{s}", (0.1, 1.6, 0.1), (s * 3.0, 0, 1.42), m["satin"], e, 0.02); lights(e, m, [(s * 3.06, y, 0.72) for y in (-0.5, 0.5)], 0.05, "red")


def fw_c(e, m):
    """due cilindri gemelli"""
    chassis(e, m)
    ec.box("bd", (6.0, 1.5, 0.1), (0, 0, 0.64), m["deck"], e, 0.02)
    for s in (-1, 1):
        t = pivot(e, (0, s * 0.4, 1.12), (0, PI / 2, 0)); r = 0.39; L = 2.45
        lathe(f"tk{s}", [(0, -L - 0.3)] + [(r * math.sin(a), -L - 0.3 * math.cos(a)) for a in [k / 8 * PI / 2 for k in range(1, 9)]] + [(r * math.cos(a), L + 0.3 * math.sin(a)) for a in [k / 8 * PI / 2 for k in range(0, 8)]] + [(0, L + 0.3)], (0, 0, 0), m["plain"], t, 48)
        for k in range(6):
            ring(f"bn{s}{k}", (-2.3 + k * 0.92, s * 0.4, 1.12), r * 1.05, 0.1, m["orange" if k in (0, 5) else "iron"], e, "X", 48)
        ec.box(f"sd{s}", (5.4, 0.1, 0.2), (0, s * 0.72, 0.76), m["satin"], e, 0.02); ec.box(f"lv{s}", (0.66, 0.06, 0.07), (0, s * 0.8, 1.12), m["cyan"], e, 0.01); ec.box(f"lf{s}", (0.76, 0.05, 0.15), (0, s * 0.775, 1.12), m["iron"], e, 0.01)
        lights(e, m, [(s * 3.06, y, 0.72) for y in (-0.5, 0.5)], 0.05, "red")
    tube("mf", (-2.5, 0, 1.5), (2.5, 0, 1.5), 0.08, m["copper"], e)
    for k in range(6):
        x = -2.3 + k * 0.92 + (0.46 if k < 5 else -0.2)
        if k < 5:
            for s in (-1, 1):
                pipe_round(f"br{k}{s}", [(x, 0, 1.52), (x, s * 0.4, 1.58), (x, s * 0.4, 1.44)], 0.045, m, e, bend=0.08, mat=m["chrome"])
            ec.box(f"vb{k}", (0.2, 0.2, 0.2), (x, 0, 1.54), m["iron"], e, 0.02); wheel(f"vw{k}", (x, 0, 1.6), m, e, r=0.12)
    for s in (-1, 1):
        ec.box(f"en{s}", (0.14, 1.5, 0.7), (s * 2.94, 0, 0.98), m["satin"], e, 0.04); ec.box(f"eo{s}", (0.15, 1.51, 0.07), (s * 2.94, 0, 1.16), m["orange"], e, 0.01)


def train(fn, loco=False):
    def build(root, m):
        colors(m)
        tr_a(ground(root, -1, 1.5), m, 8); tr_a(ground(root, 4.25, 0, PI / 2), m, 8)
        fn(ground(root, -1, 1.5), m); fn(ground(root, 4.25, 0, -PI / 2), m)
    build.__doc__ = fn.__doc__
    return build


# ------------------------------------------------------------------ segnali
SC = {"r": ("#ff3524", "#4d1613"), "y": ("#ffc62b", "#4a3a10"), "g": ("#4dff47", "#123f16"), "b": ("#38a8ff", "#12304d")}


def lamp(c, on):
    return emit("son_" + c, SC[c][0], 2.4) if on else rich("soff_" + c, SC[c][1], 0.0, 0.25, seams=False, edge=0.2, cavity=0.3)


def sg_foot(e, m, w=0.6, d=0.6):
    ec.box("pl", (w, d, 0.06), (0, 0, 0.03), m["iron"], e, 0.015)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ring(f"pb{sx}{sy}", (sx * (w / 2 - 0.08), sy * (d / 2 - 0.08), 0.07), 0.035, 0.04, m["steel"], e, v=6)


def sg_a(e, m, st, chain):
    """semaforo a colonna"""
    sg_foot(e, m)
    if not chain:
        ring("pf", (0, 0.1, 0.1), 0.13, 0.1, m["plain"], e, v=24); cyl("pp", 0.06, 0.5, (0, 0.12, 0.3), m["chrome"], e, v=16)
        q = pivot(e, (0, 0.02, 0.62), (math.radians(-30), 0, 0))
        ec.box("bk", (0.4, 0.16, 0.98), (0, 0.04, 0), m["satin"], q, 0.06); ec.box("bf", (0.33, 0.03, 0.9), (0, -0.045, 0), m["graph"], q, 0.02)
        for k, c in enumerate("ryg"):
            z = 0.29 - k * 0.29
            ring(f"rr{k}", (0, -0.06, z), 0.135, 0.04, m["chrome"], q, "Y", 32); ring(f"rl{k}", (0, -0.085, z), 0.115, 0.04, lamp(c, c == st), q, "Y", 32)
        for s in (-1, 1):
            ec.box(f"bo{s}", (0.035, 0.17, 0.6), (s * 0.2, 0.04, 0), m["orange"], q, 0.008)
    else:
        q = pivot(e, (0, 0.02, 0.26), (math.radians(-42), 0, 0))
        ec.box("bb", (0.4, 0.3, 0.2), (0, 0.06, 0.14), m["iron"], e, 0.03); ec.box("bk", (0.54, 0.16, 0.46), (0, 0.04, 0), m["satin"], q, 0.06)
        ring("rr", (0, -0.05, 0), 0.2, 0.05, m["chrome"], q, "Y", 36); ring("rl", (0, -0.075, 0), 0.17, 0.05, lamp(st, True), q, "Y", 36)
        for s in (-1, 1):
            ec.box(f"bo{s}", (0.035, 0.17, 0.3), (s * 0.265, 0.04, 0), m["orange"], q, 0.008)


def sg_b(e, m, st, chain):
    """barre luminose"""
    sg_foot(e, m)
    if not chain:
        prism_x("bd", [(-0.26, 0), (0.24, 0), (0.24, 0.72), (0.1, 0.72)], 0.46, m["satin"], e, (0, 0, 0.06))
        q = pivot(e, (0, -0.085, 0.42), (-math.atan2(0.36, 0.72), 0, 0)); ec.box("fp", (0.38, 0.03, 0.72), (0, -0.01, 0), m["graph"], q, 0.01)
        for k, c in enumerate("ryg"):
            ec.box(f"br{k}", (0.32, 0.04, 0.16), (0, -0.03, 0.22 - k * 0.22), lamp(c, c == st), q, 0.02)
        for s in (-1, 1):
            ec.box(f"ed{s}", (0.04, 0.3, 0.05), (s * 0.23, 0.13, 0.79), m["orange"], e, 0.008)
    else:
        prism_x("bd", [(-0.26, 0), (0.24, 0), (0.24, 0.3), (0.05, 0.3)], 0.56, m["satin"], e, (0, 0, 0.06))
        q = pivot(e, (0, -0.11, 0.22), (-math.atan2(0.31, 0.3), 0, 0)); ec.box("fp", (0.5, 0.03, 0.36), (0, -0.01, 0), m["graph"], q, 0.01)
        for s in (-1, 1):
            ec.box(f"br{s}", (0.2, 0.04, 0.26), (s * 0.12, -0.03, 0), lamp(st, True), q, 0.02); ec.box(f"ed{s}", (0.05, 0.2, 0.05), (s * 0.27, 0.14, 0.36), m["orange"], e, 0.008)


def sg_c(e, m, st, chain):
    """faro ad anelli"""
    sg_foot(e, m)
    lathe("bs", [(0, 0), (0.26, 0), (0.26, 0.08), (0.17, 0.16), (0, 0.16)], (0, 0, 0.06), m["satin"], e, 36); ring("bo", (0, 0, 0.12), 0.27, 0.04, m["orange"], e)
    if not chain:
        cyl("co", 0.1, 0.75, (0, 0, 0.5), m["iron"], e, v=24)
        for k, c in enumerate("gyr"):
            z = 0.34 + k * 0.235
            ring(f"lm{k}", (0, 0, z), 0.19, 0.19, lamp(c, c == st), e, v=32); ring(f"lr{k}", (0, 0, z + 0.115), 0.195, 0.04, m["chrome"], e, v=32)
        lathe("cp", [(0.16, 0), (0.1, 0.04), (0, 0.05)], (0, 0, 0.94), m["iron"], e, 32)
    else:
        sphere("dm", 0.2, (0, 0, 0.24), lamp(st, True), e); ring("dr", (0, 0, 0.26), 0.215, 0.05, m["chrome"], e)


def signals(fn):
    def build(root, m):
        colors(m)
        for k, c in enumerate("gyr"):
            fn(ground(root, -1.5 + 1.5 * k, -0.75), m, c, False)
        for k, c in enumerate("rygb"):
            fn(ground(root, -2.25 + 1.5 * k, 1.25), m, c, True)
    build.__doc__ = fn.__doc__
    return build


# ------------------------------------------------------------------ fermata 2x2 (binario a ovest)
def st_base(root, m):
    colors(m); tr_a(ground(root, -2, 0, PI / 2), m, 10)
    deck(root, m, 2, 2); dress(root, m, 2, 2)
    q = ground(root, 0, 0)
    for k in range(3):                                                        # sensori a bordo trave
        ec.box(f"se{k}", (0.22, 0.34, 0.16), (-1.2, -0.7 + k * 0.7, 0.1), m["satin"], q, 0.02); ring(f"sl{k}", (-1.28, -0.7 + k * 0.7, 0.2), 0.05, 0.04, m["cyan"], q, v=14)
        cable(f"sc{k}", [(-1.1, -0.7 + k * 0.7, 0.08), (-0.9, -0.7 + k * 0.7, 0.08)], m, q, 0.025)
    return q


def st_a(root, m):
    """portale a mensola"""
    q = st_base(root, m)
    ring("b0", (0.2, 0.2, 0.14), 0.42, 0.16, m["satin"], q); bolts_ring("bb", (0.2, 0.2, 0.23), 0.36, 12, m, q, size=0.05)
    lattice("la", 0.2, 0.2, 0.2, 2.7, 0.42, m, q, mat=m["satin"], n=5)
    ec.box("hd", (0.6, 0.6, 0.34), (0.2, 0.2, 2.8), m["iron"], q, 0.04); ec.box("ho", (0.62, 0.62, 0.07), (0.2, 0.2, 2.92), m["red_p"], q, 0.012)
    ec.box("ar", (2.5, 0.28, 0.22), (-1.1, 0.2, 2.8), m["satin"], q, 0.03)
    for k in range(7):
        ec.box(f"an{k}", (0.12, 0.3, 0.14), (-2.15 + k * 0.32, 0.2, 2.8), m["iron"], q, 0.02)
    ec.box("pn", (1.5, 0.12, 0.55), (-1.5, 0.02, 2.55), m["iron"], q, 0.03); ec.box("pr", (1.4, 0.04, 0.42), (-1.5, -0.05, 2.55), m["red_p"], q, 0.01); glyph("gl", "STOP", (-1.5, -0.08, 2.55), 0.42, m["lit"], q, rot=(PI / 2, 0, 0))
    cabinet("cb", -0.4, -0.75, 0.06, 0.6, 0.3, 0.5, m, q); jbox("jb", (0.65, -0.5, 0.28), m, q, size=(0.4, 0.34, 0.4), mat=m["alu"])
    greeble("gr", -0.75, 0.75, -1.0, 1.15, m, root, off(circles=[(0.2, 0.28, 0.62)], rects=[(-0.8, 0.0, -1.4, -0.75), (0.4, 0.9, -1.1, -0.4)]), 5, 0.36)
    for s in (-1, 1):
        pipe_round(f"ca{s}", [(0.2 + s * 0.1, -0.1, 0.1), (0.2 + s * 0.1, -0.1, 0.5), (0.2 + s * 0.1, 0.02, 2.6)], 0.03, m, q, bend=0.05, mat=m["copper"])


def st_b(root, m):
    """totem con tabellone"""
    q = st_base(root, m)
    ec.box("bs", (1.3, 0.8, 0.2), (0, 0.15, 0.14), m["iron"], q, 0.04)
    ec.box("bd", (0.95, 0.36, 2.1), (0, 0.2, 1.2), m["satin"], q, 0.05)
    for s in (-1, 1):
        ec.box(f"ed{s}", (0.1, 0.42, 2.14), (s * 0.48, 0.2, 1.2), m["red_p"], q, 0.02)
    ec.box("sf", (0.8, 0.04, 0.9), (0, 0.01, 1.65), m["iron"], q, 0.015); ec.box("ss", (0.72, 0.04, 0.82), (0, -0.005, 1.65), m["hmi"], q, 0.005); glyph("gl", "P", (0, -0.035, 1.66), 0.85, m["lit"], q, rot=(PI / 2, 0, 0))
    for k in range(4):
        ec.box(f"sl{k}", (0.7, 0.03, 0.06), (0, 0.0, 1.04 - k * 0.12), m["cyan" if k < 2 else "graph"], q, 0.005)
    grille("gr", (0, 0.0, 0.48), 0.7, 0.3, m, q, slats=4)
    ec.box("tp", (1.1, 0.5, 0.08), (0, 0.2, 2.3), m["plain"], q, 0.02)
    ring("bl", (0, 0.2, 2.38), 0.14, 0.1, m["iron"], q); cyl("bm", 0.11, 0.18, (0, 0.2, 2.5), m["red"], q, v=24); ring("bc", (0, 0.2, 2.61), 0.13, 0.04, m["chrome"], q)
    manifold("mf", -0.2, -1.0, 0.9, m, root, 3); jbox("jb", (0.65, -0.65, 0.26), m, q, size=(0.36, 0.4, 0.36), mat=m["alu"]); cabinet("cb", -0.6, -0.2, 0.06, 0.34, 0.3, 0.5, m, q)


def st_c(root, m):
    """banchina con pensilina"""
    q = st_base(root, m)
    ec.box("pf", (1.8, 1.8, 0.26), (0, 0, 0.16), m["satin"], q, 0.03); ec.box("pt", (1.7, 1.7, 0.03), (0, 0, 0.3), m["iron"], q, 0.006); ec.box("ph", (0.14, 1.7, 0.035), (-0.78, 0, 0.3), m["hzb"], q, 0.004)
    for j in range(8):
        ec.box(f"pg{j}", (1.4, 0.05, 0.02), (0.08, -0.75 + j * 0.21, 0.32), m["graph"], q, 0.003)
    for y in (-0.62, 0.62):
        ec.box(f"po{y}", (0.14, 0.14, 1.75), (0.62, y, 1.15), m["satin"], q, 0.02); ring(f"pb{y}", (0.62, y, 0.34), 0.16, 0.08, m["iron"], q, v=24)
        prism(f"br{y}", [(0, 0), (-1.1, 0.34), (-1.1, 0.42), (0, 0.22)], 0.09, m["iron"], q, (0.62, y, 1.72))
    r = pivot(q, (-0.05, 0, 2.12), (0, math.radians(13), 0))
    ec.box("rf", (1.8, 1.75, 0.06), (0, 0, 0), m["satin"], r, 0.02); ec.box("re", (0.1, 1.77, 0.1), (-0.88, 0, 0), m["red_p"], r, 0.015)
    for k in range(6):
        ec.box(f"rg{k}", (1.6, 0.2, 0.03), (0.04, -0.7 + k * 0.28, 0.04), m["clear" if k % 2 else "alu"], r, 0.01)
    ec.box("rl", (0.05, 1.6, 0.03), (-0.9, 0, -0.06), m["warm"], r, 0.005)
    ec.box("ms", (0.14, 0.14, 0.9), (0.62, 0, 2.3), m["iron"], q, 0.02); ec.box("sg", (0.62, 0.12, 0.42), (0.5, 0, 2.75), m["red_p"], q, 0.03); glyph("gl", "T", (0.5, -0.07, 2.75), 0.42, m["lit"], q, rot=(PI / 2, 0, 0))
    ec.box("bn", (0.26, 0.9, 0.06), (0.4, 0.0, 0.6), m["orange"], q, 0.02); cabinet("cb", 0.1, -0.72, 0.3, 0.5, 0.22, 0.45, m, q)


V = {
    "rails": ([("A", rails(tr_a)), ("B", rails(tr_b)), ("C", rails(tr_c))], (10, 8), (0.2, 0), 0.0),
    "rail-signals": ([(k, signals(f)) for k, f in zip("ABC", (sg_a, sg_b, sg_c))], (8, 6), (0.2, -0.2), 0.0),
    "train-stop": ([("A", st_a), ("B", st_b), ("C", st_c)], (9, 11), (0.4, -0.4), 0.0),
    "locomotive": ([(k, train(f)) for k, f in zip("ABC", (lo_a, lo_b, lo_c))], (13, 11), (0.4, -0.2), 0.0),
    "cargo-wagon": ([(k, train(f)) for k, f in zip("ABC", (cw_a, cw_b, cw_c))], (13, 11), (0.4, -0.2), 0.0),
    "fluid-wagon": ([(k, train(f)) for k, f in zip("ABC", (fw_a, fw_b, fw_c))], (13, 11), (0.4, -0.2), 0.0),
}
if __name__ == "__main__":
    vs, fr, sh, bh = V[ENT]
    run_metal(OUT, ENT, vs, fr, sh, bh, samples=int(os.environ.get("S", 64)))
