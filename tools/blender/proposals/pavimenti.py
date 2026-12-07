"""Proposte per le pavimentazioni: A cemento industriale, B piastre metalliche, C fondazioni modulari.

Per ogni stile e materiale (pietra, cemento, raffinato): riquadro continuo di 16 x 16 tile, versione a
strisce nei due versi e fogli dei bordi. I bordi stanno sulla casella accanto al pavimento:
l'overlay e' il cordolo con la sua ombra, la maschera e' bianca dove il pavimento sconfina.

Uso: Blender -b -P tools/blender/proposals/pavimenti.py -- <cartella> [A|B|C ...]
"""
import math, os, sys
import bpy
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import camera_rig
import terrain as T
from terrain import N, P, PX, PY, R2, lin, mix, smooth

V, U = np.mgrid[0:N, 0:N] / 64.0            # caselle; V cresce verso nord
W = 11 / 64                                 # quanto il pavimento sconfina nella casella accanto


def rnd(ids, lo=-1.0, hi=1.0):
    return T.rng.uniform(lo, hi, 8192)[ids.astype(int) % 8192]


def grid(pu, pv, bond=0.0):
    """Lastre pu x pv: distanza dal bordo, indice, coordinate dal centro della lastra."""
    r = np.floor(V / pv)
    uu = (U + bond * pu * (r % 2)) % P
    c = np.floor(uu / pu)
    x, y = uu - (c + 0.5) * pu, V - (r + 0.5) * pv
    return np.minimum(pu / 2 - abs(x), pv / 2 - abs(y)), r * 137 + c, x, y


def hexes(w, rows):
    s = P / rows; d1 = np.full((N, N), 9.0); d2 = d1.copy(); idx = np.zeros((N, N))
    r0 = np.floor(V / s)
    for dr in (-1, 0, 1, 2):
        r = r0 + dr; off = (r % 2) * w / 2; c0 = np.round((U - off) / w)
        for dc in (-1, 0, 1):
            c = c0 + dc; d = np.hypot(U - off - c * w, V - r * s)
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d)); d1 = np.where(near, d, d1)
            idx = np.where(near, (r % rows) * 137 + c % round(P / w), idx)
    return (d2 - d1) / 2, idx


def disc(x, y, cx, cy, r):
    """Viti o piastrine simmetriche nei quattro angoli della lastra."""
    return 1 - smooth(r * 0.75, r, np.hypot(abs(x) - cx, abs(y) - cy))


def tread(x, y, p=0.25):
    """Mandorle della lamiera: losanghe alternate a +45 e -45 gradi."""
    i, j = np.floor(U / p), np.floor(V / p)
    a, b = U - (i + 0.5) * p, V - (j + 0.5) * p
    s = np.where((i + j) % 2 == 0, 1.0, -1.0)
    l, t = (a + s * b) / R2, (a - s * b) / R2
    return 1 - smooth(0.7, 1.0, (l / (p * 0.46)) ** 2 + (t / (p * 0.15)) ** 2)


STEEL, DARK, ORANGE = lin((150, 154, 158)), lin((46, 48, 51)), lin((206, 112, 38))


