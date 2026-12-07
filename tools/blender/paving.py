"""Pavimentazioni (proposta B, piastre metalliche): pietra, cemento, cemento raffinato e strisce.

Per ogni materiale un riquadro continuo di 16 x 16 tile (stessa camera e stesso sole delle strutture),
le due versioni a strisce sullo stesso rilievo e i fogli dei bordi. I bordi stanno sulla casella
accanto al pavimento: `<parte>.png` e' il cordolo con la sua ombra, `<parte>-mask.png` e' bianca
dove il pavimento sconfina, `<parte>-wall.png` e' il muro che scende nell'acqua.
Righe dei fogli: lato del pavimento n, e, s, w e in ordine orario per angoli e rientranze.

Uso: Blender -b -P tools/blender/paving.py -- [stone-path|concrete|refined-concrete ...]
Scrive graphics/terrain/paving/ e le icone in graphics/icons/.
"""
import math, os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import camera_rig
import terrain as T
from terrain import N, P, R2, lin, mix, smooth

OUT = os.path.join(HERE, "..", "..", "graphics", "terrain", "paving")
ICONS = os.path.join(HERE, "..", "..", "graphics", "icons")
V, U = np.mgrid[0:N, 0:N] / 64.0            # caselle; V cresce verso nord
W = 11 / 64                                 # quanto il pavimento sconfina nella casella accanto
DEEP = 0.56                                 # altezza del muro fino all'acqua
STEEL = lin((150, 154, 158))


def rnd(ids, lo=-1.0, hi=1.0):
    return T.rng.uniform(lo, hi, 8192)[ids.astype(int) % 8192]


def grid(pu, pv, bond=0.0):
    """Lastre pu x pv: distanza dal bordo, indice, coordinate dal centro della lastra."""
    r = np.floor(V / pv)
    uu = (U + bond * pu * (r % 2)) % P
    c = np.floor(uu / pu)
    x, y = uu - (c + 0.5) * pu, V - (r + 0.5) * pv
    return np.minimum(pu / 2 - abs(x), pv / 2 - abs(y)), r * 137 + c, x, y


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


def surface(kind):
    """Rilievo (in caselle), colore lineare e maschera di viti e giunti, che la vernice lascia scoperti."""
    fine, grain, spot, wide = T.noise(0.16), T.noise(0.05, 0.35), T.noise(0.9), T.noise(3.5, 0.4)
    def tint(rgb, i, dv):
        c = lin(rgb) * (1 + dv * rnd(i))[..., None]
        return c * (1 + 0.05 * grain + 0.05 * spot + 0.05 * wide)[..., None]
    h = 0.0016 * grain + 0.0012 * fine
    if kind == "stone-path":                             # cubetti divisi da listelli ogni 4 caselle
        e, i, x, y = grid(0.5, 0.5)
        E, _, X, Y = grid(4, 4); bare = 1 - smooth(0.05, 0.065, E)
        h += (0.02 * smooth(0.008, 0.045, e) + 0.005 * rnd(i) + 0.003 * fine) * (1 - bare) + 0.024 * bare
        h -= 0.02 * (1 - smooth(0.004, 0.012, E))
        c = mix(lin((56, 54, 50)), tint((112, 107, 98), i, 0.13), smooth(0.004, 0.024, e)); c = mix(c, STEEL * 0.42, bare)
    elif kind == "concrete":                             # lastre 2 x 2 in cornice imbullonata
        e, i, x, y = grid(2, 2)
        k = disc(x, y, 0.88, 0.88, 0.05)
        m = np.maximum(1 - smooth(0.085, 0.10, e), (abs(x) + abs(y) > 1.68) * 1.0)
        h += 0.014 * m + 0.012 * k - 0.02 * (1 - smooth(0.006, 0.018, e)) + 0.003 * rnd(i)
        h -= 0.006 * smooth(1.4, 2.6, T.noise(0.2)) * (1 - m)                     # scheggiature
        c = mix(tint((118, 116, 110), i, 0.06), STEEL * 0.44 * (1 + 0.05 * grain)[..., None], m); c = mix(c, STEEL, k)
        bare = k
    else:                                                # lamiera mandorlata avvitata
        e, i, x, y = grid(2, 2)
        t = tread(x, y) * smooth(0.10, 0.12, e)
        k = np.maximum(disc(x, y, 0.93, 0.93, 0.04), np.maximum(disc(x, y, 0.0, 0.93, 0.04), disc(x, y, 0.93, 0.0, 0.04)))
        g = smooth(0.006, 0.02, e)
        h += 0.014 * t + 0.008 * k - 0.025 * (1 - smooth(0.01, 0.024, e)) - 0.0008 * grain
        c = tint((90, 94, 98), i, 0.05) * (1 + 0.30 * t)[..., None]; c = mix(c, STEEL * 1.1, k)
        c = mix(lin((34, 36, 38)), c, g); bare = np.maximum(k, 1 - g)
    # Usura: poche macchie larghe e sfumate, graffi chiari nei due versi.
    oil = smooth(1.0, 3.2, T.noise(2.2, 0.6) + 0.35 * spot)
    sc = smooth(1.9, 3.2, T.noise(0.3, 0.4, (0.15, 4))) + smooth(1.9, 3.2, T.noise(0.3, 0.4, (4, 0.15)))
    return h, c * (1 - 0.26 * oil + (0.04 if kind == "stone-path" else 0.18) * sc)[..., None], bare


