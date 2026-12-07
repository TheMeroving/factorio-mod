"""Razzo in partenza e capsula in arrivo.  blender -b -P razzi.py -- OUT rocket

Ogni proposta mostra il razzo con la capsula agganciata, la capsula chiusa (in volo) e aperta (in arrivo).
Ingombri del gioco base: razzo 4,8 x 11,7 caselle sullo schermo, capsula 1,2 x 2,7."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit2 import *  # noqa

OUT, ENT = (sys.argv[sys.argv.index("--") + 1:] + ["", ""])[:2]
FRONT = -PI / 2                                     # lato verso la camera


def plate(n, r, z, h, a, w, mat, e, t=0.035, x=0.0, y=0.0, r1=None):
    """Piastra curva appoggiata a un fusto di raggio r (r1 in alto), centrata sull'angolo a, larga w."""
    q, r1 = w / r / 2, r if r1 is None else r1
    return lathe(n, [(r - 0.02, 0), (r + t, 0), (r1 + t, h), (r1 - 0.02, h)], (x, y, z), mat, e, max(6, int(w / 0.06)), closed=True, a0=a - q, a1=a + q)


def bell(n, x, y, z, r, h, m, e, mat=None, ribs=4, throat=0.42):
    """Ugello a campana: gola in alto a quota z, bocca di raggio r a z - h."""
    pr = [(r * (throat + (1 - throat) * t ** 0.6), -h * t) for t in (0, 0.12, 0.3, 0.55, 0.8, 1.0)]
    lathe(n, pr[::-1], (x, y, z), mat or m["copper"], e, 48)
    lathe(n + "_i", [(r * 0.96, -h + 0.01), (r * 0.5, -h * 0.3), (0, -h * 0.3)], (x, y, z), m["black"], e, 32)
    for k in range(ribs):
        t = (k + 1) / ribs
        torus(f"{n}_t{k}", r * (throat + (1 - throat) * t ** 0.6) + 0.01, 0.022 + 0.016 * (k == ribs - 1), (x, y, z - h * t), m["plain"], e)
    cyl(n + "_h", r * 0.5, 0.2, (x, y, z + 0.08), m["iron"], e, v=24)


def weld(n, r, zs, m, e, x=0.0, y=0.0, mat="plain", k=0.018):
    for i, z in enumerate(zs):
        torus(f"{n}{i}", r + 0.004, k, (x, y, z), m[mat], e)


def raceway(n, r, a, z0, z1, m, e, w=0.16, mat="iron", x=0.0, y=0.0):
    """Canalina verticale con fascette."""
    px, py = x + math.cos(a) * (r + 0.04), y + math.sin(a) * (r + 0.04)
    ec.box(n, (0.12, w, z1 - z0), (px, py, (z0 + z1) / 2), m[mat], e, 0.02, rotation=(0, 0, a))
    c = max(2, int((z1 - z0) / 0.55))
    for k in range(c + 1):
        ec.box(f"{n}{k}", (0.15, w + 0.08, 0.05), (px, py, z0 + (z1 - z0) * k / c), m["plain"], e, 0.008, rotation=(0, 0, a))


def rcs(n, r, a, z, m, e, x=0.0, y=0.0):
    """Blocchetto di motorini d'assetto."""
    p = pivot(e, (x + math.cos(a) * r, y + math.sin(a) * r, z), (0, 0, a))
    ec.box(n, (0.16, 0.24, 0.24), (0.06, 0, 0), m["alu"], p, 0.03)
    for q in (-1, 1):
        cyl(f"{n}y{q}", 0.05, 0.1, (0.08, q * 0.15, 0), m["iron"], p, "Y", v=14); cyl(f"{n}z{q}", 0.05, 0.1, (0.08, 0, q * 0.15), m["iron"], p, v=14)


def bay(n, r, z, h, m, e, k=22, x=0.0, y=0.0):
    """Vano tecnico aperto tutto attorno: fondo scuro, bombole, montanti, collettori."""
    tube_wall(n + "_d", (x, y, z), r - 0.02, r + 0.015, h, m["black"], e, v=96)
    for zz in (z, z + h):
        torus(f"{n}_t{zz:.2f}", r + 0.06, 0.07, (x, y, zz), m["plain"], e)
    for q in (0.3, 0.72):
        torus(f"{n}_c{q}", r + 0.04, 0.03, (x, y, z + h * q), m["copper"], e)
    for i in range(k):
        a = 2 * PI * i / k
        px, py = x + math.cos(a) * (r + 0.05), y + math.sin(a) * (r + 0.05)
        if i % 3 == 0:
            ec.box(f"{n}m{i}", (0.16, 0.09, h), (px, py, z + h / 2), m["satin"], e, 0.01, rotation=(0, 0, a))
        else:
            cyl(f"{n}b{i}", min(0.15, 1.9 * r / k), h * 0.6, (px, py, z + h * 0.5), (m["chrome"], m["white"], m["orange"], m["alu"])[(i * 5) % 7 % 4] if i % 5 else m["copper"], e, v=18, bevel=0.05)