def surface(look, kind):
    """Rilievo (in caselle) e colore lineare del pavimento."""
    fine, grain, spot, wide = T.noise(0.16), T.noise(0.05, 0.35), T.noise(0.9), T.noise(3.5, 0.4)
    def tint(rgb, i, dv=0.05):
        c = lin(rgb) * (1 + dv * rnd(i))[..., None]
        return c * (1 + 0.05 * grain + 0.05 * spot + 0.04 * wide)[..., None]
    h = 0.0016 * grain + 0.0012 * fine
    chip = 0.03 * smooth(1.2, 2.4, T.noise(0.22))          # spigoli scheggiati
    if look == "A" and kind == "pietra":
        e, i, x, y = grid(0.5, 0.25, 0.5)
        h += 0.022 * smooth(0.006, 0.04, e) + 0.006 * rnd(i) + 0.03 * x * rnd(i) + 0.003 * fine
        c = tint((122, 114, 101), i, 0.16); c = mix(lin((62, 57, 49)), c, smooth(0.004, 0.022, e))
    elif look == "A" and kind == "cemento":
        e, i, x, y = grid(2, 2); e = e - chip
        g = smooth(0.012, 0.035, e)
        ck, _ = T.voronoi(9, 9, warp=0.2)
        crack = (1 - smooth(0.004, 0.018, ck)) * (rnd(i) > 0.45) * g
        h += 0.02 * g + 0.004 * rnd(i) - 0.008 * crack
        c = tint((128, 125, 117), i, 0.07) * (1 - 0.3 * crack)[..., None]
        c = mix(lin((60, 59, 56)), c, g)
    elif look == "A":
        e, i, x, y = grid(4, 4)
        j = 1 - smooth(0.035, 0.05, e); k = disc(x, y, 1.80, 1.80, 0.055)
        pl = smooth(1.66, 1.68, abs(x)) * smooth(1.66, 1.68, abs(y)) * (1 - j)
        h += 0.008 * j + 0.012 * k + 0.007 * pl - 0.02 * (1 - smooth(0.004, 0.014, e)) - 0.0008 * grain
        c = tint((98, 99, 99), i, 0.04); c = mix(c, STEEL * 0.8, np.maximum(j, pl)); c = mix(c, STEEL * 1.2, k)
    elif look == "B" and kind == "pietra":
        e, i, x, y = grid(0.5, 0.5)
        E, _, X, Y = grid(4, 4); f = 1 - smooth(0.05, 0.065, E)
        h += (0.02 * smooth(0.008, 0.045, e) + 0.005 * rnd(i) + 0.003 * fine) * (1 - f) + 0.026 * f
        c = mix(lin((56, 54, 50)), tint((112, 107, 98), i, 0.13), smooth(0.004, 0.024, e)); c = mix(c, STEEL * 0.55, f)
    elif look == "B" and kind == "cemento":
        e, i, x, y = grid(2, 2)
        f = 1 - smooth(0.085, 0.10, e); k = disc(x, y, 0.88, 0.88, 0.05)
        pl = (abs(x) + abs(y) > 1.68) * (1 - f)
        m = np.maximum(f, pl)
        h += 0.014 * m + 0.012 * k - 0.02 * (1 - smooth(0.006, 0.018, e)) + 0.003 * rnd(i)
        c = mix(tint((118, 116, 110), i, 0.06), STEEL * 0.62 * (1 + 0.04 * grain)[..., None], m); c = mix(c, STEEL * 1.2, k)
    elif look == "B":
        e, i, x, y = grid(2, 2)
        m = smooth(0.10, 0.12, e); t = tread(x, y) * m
        k = np.maximum(disc(x, y, 0.93, 0.93, 0.04), np.maximum(disc(x, y, 0.0, 0.93, 0.04), disc(x, y, 0.93, 0.0, 0.04)))
        h += 0.014 * t + 0.008 * k - 0.025 * (1 - smooth(0.01, 0.024, e)) - 0.0008 * grain
        c = tint((90, 94, 98), i, 0.05) * (1 + 0.30 * t)[..., None]; c = mix(c, STEEL * 1.1, k)
        c = mix(lin((34, 36, 38)), c, smooth(0.006, 0.02, e))
    elif look == "C" and kind == "pietra":
        e, i = hexes(0.5, 36)
        h += 0.024 * smooth(0.006, 0.04, e) + 0.005 * rnd(i) + 0.002 * fine
        c = mix(lin((60, 58, 53)), tint((118, 113, 105), i, 0.12), smooth(0.004, 0.02, e))
    elif look == "C" and kind == "cemento":
        e, i, x, y = grid(4, 4); e = e - chip * (e < 0.2); s, _, _, _ = grid(1, 1)
        fr = 1 - smooth(0.30, 0.34, e)
        score = (1 - smooth(0.008, 0.02, s)) * (1 - fr)
        tri = (abs(x) + abs(y) > 3.18) * (e > 0.36)
        h += 0.016 * fr + 0.04 * smooth(0.01, 0.07, e) - 0.008 * score + 0.006 * tri
        c = tint((132, 129, 122), i, 0.04) * (1 + 0.09 * fr - 0.25 * score)[..., None]
        c = mix(c, lin((74, 75, 76)), tri * 1.0); c = mix(lin((58, 57, 55)), c, smooth(0.008, 0.03, e))
    else:
        e, i, x, y = grid(2, 2); E, _, X, Y = grid(4, 4)
        cut = np.minimum(e, (1.82 - abs(x) - abs(y)) / R2)
        g = smooth(0.015, 0.05, cut)
        ch = smooth(0.2, 0.215, cut) * (1 - smooth(0.235, 0.25, cut))
        k = disc(x, y, 0.80, 0.80, 0.035)
        h += 0.026 * g - 0.008 * ch + 0.008 * k - 0.0008 * grain
        c = tint((82, 86, 91), i, 0.06) * (1 - 0.3 * ch)[..., None]; c = mix(lin((32, 34, 36)), c, g); c = mix(c, STEEL, k)
        tick = (abs(abs(X) - 1.5) < 0.16) * (abs(E - 0.12) < 0.022) * (abs(Y) > 1.8)
        c = mix(c, ORANGE, tick * 0.9)
    # Usura: macchie scure e graffi chiari nei due versi.
    oil = smooth(1.2, 2.6, T.noise(1.3)); sc = smooth(1.7, 3.0, T.noise(0.3, 0.4, (0.15, 4))) + smooth(1.7, 3.0, T.noise(0.3, 0.4, (4, 0.15)))
    return h, c * (1 - 0.28 * oil + (0.05 if kind == "pietra" else 0.22) * sc)[..., None]