def stripes(c, sign, bare):
    """Vernice gialla e nera consumata, inclinata a 45 gradi."""
    s = (U + sign * V) % 1.0
    y = smooth(0.0, 0.03, s) * (1 - smooth(0.5, 0.53, s))
    wear = np.clip(0.92 - 0.6 * smooth(1.0, 2.2, T.noise(0.25)) - 0.35 * smooth(0.2, 1.8, T.noise(1.2)), 0, 1) * (1 - bare)
    lum = np.clip(c.mean(-1) / np.median(c.mean(-1)), 0.25, 1.35)[..., None] ** 0.8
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


def floor(name, h, c):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    T.ground(h, c); shoot(os.path.join(OUT, name + ".png"), P, P, P / 2, P / 2, False, 192)


# --- bordi: caselle con il pavimento sui lati (bit n, e, s, w) o solo in diagonale -----------------
ROWS = {"side": ["n", "e", "s", "w"], "inner-corner": ["ne", "es", "sw", "wn"], "outer-corner": ["NE", "SE", "SW", "NW"],
        "u": ["wne", "nes", "esw", "swn"], "o": ["nesw"]}


def inside(cfg, x, y):
    """Distanza (positiva dentro il pavimento che sconfina); x verso est, y verso nord, casella 0-1."""
    a = {"n": y - 1 + W, "s": W - y, "e": x - 1 + W, "w": W - x}
    if cfg.isupper():
        return np.minimum(a[cfg[0].lower()], a[cfg[1].lower()])
    return np.max([a[k] for k in cfg], axis=0)


# Cordolo: larghezza, altezza, colore, viti. Muro: colore, tipo.
CURB = {"stone-path": (0.10, 0.045, (112, 115, 118), False), "concrete": (0.12, 0.05, (116, 120, 124), True),
        "refined-concrete": (0.12, 0.05, (100, 104, 108), True)}


def curb(kind, cfg, ox, oy):
    cw, ch, rgb, bolts = CURB[kind]
    n, m = 128, 24                              # campioni per casella; il cordolo prosegue oltre la casella
    g = np.arange(-m, n + m + 1) / n; x, y = np.meshgrid(g, g)
    d = inside(cfg, x, y)
    s = np.where(np.abs(np.gradient(d, axis=1)) > np.abs(np.gradient(d, axis=0)), y, x)
    f = s % 1.0; jt = smooth(0.004, 0.02, np.minimum(f, 1 - f))
    z = ch * smooth(0.0, 0.03, d) * (1 - 0.75 * smooth(cw - 0.03, cw, d)) * (0.55 + 0.45 * jt)
    c = lin(rgb) * np.ones_like(d)[..., None] * (0.55 + 0.45 * jt)[..., None]
    if bolts:
        b = 1 - smooth(0.018, 0.028, np.hypot(d - cw / 2, (s % 0.5) - 0.25)); z = z + 0.012 * b; c = mix(c, STEEL * 1.2, b)
    w = len(g); a = (np.arange(w - 1)[:, None] * w + np.arange(w - 1)[None]).ravel()
    F = np.c_[a, a + 1, a + w + 1, a + w]
    keep = ((d > -0.001) & (d < cw + 0.001)).ravel()[F].all(1)
    T.mesh(kind, np.c_[(x + ox).ravel(), ((y + oy) * R2).ravel(), z.ravel()], F[keep], c.reshape(-1, 3), 0.6)


def wall(kind, cfg, ox, oy):
    """Muro rivolto a sud, l'unico visibile: palancole d'acciaio, o blocchi per la pietra."""
    if "n" not in cfg.lower():
        return
    m = 0.19
    x0, x1 = {"NE": (1 - W, 1 + m), "NW": (-m, W)}.get(cfg, (W if "w" in cfg else -m, 1 - W if "e" in cfg else 1 + m))
    gx, gt = np.linspace(x0, x1, int((x1 - x0) * 160) + 1), np.linspace(0, 1, 97)
    x, t = np.meshgrid(gx, gt); zz = -t * DEEP; lid = smooth(0.0, 0.05, t)
    if kind == "stone-path":
        r = np.floor(t * 3); u = x * 2 + 0.5 * (r % 2); e = np.minimum(np.minimum(u % 1, 1 - u % 1) / 2, np.minimum(t * 3 % 1, 1 - t * 3 % 1) * DEEP / 3)
        out = 0.03 * smooth(0.005, 0.03, e)
        c = lin((150, 144, 132)) * (0.35 + 0.65 * smooth(0.003, 0.016, e))[..., None] * (1 + 0.10 * np.sin(np.floor(u) * 2.4 * np.pi + r * 5))[..., None]
    else:
        p = abs((x * 4) % 1 - 0.5) * 2                      # profilo a greca, quattro palancole per casella
        out = 0.06 * smooth(0.3, 0.6, p)
        c = lin((146, 151, 156)) * (0.55 + 0.45 * smooth(0.3, 0.6, p))[..., None]
        beam = smooth(0.10, 0.13, t) * (1 - smooth(0.30, 0.33, t))          # trave orizzontale
        out = np.maximum(out, 0.09 * beam); c = mix(c, lin((168, 173, 178)), beam)
    c = mix(c, lin((84, 80, 54)), 0.75 * smooth(0.45, 0.95, t + 0.05 * np.sin(19 * x)))      # umido e alghe in basso
    w = len(gx); a = (np.arange(len(gt) - 1)[:, None] * w + np.arange(w - 1)[None]).ravel()
    F = np.c_[a, a + w, a + w + 1, a + 1]
    T.mesh(kind, np.c_[(x + ox).ravel(), ((1 - W + oy) * R2 - out * lid).ravel(), zz.ravel()], F, c.reshape(-1, 3), 0.7)


