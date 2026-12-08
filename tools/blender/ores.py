"""Giacimenti (proposta F, docs/brief.md): lastre di minerale quasi a filo del suolo, e pozza di greggio.

Il gioco sceglie a caso la variante di ogni casella (misurato con un foglio numerato), quindi un disegno
continuo non si puo' fare. Ogni variante riempie percio' la stessa sagoma irregolare, che si incastra con se
stessa su tutti i lati: il contorno combacia sempre, dentro le lastre sono divise in modo diverso. Serve
`randomize_visual_position = false`.

Foglio: una colonna per variante, una riga per stadio (dal piu' ricco al piu' povero: si perdono lastre).
Uso: Blender -b -P tools/blender/ores.py -- [nomi...]      (senza nomi: tutti)
Scrive graphics/ores/<nome>.png e, per l'uranio, <nome>-glow.png; crude-oil.png ha quattro varianti e nessuno stadio.
"""
import math, os, sys, zlib
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import camera_rig
OUT = os.path.join(HERE, "..", "..", "graphics", "ores")
R2 = math.sqrt(2.0); SAMPLES = 192; NV, NS, CELL = 16, 8, 2      # varianti, stadi, lato della cella in tile
STEP = 1 / 90; GAP = 0.028; SHADOW = 0.5
KEEP = (1.0, 1.0, 0.92, 0.80, 0.66, 0.50, 0.34, 0.18)             # quota di lastre rimaste
TALL = (1.35, 1.15, 1.0, 0.9, 0.8, 0.7, 0.6, 0.5)


def lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


# colori chiaro e scuro, terra fra le lastre, metallo, ruvidita', altezza, rugosita'
MINERALI = {
    "iron-ore":    dict(c=((196, 200, 202), (128, 136, 144)), terra=(58, 52, 46), metal=0.85, rough=0.38, h=0.075, bump=0.75),
    "copper-ore":  dict(c=((226, 128, 82), (168, 80, 48)), terra=(66, 44, 34), metal=0.80, rough=0.38, h=0.075, bump=0.75),
    "coal":        dict(c=((63, 62, 64), (32, 32, 34)), terra=(26, 24, 22), metal=0.0, rough=0.34, h=0.085, bump=0.9),
    "stone":       dict(c=((196, 176, 134), (142, 124, 94)), terra=(74, 62, 46), metal=0.0, rough=0.85, h=0.110, bump=1.2),
    "uranium-ore": dict(c=((92, 150, 50), (34, 74, 24)), terra=(38, 46, 26), metal=0.0, rough=0.42, h=0.080, bump=0.8),
}


def near(P, S):
    """Distanza dal primo e dal secondo seme e indice del primo."""
    d = np.hypot(P[..., None, 0] - S[:, 0], P[..., None, 1] - S[:, 1]); i = np.argsort(d, -1)[..., :2]
    a = np.take_along_axis(d, i, -1); return a[..., 0], a[..., 1], i


def edge(P, S):
    """Seme piu' vicino e distanza vera dal confine della cella."""
    d1, d2, i = near(P, S); L = np.hypot(*(S[i[..., 0]] - S[i[..., 1]]).T).T
    return i[..., 0], (d2 ** 2 - d1 ** 2) / (2 * np.maximum(L, 1e-6))


# Sagoma comune: unione di celle di un Voronoi periodico (periodo 1 x radice di 2 nel mondo). Di ogni cella si
# prende una sola copia, scelta fra quelle attaccate al pezzo gia' fatto: la sagoma si incastra con se stessa.
# Fra molte prove si tiene la piu' frastagliata che sta nella cella del foglio.
K = 6; SH = np.array([(a, b * R2) for a in (-2, -1, 0, 1, 2) for b in (-2, -1, 0, 1, 2)], float)


