"""Terreno naturale (proposta A, sobrio): una texture continua di 16 x 16 tile per ogni tile naturale.

Il rumore e' periodico e gli oggetti vicini al bordo sono copiati dall'altra parte, quindi il
riquadro si ripete senza giunte. Stessa camera e stesso sole delle strutture. Il colore medio
di ogni terreno e' quello della tabella TERRENI, cosi' i passaggi tra vicini sono graduali.

Uso: Blender -b -P tools/blender/terrain.py -- [nomi...]      (senza nomi: tutti)
Scrive graphics/terrain/<nome>.png e graphics/terrain/colors.lua.
"""
import math, os, sys
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import camera_rig

OUT = os.path.join(HERE, "..", "..", "graphics", "terrain")
P = 16                       # lato in tile
R2 = math.sqrt(2.0)
PX, PY = float(P), P * R2    # periodo nel mondo (la profondita' e' accorciata dalla camera)
M = 1.5                      # margine ripetuto attorno
N = 1024                     # campioni del rilievo per periodo
SAMPLES = 256
rng = None

# colore: media finale (sRGB). erba: quanti fili; secco: quota di fili paglierini; sassi: quanti;
# grossi: pietre isolate; onde: ampiezza delle increspature; crepe: 0-1; gobbe: rilievo largo.
TERRENI = {
    "grass-1": dict(colore=(72, 78, 50), erba=135000, secco=0.10, sassi=250, gobbe=0.030),
    "grass-2": dict(colore=(83, 83, 56), erba=112000, secco=0.30, sassi=700, gobbe=0.030),
    "grass-3": dict(colore=(94, 89, 63), erba=84000, secco=0.55, sassi=1800, gobbe=0.028),
    "grass-4": dict(colore=(102, 92, 69), erba=52000, secco=0.80, sassi=3500, gobbe=0.026),
    "dry-dirt": dict(colore=(136, 124, 103), sassi=3500, crepe=0.9, gobbe=0.014),
    "dirt-1": dict(colore=(130, 116, 95), sassi=7000, gobbe=0.020),
    "dirt-2": dict(colore=(123, 109, 89), sassi=11000, gobbe=0.022),
    "dirt-3": dict(colore=(115, 102, 83), sassi=16000, gobbe=0.022, grossi=40),
    "dirt-4": dict(colore=(107, 94, 77), sassi=14000, crepe=0.35, gobbe=0.022),
    "dirt-5": dict(colore=(100, 87, 71), sassi=19000, gobbe=0.024, grossi=50),
    "dirt-6": dict(colore=(93, 81, 66), sassi=15000, gobbe=0.026, erba=5000, secco=0.9),
    "dirt-7": dict(colore=(86, 75, 61), sassi=12000, gobbe=0.026, erba=10000, secco=0.7),
    "sand-1": dict(colore=(170, 159, 136), onde=0.013, sassi=900, gobbe=0.014),
    "sand-2": dict(colore=(162, 151, 128), onde=0.009, sassi=2600, gobbe=0.018),
    "sand-3": dict(colore=(153, 141, 119), onde=0.005, sassi=7000, gobbe=0.018, grossi=25),
    "red-desert-0": dict(colore=(117, 99, 76), erba=36000, secco=0.9, sassi=5000, gobbe=0.024),
    "red-desert-1": dict(colore=(121, 95, 78), sassi=17000, crepe=0.5, gobbe=0.022, grossi=50),
    "red-desert-2": dict(colore=(134, 108, 89), sassi=9000, crepe=0.3, gobbe=0.020, grossi=20),
    "red-desert-3": dict(colore=(147, 122, 101), onde=0.007, sassi=4000, gobbe=0.018),
    "landfill": dict(colore=(101, 93, 81), sassi=46000, gobbe=0.012, grossi=90),
}


def lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def noise(size, spread=0.5, aniso=(1, 1)):
    """Rumore periodico, media 0 e deviazione 1; size = dimensione delle macchie in tile."""
    f = np.fft.fft2(rng.standard_normal((N, N)))
    ky = np.fft.fftfreq(N, 1.0 / N)[:, None] * aniso[1] / PY
    kx = np.fft.fftfreq(N, 1.0 / N)[None, :] * aniso[0] / PX
    k = np.hypot(kx, ky) * size
    h = np.fft.ifft2(f * np.exp(-((np.log(np.maximum(k, 1e-6)) / spread) ** 2) / 2)).real
    return (h - h.mean()) / h.std()


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def voronoi(nx, ny, jitter=0.95, warp=0.09):
    """Celle periodiche: distanza dal bordo (0 sul bordo) e indice della cella."""
    pts = rng.random((ny, nx, 2)) * jitter + (1 - jitter) / 2
    gy, gx = np.mgrid[0:N, 0:N] / N
    u = (gx * nx + warp * noise(0.7)) % nx; v = (gy * ny + warp * noise(0.7)) % ny
    iu, iv = np.floor(u).astype(int), np.floor(v).astype(int)
    d1 = np.full((N, N), 9.0); d2 = d1.copy(); idx = np.zeros((N, N), int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            cx, cy = iu + dx, iv + dy
            p = pts[cy % ny, cx % nx]
            d = np.hypot(cx + p[..., 0] - u, cy + p[..., 1] - v)
            n = (cy % ny) * nx + cx % nx
            near = d < d1
            d2 = np.where(near, d1, np.minimum(d2, d))
            idx = np.where(near, n, idx); d1 = np.where(near, d, d1)
    return d2 - d1, idx


def at(a, x, y):
    return a[(np.asarray(y) / PY * N).astype(int) % N, (np.asarray(x) / PX * N).astype(int) % N]


def mesh(name, verts, faces, colors, rough=0.95):
    """Maglia da array numpy: tutte le facce hanno lo stesso numero di lati."""
    me = bpy.data.meshes.new(name)
    k = faces.shape[1]
    me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
    me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, k, dtype=np.int32))
    me.update(calc_edges=True)
    at_ = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
    at_.data.foreach_set("color", np.c_[np.clip(colors, 0, 1), np.ones(len(colors))].astype(np.float32).ravel())
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; b = nt.nodes["Principled BSDF"]
    a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "col"
    nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 0.15
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob


def wrap(x, y, *more):
    """Copie oltre il bordo per gli oggetti vicini al margine."""
    parts = []
    for dy in (-PY, 0, PY):
        for dx in (-PX, 0, PX):
            X, Y = x + dx, y + dy
            k = (X > -M) & (X < PX + M) & (Y > -M) & (Y < PY + M)
            parts.append([X[k], Y[k]] + [m[k] for m in more])
    return [np.concatenate(c) for c in zip(*parts)]


def ground(h, col):
    mx, my = int(M / PX * N), int(M / PY * N)
    ix, iy = np.arange(-mx, N + mx + 1), np.arange(-my, N + my + 1)
    gx, gy = np.meshgrid(ix, iy)
    v = np.c_[(gx * PX / N).ravel(), (gy * PY / N).ravel(), h[gy % N, gx % N].ravel()]
    c = col[gy % N, gx % N].reshape(-1, 3)
    w, t = len(ix), len(iy)
    a = (np.arange(t - 1)[:, None] * w + np.arange(w - 1)[None]).ravel()
    ob = mesh("suolo", v, np.c_[a, a + 1, a + w + 1, a + w], c)
    ob.data.shade_smooth()


def scatter(n, mask=None):
    x, y = rng.random(n) * PX, rng.random(n) * PY
    if mask is not None:
        k = rng.random(n) < at(mask, x, y); x, y = x[k], y[k]
    return x, y