def edges(kind):
    cells = [(k, cfg) for k, rows in ROWS.items() for cfg in rows]
    c = (np.arange(64) + 0.5) / 64; x, y = np.meshgrid(c, c)
    for suffix, build, z in (("", curb, 0.0), ("-wall", wall, -DEEP)):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for q, (k, cfg) in enumerate(cells):
            build(kind, cfg, (q % 5) * 2, (q // 5) * 2)          # distanziate: le ombre non si toccano
        bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, z)); bpy.context.object.is_shadow_catcher = True
        path = os.path.join(OUT, "tmp.png")
        shoot(path, 10, 8, 4.5, 3.5, True, 256)
        im = bpy.data.images.load(path); a = np.array(im.pixels[:], np.float32).reshape(8 * 64, 10 * 64, 4); os.remove(path)
        sheets = {}
        for q, (k, cfg) in enumerate(cells):
            px, py = (q % 5) * 128 + 32, (q // 5) * 128 + 32
            p = a[py:py + 64, px:px + 64].copy()
            if build is wall:                                    # il piede sfuma nell'acqua
                p[..., 3] *= smooth(1 - W - DEEP * 0.71 + 0.02, 1 - W - DEEP * 0.40, y)
            sheets.setdefault(k, []).append((p, cfg))
        for k, rows in sheets.items():                           # riga 0 in alto
            save(os.path.join(OUT, "%s-%s%s.png" % (kind, k, suffix)), np.concatenate([p for p, _ in rows[::-1]]))
            if build is curb:
                mk = np.concatenate([np.repeat((inside(cfg, x, y) > 0.02)[..., None], 4, 2) for _, cfg in rows[::-1]]).astype(np.float32)
                mk[..., 3] = 1
                save(os.path.join(OUT, "%s-%s-mask.png" % (kind, k)), mk)


def save(path, a):
    o = bpy.data.images.new("o", a.shape[1], a.shape[0], alpha=True)
    o.pixels = np.clip(a, 0, 1).astype(np.float32).ravel(); o.filepath_raw, o.file_format = path, "PNG"; o.save()


def icon(name, h, c):
    """Due lastre da 2 x 2 caselle impilate, viste di spigolo."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    n = 128; hh, cc = h[:n + 1, :n + 1], c[:n + 1, :n + 1]
    g = np.arange(n + 1) / 64 - 1; x, y = np.meshgrid(g, g); a = (np.arange(n)[:, None] * (n + 1) + np.arange(n)[None]).ravel()
    for z, turn in ((0.0, 0.60), (0.40, 0.785)):
        top = T.mesh("top", np.c_[x.ravel(), y.ravel(), (hh * 1.6 + z).ravel()], np.c_[a, a + 1, a + n + 2, a + n + 1], cc.reshape(-1, 3) * 1.25, 0.6)
        b = np.array([[sx, sy, zz] for zz in (z - 0.28, z - 0.01) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], float)
        side = T.mesh("side", b, np.array([[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]), np.tile(cc.mean((0, 1)) * 0.9, (8, 1)), 0.6)
        for o in (top, side):
            o.rotation_euler.z = turn
    camera_rig.setup(3.0, 3.0, body_height=0.3, samples=512, px_per_tile=64 / 3.0)
    bpy.context.scene.render.filepath = os.path.join(ICONS, name + ".png")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(OUT, exist_ok=True)
    for kind in args or list(CURB):
        T.rng = np.random.default_rng(700 + list(CURB).index(kind))
        h, c, bare = surface(kind)
        floor(kind, h, c)
        if kind != "stone-path":
            hazard = kind.replace("concrete", "hazard-concrete")
            for side, sign in (("left", -1), ("right", 1)):
                st = stripes(c, sign, bare); floor("%s-%s" % (hazard, side), h, st)
                if side == "left":
                    icon(hazard, h, st)
            icon(kind, h, c)
        edges(kind)
        print("FATTO", kind)
