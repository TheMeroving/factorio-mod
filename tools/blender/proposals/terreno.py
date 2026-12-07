"""Proposte per il terreno naturale: tre stili (A sobrio, B rigoglioso, C minerale) per
erba, terra e sabbia. Ogni texture e' un riquadro continuo di P x P tile (si ripete senza
giunte): il rumore e' periodico e gli oggetti vicini al bordo sono copiati dall'altra parte.

Uso: Blender -b -P tools/blender/proposals/terreno.py -- <cartella> <A|B|C> <erba|terra|sabbia> [campioni]
"""
import math, os, sys
import bpy
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import camera_rig

P = 16                       # lato in tile
R2 = math.sqrt(2.0)
PX, PY = float(P), P * R2    # periodo nel mondo (la profondita' e' accorciata dalla camera)
M = 1.5                      # margine ripetuto attorno
N = 1024                     # campioni del rilievo per periodo
out, look, kind = sys.argv[sys.argv.index("--") + 1:][:3]
rest = sys.argv[sys.argv.index("--") + 4:]
samples = int(rest[0]) if rest else 48
rng = np.random.default_rng({"A": 11, "B": 22, "C": 33}[look] + {"erba": 0, "terra": 1, "sabbia": 2}[kind])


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


def blades(n, h, length, width, cols, mask=None, lean=0.75):
    """Fili d'erba: nastri a due segmenti, piegati, piu' scuri alla base."""
    x, y = scatter(n, mask); n = len(x)
    L = length * rng.uniform(0.55, 1.3, n); an = rng.uniform(0, 2 * np.pi, n)
    le = lean * rng.uniform(0.4, 1.3, n); W = width * rng.uniform(0.7, 1.3, n)
    c = np.asarray(cols)[rng.integers(0, len(cols), n)] * rng.uniform(0.75, 1.25, (n, 1))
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


bpy.ops.wm.read_factory_settings(use_empty=True)
TONE = noise(3.5, 0.4)                      # variazione larga, tenue: evita la ripetizione visibile
fine, mid, grain = noise(0.16), noise(1.6, 0.45), noise(0.05, 0.35)

if kind == "erba":
    if look == "A":
        h = 0.03 * mid + 0.005 * fine
        col = mix(lin((96, 88, 64)), lin((82, 82, 54)), smooth(-1, 1, mid)) * (1 + 0.12 * grain[..., None])
        ground(h, col)
        blades(115000, h, 0.13, 0.026, [lin(c) for c in ((122, 130, 80), (108, 118, 72), (136, 136, 90), (150, 140, 100))],
               np.clip(0.75 + 0.2 * mid, 0.25, 1))
        stones(350, h, 0.02, 0.07, [lin((120, 114, 102)), lin((98, 94, 86))])
    elif look == "B":
        h = 0.045 * mid + 0.006 * fine
        ground(h, mix(lin((82, 72, 46)), lin((72, 84, 44)), smooth(-1, 1, mid)) * (1 + 0.12 * grain[..., None]))
        tuft = smooth(0.1, 1.2, noise(0.8))
        blades(150000, h, 0.15, 0.03, [lin(c) for c in ((108, 138, 70), (94, 124, 62), (126, 148, 78), (146, 152, 88))])
        blades(60000, h, 0.27, 0.036, [lin(c) for c in ((116, 148, 72), (138, 162, 84), (100, 130, 66))], tuft, 0.6)
        stones(220, h, 0.04, 0.17, [lin((132, 126, 114)), lin((108, 104, 96))], 1 - tuft, 0.65)
    else:
        bare = smooth(0.0, 0.9, noise(0.9))
        h = 0.025 * mid + 0.005 * fine - 0.02 * bare
        ground(h, mix(lin((84, 88, 66)), lin((120, 115, 105)), bare) * (1 + 0.14 * grain[..., None]))
        blades(120000, h, 0.085, 0.028, [lin(c) for c in ((116, 126, 88), (128, 134, 96), (104, 116, 80), (146, 146, 112))],
               1 - 0.92 * bare)
        stones(14000, h, 0.018, 0.075, [lin(c) for c in ((152, 147, 137), (128, 125, 119), (168, 162, 150))],
               np.clip(bare, 0.06, 1), 0.6)