def blades(n, h, length, width, cols, mask=None, lean=0.75, prob=None):
    """Fili d'erba: nastri a due segmenti, piegati, piu' scuri alla base."""
    x, y = scatter(n, mask); n = len(x)
    L = length * rng.uniform(0.55, 1.3, n); an = rng.uniform(0, 2 * np.pi, n)
    le = lean * rng.uniform(0.4, 1.3, n); W = width * rng.uniform(0.7, 1.3, n)
    c = np.asarray(cols)[rng.choice(len(cols), n, p=prob)] * rng.uniform(0.75, 1.25, (n, 1))
    c = c * (1 + 0.16 * at(TONE, x, y))[:, None]
    x, y, L, an, le, W, *cc = wrap(x, y, L, an, le, W, c[:, 0], c[:, 1], c[:, 2])
    c = np.stack(cc, 1); n = len(x); z = at(h, x, y) - 0.01
    dx, dy = np.cos(an), np.sin(an); wx, wy = -dy * W / 2, dx * W / 2
    V = np.zeros((n, 6, 3)); C = np.zeros((n, 6, 3))
    for i, (s, up, w) in enumerate(((0, 0, 1), (0.35, 0.65, 0.85), (1.0, 1.0, 0.12))):
        bx, by, bz = x + dx * L * le * s, y + dy * L * le * s, z + L * up * 0.8
        V[:, 2 * i] = np.c_[bx - wx * w, by - wy * w, bz]; V[:, 2 * i + 1] = np.c_[bx + wx * w, by + wy * w, bz]
        C[:, 2 * i] = C[:, 2 * i + 1] = c * (0.55, 0.95, 1.2)[i]
    b = np.arange(n)[:, None] * 6
    F = np.concatenate([b + [0, 1, 3, 2], b + [2, 3, 5, 4]])
    mesh("erba", V.reshape(-1, 3), F, C.reshape(-1, 3), 0.8)


def stones(n, h, smin, smax, cols, mask=None, flat=0.6, power=2.5, sink=0.25, sharp=0.28):
    """Sassi: icosfere deformate a faccette, affondate nel suolo."""
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    o = bpy.context.object; me = o.data
    bv = np.array([v.co[:] for v in me.vertices]); bf = np.array([p.vertices[:] for p in me.polygons])
    bpy.data.objects.remove(o)
    x, y = scatter(n, mask); n = len(x)
    if not n: return
    s = smin + (smax - smin) * rng.random(n) ** power
    an = rng.uniform(0, 2 * np.pi, n); seed = rng.integers(0, 24, n)
    c = np.asarray(cols)[rng.integers(0, len(cols), n)] * rng.uniform(0.8, 1.2, (n, 1))
    x, y, s, an, seed, *cc = wrap(x, y, s, an, seed, c[:, 0], c[:, 1], c[:, 2]); c = np.stack(cc, 1)
    shapes = []
    for _ in range(24):           # tagli con piani casuali: faccette da roccia
        v = bv.copy()
        for _ in range(9):
            d = rng.standard_normal(3); d /= np.linalg.norm(d); t = rng.uniform(1 - 2 * sharp, 1 - sharp / 2)
            over = np.maximum(v @ d - t, 0); v -= over[:, None] * d
        shapes.append(v * [rng.uniform(0.8, 1.25), rng.uniform(0.7, 1.0), flat * rng.uniform(0.8, 1.2)])
    v = np.array(shapes)[seed]
    ca, sa = np.cos(an)[:, None], np.sin(an)[:, None]
    V = np.stack([v[..., 0] * ca - v[..., 1] * sa, v[..., 0] * sa + v[..., 1] * ca, v[..., 2]], -1) * s[:, None, None]
    V += np.stack([x, y, at(h, x, y) + s * flat * (0.5 - sink)], -1)[:, None]
    F = (bf[None] + (np.arange(len(x)) * len(bv))[:, None, None]).reshape(-1, 3)
    mesh("sassi", V.reshape(-1, 3), F, np.repeat(c, len(bv), 0))


def mix(a, b, t):
    t = np.asarray(t)[..., None]
    return np.asarray(a) * (1 - t) + np.asarray(b) * t