def outline():
    best, score = None, -1
    for t in range(400):
        r = np.random.default_rng(t); q = r.uniform(0, 1, (K, 2)) * [1, R2]; G = np.stack(np.meshgrid(np.arange(0, 1, 0.05), np.arange(0, R2, 0.05)), -1).reshape(-1, 2)
        for _ in range(4):                             # semi ben distanziati, anche attraverso i bordi
            D = G[:, None] - q; D -= np.round(D / [1, R2]) * [1, R2]; i = np.hypot(D[..., 0], D[..., 1]).argmin(1)
            q = np.array([q[j] + D[i == j, j].mean(0) if (i == j).any() else q[j] for j in range(K)])
        mine = [q[0] - np.round((q[0]) / [1, R2]) * [1, R2]]; left = list(range(1, K))
        while left:
            j = left.pop(r.integers(0, len(left))); C = q[j] + SH; d = np.min([np.hypot(*(C - m).T) for m in mine], 0)
            C = C[(d < 0.66) & (np.abs(C[:, 0] - mine[0][0]) < 0.62) & (np.abs(C[:, 1] - mine[0][1]) < 0.80)]
            if not len(C): break
            mine.append(C[r.integers(0, len(C))])
        if len(mine) < K: continue
        mine = np.array(mine); mine = mine - (mine.max(0) + mine.min(0)) / 2
        if np.abs(mine[:, 0]).max() > 0.60 or np.abs(mine[:, 1]).max() > 0.82: continue
        near2 = np.hypot(*(mine[:, None] - mine).transpose(2, 0, 1)); joined = (near2 < 0.64).sum() / 2
        links = near2 < 0.58; seen = {0}; todo = [0]           # un pezzo solo
        while todo:
            for k in np.where(links[todo.pop()])[0]:
                if k not in seen: seen.add(k); todo.append(k)
        if len(seen) == K and 99 - joined > score: best, score = mine, 99 - joined
    return best


BASE = outline(); COPIES = np.concatenate([BASE + s for s in SH]); MINE = np.repeat([(s == 0).all() for s in SH], K)
gx = np.arange(-0.95, 0.95, STEP); gy = np.arange(-1.25, 1.25, STEP); PT = np.stack(np.meshgrid(gx, gy), -1)
_d = np.hypot(PT[..., None, 0] - COPIES[:, 0], PT[..., None, 1] - COPIES[:, 1])
INSIDE = np.where(MINE, _d, 9).min(-1) < np.where(MINE, 9, _d).min(-1)


def border_distance():
    """Distanza di ogni punto interno dal contorno della sagoma."""
    out = PT[~INSIDE]; ins = PT[INSIDE]; D = np.zeros(INSIDE.shape)
    b = INSIDE ^ (np.roll(INSIDE, 1, 0) & np.roll(INSIDE, -1, 0) & np.roll(INSIDE, 1, 1) & np.roll(INSIDE, -1, 1) & INSIDE); B = PT[b]
    D[INSIDE] = np.concatenate([np.hypot(q[:, None, 0] - B[:, 0], q[:, None, 1] - B[:, 1]).min(1) for q in np.array_split(ins, 40)]); return D


BORDER = border_distance()


def variant(rng, k):
    """Semi delle lastre, distribuiti nella sagoma (rilassamento) con misure diverse."""
    n = (5, 6, 7, 6, 5, 8, 6, 7)[k % 8]; ins = PT[INSIDE]; S = ins[rng.integers(0, len(ins), n)]
    for _ in range(5):
        _, _, i = near(ins, S); S = np.array([ins[i[:, 0] == j].mean(0) if (i[:, 0] == j).any() else S[j] for j in range(n)])
    return S + rng.normal(0, 0.045, S.shape)


def tile(rng, S, order, look, stage, m):
    """Rilievo della casella: piano per lastra, bordo smussato, terra dove la lastra manca."""
    i, e = edge(PT, S); d = np.minimum(e, BORDER) - GAP / 2; n = len(S)
    keep = np.zeros(n, bool); keep[order[:max(1, round(n * KEEP[stage]))]] = True
    d = d - look["wear"][i] * max(0, stage - 2) * 0.012                # le lastre rimaste si assottigliano
    ok = INSIDE & keep[i] & (d > 0)
    b = np.clip(d / 0.05, 0, 1); b = np.sqrt(1 - (1 - b) ** 2)
    tilt = (PT - S[i]) @ np.zeros(2) + (PT[..., 0] - S[i][..., 0]) * look["tilt"][i, 0] + (PT[..., 1] - S[i][..., 1]) * look["tilt"][i, 1]
    top = np.maximum(m["h"] * TALL[stage] * look["z"][i] + tilt, 0.02)
    z = top * (0.35 + 0.65 * b)
    c = look["col"][i] * (0.55 + 0.45 * b)[..., None]
    H, Wd = ok.shape; idx = np.arange(H * Wd).reshape(H, Wd)
    f = ok[:-1, :-1] & ok[1:, :-1] & ok[:-1, 1:] & ok[1:, 1:]
    F = np.stack([idx[:-1, :-1][f], idx[:-1, 1:][f], idx[1:, 1:][f], idx[1:, :-1][f]], -1)
    V = np.c_[PT.reshape(-1, 2), z.ravel()]; used = np.unique(F); remap = np.zeros(H * Wd, int); remap[used] = np.arange(len(used))
    V, F, C = V[used], remap[F], c.reshape(-1, 3)[used]
    # fianchi: il bordo scende fino a terra
    E = np.concatenate([F[:, [a, (a + 1) % 4]] for a in range(4)]); key = np.sort(E, 1); _, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    E = E[cnt[inv.ravel()] == 1]; bv = np.unique(E); low = np.zeros(len(V), int); low[bv] = len(V) + np.arange(len(bv))
    V = np.concatenate([V, V[bv] * [1, 1, 0]]); C = np.concatenate([C, C[bv] * 0.3])
    F = np.concatenate([F, np.c_[E[:, 1], E[:, 0], low[E[:, 0]], low[E[:, 1]]]])
    return V, F, C