elif kind == "terra":
    if look == "A":
        h = 0.022 * mid + 0.006 * fine + 0.0035 * grain
        ground(h, mix(lin((104, 90, 71)), lin((122, 107, 86)), smooth(-1.2, 1.2, mid)) * (1 + 0.10 * grain[..., None]))
        stones(16000, h, 0.012, 0.07, [lin(c) for c in ((138, 125, 107), (116, 103, 86), (154, 143, 126))])
    elif look == "B":
        e, cell = voronoi(20, 28)
        crack = (1 - smooth(0.02, 0.10, e)) * smooth(0.0, 0.8, noise(2.5))
        h = 0.035 * mid + 0.009 * fine + 0.004 * grain - 0.05 * crack
        c = mix(lin((118, 90, 62)), lin((138, 108, 76)), smooth(-1.2, 1.2, mid)) * (1 + 0.12 * grain[..., None])
        ground(h, c * (1 - 0.45 * crack[..., None]))
        stones(15000, h, 0.015, 0.09, [lin(c) for c in ((140, 112, 80), (116, 90, 62), (150, 130, 104))])
        stones(130, h, 0.10, 0.26, [lin((138, 122, 100)), lin((120, 104, 84))], None, 0.65)
    else:
        h = 0.022 * mid + 0.007 * fine + 0.003 * grain
        ground(h, mix(lin((100, 95, 86)), lin((118, 112, 102)), smooth(-1, 1, mid)) * (1 + 0.12 * grain[..., None]))
        stones(42000, h, 0.018, 0.085, [lin(c) for c in ((138, 133, 124), (114, 111, 105), (156, 149, 137), (128, 117, 102))],
               np.clip(0.6 + 0.4 * mid, 0.12, 1), 0.6)
        stones(160, h, 0.09, 0.2, [lin((130, 127, 121)), lin((112, 110, 107))])
else:
    gy, gx = np.mgrid[0:N, 0:N] / N
    if look == "A":
        rip = np.sin(2 * np.pi * (3 * gx + 46 * gy) + 1.8 * noise(2.6, 0.35))
        h = 0.018 * mid + 0.010 * rip * smooth(-1.2, 0.8, noise(3)) + 0.0026 * grain
        ground(h, mix(lin((152, 138, 112)), lin((164, 151, 126)), smooth(-1, 1, mid)) * (1 + 0.08 * grain[..., None]))
        stones(2500, h, 0.01, 0.05, [lin((146, 136, 118)), lin((128, 118, 102))])
    elif look == "B":
        rip = np.sin(2 * np.pi * (5 * gx + 36 * gy) + 2.4 * noise(2.6, 0.35))
        h = 0.03 * mid + 0.018 * rip * smooth(-1.6, 0.4, noise(3)) + 0.003 * grain
        ground(h, mix(lin((176, 146, 98)), lin((194, 166, 116)), smooth(-1, 1, mid)) * (1 + 0.06 * grain[..., None]))
        stones(900, h, 0.015, 0.06, [lin((170, 144, 104)), lin((142, 120, 88))])
        stones(70, h, 0.09, 0.24, [lin((166, 146, 114)), lin((148, 130, 102))], None, 0.6)
    else:
        e, cell = voronoi(13, 18)
        plate = smooth(-0.1, 0.5, noise(2.2))
        lev = rng.uniform(-1, 1, 13 * 18)[cell]
        edge = smooth(0.03, 0.14, e)
        h = 0.018 * mid + 0.0028 * grain + plate * (0.028 * edge + 0.014 * lev * edge) + 0.006 * fine
        c = mix(lin((158, 152, 138)), lin((154, 149, 139)), plate) * (1 + 0.07 * (lev * plate)[..., None] + 0.05 * grain[..., None])
        ground(h, c * (1 - 0.3 * (plate * (1 - edge))[..., None]))
        stones(15000, h, 0.012, 0.065, [lin(c) for c in ((158, 154, 144), (134, 131, 124), (172, 167, 154))], 1 - 0.8 * plate)

camera_rig.setup(P, P, (PX / 2, -P / 2), 0.0, samples=samples, px_per_tile=64)
# Il centro dell'immagine deve guardare il centro del periodo a quota zero.
cam = bpy.context.scene.camera
cam.location = (PX / 2, PY / 2 - 50 * math.cos(math.pi / 4), 50 * math.sin(math.pi / 4))
bpy.context.scene.render.film_transparent = False
bpy.context.scene.cycles.use_denoising = samples < 200
bpy.context.scene.render.filepath = os.path.join(out, f"{look}-{kind}.png")
bpy.ops.render.render(write_still=True)
