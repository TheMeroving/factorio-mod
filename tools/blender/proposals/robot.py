"""Robot logistico e robot di costruzione.  blender -b -P robot.py -- OUT [A B C]

Modelli in quarti di casella (4 unita = 1 casella): a 64 px per unita il render e quattro volte lo sprite.
Ogni tavola ha tre file (logistico vuoto, logistico col carico, costruzione) per otto versi, da nord in senso orario.
Ingombri del gioco base: logistico 1,0 x 1,2 caselle, costruzione 0,95 x 1,0. Muso verso +Y, centro del corpo a z = 0."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit2 import *  # noqa

ARGS = sys.argv[sys.argv.index("--") + 1:]
STEP = 5.4                                          # passo della griglia in unita di schermo
TILT = math.radians(11)                             # muso basso in volo


def beam(n, p0, p1, w, t, mat, e, b=0.02):
    """Barra a sezione rettangolare da p0 a p1 (w in orizzontale)."""
    a, c = Vector(p0), Vector(p1)
    d = c - a
    o = ec.box(n, (w, t, d.length), tuple((a + c) / 2), mat, e, b)
    z = d.normalized()
    x = Vector((-z.y, z.x, 0))
    x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0))
    y = z.cross(x)
    from mathutils import Matrix
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Matrix((x, y, z)).transposed().to_quaternion()
    return o


def duct(n, x, y, z, r, h, m, e, mat, blades=7, lip="plain", hub="iron", ph=0.2):
    """Ventola intubata vista da sopra: parete, labbro, fondo nero, pale svergolate, mozzo."""
    t = r * 0.17
    lathe(n, [(r - t, -h / 2), (r - 0.02, -h / 2), (r, -h * 0.2), (r, h * 0.35), (r - t * 0.4, h / 2), (r - t, h * 0.36)], (x, y, z), mat, e, 56, closed=True)
    torus(n + "l", r - t * 0.45, t * 0.42, (x, y, z + h * 0.45), m[lip], e)
    cyl(n + "v", r - t * 0.9, 0.03, (x, y, z - h * 0.3), m["void"], e, v=40, bevel=0)
    L = r - t
    for k in range(blades):
        a = 2 * PI * k / blades + ph
        ec.box(f"{n}b{k}", (L * 0.82, L * 0.3, 0.035), (x + math.cos(a) * L * 0.55, y + math.sin(a) * L * 0.55, z + h * 0.08), m["chrome"], e, 0.008, rotation=(0.42, 0, a))
    cyl(n + "h", r * 0.25, h * 0.6, (x, y, z + h * 0.06), m[hub], e, v=24)
    sphere(n + "c", r * 0.22, (x, y, z + h * 0.34), m["plain"], e, 0.6)


def claw(n, x, y, a, z, op, m, e, L=1.0, w=0.3, tip="orange"):
    """Griffa a due segmenti che esce nel verso a; op = 1 aperta, 0 chiusa sul carico."""
    u = Vector((math.cos(a), math.sin(a), 0)); P = Vector((x, y, z)); Z = Vector((0, 0, 1))
    k = P + u * (0.42 + 0.22 * op) * L - Z * (0.5 - 0.12 * op) * L
    q = k + u * (-0.12 + 0.42 * op) * L - Z * 0.62 * L
    f = q + u * (-0.3 + 0.3 * op) * L - Z * 0.4 * L
    s = Vector((-u.y, u.x, 0)) * w * 0.62
    tube(n + "j", tuple(P - s), tuple(P + s), w * 0.42, m["iron"], e, v=16)
    beam(n + "0", P, k, w * 0.8, w * 0.5, m["plain"], e)
    tube(n + "k", tuple(k - s), tuple(k + s), w * 0.36, m["chrome"], e, v=16)
    beam(n + "1", k, q, w, w * 0.4, m["satin"], e)
    beam(n + "2", q, f, w * 0.95, w * 0.42, m[tip], e)
    tube(n + "p", tuple(P + u * 0.1 * L - Z * 0.42 * L), tuple(k.lerp(q, 0.45)), w * 0.14, m["chrome"], e, v=10)


def tool_arm(n, x, y, z, s, m, e, L=1.0, torch=True, work=0.0):
    """Braccio da lavoro in avanti (+Y): spalla, gomito, polso con saldatore o pinza."""
    P = [Vector((x, y, z)), Vector((x + s * 0.3 * L, y + 0.42 * L, z + 0.06 * L)), Vector((x + s * 0.08 * L, y + 0.78 * L, z - (0.42 + 0.2 * work) * L))]
    for k in range(3):
        sphere(f"{n}s{k}", (0.22 - 0.02 * k) * L, tuple(P[k]), m["iron"] if k != 1 else m["orange"], e)
    beam(n + "a", P[0], P[1], 0.28 * L, 0.24 * L, m["plain"], e); beam(n + "b", P[1], P[2], 0.25 * L, 0.22 * L, m["plain"], e)
    tube(n + "c", tuple(P[0] + Vector((0, 0.1, 0.2)) * L), tuple(P[1] + Vector((0, 0, 0.16)) * L), 0.05 * L, m["chrome"], e, v=10)
    q = P[2]
    if torch:
        tube(n + "t", tuple(q), tuple(q + Vector((0, 0.2, -0.36)) * L), 0.13 * L, m["copper"], e, v=16)
        sphere(n + "g", 0.14 * L, tuple(q + Vector((0, 0.23, -0.42)) * L), m["cyan"], e)
    else:
        for i in (-1, 1):
            beam(f"{n}f{i}", q, q + Vector((i * 0.2, 0.16, -0.2)) * L, 0.14 * L, 0.15 * L, m["plain"], e); beam(f"{n}h{i}", q + Vector((i * 0.2, 0.16, -0.2)) * L, q + Vector((i * 0.06, 0.3, -0.46)) * L, 0.14 * L, 0.15 * L, m["iron"], e)


def antenna(n, x, y, z, h, m, e, led):
    tube(n, (x, y, z), (x * 1.15, y - 0.12, z + h), 0.04, m["graph"], e, v=8); sphere(n + "l", 0.11, (x * 1.15, y - 0.12, z + h), m[led], e)
    cyl(n + "b", 0.1, 0.12, (x, y, z), m["iron"], e, v=16)


def eye(n, x, y, z, m, e, w=0.4):
    """Faro e sensore sul muso."""
    ec.box(n, (w + 0.16, 0.16, 0.3), (x, y, z), m["graph"], e, 0.05); ec.box(n + "g", (w, 0.06, 0.13), (x, y + 0.08, z + 0.02), m["cyan"], e, 0.02)
    ec.box(n + "t", (w, 0.09, 0.03), (x, y + 0.03, z + 0.155), m["cyan"], e, 0.005)


# ---------------------------------------------------------------- A: quadricottero
def hull(n, w, l, h, z, m, e, mat, acc):
    """Corpo a lamiere: guscio smussato, coperchio imbullonato, fascia colorata, alette delle batterie."""
    ec.box(n, (w, l, h), (0, 0, z), m["iron"], e, 0.14); ec.box(n + "t", (w * 0.86, l * 0.9, h * 0.5), (0, 0, z + h * 0.38), m[mat], e, 0.1)
    t = z + h * 0.64
    ec.box(n + "o", (w * 0.88, l * 0.17, h * 0.2), (0, l * 0.22, t - h * 0.06), m[acc], e, 0.03)
    for k in range(4):
        ec.box(f"{n}f{k}", (w * 0.6, 0.07, 0.12), (0, -l * 0.34 + k * 0.15, t + 0.02), m["graph"] if k % 2 else m["chrome"], e, 0.01)
    for sx in (-1, 1):
        for sy in (-0.4, 0.4):
            cyl(f"{n}r{sx}{sy}", 0.05, 0.05, (sx * w * 0.35, sy * l, t), m["steel"], e, v=10)


def quad(e, m, r, dx, dy, shell, acc):
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam(f"am{sx}{sy}", (sx * 0.3, sy * 0.4, 0), (sx * dx, sy * dy, -0.06), 0.2, 0.2, m["plain"], e); tube(f"ac{sx}{sy}", (sx * 0.3, sy * 0.25, 0.1), (sx * dx * 0.9, sy * dy * 0.75, 0.06), 0.045, m["copper"], e, v=8)
            duct(f"d{sx}{sy}", sx * dx, sy * dy, 0.06, r, 0.4, m, e, m[shell], 5, lip=acc if sy > 0 else "plain", ph=sx * 0.4 + sy)


def log_a(e, m, op):
    quad(e, m, 0.74, 1.14, 1.02, "alu", "orange")
    hull("h", 0.95, 2.1, 0.62, 0.12, m, e, "alu", "orange")
    eye("ey", 0, 1.1, 0.12, m, e)
    antenna("an", -0.3, -0.85, 0.5, 0.75, m, e, "green" if op else "warm")
    ec.box("cr", (1.3, 1.3, 0.22), (0, 0, -0.4), m["iron"], e, 0.05)
    for k in range(4):
        a = k * PI / 2
        claw(f"c{k}", math.cos(a) * 0.55, math.sin(a) * 0.55, a, -0.45, op, m, e, 1.15, 0.36)


def con_a(e, m, op):
    quad(e, m, 0.6, 0.98, 0.86, "satin", "yellow")
    hull("h", 0.95, 1.8, 0.8, 0.2, m, e, "alu", "yellow")
    antenna("an", 0.3, -0.7, 0.65, 0.5, m, e, "red")
    eye("ey", 0, 0.95, 0.3, m, e, 0.36)
    ec.box("bl", (0.8, 1.0, 0.5), (0, -0.1, -0.5), m["iron"], e, 0.1)
    tool_arm("tl", -0.35, 0.5, -0.45, -1, m, e, 1.15); tool_arm("tr", 0.35, 0.5, -0.45, 1, m, e, 1.15, False)
    for s in (-1, 1):
        cyl(f"bo{s}", 0.17, 0.8, (s * 0.5, -0.35, -0.5), m["chrome"], e, "Y", v=20)


# ---------------------------------------------------------------- B: turbina singola
def log_b(e, m, op):
    duct("d", 0, 0, 0.05, 1.38, 0.62, m, e, m["alu"], 11, hub="iron")
    for k in range(8):
        a = 2 * PI * k / 8 + PI / 8
        p = pivot(e, (math.cos(a) * 1.36, math.sin(a) * 1.36, 0.02), (0, 0, a))
        ec.box(f"sg{k}", (0.1, 0.62, 0.36), (0, 0, 0), m["alu"] if k % 2 else m["iron"], p, 0.03)
        ec.box(f"sr{k}", (0.05, 0.06, 0.3), (0.06, 0.2, 0), m["plain"], p, 0.01); ec.box(f"sR{k}", (0.05, 0.06, 0.3), (0.06, -0.2, 0), m["plain"], p, 0.01)
    for k in range(4):                                               # croce di rinforzo sopra la girante
        a = k * PI / 2 + PI / 4
        beam(f"x{k}", (math.cos(a) * 0.3, math.sin(a) * 0.3, 0.44), (math.cos(a) * 1.4, math.sin(a) * 1.4, 0.36), 0.15, 0.1, m["plain"], e)
    cyl("hb", 0.42, 0.2, (0, 0, 0.46), m["iron"], e, v=32); cyl("ho", 0.3, 0.1, (0, 0, 0.58), m["orange"], e, v=32); sphere("hc", 0.17, (0, 0, 0.62), m["chrome"], e, 0.7)
    lathe("of", [(1.28, 0), (1.43, 0), (1.43, 0.2), (1.28, 0.2)], (0, 0, 0.22), m["orange"], e, 20, closed=True, a0=PI / 2 - 0.5, a1=PI / 2 + 0.5)
    eye("ey", 0, 1.44, 0.02, m, e, 0.5)
    lathe("bw", [(0, -0.75), (0.5, -0.7), (0.95, -0.4), (1.1, -0.2), (0, -0.2)], (0, 0, 0), m["iron"], e, 48); torus("bg", 0.8, 0.05, (0, 0, -0.52), m["cyan"], e)
    antenna("an", -0.75, -1.1, 0.4, 0.7, m, e, "green" if op else "warm")
    for k in range(4):
        a = k * PI / 2 + PI / 4
        claw(f"c{k}", math.cos(a) * 1.32, math.sin(a) * 1.32, a, -0.05, op - 0.35, m, e, 1.1, 0.4)


def con_b(e, m, op):
    duct("d", 0, 0, 0.5, 1.08, 0.55, m, e, m["plain"], 9, hub="graph")
    lathe("bd", [(0, -0.75), (0.7, -0.75), (0.95, -0.5), (1.08, -0.25), (1.08, 0.3), (0, 0.3)], (0, 0, 0), m["alu"], e, 64)
    tube_wall("yb", (0, 0, -0.22), 1.0, 1.13, 0.36, m["yellow"], e)
    for k in range(6):
        a = 2 * PI * k / 6 + PI / 6
        p = pivot(e, (math.cos(a) * 1.1, math.sin(a) * 1.1, 0.12), (0, 0, a))
        ec.box(f"rb{k}", (0.16, 0.2, 1.0), (0, 0, 0), m["iron"], p, 0.03); cyl(f"rc{k}", 0.06, 0.05, (0.09, 0, 0.3), m["steel"], p, "X", v=10)
    torus("ig", 0.9, 0.05, (0, 0, -0.56), m["graph"], e)
    lathe("th", [(0.55, 0), (0.62, -0.3), (0, -0.3)], (0, 0, -0.72), m["copper"], e, 40); torus("tg", 0.6, 0.06, (0, 0, -1.0), m["cyan"], e)
    eye("ey", 0, 1.14, 0.1, m, e, 0.4)
    antenna("an", 0.55, -0.85, 0.75, 0.45, m, e, "red")
    tool_arm("tl", -0.7, 0.75, -0.4, -1, m, e, 1.1, True, op); tool_arm("tr", 0.7, 0.75, -0.4, 1, m, e, 1.1, False, op)


# ---------------------------------------------------------------- C: bimotore
def nacelle(n, s, x, y, r, h, m, e, acc):
    p = pivot(e, (s * x, y, 0.05), (math.radians(-8), 0, 0))
    lathe(n, [(0, -h * 0.5), (r * 0.8, -h * 0.5), (r, -h * 0.2), (r, h * 0.3), (r * 0.9, h * 0.45), (r * 0.72, h * 0.45), (r * 0.68, h * 0.3), (0, h * 0.3)], (0, 0, 0), m["alu"], p, 48)
    torus(n + "l", r * 0.82, r * 0.12, (0, 0, h * 0.46), m["chrome"], p); cyl(n + "v", r * 0.72, 0.03, (0, 0, h * 0.32), m["void"], p, v=32, bevel=0)
    for k in range(8):
        a = 2 * PI * k / 8
        ec.box(f"{n}b{k}", (r * 0.55, r * 0.2, 0.03), (math.cos(a) * r * 0.42, math.sin(a) * r * 0.42, h * 0.38), m["plain"], p, 0.005, rotation=(0.4, 0, a))
    sphere(n + "c", r * 0.22, (0, 0, h * 0.42), m[acc], p)
    tube_wall(n + "o", (0, 0, h * 0.02), r * 0.9, r * 1.05, h * 0.2, m[acc], p); tube_wall(n + "i", (0, 0, -h * 0.28), r * 0.8, r * 1.05, h * 0.12, m["iron"], p)
    lathe(n + "n", [(r * 0.6, 0), (r * 0.82, -0.38), (r * 0.7, -0.38), (0, -0.2)], (0, 0, -h * 0.46), m["copper"], p, 40)
    torus(n + "g", r * 0.66, 0.07, (0, 0, -h * 0.46 - 0.38), m["cyan"], p)


def fuselage(n, w, l, m, e, mat, acc):
    """Fusoliera affusolata lungo Y: muso vetrato, dorso con alette, coda."""
    q = l / 2
    pts = [(-q, -0.05), (-q * 0.75, -0.34), (q * 0.6, -0.36), (q, -0.1), (q * 0.92, 0.12), (q * 0.5, 0.42), (-q * 0.5, 0.46), (-q, 0.2)]
    prism_x(n, pts, w, m["iron"], e)
    prism_x(n + "s", [(y * 0.93, z * 1.12 + 0.04) for y, z in pts], w * 0.74, m[mat], e)
    prism_x(n + "g", [(q * 0.98, -0.02), (q * 0.94, 0.16), (q * 0.6, 0.46), (q * 0.55, 0.3)], w * 0.5, m["graph"], e)
    ec.box(n + "e", (w * 0.42, 0.09, 0.2), (0, q * 0.8, 0.34), m["cyan"], e, 0.02, rotation=(math.radians(50), 0, 0))
    ec.box(n + "o", (w * 0.78, 0.26, 0.06), (0, q * 0.24, 0.55), m[acc], e, 0.015)
    for k in range(5):
        ec.box(f"{n}f{k}", (w * 0.5, 0.06, 0.12), (0, -q * 0.62 + k * 0.15, 0.56), m["chrome"] if k % 2 else m["graph"], e, 0.01)


def log_c(e, m, op):
    fuselage("f", 1.0, 3.0, m, e, "alu", "orange")
    for s in (-1, 1):
        beam(f"w{s}", (s * 0.3, 0, 0.1), (s * 1.3, 0, 0.1), 0.5, 0.16, m["plain"], e); tube(f"wh{s}", (s * 0.4, -0.32, 0.12), (s * 1.2, -0.25, 0.12), 0.05, m["copper"], e, v=8)
        nacelle(f"n{s}", s, 1.42, 0, 0.6, 1.2, m, e, "orange")
        prism_x(f"t{s}", [(-1.5, 0.1), (-1.05, 0.1), (-1.3, 0.75), (-1.6, 0.75)], 0.1, m["plain"], e, (s * 0.38, 0, 0)); ec.box(f"to{s}", (0.12, 0.3, 0.12), (s * 0.38, -1.46, 0.76), m["orange"], e, 0.02)
        for k, y in enumerate((-0.8, 0.85)):
            claw(f"c{s}{k}", s * 0.42, y, 0 if s > 0 else PI, -0.25, op, m, e, 1.15, 0.36)
    sphere("ld", 0.11, (0, -1.5, 0.28), m["green" if op else "warm"], e)


def con_c(e, m, op):
    fuselage("f", 1.05, 2.3, m, e, "alu", "yellow")
    for s in (-1, 1):
        beam(f"w{s}", (s * 0.3, -0.25, 0.1), (s * 1.1, -0.25, 0.1), 0.4, 0.16, m["plain"], e)
        nacelle(f"n{s}", s, 1.2, -0.25, 0.52, 1.1, m, e, "yellow")
    beam("tb", (0, -1.0, 0.1), (0, -1.6, 0.35), 0.2, 0.16, m["iron"], e); ec.box("tp", (1.0, 0.3, 0.08), (0, -1.6, 0.4), m["plain"], e, 0.02); sphere("ld", 0.11, (0, -1.62, 0.5), m["red"], e)
    ec.box("bl", (0.8, 1.2, 0.35), (0, 0.1, -0.45), m["graph"], e, 0.08)
    tool_arm("tl", -0.35, 0.55, -0.4, -1, m, e, 1.15); tool_arm("tr", 0.35, 0.55, -0.4, 1, m, e, 1.15, False)


V = {"A": (log_a, con_a), "B": (log_b, con_b), "C": (log_c, con_c)}


def table(out, letter):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lib.CTX.body_h, lib.CTX.stretch = 0.0, 1.0
    rig = camera_rig.setup(8 * STEP, 3 * STEP, samples=64)
    root = ec.root_empty(rig)
    m = more(metal_mats())
    log, con = V[letter]
    for row, (f, op) in enumerate(((log, 1.0), (log, 0.0), (con, 0.0))):
        for k in range(8):
            p = pivot(root, ((k - 3.5) * STEP, my((row - 1) * STEP), 0), (0, 0, -k * PI / 4))
            f(pivot(p, (0, 0, 0), (-TILT, 0, 0)), m, op)
    passes.render_all(os.path.join(out, f"robot-{letter}"), rig, kinds=("color",))


if __name__ == "__main__":
    os.makedirs(ARGS[0], exist_ok=True)
    for x in ARGS[1:] or "ABC":
        table(ARGS[0], x)
        print("PROPOSTA robot", x)
