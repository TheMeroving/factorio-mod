"""Componenti in metallo a densita vanilla, con inserti verniciati (arancio/bianco)."""
from lib import *  # noqa: F401,F403
import lib
import math

PI = math.pi
R2 = math.sqrt(2)


def span(h):
    """(fronte, centro, retro) in y del modello di un'impronta alta h caselle."""
    return my(h / 2), my(0), my(-h / 2)


def deck(root, m, w, h, curb=True):
    """Basamento: piastra scura, cordolo di ferro con rivetti, bordo a strisce, tirafondi agli angoli."""
    plinth(root, m, w, h, mat=m["deck"])
    f, c, b = span(h)
    if curb:
        for s in (-1, 1):
            ec.box(f"curb{s}", (0.08, b - f - 0.2, 0.12), (s * (w / 2 - 0.1), c, 0.1), m["iron"], root, 0.015)
        ec.box("curb_b", (w - 0.2, 0.08, 0.12), (0, b - 0.12, 0.1), m["iron"], root, 0.015)
        for s in (-1, 1):
            rivets(f"crv{s}", (s * (w / 2 - 0.1), f + 0.2, 0.165), (s * (w / 2 - 0.1), b - 0.2, 0.165), int(h * 5), m, root)
            for yy in (f + 0.2, b - 0.2):
                ec.box(f"anc{s}{yy:.1f}", (0.2, 0.2, 0.08), (s * (w / 2 - 0.16), yy, 0.1), m["plain"], root, 0.02)


def ring(name, c, r, t, mat, root, axis="Z", v=48):
    return cyl(name, r, t, c, mat, root, axis=axis, v=v, bevel=0.008)


def ax(axis, c, d):
    x, y, z = c
    return {"X": (x + d, y, z), "Y": (x, y + d, z), "Z": (x, y, z + d)}[axis]


def motor(name, c, r, L, m, root, axis="X", s=1, mat=None):
    """Motore elettrico alettato: cassa verniciata, scudi di ferro, calotta, morsettiera. s = verso della ventola."""
    mat = mat or m["orange"]
    cyl(name, r * 0.88, L, c, mat, root, axis=axis, v=28)
    for k in range(10):
        a = k * PI / 5
        u, w = math.cos(a) * r * 0.92, math.sin(a) * r * 0.92
        if axis == "X":
            loc, size, rot = (c[0], c[1] + u, c[2] + w), (L * 0.8, r * 0.2, r * 0.1), (a, 0, 0)
        elif axis == "Y":
            loc, size, rot = (c[0] + u, c[1], c[2] + w), (r * 0.2, L * 0.8, r * 0.1), (0, -a, 0)
        else:
            loc, size, rot = (c[0] + u, c[1] + w, c[2]), (r * 0.2, r * 0.1, L * 0.8), (0, 0, a)
        ec.box(f"{name}_f{k}", size, loc, mat, root, 0.003, rotation=rot)
    ring(name + "_e1", ax(axis, c, s * L * 0.5), r, L * 0.14, m["iron"], root, axis, 28)
    ring(name + "_e2", ax(axis, c, -s * L * 0.5), r, L * 0.12, m["iron"], root, axis, 28)
    ring(name + "_cap", ax(axis, c, s * L * 0.62), r * 0.8, L * 0.16, m["alu"], root, axis, 28)
    if axis != "Z":
        ec.box(name + "_tb", (r * 0.8, r * 0.8, r * 0.5), (c[0], c[1], c[2] + r * 1.1), m["white"], root, 0.01)