def conduits(n, r, a, z0, z1, m, e, k=3, x=0.0, y=0.0, mats=("copper", "chrome", "iron")):
    """Fascio di tubi verticali con selle e flange."""
    for i in range(k):
        b = a + (i - (k - 1) / 2) * 0.13 / r
        px, py = x + math.cos(b) * (r + 0.07), y + math.sin(b) * (r + 0.07)
        tube(f"{n}{i}", (px, py, z0 + 0.12 * i), (px, py, z1 - 0.16 * i), 0.045, m[mats[i % len(mats)]], e, v=12)
        cyl(f"{n}f{i}", 0.07, 0.06, (px, py, z0 + (z1 - z0) * (0.3 + 0.17 * i)), m["plain"], e, v=14)
        sphere(f"{n}e{i}", 0.07, (px, py, z1 - 0.16 * i), m["iron"], e)
    c = max(2, int((z1 - z0) / 0.7))
    for j in range(c):
        plate(f"{n}s{j}", r, z0 + 0.2 + (z1 - z0 - 0.5) * j / (c - 1), 0.06, a, 0.13 * k + 0.12, m["iron"], e, 0.13, x, y)


def leg(n, r, a, z, L, spread, m, e, mat="alu"):
    """Zampa: aperta scende verso l'esterno, chiusa sta aderente al fusto (spread = 0)."""
    p = pivot(e, (math.cos(a) * r, math.sin(a) * r, z), (0, 0, a))
    x1, z1 = math.sin(spread) * L, -math.cos(spread) * L
    tube(n + "a", (0.04, 0, 0), (0.04 + x1, 0, z1), 0.045, m[mat], p, v=12)
    tube(n + "b", (0.04 + x1 * 0.45, 0, z1 * 0.45), (0.04 + x1, 0, z1), 0.03, m["chrome"], p, v=12)
    tube(n + "c", (0.0, 0, -L * 0.5), (0.04 + x1 * 0.6, 0, z1 * 0.6), 0.025, m["iron"], p, v=10)
    cyl(n + "f", 0.12 if spread else 0.07, 0.05, (0.04 + x1, 0, z1), m["iron"], p, v=20)


# ---------------------------------------------------------------- capsule (base a z = 0, alte 2,5, larghe 1,2)
def pod_a(e, m, op=0.0):
    """Cono troncato con scudo termico e quattro zampe."""
    bell("pn", 0, 0, 0.3, 0.3, 0.34, m, e, ribs=3)
    lathe("ps", [(0, 0.22), (0.5, 0.24), (0.6, 0.36), (0.6, 0.46), (0, 0.46)], (0, 0, 0), m["graph"], e, 48)
    lathe("pb", [(0, 0.46), (0.58, 0.46), (0.58, 1.25), (0.34, 2.08), (0, 2.08)], (0, 0, 0), m["satin"], e, 64)
    weld("pw", 0.58, (0.5, 0.86, 1.25), m, e)
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 8
        plate(f"pp{k}", 0.58, 0.93, 0.27, a, 0.34, m["alu"] if k % 2 else m["iron"], e, 0.025)
        plate(f"pq{k}", 0.58, 0.56, 0.24, a, 0.34, m["iron"] if k % 2 else m["plain"], e, 0.025)
    plate("po", 0.585, 1.17, 0.07, 0, 2 * PI * 0.58 * 0.999, m["orange"], e, 0.02)
    for a in (FRONT - 0.62, FRONT, FRONT + 0.62):          # oblo
        x, y = math.cos(a) * 0.49, math.sin(a) * 0.49
        p = pivot(e, (x, y, 1.56), (0, math.radians(74), a))
        p.rotation_euler = (0, math.radians(74), a)
        cyl(f"pg{a:.1f}", 0.12, 0.07, (0, 0, 0), m["chrome"], p, v=24); cyl(f"pl{a:.1f}", 0.085, 0.09, (0, 0, 0), m["cyan"], p, v=24)
    lathe("pt", [(0, 0), (0.36, 0), (0.36, 0.1), (0.27, 0.16), (0.27, 0.28), (0.18, 0.36), (0, 0.36)], (0, 0, 2.06), m["iron"], e, 40)
    ring("ptr", (0, 0, 2.43), 0.13, 0.04, m["chrome"], e, v=24); bolts_ring("pbt", (0, 0, 2.18), 0.315, 12, m, e, size=0.03)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        rcs(f"pr{k}", 0.56, a, 1.06, m, e); leg(f"pz{k}", 0.6, a, 0.8, 0.82 if op else 0.5, 0.75 * op, m, e)