def slab(rng, m, cols):
    """Lastra sciolta, appoggiata sulle altre a cavallo del contorno: rompe la trama delle caselle."""
    b = PT[INSIDE & (BORDER < 0.10) & (np.abs(PT[..., 0]) < 0.5) & (np.abs(PT[..., 1]) < 0.7)]; p = b[rng.integers(0, len(b))]; n = rng.integers(5, 8)
    a = np.sort(np.arange(n) / n * 6.283 + rng.uniform(-0.3, 0.3, n)); R = rng.uniform(0.24, 0.44) * rng.uniform(0.8, 1.15, n); q = np.c_[np.cos(a) * R * 1.15, np.sin(a) * R]
    z0 = m["h"] * 0.8; h = m["h"] * rng.uniform(0.5, 0.9); t = rng.normal(0, 0.06, 2); V = []
    for k, z in ((1.0, 0.0), (1.0, h * 0.6), (0.93, h), (0.0, h)): Q = q * k; V.append(np.c_[Q + p, z0 + z + Q @ t])
    V = np.concatenate(V); j = np.arange(n); x = (j + 1) % n; F = np.concatenate([np.c_[j + l * n, x + l * n, x + (l + 1) * n, j + (l + 1) * n] for l in range(3)])
    c = (cols[0] * 0.7 + cols[1] * 0.3) * rng.uniform(0.85, 1.25); return V, F, np.tile(c, (len(V), 1)) * np.repeat([0.4, 0.95, 1.0, 1.0], n)[:, None]


def crumbs(rng, n, m, cols, size=(0.012, 0.035)):
    """Briciole a terra dentro la sagoma: ottaedri irregolari."""
    ins = PT[INSIDE & (BORDER > 0.05)]; O = np.array([(1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
    T = np.array([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)]); V, F, C = [], [], []
    for k in range(n):
        s = rng.uniform(*size); p = ins[rng.integers(0, len(ins))]; a = rng.uniform(0, 6.28); v = O * rng.uniform(0.6, 1.2, (6, 1)) * s
        v = np.c_[v[:, 0] * math.cos(a) - v[:, 1] * math.sin(a), v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a), v[:, 2] * 0.8 + s * 0.4] + [*p, 0]
        V.append(v); F.append(T + 6 * k); C.append(np.tile(cols[rng.integers(0, 2)] * rng.uniform(0.7, 1.2), (6, 1)))
    F = np.concatenate(F); return np.concatenate(V), np.c_[F, F[:, 2]][:, :3], np.concatenate(C)


def mesh(name, V, F, C, mat, loc, smooth):
    me = bpy.data.meshes.new(name); k = F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F))
    me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32)); me.update(calc_edges=True)
    me.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[np.clip(C, 0, 1), np.ones(len(C))].astype(np.float32).ravel())
    me.materials.append(mat)
    if smooth: me.shade_smooth()
    ob = bpy.data.objects.new(name, me); ob.location = loc; bpy.context.scene.collection.objects.link(ob); return ob


def material(m):
    q = bpy.data.materials.new("minerale"); q.use_nodes = True; N, L = q.node_tree.nodes, q.node_tree.links; b = N["Principled BSDF"]
    a = N.new("ShaderNodeVertexColor"); a.layer_name = "col"; xy = N.new("ShaderNodeNewGeometry").outputs["Position"]

    def noise(scale, detail):
        t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = detail; L.new(xy, t.inputs["Vector"]); return t.outputs[0]
    r = N.new("ShaderNodeMapRange"); k = N.new("ShaderNodeVectorMath"); k.operation = "SCALE"
    for n, v in (("From Min", 0.3), ("From Max", 0.7), ("To Min", 0.6), ("To Max", 1.4)): r.inputs[n].default_value = v
    L.new(noise(6, 8), r.inputs["Value"]); L.new(a.outputs["Color"], k.inputs[0]); L.new(r.outputs["Result"], k.inputs["Scale"]); L.new(k.outputs["Vector"], b.inputs["Base Color"])
    p = N.new("ShaderNodeBump"); p.inputs["Strength"].default_value = min(m["bump"], 1); p.inputs["Distance"].default_value = 0.05 * m["bump"]
    L.new(noise(6, 6), p.inputs["Height"]); L.new(p.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Metallic"].default_value = m["metal"]; b.inputs["Roughness"].default_value = m["rough"]; b.inputs["Specular IOR Level"].default_value = 0.5
    return q


def shot(name):
    sc = bpy.context.scene; p = os.path.join(bpy.app.tempdir, name + ".png"); sc.render.filepath = p
    bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); w, h = im.size
    a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy(); bpy.data.images.remove(im); return a