def pump_unit(name, x, y, z, s, m, root, k=1.0):
    """Gruppo pompa lungo X: piastra, chiocciola d'acciaio, giunto giallo, motore arancio. s = lato della chiocciola."""
    ec.box(name + "_pl", (0.72 * k, 0.34 * k, 0.06), (x, y, z + 0.03), m["iron"], root, 0.01)
    vz = z + 0.2 * k
    ring(name + "_v", (x + s * 0.24 * k, y, vz), 0.17 * k, 0.17 * k, m["plain"], root, "X", 32)
    ring(name + "_vf", (x + s * 0.34 * k, y, vz), 0.12 * k, 0.05 * k, m["iron"], root, "X", 24)
    bolts_ring(name + "_vb", (x + s * 0.335 * k, y, vz), 0.145 * k, 8, m, root, axis="X", size=0.03 * k)
    ec.box(name + "_g", (0.1 * k, 0.16 * k, 0.18 * k), (x + s * 0.09 * k, y, vz), m["yellow"], root, 0.01)
    motor(name + "_m", (x - s * 0.14 * k, y, vz), 0.13 * k, 0.28 * k, m, root, "X", -s)
    return (x + s * 0.24 * k, y, vz + 0.17 * k)


def drum(name, c, r, L, m, root, axis="X", mat=None, ends=None, bands=3, saddles=True, stripe=None, z0=0.06):
    """Tamburo orizzontale: mantello, fasce con bulloni, testate bombate flangiate, selle, fascia verniciata."""
    mat = mat or m["satin"]
    cyl(name, r, L, c, mat, root, axis=axis, v=56)
    for s in (-1, 1):
        e = ax(axis, c, s * L / 2)
        ring(f"{name}_fl{s}", e, r * 1.1, 0.07, m["iron"], root, axis, 56)
        bolts_ring(f"{name}_fb{s}", ax(axis, e, s * 0.04), r * 1.03, 14, m, root, axis=axis, size=0.035)
        cap = sphere(f"{name}_cap{s}", r * 0.95, e, ends or m["orange"], root)
        cap.scale = {"X": (0.3, 1, 1), "Y": (1, 0.3, 1), "Z": (1, 1, 0.3)}[axis]
    for k in range(bands):
        p = ax(axis, c, -L / 2 + (k + 1) * L / (bands + 1))
        ring(f"{name}_bd{k}", p, r * 1.03, 0.045, m["chrome"] if k % 2 else m["iron"], root, axis, 56)
    if stripe is not None:
        ring(name + "_st", ax(axis, c, stripe), r * 1.012, L * 0.14, m["orange"], root, axis, 56)
    if saddles:
        for s in (-1, 1):
            p = ax(axis, c, s * L * 0.3)
            h = c[2] - r * 0.5 - z0
            size = (0.12, r * 1.5, h) if axis == "X" else (r * 1.5, 0.12, h)
            ec.box(f"{name}_sd{s}", size, (p[0], p[1], z0 + h / 2), m["iron"], root, 0.012)