def ease(t, a, b):
    t = min(1.0, max(0.0, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def pod_b(e, m, op=0.0, lg=0.0):
    """Modulo cilindrico. op: pannelli solari ripiegati (0) o stesi (1); lg: zampe chiuse (0) o aperte (1)."""
    sol = rich("m_solar", "#2c5f9c", 0.55, 0.22, seams=False, edge=0.2, cavity=0.3)
    bell("pn", 0, 0, 0.34, 0.27, 0.36, m, e, ribs=3)
    lathe("ps", [(0, 0.3), (0.36, 0.3), (0.5, 0.5), (0, 0.5)], (0, 0, 0), m["iron"], e, 40)
    cyl("pb", 0.48, 1.2, (0, 0, 1.1), m["satin"], e, v=64)
    for k in range(6):
        torus(f"pv{k}", 0.485, 0.035, (0, 0, 0.62 + k * 0.1), m["plain"] if k % 2 else m["copper"], e)
    plate("po", 0.485, 1.2, 0.09, 0, 2 * PI * 0.484, m["orange"], e, 0.02)
    for k in range(8):
        a = 2 * PI * k / 8
        plate(f"pp{k}", 0.48, 1.34, 0.3, a, 0.28, m["alu"] if k % 2 else m["white"], e, 0.03)
    lathe("pd", [(0, 0), (0.5, 0), (0.5, 0.06), (0.43, 0.24), (0.28, 0.42), (0, 0.5)], (0, 0, 1.7), m["chrome"], e, 56)
    ring("pdr", (0, 0, 2.2), 0.17, 0.08, m["iron"], e, v=24); ring("pdo", (0, 0, 2.26), 0.1, 0.05, m["orange"], e, v=20)
    bolts_ring("pbb", (0, 0, 1.77), 0.47, 18, m, e, size=0.03)
    tube("an", (0.2, 0.1, 2.0), (0.2 + 0.2 * op, 0.1, 2.55), 0.015, m["plain"], e, v=8); sphere("ar", 0.035, (0.2 + 0.2 * op, 0.1, 2.56), m["red"], e)
    for k, a in enumerate((PI + 0.12, -0.12, PI / 2, FRONT)):
        p = pivot(e, (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.0), (0, 0, a))
        if k > 1:
            rcs(f"pr{k}", 0.48, a, 0.95 if k == 3 else 1.1, m, e)
            continue
        out, L, W = 0.05 + 0.17 * ease(op, 0.0, 0.25), 0.6, 0.46
        cyl(f"ph{k}", 0.05, 0.36, (0.04, 0, 1.5), m["chrome"], p, "Y", v=14)
        tube(f"pa{k}", (0, 0, 1.5), (out, 0, 1.5), 0.04, m["plain"], p, v=10)
        q = pivot(p, (out, 0, 1.5), (math.radians(38) * (1 if k else -1) * ease(op, 0.7, 1.0), 0, 0))
        q = pivot(q, (0, 0, 0), (0, PI / 2 * (1 - ease(op, 0.15, 0.65)), 0))           # pende lungo il fusto, poi si alza
        for j in range(2):
            if j:                                                   # il secondo e ripiegato sul primo
                q = pivot(q, (L + 0.02, 0, 0.025), (0, -PI * (1 - ease(op, 0.45, 0.9)), 0))
                cyl(f"pj{k}", 0.025, W, (0, 0, 0), m["chrome"], q, "Y", v=10)
            ec.box(f"pf{k}{j}", (L - 0.02, W, 0.03), (L / 2, 0, 0), m["plain"], q, 0.008)
            ec.box(f"pg{k}{j}", (L - 0.14, 0.05, 0.03), (L / 2, 0, -0.02), m["iron"], q, 0.005)
            for u in range(3):
                for v in range(2):
                    ec.box(f"pc{k}{j}{u}{v}", (0.165, 0.19, 0.012), (0.11 + u * 0.188, -0.104 + v * 0.208, 0.016), sol, q, 0)
    for k in range(4):
        leg(f"lg{k}", 0.49, PI / 4 + k * PI / 2, 0.74, 0.8 if lg else 0.6, 0.62 * lg, m, e)


def pod_c(e, m, op=0.0):
    """Container ottagonale con quattro propulsori agli angoli."""
    lathe("ps", [(0, 0.34), (0.5, 0.34), (0.56, 0.46), (0, 0.46)], (0, 0, 0), m["iron"], e, 8, phase=PI / 8)
    lathe("pb", [(0, 0.46), (0.54, 0.46), (0.54, 1.86), (0, 1.86)], (0, 0, 0), m["satin"], e, 8, phase=PI / 8)
    r = 0.54 * math.cos(PI / 8)
    for k in range(8):
        a = k * PI / 4
        p = pivot(e, (math.cos(a) * r, math.sin(a) * r, 0), (0, 0, a))
        big = k % 2 == 0
        for j in range(3):
            ec.box(f"pp{k}{j}", (0.05, 0.3, 0.36), (0.01, 0, 0.72 + j * 0.43), (m["alu"], m["iron"], m["alu"])[j] if big else (m["iron"], m["plain"], m["iron"])[j], p, 0.02)
            for u in (-0.08, 0.0, 0.08):
                ec.box(f"pu{k}{j}{u}", (0.03, 0.03, 0.28), (0.045, u, 0.72 + j * 0.43), m["plain"], p, 0.005)
    for z in (0.5, 0.94, 1.37, 1.82):
        lathe(f"pz{z}", [(0.5, 0), (0.585, 0), (0.585, 0.06), (0.5, 0.06)], (0, 0, z - 0.03), m["orange"] if z == 1.37 else m["plain"], e, 8, closed=True, phase=PI / 8)
    lathe("pt", [(0, 0), (0.52, 0), (0.4, 0.16), (0, 0.16)], (0, 0, 1.86), m["iron"], e, 8, phase=PI / 8)
    ring("pth", (0, 0, 2.05), 0.24, 0.08, m["chrome"], e, v=32); ring("pto", (0, 0, 2.11), 0.14, 0.05, m["orange"], e, v=24)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        s = 0.54 + 0.3 * op
        p = pivot(e, (math.cos(a) * s, math.sin(a) * s, 0), (0, 0, a))
        tube(f"pa{k}", (-0.1 - 0.3 * op, 0, 1.2), (0.06, 0, 1.2), 0.05, m["chrome"], p, v=12)
        tube(f"pA{k}", (-0.1 - 0.3 * op, 0, 0.7), (0.06, 0, 0.7), 0.05, m["chrome"], p, v=12)
        cyl(f"pc{k}", 0.115, 0.95, (0.06, 0, 0.98), m["plain"], p, v=24)
        sphere(f"pd{k}", 0.115, (0.06, 0, 1.45), m["white"], p)
        weld(f"pw{k}", 0.115, (0.62, 0.98, 1.34), m, p, x=0.06, mat="iron", k=0.02)
        bell(f"pn{k}", 0.06, 0, 0.5, 0.14, 0.3, m, p, ribs=2)


# ---------------------------------------------------------------- razzi (base a z = 0, capsula agganciata in cima)
def rk_a(e, m):
    R, z0, z1 = 1.55, 0.95, 8.3
    for k in range(3):
        a = FRONT + k * 2 * PI / 3
        bell(f"n{k}", math.cos(a) * 0.72, math.sin(a) * 0.72, 1.0, 0.6, 0.95, m, e, ribs=5)
    lathe("sk", [(0, 0), (R + 0.06, 0), (R + 0.06, 0.55), (R, 0.7), (0, 0.7)], (0, 0, z0 - 0.2), m["iron"], e, 96)
    cyl("bd", R, z1 - z0, (0, 0, (z0 + z1) / 2), m["satin"], e, v=128, bevel=0)
    weld("w", R, [z0 + 0.7 + k * 0.62 for k in range(11)], m, e)
    for j, (z, h, n) in enumerate(((1.75, 0.5, 18), (3.6, 0.52, 18), (6.1, 0.5, 18))):
        for k in range(n):
            if (k * 7 + j * 3) % 5:
                plate(f"pp{j}{k}", R, z, h, 2 * PI * k / n, 0.46, (m["alu"], m["iron"], m["plain"])[(k + j) % 3], e, 0.03)
    plate("ob", R, 5.45, 0.28, 0, 2 * PI * R * 0.9999, m["orange"], e, 0.02)
    plate("wb", R, 5.8, 0.08, 0, 2 * PI * R * 0.9999, m["white"], e, 0.02)
    bolts_ring("b1", (0, 0, z0 + 0.4), R + 0.07, 48, m, e, size=0.06)
    pr = [(R, 0), (R * 0.97, 0.6), (R * 0.88, 1.25), (R * 0.72, 1.85), (0.82, 2.25), (0.74, 2.3), (0, 2.3)]
    lathe("no", pr, (0, 0, z1), m["alu"], e, 96)
    for k in range(12):                                              # costole dell'ogiva
        a = 2 * PI * k / 12 + PI / 12
        for j in range(4):
            (r0, h0), (r1, h1) = pr[j], pr[j + 1]
            tube(f"nr{k}{j}", (math.cos(a) * r0, math.sin(a) * r0, z1 + h0), (math.cos(a) * r1, math.sin(a) * r1, z1 + h1), 0.03, m["plain"], e, v=8)
    weld("nw", R * 0.97, (z1 + 0.6,), m, e); weld("nx", R * 0.88, (z1 + 1.25,), m, e)
    tube_wall("cr", (0, 0, z1 + 2.2), 0.62, 0.84, 0.22, m["iron"], e); bolts_ring("cb", (0, 0, z1 + 2.43), 0.73, 20, m, e, size=0.05)
    for k in range(4):                                               # pinne a delta e prese d'assetto
        a = PI / 4 + k * PI / 2
        p = pivot(e, (math.cos(a) * R, math.sin(a) * R, 0), (0, 0, a))
        prism(f"f{k}", [(-0.05, 0.75), (0.72, 0.45), (0.72, 1.25), (-0.05, 3.3)], 0.12, m["plain"], p)
        prism(f"fo{k}", [(0.5, 0.52), (0.75, 0.42), (0.75, 1.3), (0.5, 1.84)], 0.14, m["orange"], p)
        for j in range(4):
            ec.box(f"fr{k}{j}", (0.42 - j * 0.07, 0.17, 0.04), (0.2 - j * 0.035, 0, 1.0 + j * 0.4), m["iron"], p, 0.008)
        prism(f"g{k}", [(-0.05, 8.0), (0.42, 8.05), (0.42, 8.5), (-0.1, 9.0)], 0.1, m["iron"], p)
        rcs(f"rc{k}", R, a + 0.5, 7.7, m, e)
    bay("by", R, 4.35, 0.85, m, e, 33)
    for j, a in enumerate((FRONT - 1.05, FRONT + 0.62, FRONT - 0.28)):
        conduits(f"cd{j}", R, a, (1.6, 1.5, 5.95)[j], (4.2, 4.2, 8.2)[j], m, e, 4 if j < 2 else 3)
    for k in range(10):                                              # pompe e attacchi sopra la gonna
        a = 2 * PI * k / 10 + 0.1
        x, y = math.cos(a) * (R + 0.1), math.sin(a) * (R + 0.1)
        cyl(f"pu{k}", 0.13, 0.3, (x, y, 1.62), m["chrome"] if k % 2 else m["iron"], e, v=20); sphere(f"pk{k}", 0.13, (x, y, 1.8), m["plain"], e)
    torus("pm", R + 0.1, 0.05, (0, 0, 1.45), m["copper"], e)
    for k in range(12):                                              # piastre dell'ogiva
        a = 2 * PI * k / 12
        if k % 3 != 1:
            plate(f"np{k}", R * 0.965, 8.98, 0.42, a, 0.5, m["iron"] if k % 2 else m["plain"], e, 0.03, r1=R * 0.895)
        plate(f"nq{k}", R, 8.38, 0.4, a, 0.52, m["plain"] if k % 2 else m["iron"], e, 0.03, r1=R * 0.98)
    raceway("rw1", R, FRONT - 0.62, 1.6, 8.1, m, e); raceway("rw2", R, FRONT + 0.95, 1.6, 6.9, m, e, 0.22, "plain")
    plate("dr", R, 7.0, 0.85, FRONT + 0.2, 0.75, m["iron"], e, 0.05); plate("dr2", R + 0.05, 7.08, 0.69, FRONT + 0.2, 0.6, m["alu"], e, 0.02)
    ladder("ld", 0.28, -R - 0.06, 1.9, 4.2, m, e)
    pod_a(pivot(e, (0, 0, z1 + 2.2)), m)


def rk_b(e, m):
    R, z1 = 1.05, 9.5
    bell("n", 0, 0, 1.15, 0.72, 1.1, m, e, ribs=6)
    cyl("bd", R, z1 - 1.1, (0, 0, (z1 + 1.1) / 2), m["satin"], e, v=96, bevel=0)
    weld("w", R, [1.5 + k * 0.6 for k in range(14)], m, e)
    bay("by", R, 8.65, 0.6, m, e, 24)
    for k in range(14):
        plate(f"pc{k}", R, 7.3, 0.75, 2 * PI * k / 14, 0.38, (m["alu"], m["plain"], m["iron"])[k % 3], e, 0.03)
    plate("ob", R, 8.2, 0.26, 0, 2 * PI * R * 0.9999, m["orange"], e, 0.025)
    for k in range(4):                                               # quattro booster
        a = PI / 4 + k * PI / 2
        x, y, r = math.cos(a) * (R + 0.62), math.sin(a) * (R + 0.62), 0.64
        bell(f"bn{k}", x, y, 0.95, 0.5, 0.9, m, e, ribs=4)
        lathe(f"bk{k}", [(0, 0), (r + 0.05, 0), (r + 0.05, 0.5), (r, 0.6), (0, 0.6)], (x, y, 0.85), m["iron"], e, 48)
        cyl(f"bb{k}", r, 4.9, (x, y, 3.85), m["alu"] if k % 2 else m["satin"], e, v=64, bevel=0)
        weld(f"bw{k}", r, [1.7 + j * 0.55 for j in range(9)], m, e, x, y)
        lathe(f"bc{k}", [(r, 0), (r * 0.93, 0.3), (r * 0.66, 0.85), (r * 0.3, 1.25), (0, 1.35)], (x, y, 6.3), m["white"], e, 56)
        plate(f"bo{k}", r, 5.95, 0.2, 0, 2 * PI * r * 0.9999, m["orange"], e, 0.025, x, y); weld(f"bx{k}", r * 0.93, (6.6,), m, e, x, y, "iron")
        bolts_ring(f"bt{k}", (x, y, 1.2), r + 0.06, 22, m, e, size=0.055)
        for j, z in enumerate((2.2, 5.3)):                           # collari di aggancio
            tube_wall(f"bj{k}{j}", (x, y, z), r, r + 0.08, 0.24, m["iron"], e)
            tube(f"bl{k}{j}", (math.cos(a) * R * 0.9, math.sin(a) * R * 0.9, z + 0.45), (x, y, z + 0.12), 0.08, m["chrome"], e, v=14)
        for j in range(8):
            b = 2 * PI * j / 8 + 0.2
            plate(f"bp{k}{j}", r, 3.1 + 0.55 * (j % 3), 0.48, b, 0.34, (m["iron"], m["plain"])[j % 2], e, 0.03, x, y)
        bay(f"bv{k}", r, 4.75, 0.5, m, e, 15, x, y)
        conduits(f"bq{k}", r, FRONT + (-0.35 if x < 0 else 0.35), 1.7, 4.6, m, e, 3, x, y)
        for j in range(8):                                           # ogiva del booster: spicchi e motorini di distacco
            b = 2 * PI * j / 8 + PI / 8
            tube(f"bz{k}{j}", (x + math.cos(b) * r * 0.93, y + math.sin(b) * r * 0.93, 6.6), (x + math.cos(b) * r * 0.66, y + math.sin(b) * r * 0.66, 7.15), 0.02, m["plain"], e, v=8)
        ring(f"by{k}", (x, y, 7.63), 0.12, 0.1, m["iron"], e, v=20); torus(f"bu{k}", r * 0.66, 0.03, (x, y, 7.15), m["plain"], e)
        rcs(f"bs{k}", r * 0.9, FRONT, 6.72, m, e, x, y)
        raceway(f"br{k}", r, FRONT + (0.5 if x < 0 else -0.5), 1.6, 5.9, m, e, 0.12, "iron", x, y)
    for s in (-1, 1):                                                # condotte davanti, fra i booster
        tube(f"fl{s}", (s * 0.2, -R - 0.12, 1.4), (s * 0.2, -R - 0.12, 7.0), 0.1, m["copper"] if s < 0 else m["chrome"], e, v=20)
        for j in range(9):
            cyl(f"ff{s}{j}", 0.135, 0.06, (s * 0.2, -R - 0.12, 1.7 + j * 0.63), m["iron"], e, v=20)
    n = 12                                                           # interstadio a traliccio
    cyl("ic", 0.62, 0.9, (0, 0, z1 + 0.45), m["iron"], e, v=40)
    for k in range(n):
        P = lambda i, r, z: (math.cos(2 * PI * i / n) * r, math.sin(2 * PI * i / n) * r, z)
        tube(f"i1{k}", P(k, R - 0.04, z1), P(k + 0.5, 0.82, z1 + 0.9), 0.04, m["plain"], e, v=8); tube(f"i2{k}", P(k + 1, R - 0.04, z1), P(k + 0.5, 0.82, z1 + 0.9), 0.04, m["plain"], e, v=8)
    tube_wall("it", (0, 0, z1 - 0.05), R - 0.12, R + 0.05, 0.14, m["plain"], e)
    tube_wall("ia", (0, 0, z1 + 0.85), 0.5, 0.88, 0.2, m["iron"], e); bolts_ring("ib", (0, 0, z1 + 1.06), 0.76, 20, m, e, size=0.05)
    for k in range(4):                                               # ganasce che tengono la capsula
        a = PI / 4 + k * PI / 2
        p = pivot(e, (math.cos(a) * 0.72, math.sin(a) * 0.72, z1 + 1.0), (0, 0, a))
        prism(f"j{k}", [(-0.08, 0), (0.14, 0), (0.06, 0.95), (-0.14, 1.05)], 0.2, m["orange"], p); tube(f"k{k}", (0.2, 0, -0.1), (0.04, 0, 0.7), 0.05, m["chrome"], p, v=12)
    pod_b(pivot(e, (0, 0, z1 + 0.95)), m)


def rk_c(e, m):
    R, n = 1.6, 8
    P = lambda i, r, z: (math.cos(2 * PI * (i + 0.5) / n) * r, math.sin(2 * PI * (i + 0.5) / n) * r, z)
    for k in range(8):
        a = 2 * PI * (k + 0.5) / 8
        bell(f"n{k}", math.cos(a) * 1.08, math.sin(a) * 1.08, 0.95, 0.4, 0.8, m, e, ribs=3)
    lathe("hs", [(0, 0), (R, 0), (R + 0.1, 0.2), (R + 0.1, 0.75), (R, 0.9), (0, 0.9)], (0, 0, 0.85), m["iron"], e, 8, phase=PI / 8)
    cyl("core", 0.6, 8.2, (0, 0, 5.5), m["graph"], e, v=40)
    tiers = ((1.75, 4.05), (4.05, 6.35), (6.35, 8.65))
    for j, (a0, a1) in enumerate(tiers):                             # tre piani: serbatoi, casse, serbatoi
        for k in range(n):
            a = 2 * PI * k / n
            x, y = math.cos(a) * 1.08, math.sin(a) * 1.08
            if j != 1:
                cyl(f"t{j}{k}", 0.4, 1.4, (x, y, (a0 + a1) / 2), m["chrome"] if (k + j) % 2 else m["alu"], e, v=40)
                for q in (-1, 1):
                    sphere(f"s{j}{k}{q}", 0.4, (x, y, (a0 + a1) / 2 + q * 0.7), m["chrome"] if (k + j) % 2 else m["alu"], e, 0.8)
                weld(f"tw{j}{k}", 0.4, ((a0 + a1) / 2 - 0.4, (a0 + a1) / 2, (a0 + a1) / 2 + 0.4), m, e, x, y, "iron", 0.025)
            else:
                p = pivot(e, (math.cos(a) * 1.12, math.sin(a) * 1.12, 0), (0, 0, a))
                ec.box(f"c{k}", (0.62, 0.95, 1.95), (0, 0, (a0 + a1) / 2), (m["satin"], m["white"], m["satin"], m["iron"])[k % 4], p, 0.04)
                for u in range(5):
                    ec.box(f"cu{k}{u}", (0.04, 0.08, 1.75), (0.33, -0.34 + u * 0.17, (a0 + a1) / 2), m["plain"] if u % 2 else m["iron"], p, 0.01)
                ec.box(f"co{k}", (0.05, 0.9, 0.12), (0.345, 0, a1 - 0.36), m["orange"], p, 0.01)
    for z in (1.75, 4.05, 6.35, 8.65):
        lathe(f"d{z}", [(0.4, 0), (R + 0.06, 0), (R + 0.06, 0.16), (0.4, 0.16)], (0, 0, z - 0.08), m["plain"], e, 8, closed=True, phase=PI / 8)
        for k in range(n):
            ec.box(f"dn{z}{k}", (0.22, 0.22, 0.3), P(k, R + 0.02, z), m["iron"], e, 0.03, rotation=(0, 0, 2 * PI * (k + 0.5) / n))
    for k in range(n):
        tube(f"v{k}", P(k, R, 1.5), P(k, R, 8.7), 0.085, m["satin"], e, v=14)
        for j, (a0, a1) in enumerate(tiers):
            if j != 1:
                i0, i1 = (k, k + 1) if (j + k) % 2 else (k + 1, k)
                tube(f"x{k}{j}", P(i0, R, a0), P(i1, R, a1), 0.045, m["plain"], e, v=10)
    for k in range(n):                                               # collettori, valvole e quadri su ogni lato
        a = 2 * PI * k / n
        p = pivot(e, (math.cos(a) * 1.5, math.sin(a) * 1.5, 0), (0, 0, a))
        for j, z in enumerate((2.0, 3.78, 6.6, 8.38)):
            tube(f"cm{k}{j}", (0, -0.56, z), (0, 0.56, z), 0.055, m["copper"] if j % 2 else m["chrome"], p, v=12)
            for u in (-0.3, 0.3):
                cyl(f"cf{k}{j}{u}", 0.085, 0.07, (0, u, z), m["iron"], p, "Y", v=16)
        for u, mt in ((-0.46, "copper"), (0.46, "chrome")):
            tube(f"cv{k}{u}", (0.04, u, 2.0), (0.04, u, 3.78), 0.035, m[mt], p, v=10); tube(f"cw{k}{u}", (0.04, u, 6.6), (0.04, u, 8.38), 0.035, m[mt], p, v=10)
        torus(f"cr{k}", 0.13, 0.025, (0.1, 0.12, 2.02), m["orange"], p, (0, PI / 2, 0))
        ec.box(f"cq{k}", (0.12, 0.34, 0.34), (0.14, -0.1, 1.35), m["alu"], p, 0.02); ec.box(f"cl{k}", (0.03, 0.12, 0.06), (0.21, -0.1, 1.42), m["warm"] if k % 2 else m["green"], p, 0)
        ec.box(f"ci{k}", (0.1, 0.7, 0.1), (0.14, 0, 5.2), m["iron"], p, 0.01)
        for u in (-0.2, 0.2):
            tube(f"ck{k}{u}", (0.2, u, 4.5), (0.2, u, 5.9), 0.025, m["chrome"], p, v=8)
    lathe("ad", [(R, 0), (R, 0.15), (0.95, 1.15), (0.8, 1.2), (0, 1.2)], (0, 0, 8.73), m["satin"], e, 8, phase=PI / 8)
    for k in range(n):                                               # spalla con griglie e costole
        tube(f"ar{k}", P(k, R, 8.88), P(k, 0.95, 9.88), 0.06, m["plain"], e, v=10)
    for k in range(4):
        a = k * PI / 2
        p = pivot(e, (math.cos(a) * 1.2, math.sin(a) * 1.2, 9.4), (0, math.radians(48), a))
        ec.box(f"ag{k}", (0.7, 0.55, 0.06), (0, 0, 0), m["iron"], p, 0.01)
        for u in range(5):
            ec.box(f"au{k}{u}", (0.06, 0.48, 0.05), (-0.26 + u * 0.13, 0, 0.05), m["alu"], p, 0.005)
    lathe("ao", [(0.6, 0), (0.98, 0), (0.98, 0.2), (0.6, 0.2)], (0, 0, 9.88), m["plain"], e, 8, closed=True, phase=PI / 8)
    for k in range(4):
        a = k * PI / 2 + 0.0
        p = pivot(e, (math.cos(a) * 0.82, math.sin(a) * 0.82, 10.0), (0, 0, a))
        prism(f"j{k}", [(-0.06, 0), (0.12, 0), (0.06, 0.6), (-0.2, 0.75)], 0.18, m["orange"], p)
    pod_c(pivot(e, (0, 0, 9.75)), m)


def scheda(rk, pod, doc):
    def build(root, m):
        more(m)
        rk(pivot(root, (-1.6, my(4.8, 0), 0)), m)
        pod(pivot(root, (2.5, my(-1.2, 0), 0)), m, 0.0)
        pod(pivot(root, (2.5, my(3.8, 0), 0)), m, 1.0)
    build.__doc__ = doc
    return build


V = {"rocket": ([("A", scheda(rk_a, pod_a, "monostadio in acciaio")), ("B", scheda(rk_b, pod_b, "nucleo e quattro booster")),
                 ("C", scheda(rk_c, pod_c, "cargo a traliccio"))], (13, 15), (0.0, 0.0), 0.0)}
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    run_metal(OUT, ENT, *V[ENT])