def save(a, path):
    h, w = a.shape[:2]; im = bpy.data.images.new("o", w, h, alpha=True); im.alpha_mode = "STRAIGHT"
    im.pixels = np.clip(a, 0, 1)[::-1].astype(np.float32).ravel(); im.filepath_raw, im.file_format = path, "PNG"; im.save()


def over(a, b):
    """a sopra b, alpha non premoltiplicato."""
    A, B = a[..., 3:], b[..., 3:] * (1 - a[..., 3:]); T = A + B
    return np.concatenate([(a[..., :3] * A + b[..., :3] * B) / np.maximum(T, 1e-4), T], -1)


def soil(color):
    """Terra fra le lastre: dentro la sagoma comune e non oltre, cosi' non sporca le caselle vicine."""
    n = CELL * 64; s = 4; u = (np.arange(n * s) + 0.5) / (64 * s) - CELL / 2; X, Y = np.meshgrid(u, -u * R2); P = np.stack([X, Y], -1)
    d = np.hypot(P[..., None, 0] - COPIES[:, 0], P[..., None, 1] - COPIES[:, 1]); a = (np.where(MINE, d, 9).min(-1) <= np.where(MINE, 9, d).min(-1)).astype(float)
    a = a.reshape(n, s, n, s).mean((1, 3)); g = np.random.default_rng(3).uniform(0.75, 1.25, (n, n, 1))
    return np.concatenate([np.asarray(color) / 255 * g, a[..., None]], -1)


def two_passes(obs, size):
    bpy.ops.mesh.primitive_plane_add(size=size * 4); g = bpy.context.object; bpy.context.scene.cycles.use_denoising = False
    g.visible_camera = False; body = shot("corpo"); g.visible_camera = True; g.is_shadow_catcher = True
    for o in obs: o.visible_camera = False
    sh = shot("ombra"); sh[..., :3] = 0; sh[..., 3] = np.clip((sh[..., 3] - 0.03) / 0.75, 0, 1) * SHADOW; return body, sh


def render(name, m):
    bpy.ops.wm.read_factory_settings(use_empty=True); W, H = NV * CELL, NS * CELL; camera_rig.setup(W, H, (0, 0), 0.0, samples=SAMPLES); mat = material(m); obs = []
    cols = [lin(c) for c in m["c"]]
    for v in range(NV):
        rng = np.random.default_rng(zlib.crc32(name.encode()) + v); S = variant(rng, v); n = len(S); w = rng.random((n, 1))
        look = dict(z=rng.uniform(0.5, 1.7, n), tilt=rng.normal(0, 0.10, (n, 2)), wear=rng.uniform(0.6, 1.4, n), col=(cols[0] * w + cols[1] * (1 - w)) * rng.uniform(0.75, 1.25, (n, 1)))
        order = rng.permutation(n)
        for s in range(NS):
            loc = ((v + 0.5) * CELL - W / 2, (H / 2 - (s + 0.5) * CELL) * R2, 0)
            obs.append(mesh("lastre", *tile(rng, S, order, look, s, m), mat, loc, True))
            for k in range((1, 2, 1, 1)[v % 4] if s < 3 else (v % 2 if s < 5 else 0)): obs.append(mesh("sciolta", *slab(np.random.default_rng(zlib.crc32(name.encode()) + 99 * v + k), m, cols), mat, loc, False))
            obs.append(mesh("briciole", *crumbs(np.random.default_rng(v), 10 + 5 * s, m, cols), mat, loc, False))
    body, sh = two_passes(obs, W); g = soil(m["terra"]); out = over(body, sh); n = CELL * 64
    for v in range(NV):
        for s in range(NS):
            q = g.copy(); q[..., 3] *= (0.92, 0.92, 0.85, 0.72, 0.58, 0.44, 0.30, 0.18)[s]
            a = np.s_[s * n:(s + 1) * n, v * n:(v + 1) * n]; c = body[a][..., 3]
            if max(c[0].max(), c[-1].max(), c[:, 0].max(), c[:, -1].max()) > 0.05: print("BORDO", name, v, s)
            out[a] = over(out[a], q)
    save(out, os.path.join(OUT, name + ".png"))
    if name == "uranium-ore":
        e = body.copy(); k = np.clip((e[..., 1:2] - 0.20) / 0.40, 0, 1) ** 1.2; e[..., :3] = np.array([0.30, 1.0, 0.10]) * k; e[..., 3] *= 0.6;   # solo le facce piu' chiare
        save(e, os.path.join(OUT, name + "-glow.png"))
    print("MINERALE", name, "colore medio", (body[..., :3][body[..., 3] > 0.9].mean(0) * 255).astype(int))