def vessel(name, x, y, z0, r, h, m, root, mat=None, stripe=True, top="motor", bands=2, dome=0.36, stripe_mat=None):
    """Recipiente verticale: gonna, mantello, fasce rivettate, fascia verniciata, calotta, bocchelli,
    livello, manometro, passo d'uomo; in cima un agitatore (motor) o un bocchello (nozzle)."""
    mat = mat or m["satin"]
    ring(name + "_sk", (x, y, z0 + 0.07), r * 1.06, 0.14, m["iron"], root)
    bolts_ring(name + "_skb", (x, y, z0 + 0.15), r * 1.0, 16, m, root, size=0.04)
    cyl(name, r, h, (x, y, z0 + h / 2), mat, root, v=56)
    for k in range(bands):
        zz = z0 + (k + 1) * h / (bands + 1)
        ring(f"{name}_b{k}", (x, y, zz), r + 0.018, 0.05, m["iron"], root)
        for a in range(13):
            g = -PI / 2 + (a - 6) * 0.22
            ec.box(f"{name}_r{k}_{a}", (0.03, 0.03, 0.03), (x + math.cos(g) * (r + 0.025), y + math.sin(g) * (r + 0.025), zz),
                   m["steel"], root, 0.005)
    if stripe:
        ring(name + "_st", (x, y, z0 + h * 0.86), r + 0.008, h * 0.13, stripe_mat or m["orange"], root)
    sphere(name + "_d", r, (x, y, z0 + h), mat, root, sz=dome)
    ring(name + "_rim", (x, y, z0 + h), r + 0.025, 0.06, m["iron"], root)
    t = z0 + h + r * dome
    q = r / 0.6
    nozzle(name + "_n1", (x, y), r, -PI / 2 - 0.55, z0 + h * 0.3, 0.06 * q, m, root, 0.12)
    nozzle(name + "_n2", (x, y), r, -PI / 2 + 0.6, z0 + h * 0.52, 0.05 * q, m, root, 0.1)
    level_tube(name + "_lv", x - 0.05, y - r - 0.04, z0 + h * 0.2, z0 + h * 0.75, m, root)
    gauge(name + "_g", (x + 0.16 * q, y - r * 0.97, z0 + h * 0.72), m, root, r=0.07 * q)
    hatch(name + "_mh", (x - r * 0.48, y - r * 0.2, t - r * dome * 0.2), r * 0.22, m, root)
    if top == "motor":
        ring(name + "_tf", (x, y, t), r * 0.34, 0.08, m["iron"], root)
        bolts_ring(name + "_tb", (x, y, t + 0.05), r * 0.28, 8, m, root, size=0.035)
        ec.box(name + "_gb", (r * 0.42, r * 0.42, 0.16), (x, y, t + 0.12), m["alu"], root, 0.02)
        motor(name + "_mo", (x, y, t + 0.36), r * 0.24, 0.32, m, root, "Z", 1)
    elif top == "nozzle":
        ring(name + "_tn", (x, y, t + 0.05), r * 0.2, 0.18, m["pipe"], root)
        ring(name + "_tnf", (x, y, t + 0.15), r * 0.32, 0.05, m["iron"], root)
    return t


def cabinet(name, x, y, z, w, d, h, m, root, mat=None, lamp=True):
    """Quadro di comando: telaio di ferro, ante verniciate, schermo, griglia, maniglia, torretta."""
    paneled_box(name, (w, d, h), (x, y, z + h / 2), m, root, cols=2, rows=1, mat=mat or m["white"], gap=0.03)
    f = y - d / 2
    hmi_panel(name + "_h", (x - w * 0.12, f - 0.015, z + h * 0.68), w * 0.42, h * 0.2, m, root)
    grille(name + "_g", (x, f - 0.01, z + h * 0.26), w * 0.62, h * 0.24, m, root, slats=3)
    ec.box(name + "_hd", (0.03, 0.04, h * 0.2), (x + w * 0.34, f - 0.03, z + h * 0.6), m["chrome"], root, 0.005)
    ec.box(name + "_tp", (w + 0.06, d + 0.06, 0.04), (x, y, z + h + 0.02), m["orange"], root, 0.01)
    if lamp:
        status_lamp(name + "_l", (x + w * 0.3, y, z + h + 0.04), m, root)


def bundle(name, pts, n, r, m, root, off=(0.0, 0.0, 0.0), mats_=None, bend=0.12):
    """Fascio di n tubi paralleli, ciascuno spostato di off rispetto al precedente."""
    for k in range(n):
        q = [(p[0] + off[0] * k, p[1] + off[1] * k, p[2] + off[2] * k) for p in pts]
        mat = (mats_ or [m["pipe"], m["chrome"], m["pipe"]])[k % 3]
        pipe_round(f"{name}_{k}", q, r, m, root, bend=bend, mat=mat)