def stripes(c, sign):
    """Vernice gialla e nera consumata, inclinata a 45 gradi."""
    s = (U + sign * V) % 1.0
    y = smooth(0.0, 0.03, s) * (1 - smooth(0.5, 0.53, s))
    wear = np.clip(0.9 - 0.6 * smooth(1.0, 2.2, T.noise(0.25)) - 0.35 * smooth(0.2, 1.8, T.noise(1.2)), 0, 1)
    lum = (c.mean(-1) / c.mean())[..., None] ** 0.8
    return mix(c, mix(lin((52, 52, 52)), lin((172, 136, 58)), y) * lum, wear)


def shoot(path, w, hh, cx, cy, transparent, samples):
    camera_rig.setup(w, hh, samples=samples, px_per_tile=64)
    sc = bpy.context.scene
    sc.camera.location = (cx, cy * R2 - 50 * math.cos(math.pi / 4), 50 * math.sin(math.pi / 4))
    sc.render.film_transparent = transparent
    sc.render.image_settings.color_mode = "RGBA" if transparent else "RGB"
    sc.cycles.use_denoising = False
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def floor(path, h, c):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    T.ground(h, c); shoot(path, P, P, P / 2, P / 2, False, 128)


# --- bordi: caselle con il pavimento sui lati (bit n, e, s, w) o solo in diagonale -----------------
ROWS = {"side": ["n", "e", "s", "w"], "inner-corner": ["ne", "es", "sw", "wn"], "outer-corner": ["NE", "SE", "SW", "NW"],
        "u": ["wne", "nes", "esw", "swn"], "o": ["nesw"]}


def inside(cfg, x, y):
    """Distanza (positiva dentro il pavimento che sconfina); x verso est, y verso nord, casella 0-1."""
    a = {"n": y - 1 + W, "s": W - y, "e": x - 1 + W, "w": W - x}
    if cfg.isupper():
        return np.minimum(a[cfg[0].lower()], a[cfg[1].lower()])
    return np.max([a[k] for k in cfg], axis=0)


CURB = {  # larghezza, altezza, colore, pezzi per casella, viti
    "A-pietra": (0.13, 0.045, (126, 119, 107), 2, 0), "A-cemento": (0.14, 0.05, (136, 133, 126), 1, 0), "A-raffinato": (0.10, 0.04, (138, 142, 146), 1, 1),
    "B-pietra": (0.10, 0.045, (112, 115, 118), 1, 0), "B-cemento": (0.12, 0.05, (122, 126, 130), 1, 1), "B-raffinato": (0.12, 0.05, (100, 104, 108), 1, 1),
    "C-pietra": (0.12, 0.045, (124, 120, 112), 1, 0), "C-cemento": (0.15, 0.06, (146, 143, 136), 1, 0), "C-raffinato": (0.14, 0.055, (84, 88, 93), 1, 1)}