def build(name, t):
    """Rilievo, colori, erba e sassi del terreno; il suolo prende la tinta di `colore`."""
    global rng, TONE
    rng = np.random.default_rng(1000 + list(TERRENI).index(name))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    TONE = noise(3.5, 0.4)
    fine, mid, grain, speck = noise(0.16), noise(1.6, 0.45), noise(0.05, 0.35), noise(0.35)
    base = np.asarray(t["colore"], float)
    h = t["gobbe"] * mid + 0.006 * fine + 0.0036 * grain
    if t.get("erba", 0) > 30000:                      # sotto l'erba il suolo e' terra, non verde
        base = base * (1.08, 1.0, 0.98)
    col = mix(lin(base * 0.94), lin(np.minimum(base * 1.07, 255)), smooth(-1.2, 1.2, mid))
    col = col * (1 + 0.09 * grain + 0.05 * speck + 0.04 * TONE)[..., None]
    if t.get("onde"):
        gy, gx = np.mgrid[0:N, 0:N] / N
        rip = np.sin(2 * np.pi * (3 * gx + 46 * gy) + 1.8 * noise(2.6, 0.35))
        h = h - 0.003 * fine + t["onde"] * rip * smooth(-1.4, 0.6, noise(3))
    if t.get("crepe"):
        e, _ = voronoi(22, 31)
        crack = (1 - smooth(0.015, 0.09, e)) * smooth(0.9 - 2.2 * t["crepe"], 1.5 - 1.6 * t["crepe"], noise(2.5)) * 0.9
        h = h - 0.035 * crack
        col = col * (1 - 0.35 * crack)[..., None]
    ground(h, col)
    if t.get("erba"):
        verde = [(122, 130, 80), (108, 118, 72), (136, 136, 90)]
        paglia = [(158, 144, 104), (146, 128, 92), (172, 158, 120)]
        k = t["secco"]
        pr = np.array([(1 - k) / 3] * 3 + [k / 3] * 3)
        blades(int(t["erba"] * 1.25), h, 0.13, 0.026, [lin(c) for c in verde + paglia],
               np.clip(0.72 + 0.24 * mid, 0.15, 1), prob=pr / pr.sum())
    pietra = [lin(np.minimum(np.asarray(t["colore"]) * f * (0.97, 1.0, 1.06), 235)) for f in (1.0, 1.16, 1.32)]
    if t.get("sassi"):
        stones(t["sassi"], h, 0.012, 0.07, pietra, np.clip(0.75 + 0.3 * speck, 0.15, 1))
    if t.get("grossi"):
        stones(t["grossi"], h, 0.07, 0.16, pietra)


def render(name, t):
    camera_rig.setup(P, P, (PX / 2, -P / 2), 0.0, samples=SAMPLES, px_per_tile=64)
    sc = bpy.context.scene
    # Il centro dell'immagine guarda il centro del periodo a quota zero.
    sc.camera.location = (PX / 2, PY / 2 - 50 * math.cos(math.pi / 4), 50 * math.sin(math.pi / 4))
    sc.render.film_transparent = False
    sc.render.image_settings.color_mode = "RGB"
    sc.cycles.use_denoising = False                   # il filtro impasta la grana
    path = os.path.join(OUT, name + ".png")
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    # Media portata al colore della tabella, poi controllo della giunta.
    im = bpy.data.images.load(path); n = P * 64
    a = np.array(im.pixels[:], dtype=np.float32).reshape(n, n, -1)[..., :3]
    a = np.clip(a * (np.asarray(t["colore"]) / 255 / a.mean((0, 1))), 0, 1)
    seam = max(np.abs(a[0] - a[-1]).mean() / np.abs(np.diff(a, axis=0)).mean(),
               np.abs(a[:, 0] - a[:, -1]).mean() / np.abs(np.diff(a, axis=1)).mean())
    o = bpy.data.images.new("o", n, n, alpha=False)
    o.pixels = np.dstack([a, np.ones((n, n), np.float32)]).ravel()
    o.filepath_raw, o.file_format = path, "PNG"; o.save()
    print("TERRENO %-13s contrasto %.1f  giunta %.2f" % (name, a.mean(2).std() * 255, seam))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(OUT, exist_ok=True)
    for name in args or TERRENI:
        build(name, TERRENI[name]); render(name, TERRENI[name])
    with open(os.path.join(OUT, "colors.lua"), "w") as f:
        f.write("-- Generato da tools/blender/terrain.py: colore medio di ogni terreno.\nreturn {\n")
        for name, t in TERRENI.items():
            f.write('  ["%s"] = {%d, %d, %d},\n' % (name, *t["colore"]))
        f.write("}\n")