def lattice(name, x, y, z0, z1, w, m, root, mat=None, n=4, w1=None):
    """Torre a traliccio a sezione quadrata, rastremata da w a w1."""
    mat = mat or m["iron"]
    w1 = w1 or w
    def corner(i, t):
        ww = (w + (w1 - w) * t) / 2
        sx, sy = ((-1, -1), (1, -1), (1, 1), (-1, 1))[i % 4]
        return (x + sx * ww, y + sy * ww, z0 + (z1 - z0) * t)
    for i in range(4):
        tube(f"{name}_c{i}", corner(i, 0), corner(i, 1), 0.04, mat, root, v=10)
        for k in range(n):
            a, b = k / n, (k + 1) / n
            tube(f"{name}_d{i}{k}", corner(i + (k % 2), a), corner(i + 1 - (k % 2), b), 0.022, mat, root, v=8)
            tube(f"{name}_h{i}{k}", corner(i, b), corner(i + 1, b), 0.022, mat, root, v=8)


def ring_walk(name, x, y, z, r0, r1, m, root, rail=True, posts=14):
    """Ballatoio circolare attorno a una colonna, con ringhiera gialla."""
    ring(name, (x, y, z), r1, 0.05, m["iron"], root)
    torus(name + "_e", r1, 0.025, (x, y, z), m["plain"], root)
    if rail:
        for zz in (0.13, 0.25):
            torus(f"{name}_r{zz}", r1 - 0.02, 0.016, (x, y, z + zz), m["yellow"], root)
        for k in range(posts):
            a = 2 * PI * k / posts
            ec.box(f"{name}_p{k}", (0.026, 0.026, 0.25), (x + math.cos(a) * (r1 - 0.02), y + math.sin(a) * (r1 - 0.02), z + 0.125),
                   m["yellow"], root, 0)


def column(name, x, y, z0, r, h, m, root, walks=2, mat=None):
    """Colonna di processo: gonna, mantello con anelli, fasce arancio, ballatoi, scala, calotta e bocchello."""
    ring(name + "_sk", (x, y, z0 + 0.12), r * 1.15, 0.24, m["iron"], root)
    bolts_ring(name + "_skb", (x, y, z0 + 0.25), r * 1.06, 14, m, root, size=0.045)
    cyl(name, r, h, (x, y, z0 + h / 2), mat or m["satin"], root, v=56)
    n = int(h / 0.38)
    for k in range(1, n):
        ring(f"{name}_a{k}", (x, y, z0 + k * h / n), r + 0.015, 0.035, m["chrome"] if k % 3 == 0 else m["iron"], root)
    ring(name + "_o", (x, y, z0 + h - 0.16), r + 0.01, 0.2, m["orange"], root)
    for k in range(walks):
        ring_walk(f"{name}_w{k}", x, y, z0 + (k + 1) * h / (walks + 0.6), r, r + 0.2, m, root)
    sphere(name + "_d", r, (x, y, z0 + h), mat or m["satin"], root, sz=0.5)
    ring(name + "_t", (x, y, z0 + h + r * 0.5 + 0.05), r * 0.28, 0.18, m["pipe"], root)
    ring(name + "_tf", (x, y, z0 + h + r * 0.5 + 0.15), r * 0.42, 0.05, m["iron"], root)
    ladder(name + "_l", x - r * 0.35, y - r - 0.06, z0 + 0.1, z0 + h * 0.95, m, root)
    return z0 + h + r * 0.5 + 0.15


def stack(name, x, y, z0, r, h, m, root):
    cyl(name, r, h, (x, y, z0 + h / 2), m["plain"], root, v=28)
    for t in (0.25, 0.55):
        ring(f"{name}_b{t}", (x, y, z0 + h * t), r * 1.12, 0.04, m["iron"], root, v=28)
    ring(name + "_o", (x, y, z0 + h * 0.82), r * 1.04, h * 0.14, m["orange"], root, v=28)
    ring(name + "_t", (x, y, z0 + h), r * 1.25, 0.06, m["iron"], root, v=28)
    ring(name + "_k", (x, y, z0 + h + 0.032), r * 0.85, 0.01, m["black"], root, v=28)


def run_metal(out, ent, vs, frame, shift, body_h, samples=48):
    lib.run(out, ent, vs, frame, shift, body_h, 1.0, samples=samples, rich_materials=True)