def edges(out, tag):
    cw, ch, rgb, pieces, bolts = CURB[tag]
    n = 128                                     # campioni per casella
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cells = [(k, r, cfg) for k, rows in ROWS.items() for r, cfg in enumerate(rows)]
    for q, (k, r, cfg) in enumerate(cells):
        ox, oy = (q % 5) * 2, (q // 5) * 2      # caselle distanziate: le ombre non si toccano
        m = 24                                  # il cordolo prosegue un po' oltre la casella
        g = np.arange(-m, n + m + 1) / n; x, y = np.meshgrid(g, g)
        d = inside(cfg, x, y)
        s = np.where(np.abs(np.gradient(d, axis=1)) > np.abs(np.gradient(d, axis=0)), y, x)
        f = (s * pieces) % 1.0; jt = np.minimum(f, 1 - f) / pieces
        z = ch * smooth(0.0, 0.03, d) * (1 - 0.75 * smooth(cw - 0.03, cw, d)) * (0.55 + 0.45 * smooth(0.004, 0.02, jt))
        b = np.zeros_like(d)
        if bolts:
            b = 1 - smooth(0.018, 0.028, np.hypot(d - cw / 2, (s % 0.5) - 0.25)); z = z + 0.012 * b
        c = lin(rgb) * (0.94 + 0.06 * np.sin(91 * x + 57 * y))[..., None] * (0.55 + 0.45 * smooth(0.004, 0.02, jt))[..., None]
        c = mix(c, STEEL * 1.2, b)
        w = len(g); a = (np.arange(w - 1)[:, None] * w + np.arange(w - 1)[None]).ravel()
        F = np.c_[a, a + 1, a + w + 1, a + w]
        keep = ((d > -0.001) & (d < cw + 0.001)).ravel()[F].all(1)
        ob = T.mesh(tag, np.c_[(x + ox).ravel(), ((y + oy) * R2).ravel(), z.ravel()], F[keep], c.reshape(-1, 3), 0.6)
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.is_shadow_catcher = True
    path = os.path.join(out, "tmp-%s.png" % tag)
    shoot(path, 10, 8, 5 - 0.5, 4 - 0.5, True, 256)
    im = bpy.data.images.load(path); a = np.array(im.pixels[:], np.float32).reshape(8 * 64, 10 * 64, 4)
    sheets = {}
    for q, (k, r, cfg) in enumerate(cells):
        px, py = (q % 5) * 128 + 32, (q // 5) * 128 + 32
        sheets.setdefault(k, []).append((a[py:py + 64, px:px + 64], cfg))
    c = (np.arange(64) + 0.5) / 64; x, y = np.meshgrid(c, c)
    for k, rows in sheets.items():
        ov = np.concatenate([p for p, _ in rows[::-1]])           # riga 0 in alto
        mk = np.concatenate([np.repeat((inside(cfg, x, y) > 0.02)[..., None], 3, 2) for _, cfg in rows[::-1]]).astype(np.float32)
        save(os.path.join(out, "%s-%s.png" % (tag, k)), ov)
        save(os.path.join(out, "%s-%s-mask.png" % (tag, k)), np.dstack([mk, np.ones(mk.shape[:2], np.float32)]))
    os.remove(path)


def save(path, a):
    o = bpy.data.images.new("o", a.shape[1], a.shape[0], alpha=True)
    o.pixels = np.clip(a, 0, 1).astype(np.float32).ravel(); o.filepath_raw, o.file_format = path, "PNG"; o.save()


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    out = os.path.abspath(args[0]); os.makedirs(out, exist_ok=True)
    for look in args[1:] or "ABC":
        for q, kind in enumerate(("pietra", "cemento", "raffinato")):
            T.rng = np.random.default_rng(ord(look) * 10 + q)
            tag = "%s-%s" % (look, kind)
            h, c = surface(look, kind)
            floor(os.path.join(out, tag + ".png"), h, c)
            if kind != "pietra":
                for name, sign in (("left", 1), ("right", -1)):
                    floor(os.path.join(out, "%s-%s.png" % (tag, name)), h, stripes(c, sign))
            edges(out, tag)
            print("FATTO", tag)