def oil():
    """Greggio: pozza nera e lucida fra lastre di roccia impregnata, con macchie intorno. Quattro varianti."""
    bpy.ops.wm.read_factory_settings(use_empty=True); cw, ch = 4, 3; W, H = cw * 4, ch; camera_rig.setup(W, H, (0, 0), 0.0, samples=SAMPLES); obs = []
    m = dict(h=0.10, bump=0.9, metal=0.0, rough=0.55); mat = material(m); cols = [lin((92, 82, 72)), lin((50, 45, 41))]
    tar = material(dict(h=0, bump=0.12, metal=0.0, rough=0.06)); yy, xx = np.mgrid[0:H * 64, 0:cw * 64]; X = (xx + 0.5) / 64 - cw / 2; Y = (yy + 0.5) / 64 - ch / 2; stains = []
    for v in range(4):
        rng = np.random.default_rng(700 + v); loc = ((v + 0.5) * cw - W / 2, 0, 0); ph = rng.uniform(0, 6.28, 4)
        R = lambda a: 1 + 0.13 * np.sin(2 * a + ph[0]) + 0.09 * np.sin(3 * a + ph[1]) + 0.06 * np.sin(5 * a + ph[2])
        a = np.arange(72) / 72 * 2 * np.pi; ring = np.c_[np.cos(a) * 0.80 * R(a), np.sin(a) * 0.80 * R(a), np.full(72, 0.012)]
        V = np.concatenate([ring, ring * [0.5, 0.5, 1], [[0, 0, 0.012]]]); j = np.arange(72); x = (j + 1) % 72
        F = np.concatenate([np.c_[j, x, x + 72], np.c_[j, x + 72, j + 72], np.c_[j + 72, x + 72, np.full(72, 144)]]); obs.append(mesh("pozza", V, F, np.tile(lin((20, 17, 19)), (145, 1)), tar, loc, True))
        for k in range(46):                            # lastre: fitte sul bordo, piu' rade verso l'esterno
            b = k * 2.39996 + rng.uniform(-0.2, 0.2); q = 0.80 + 0.40 * (k / 46) ** 1.4 + rng.uniform(0, 0.06); V, F, C = slab(rng, m, cols); size = rng.uniform(0.45, 0.85) * (1.0 - 0.45 * k / 46)
            c = V[:, :2].mean(0); V = (V - [*c, m["h"] * 0.8]) * [size, size, 1]; V[:, 2] = np.maximum(V[:, 2] * rng.uniform(0.6, 1.7), 0) + 0.002 * (k % 9)
            obs.append(mesh("roccia", V + [math.cos(b) * q * R(b), math.sin(b) * q * R(b) * 0.98, 0], F, C * rng.uniform(0.7, 1.1), mat, loc, False))
        n = sum(np.sin(X * f * math.cos(t) * 3 + Y * f * math.sin(t) * 3 + o) / f ** 0.6 for f, t, o in zip(rng.uniform(1, 5, 24), rng.uniform(0, 6.28, 24), rng.uniform(0, 6.28, 24))) / 5
        d = np.hypot(X, Y * 1.35) / R(np.arctan2(-Y * R2, X)); stains.append(np.clip((1.42 + 0.22 * n - d) / 0.45, 0, 1) ** 1.3 * 0.72)
    body, sh = two_passes(obs, W); g = np.zeros_like(body); g[..., :3] = np.array([30, 25, 23]) / 255; g[..., 3] = np.concatenate(stains, 1)
    save(over(over(body, sh), g), os.path.join(OUT, "crude-oil.png")); print("MINERALE crude-oil")


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; os.makedirs(OUT, exist_ok=True)
    for name in args or [*MINERALI, "crude-oil"]: oil() if name == "crude-oil" else render(name, MINERALI[name])
