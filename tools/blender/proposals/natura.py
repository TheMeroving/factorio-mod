"""Proposte per la natura: tre stili (A sobrio, B rigoglioso, C minerale) per alberi, rocce e
giacimenti, tre piu' audaci (D, E, F) per alberi e giacimenti,
altri tre per i soli alberi (G palme e bambu', H deserto, I alberi artificiali di metallo). Ogni immagine e' una striscia trasparente con le ombre, da posare sul terreno.

Uso: Blender -b -P tools/blender/proposals/natura.py -- <cartella> <A..I> <alberi|rocce|minerali> [campioni]
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector, noise as mnoise
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import camera_rig

out, look, kind = sys.argv[sys.argv.index("--") + 1:][:3]
rest = sys.argv[sys.argv.index("--") + 4:]
samples = int(rest[0]) if rest else 64
rng = np.random.default_rng({"A": 5, "B": 6, "C": 7, "D": 8, "E": 9, "F": 10, "G": 11, "H": 12, "I": 13}[look] * 10 + {"alberi": 0, "rocce": 1, "minerali": 2}[kind])
R2 = math.sqrt(2.0)
W = 22                                             # larghezza della striscia in tile
H = {"alberi": 7, "rocce": 4, "minerali": 5}[kind]


def lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def material(name, rough=0.9, metal=0.0, spec=0.2, bump=0.0, scale=6.0, edge=0.0, trans=0.0, emit=0.0, vein=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N, L = nt.nodes, nt.links; b = N["Principled BSDF"]
    a = N.new("ShaderNodeVertexColor"); a.layer_name = "col"; col = a.outputs["Color"]
    if edge:                                       # spigoli chiari e incavi scuri
        g = N.new("ShaderNodeNewGeometry"); r = N.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.44, 0.58
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 1 - edge, 1 + edge
        L.new(g.outputs["Pointiness"], r.inputs["Value"])
        k = N.new("ShaderNodeVectorMath"); k.operation = "SCALE"
        L.new(col, k.inputs[0]); L.new(r.outputs["Result"], k.inputs["Scale"]); col = k.outputs["Vector"]
    if bump:                                       # macchie di colore a grana fine
        t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale * 0.8; t.inputs["Detail"].default_value = 8
        c = N.new("ShaderNodeTexCoord"); L.new(c.outputs["Object"], t.inputs["Vector"])
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.3, 0.7
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 0.62, 1.38
        L.new(t.outputs[0], r.inputs["Value"]); k = N.new("ShaderNodeVectorMath"); k.operation = "SCALE"
        L.new(col, k.inputs[0]); L.new(r.outputs["Result"], k.inputs["Scale"]); col = k.outputs["Vector"]
        t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 6
        c = N.new("ShaderNodeTexCoord"); L.new(c.outputs["Object"], t.inputs["Vector"])
        q = N.new("ShaderNodeBump"); q.inputs["Strength"].default_value = bump; q.inputs["Distance"].default_value = 0.05
        L.new(t.outputs[0], q.inputs["Height"]); L.new(q.outputs["Normal"], b.inputs["Normal"])
    L.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    if vein:                                       # dove met = 1: metallo lucido al posto della roccia
        g = N.new("ShaderNodeAttribute"); g.attribute_name = "met"
        for inp, lo, hi in (("Metallic", 0.0, vein[0]), ("Roughness", rough, vein[1]), ("Emission Strength", 0.0, vein[2])):
            q = N.new("ShaderNodeMapRange"); q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = lo, hi
            L.new(g.outputs["Fac"], q.inputs["Value"]); L.new(q.outputs["Result"], b.inputs[inp])
        L.new(col, b.inputs["Emission Color"])
    if emit:
        L.new(col, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if trans:
        t = N.new("ShaderNodeBsdfTranslucent"); L.new(col, t.inputs["Color"])
        s = N.new("ShaderNodeMixShader"); s.inputs["Fac"].default_value = trans
        L.new(b.outputs["BSDF"], s.inputs[1]); L.new(t.outputs["BSDF"], s.inputs[2])
        L.new(s.outputs["Shader"], N["Material Output"].inputs["Surface"])
    return m


def mesh(name, verts, faces, colors, mat, smooth=False):
    me = bpy.data.meshes.new(name); k = faces.shape[1]
    me.vertices.add(len(verts)); me.vertices.foreach_set("co", verts.astype(np.float32).ravel())
    me.loops.add(faces.size); me.loops.foreach_set("vertex_index", faces.astype(np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, k, dtype=np.int32))
    me.update(calc_edges=True)
    at = me.color_attributes.new("col", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.c_[np.clip(colors, 0, 1), np.ones(len(colors))].astype(np.float32).ravel())
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    if smooth: me.shade_smooth()
    return ob


# ------------------------------------------------------------------ alberi
def tubes(paths, color, mat, sides=10):
    """Rami: ogni percorso e' (punti, raggi). Raggio increspato per la corteccia."""
    V, F, C, n0 = [], [], [], 0
    for P, r in paths:
        P = np.asarray(P, float); r = np.asarray(r, float)
        for k in (0.75, 0.0):                      # estremita' arrotondata: niente buchi ai nodi
            P = np.concatenate([P, P[-1:] + unit(P[-1] - P[-2]) * r[-1] * 0.5]); r = np.append(r, r[-1] * k if k else 1e-4)
        n = len(P)
        s = 22 if r[0] > 0.1 else (sides if r[0] > 0.03 else 5)
        t = unit(np.gradient(P, axis=0))
        ref = np.where(np.abs(t[:, 2:3]) > 0.9, [[1.0, 0, 0]], [[0, 0, 1.0]])
        u = unit(np.cross(t, ref)); v = np.cross(t, u)
        a = np.arange(s) / s * 2 * np.pi; ridge = rng.uniform(0.82, 1.12, s)
        rr = r[:, None] * (ridge if s == 22 else 1) * (rng.uniform(0.95, 1.05, (n, s)) if s == 22 else 1)
        ring = P[:, None] + rr[..., None] * (u[:, None] * np.cos(a)[None, :, None] + v[:, None] * np.sin(a)[None, :, None])
        V.append(ring.reshape(-1, 3))
        tone = (ridge - 0.5) * 1.6 if s == 22 else np.ones(s)
        C.append((np.asarray(color)[None, None] * tone[None, :, None] * 1.35 * rng.uniform(0.85, 1.15, (n, s, 1))).reshape(-1, 3))
        i = np.arange(n - 1)[:, None] * s; j = np.arange(s)[None]; k = (j + 1) % s
        F.append(np.stack([i + j, i + k, i + s + k, i + s + j], -1).reshape(-1, 4) + n0); n0 += n * s
    mesh("rami", np.concatenate(V), np.concatenate(F), np.concatenate(C), mat, True)


def leaves(P, D, length, width, cols, mat, shade=None, droop=0.0, normal=None):
    """Foglie: rombi piegati lungo la nervatura. P = attacco, D = direzione."""
    n = len(P); L = length * rng.uniform(0.7, 1.25, n)[:, None]; w = width * rng.uniform(0.75, 1.2, n)[:, None]
    D = D + [0, 0, -droop]
    q = rng.standard_normal((n, 3)) if normal is None else unit(normal + 0.35 * rng.standard_normal((n, 3)))
    if normal is not None: D = D - (D * q).sum(1)[:, None] * q * 0.85
    D = unit(D); s = unit(np.cross(D, q)); u = np.cross(s, D)
    V = np.stack([P, P + D * L * 0.45 + s * w / 2 + u * w * 0.18, P + D * L, P + D * L * 0.45 - s * w / 2 + u * w * 0.18], 1)
    c = np.asarray(cols)[rng.integers(0, len(cols), n)] * rng.uniform(0.75, 1.25, (n, 1))
    if shade is not None: c = c * shade[:, None]
    b = np.arange(n)[:, None] * 4
    F = np.concatenate([b + [0, 1, 2], b + [0, 2, 3]])
    mesh("foglie", V.reshape(-1, 3), F, np.repeat(c, 4, 0), mat)


def walk(p, d, length, steps, wobble, up):
    P = [np.array(p, float)]; d = unit(np.array(d, float))
    for _ in range(steps):
        d = unit(d + wobble * rng.standard_normal(3) + [0, 0, up]); P.append(P[-1] + d * length / steps)
    return np.array(P), d


def roots(base, r, n, reach, paths, thick=1.0):
    for i in range(n):
        a = i / n * 2 * np.pi + rng.uniform(-0.3, 0.3); d = np.array([math.cos(a), math.sin(a), 0])
        q = np.array([base + d * r * 0.3 + [0, 0, r * 2.2], base + d * r * 0.95 + [0, 0, r * 0.95],
                      base + d * (r + reach * 0.5) + [0, 0, r * 0.28], base + d * (r + reach) + [0, 0, -0.05]])
        paths.append((q, np.array([0.55, 0.5, 0.32, 0.08]) * r * thick))


def grow(p, d, length, r, depth, paths, tips, spread, up, kids=(2, 4)):
    P, e = walk(p, d, length, 6, 0.13, up)
    paths.append((P, np.linspace(r, r * 0.62, len(P))))
    if depth == 0:
        tips.append((P[-1], e)); tips.append((P[3], e)); return
    for i in range(rng.integers(*kids) + 1):
        a = rng.uniform(0, 2 * np.pi); s = unit(np.cross(e, [math.cos(a), math.sin(a), 0.3]))
        k = len(P) - 1 if i < 2 else rng.integers(3, len(P))
        grow(P[k] - e * r * 0.5, unit(e + s * spread * rng.uniform(0.7, 1.3)), length * rng.uniform(0.6, 0.85), r * 0.6, depth - 1, paths, tips, spread, up, kids)


def broadleaf(x, y, h, trunk, r, spread, bark, cols, leafmat, barkmat, clump=0.36, per=64, size=(0.17, 0.11), up=0.06,
              flat=0.7, depth=3, fit=None, droop=0.15):
    base = np.array([x, y, 0.0]); paths, tips = [], []
    P, d = walk(base, [rng.uniform(-.08, .08), rng.uniform(-.08, .08), 1], trunk, 9, 0.05, 0.1)
    z = np.linspace(0, 1, len(P)); paths.append((P, r * (1 - 0.35 * z + 0.45 * np.exp(-z * 9))))
    roots(base, r, 7, r * 1.6, paths)
    n = 5
    for i in range(n):
        a = i / n * 2 * np.pi + rng.uniform(-0.4, 0.4)
        grow(P[-1 - (i % 2)] - [0, 0, r * 0.6], [math.cos(a) * spread, math.sin(a) * spread, 1], (h - trunk) * 0.42, r * 0.5, depth - 1, paths, tips, spread, up)
    grow(P[-1], d, (h - trunk) * 0.45, r * 0.55, depth - 1, paths, tips, spread * 0.9, up)
    T = np.array([t[0] for t in tips])
    if fit:                                        # chioma riportata alla misura voluta
        c = T.mean(0); k = fit / np.percentile(np.hypot(*(T[:, :2] - base[:2]).T), 92)
        top = P[-1]
        for q, _ in paths[8:]: q[:, :2] = top[:2] + (q[:, :2] - top[:2]) * np.clip((q[:, 2:3] - 0) / max(top[2], .1), 0, 1) * k
        T[:, :2] = top[:2] + (T[:, :2] - top[:2]) * k
    tubes(paths, bark, barkmat)
    c = T.mean(0); n = len(T) * per
    d = unit(rng.standard_normal((n, 3))); rad = clump * rng.random(n) ** 0.45
    Q = np.repeat(T, per, 0) + d * rad[:, None] * [1, 1, flat]
    o = unit(Q - c); tone = np.repeat(rng.uniform(0.8, 1.2, len(T)), per)
    shade = np.clip(0.95 + 0.55 * rad / clump * d[:, 2], 0.3, 1.5) * tone
    leaves(Q, 0.5 * o + rng.standard_normal((n, 3)), *size, cols, leafmat, shade, droop, d + 0.5 * o + [0, 0, 0.35])


def conifer(x, y, h, r0, bark, cols, leafmat, barkmat, whorls=17, r=0.14, droop=0.28, density=1.0, start=0.12, needle=(0.16, 0.042)):
    base = np.array([x, y, 0.0]); P, _ = walk(base, [0, 0, 1], h, 16, 0.012, 0.15)
    z = np.linspace(0, 1, len(P)); paths = [(P, r * (1.03 - z) + 0.06 * np.exp(-z * 14))]
    roots(base, r * 1.2 if r < 0.3 else r * 0.95, 6 if r < 0.3 else 11, min(r * 1.3, 0.3), paths, 1.0 if r < 0.3 else 0.5)
    QP, QD, QS = [], [], []
    for i in range(whorls):
        t = start + (0.97 - start) * (i / (whorls - 1)) ** 0.9
        p0 = P[0] + (P[-1] - P[0]) * 0; k = t * (len(P) - 1); j = min(int(k), len(P) - 2); p0 = P[j] + (P[j + 1] - P[j]) * (k - j)
        R = r0 * (1 - t) ** 0.85 + 0.12; nb = max(4, int(11 * (1 - t) + 4))
        off = rng.uniform(0, 6)
        for b in range(nb):
            a = off + b / nb * 2 * np.pi + rng.uniform(-0.2, 0.2); L = R * rng.uniform(0.72, 1.12)
            s = np.linspace(0, 1, 9); q = p0 + np.c_[np.cos(a) * L * s, np.sin(a) * L * s, L * (0.22 * s - droop * 2 * s ** 1.6 + 0.35 * s ** 4)]
            paths.append((q, np.linspace(0.022, 0.006, 9)))
            m = int(330 * L * density) + 30; u = rng.random(m) ** 0.75
            c = np.array([np.interp(u, s, q[:, g]) for g in range(3)]).T
            side = np.array([-math.sin(a), math.cos(a), 0]); w = 0.34 * L ** 0.6 * (1 - u) ** 0.7 + 0.03
            v = rng.uniform(-1, 1, m); c = c + side * (v * w)[:, None] + [0, 0, 1] * (-0.16 * np.abs(v) * w + rng.normal(0, 0.018, m))[:, None]
            fw = np.array([math.cos(a), math.sin(a), 0.0])
            QP.append(c); QD.append(fw + side * v[:, None] * 0.9 + rng.normal(0, 0.35, (m, 3)) + [0, 0, 0.18])
            QS.append(0.45 + 1.15 * u + rng.uniform(-0.1, 0.1))
    tubes(paths, bark, barkmat)
    leaves(np.concatenate(QP), np.concatenate(QD), *needle, cols, leafmat, np.concatenate(QS))


def bare(x, y, h, r, bark, barkmat, spread=0.8, depth=4, up=0.02):
    base = np.array([x, y, 0.0]); paths, tips = [], []
    P, d = walk(base, [rng.uniform(-.2, .2), 0, 1], h * 0.35, 8, 0.09, 0.05)
    z = np.linspace(0, 1, len(P)); paths.append((P, r * (1 - 0.3 * z + 0.4 * np.exp(-z * 9)))); roots(base, r, 6, r * 2.2, paths)
    for i in range(5):
        a = i * 2.1 + rng.uniform(-.4, .4)
        grow(P[-1] - d * r * 0.7, [math.cos(a) * spread, math.sin(a) * spread, 0.9], h * 0.27, r * 0.6, depth - 1, paths, tips, spread, up, (1, 3))
    tubes(paths, bark, barkmat); return tips


# ------------------------------------------------------------------ rocce
def ico(sub):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); o = bpy.context.object
    v = np.array([q.co[:] for q in o.data.vertices]); f = np.array([p.vertices[:] for p in o.data.polygons])
    bpy.data.objects.remove(o); return v, f


def fbm(P, scale, octaves=5):
    return np.array([mnoise.fractal(Vector(p * scale), 1.0, 2.0, octaves) for p in P])


def cells(P, scale):
    """Celle di Voronoi: distanza dal bordo e un numero casuale fisso per cella."""
    e, h = np.zeros(len(P)), np.zeros(len(P))
    for i, p in enumerate(P):
        d, q = mnoise.voronoi(Vector(p * scale)); e[i] = d[1] - d[0]; h[i] = math.sin(q[0][0] * 127.1 + q[0][1] * 311.7 + q[0][2] * 74.7) * 43758.5 % 1
    return e, h


def rock(c, size, cols, mat, cuts=14, rough=0.05, sub=5, turn=None, strata=0.0, moss=None, hard=(0.55, 0.85), crack=0.0, flat=False, vein=None):
    """Blocco: sfera tagliata da piani casuali, poi increspata. strata = gradini orizzontali."""
    v, f = ICO[sub]; v = v.copy()
    for _ in range(cuts):
        d = unit(rng.standard_normal(3)); t = rng.uniform(*hard); v -= np.maximum(v @ d - t, 0)[:, None] * d
    n = unit(v); seed = rng.uniform(0, 90, 3); N1 = fbm(v + seed, 1.7); v = v + n * (rough * N1)[:, None]
    v = v + n * (rough * 0.35 * fbm(v + seed, 6))[:, None]
    dark = 1.0
    if crack:                                      # blocchi sfalsati e fessure scure, allungati in verticale
        q = (v + 0.05 * N1[:, None] + seed) * [1, 1, 0.55]
        for sc, k in ((1.35, 1.0), (3.1, 0.22)):
            e, h = cells(q, sc); g = np.clip(e / (0.09 if k == 1 else 0.05), 0, 1); g = g * g * (3 - 2 * g)
            v = v + n * (crack * k * (1.3 * (h - 0.5) + 0.4 * (g - 1)))[:, None]; dark = dark * (1 - 0.6 * k ** 0.5 * (1 - g)) * (1 + 0.3 * k ** 0.5 * (h - 0.5))
    ore = None
    if vein is not None:                           # vene fra i blocchi e qualche blocco intero di minerale
        e, h = cells((v + 0.12 * N1[:, None] + seed) * [1, 1, 0.8], 1.6); e2, _ = cells(v + 0.1 * N1[:, None] + seed * 2, 3.4)
        ore = np.clip((0.085 - e) / 0.03, 0, 1); ore = np.maximum(ore, np.clip((0.04 - e2) / 0.02, 0, 1) * (h > 0.6)); ore = np.maximum(ore, (h > 0.80) * np.clip(e / 0.04, 0, 1))
        v = v + n * (0.045 * ore + 0.05 * ore * fbm(v + seed, 7))[:, None]
    if strata:
        s = np.sin(v[:, 2] * 13 + 2.2 * N1); v[:, :2] *= (1 + strata * np.sign(s) * np.abs(s) ** 0.4)[:, None]
    v = v * size; a = rng.uniform(0, 6.28) if turn is None else turn
    v = np.c_[v[:, 0] * math.cos(a) - v[:, 1] * math.sin(a), v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a), v[:, 2]] + c
    k = np.clip(0.5 + 0.9 * fbm(v + seed, 1.1), 0, 1)[:, None]
    C = np.asarray(cols[0]) * (1 - k) + np.asarray(cols[1]) * k
    if strata: C = C * (1 + 0.22 * np.sin(v[:, 2] * 17 + 2 * N1))[:, None]
    if ore is not None:
        o = ore[:, None]; C = C * (1 - o) + np.asarray(vein) * o * rng.uniform(0.85, 1.15); dark = np.maximum(dark, ore * 0.95)
    ob = mesh("roccia", v, f, (C := C * np.reshape(dark, (-1, 1)) * rng.uniform(0.9, 1.1)), mat, not flat)
    if ore is not None:
        ob.data.attributes.new("met", "FLOAT", "POINT").data.foreach_set("value", ore.astype(np.float32))
    if moss is not None:
        ob.data.update(); no = np.zeros(len(v) * 3, np.float32); ob.data.vertex_normals.foreach_get("vector", no)
        up = no.reshape(-1, 3)[:, 2] + 0.9 * fbm(v + seed, 2.6)
        m = np.clip((up - 0.62) * 5, 0, 1)[:, None]; C = C * (1 - m) + np.asarray(moss) * m * rng.uniform(0.75, 1.25, (len(v), 1))
        ob.data.color_attributes["col"].data.foreach_set("color", np.c_[np.clip(C, 0, 1), np.ones(len(C))].astype(np.float32).ravel())
    return ob


def prism(c, r, h, sides, axis, cols, mat, tip=0.0, worn=0.06):
    """Prisma a piu' lati: colonna di basalto (tip 0) o cristallo a punta (tip > 0)."""
    axis = unit(np.asarray(axis, float)); u = unit(np.cross(axis, [0.3, 1, 0.1])); w = np.cross(axis, u)
    a = (np.arange(sides) + rng.uniform(0, 1)) / sides * 2 * np.pi; k = r * rng.uniform(0.85, 1.15, sides)
    ring = u * np.cos(a)[:, None] * k[:, None] + w * np.sin(a)[:, None] * k[:, None]
    b = worn * r; lev = [(0, 1.0), (h - b - tip, 1.0), (h - tip, 1 - worn * 2 if not tip else 0.9), (h, 0.12 if tip else 0.0)]
    V = np.concatenate([np.asarray(c) + axis * z + ring * s for z, s in lev])
    F = np.array([[i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j]
                  for i in range(3) for j in range(sides)])
    C = np.asarray(cols[rng.integers(0, len(cols))]) * rng.uniform(0.8, 1.2) * np.repeat([0.6, 0.95, 1.2, 1.25], sides)[:, None]
    return mesh("prisma", V, F, np.broadcast_to(C, (len(V), 3)), mat)


def box(c, s, ax, ay, cols, mat):
    """Cubo smussato orientato a caso (ematite, pirite)."""
    q = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); b = 0.86
    V = np.concatenate([q * [1, b, b], q * [b, 1, b], q * [b, b, 1]]) * s
    for a, (i, j) in ((ax, (1, 2)), (ay, (0, 2)), (rng.uniform(0, 6.28), (0, 1))):
        u, w = V[:, i].copy(), V[:, j].copy(); V[:, i], V[:, j] = u * math.cos(a) - w * math.sin(a), u * math.sin(a) + w * math.cos(a)
    import bmesh
    bm = bmesh.new(); [bm.verts.new(v) for v in V + c]; bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.index_update(); V = np.array([v.co[:] for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    col = np.asarray(cols[rng.integers(0, len(cols))]) * rng.uniform(0.8, 1.2)
    return mesh("cubo", V, F, np.broadcast_to(col, (len(V), 3)), mat)


def plates(pts, mask, c1, c2, x0, mat, gap=0.035, h=0.07):
    """Lastre a filo del suolo: celle di Voronoi ritagliate, smussate e leggermente inclinate."""
    P = np.array(pts); V, F, C, n = [], [], [], 0
    for i, p in enumerate(P):
        if not mask(p): continue
        poly = [p + np.array([math.cos(a), math.sin(a)]) * min(0.75, 1.1 * np.sort(np.hypot(*(P - p).T))[2]) for a in np.linspace(0, 2 * np.pi, 13)[:-1] + rng.uniform(0, 1)]
        for j in np.argsort(np.hypot(*(P - p).T))[1:14]:
            m, d = (P[j] + p) / 2, unit(P[j] - p); new = []
            for a, b in zip(poly, poly[1:] + poly[:1]):
                da, db = (a - m) @ d + gap / 2, (b - m) @ d + gap / 2
                if da <= 0: new.append(a)
                if da * db < 0: new.append(a + (b - a) * da / (da - db))
            poly = new
            if not poly: break
        if len(poly) < 3: continue
        q = np.array(poly); c = q.mean(0); k = len(q); z = h * rng.uniform(0.4, 2.6); t = rng.normal(0, 0.16, 2)
        r = np.maximum(np.hypot(*(q - c).T), 0.02)[:, None]
        top = lambda Q, zz: np.c_[Q + [x0, 0], np.maximum(zz + (Q - c) @ t, 0.012)]
        a, b, e = c + (q - c), c + (q - c) * (1 - 0.018 / r), c + (q - c) * np.maximum(1 - 0.055 / r, 0.2)
        V += [np.c_[a + [x0, 0], np.zeros(k)], top(b, z * 0.7), top(e, z), top(c[None], z)]
        ring = np.arange(k); nx = (ring + 1) % k
        for l in (0, k): F += [np.c_[ring + l, nx + l, nx + l + k], np.c_[ring + l, nx + l + k, ring + l + k]]; F[-1] += n; F[-2] += n
        F.append(np.c_[ring + 2 * k, nx + 2 * k, np.full(k, 3 * k)] + n); w = rng.random(); col = (c1 * w + c2 * (1 - w)) * rng.uniform(0.6, 1.35)
        C.append(np.concatenate([np.tile(col * 0.35, (k, 1)), np.tile(col * 0.9, (k, 1)), np.tile(col, (k + 1, 1))])); n += 3 * k + 1
    mesh("lastre", np.concatenate(V), np.concatenate(F), np.concatenate(C), mat)


def cap(c, R, h, top, under, mat, tilt=(0, 0), ribs=0, wave=0.04, hole=0.06, spots=None):
    """Cappello o disco a cupola: sopra con nervature, sotto chiaro e cavo."""
    na, nr = 96, 22; a = np.arange(na) / na * 2 * np.pi; rr = np.linspace(hole, 1, nr); ph = rng.uniform(0, 6.28, 3)
    edge = 1 + wave * (np.sin(3 * a + ph[0]) + 0.7 * np.sin(5 * a + ph[1]) + 0.5 * np.sin(8 * a + ph[2]))
    V, C = [], []
    for side in (0, 1):
        for k in (rr if side == 0 else rr[::-1]):
            z = h * (1 - k ** 2.2) - 0.10 * h * side * (1 - k ** 6) - 0.05 * h * (k > 0.97)
            rib = np.abs(np.sin(a * ribs / 2)) if ribs else np.ones(na)
            V.append(np.c_[np.cos(a) * R * k * edge, np.sin(a) * R * k * edge, np.full(na, z) + (0.035 * R * k * (rib - 0.6) if ribs else 0)])
            col = np.asarray(top) * (0.62 + 0.55 * k) if side == 0 else np.asarray(under) * (0.6 + 0.5 * k)
            if side == 0 and k > 0.93: col = np.asarray(under) * 0.9
            c_ = np.tile(col, (na, 1)) * (0.72 + 0.4 * rib)[:, None] * rng.uniform(0.94, 1.06, (na, 1)); C.append(c_)
    V = np.concatenate(V); V[:, 2] += V[:, 0] * tilt[0] + V[:, 1] * tilt[1]; n = 2 * nr
    i = np.arange(n - 1)[:, None] * na; j = np.arange(na)[None]; k = (j + 1) % na
    ob = mesh("cappello", V + c, np.stack([i + j, i + k, i + na + k, i + na + j], -1).reshape(-1, 4), np.concatenate(C), mat, True)
    if spots is not None:
        for _ in range(int(10 * R) + 3):
            b, q = rng.uniform(0, 6.28), rng.uniform(0.1, 0.85); x, y = math.cos(b) * q * R, math.sin(b) * q * R; s = R * rng.uniform(0.04, 0.1)
            v, f = ICO[3]; mesh("macchia", v * [s, s, s * 0.45] + c + [x, y, h * (1 - q ** 2.2) + x * tilt[0] + y * tilt[1]], f, np.tile(spots, (len(v), 1)), mat, True)
    return ob


def curtain(T, length, cols, mat, barkmat, bark, per=3, size=(0.12, 0.045), spread=0.12):
    """Fronde pendenti (salice): fili che scendono dai rami, con foglioline."""
    paths, QP, QD, QS = [], [], [], []
    for p in T:
        for _ in range(per):
            q0 = p + rng.normal(0, spread, 3); L = min(length * rng.uniform(0.6, 1.15), q0[2] - 0.35)
            if L < 0.3: continue
            s = np.linspace(0, 1, 8); o = rng.normal(0, 0.16, 2)
            q = q0 + np.c_[o[0] * np.sin(s * 2.2), o[1] * np.sin(s * 2.2), 0.12 * np.sin(s * 3.1) - L * s ** 1.15]; paths.append((q, np.full(8, 0.007)))
            m = int(L * 30); u = np.sort(rng.random(m)); QP.append(np.array([np.interp(u, s, q[:, g]) for g in range(3)]).T)
            QD.append(rng.normal(0, 0.55, (m, 3)) + [0, 0, -0.8]); QS.append(np.full(m, rng.uniform(0.75, 1.3)) * (1.15 - 0.35 * u))
    tubes(paths, bark, barkmat); leaves(np.concatenate(QP), np.concatenate(QD), *size, cols, mat, np.concatenate(QS))


def giant(x, y, trunk, r, belly, limbs, reach, rise, depth, bark, barkmat, nroot=9, spread=0.8, up=0.05, size=1.0):
    """Tronco sagomato (belly = raggi lungo l'altezza) e rami maestri; restituisce le punte."""
    base = np.array([x, y, 0.0]); P, d = walk(base, [0, 0, 1], trunk, len(belly) - 1, 0.03, 0.2); paths = [(P, r * np.array(belly))]; tips = []
    roots(base, r * belly[0] * 0.95, nroot, min(r * 0.9, 0.35), paths, 0.6 if r < 0.5 else 0.4)
    for i in range(limbs):
        a = i / limbs * 2 * np.pi + rng.uniform(-.25, .25); e = np.array([math.cos(a), math.sin(a), 0]); w = r * belly[-1]
        grow(P[-1] + e * w * 0.4 - [0, 0, w * 0.8], e * reach + [0, 0, rise], size * (reach + rise) / 1.6, w * 0.42, depth, paths, tips, spread, up, (1, 3))
    tubes(paths, bark, barkmat); return np.array([t[0] for t in tips])


def tufts(T, clump, per, size, cols, mat, flat=0.6, up=0.35):
    n = len(T) * per; d = unit(rng.standard_normal((n, 3))); rad = clump * rng.random(n) ** 0.45
    shade = np.clip(0.95 + 0.55 * rad / clump * d[:, 2], 0.3, 1.5) * np.repeat(rng.uniform(0.8, 1.2, len(T)), per)
    leaves(np.repeat(T, per, 0) + d * rad[:, None] * [1, 1, flat], rng.standard_normal((n, 3)) + d * 0.5, *size, cols, mat, shade, 0.0, d + [0, 0, up])


def arc(p, a, L, rise, fall, n=14):
    s = np.linspace(0, 1, n); return np.asarray(p) + np.c_[np.cos(a) * L * s, np.sin(a) * L * s, L * (rise * s - fall * s ** 2)]


def palm(p, count, L, cols, mat, rib, barkmat, rise=(-0.5, 1.5), fall=1.0, leaf=0.42, width=0.035, per=60):
    """Chioma di fronde pennate: nervatura arcuata con foglioline ai due lati."""
    paths, QP, QD, QS = [], [], [], []
    for b in range(count):
        a = b * 2.39996 + rng.uniform(-.15, .15); t = (b + 0.5) / count; l = L * rng.uniform(0.85, 1.12); q = arc(p, a, l, rise[0] + (rise[1] - rise[0]) * t, fall)
        paths.append((q, np.linspace(0.026, 0.006, 14))); u = np.repeat(np.linspace(0.12, 1, per), 2); sd = np.tile([1, -1], per); side = np.array([-math.sin(a), math.cos(a), 0])
        d = np.array([np.interp(u, np.linspace(0, 1, 14), np.gradient(q[:, g])) for g in range(3)]).T; k = np.sin(np.pi * np.clip(u * 0.9 + 0.1, 0, 1)) ** 0.5
        QP.append(np.array([np.interp(u, np.linspace(0, 1, 14), q[:, g]) for g in range(3)]).T); QD.append((side * sd[:, None] + unit(d) * 0.75 + [0, 0, -0.28]) * (0.3 + k)[:, None]); QS.append((0.6 + 0.5 * t) * (0.8 + 0.4 * u) * rng.uniform(0.85, 1.15))
    tubes(paths, rib, barkmat); leaves(np.concatenate(QP), np.concatenate(QD), leaf, width, cols, mat, np.concatenate(QS))


def blade(p, a, L, w, rise, fall, col, mat, n=18, fold=0.25, tip=0.6, spike=False, ribs=True):
    """Foglia larga in un pezzo solo (banano, agave) o paletta di lamiera."""
    q = arc(p, a, L, rise, fall, n); s = np.linspace(0, 1, n); side = np.array([-math.sin(a), math.cos(a), 0]); v = np.linspace(-1, 1, 9)
    k = (1 - s) ** 0.7 * (0.75 + 0.5 * s) if spike else np.sin(np.pi * np.clip(s * (1 - 0.04) + 0.04, 0, 1) ** tip) ** 0.6
    wv = w * k[:, None] * v[None] * (rng.uniform(0.9, 1.05, (n, 1)) if ribs else 1)
    V = q[:, None] + side * wv[..., None] + np.array([0, 0, 1.0]) * (fold * np.abs(wv) - (0.35 * wv ** 2 / w if not spike else 0))[..., None]
    C = np.asarray(col) * ((0.82 + 0.28 * (np.arange(n) % 2)) if ribs else np.ones(n))[:, None, None] * (1.0 + 0.5 * (np.abs(v) < 0.1))[None, :, None] * (0.7 + 0.45 * s)[:, None, None]
    i = np.arange(n - 1)[:, None] * 9; j = np.arange(8)[None]; mesh("lama", V.reshape(-1, 3), np.stack([i + j, i + j + 1, i + 10 + j, i + 9 + j], -1).reshape(-1, 4), C.reshape(-1, 3), mat, True)


def ribbed(P, r, ribs, col, mat, spines=None, smat=None):
    """Fusto a coste con la punta tonda (cactus)."""
    P = np.asarray(P, float); m = 64; s = np.linspace(0, len(P) - 1, m); P = np.array([np.interp(s, np.arange(len(P)), P[:, g]) for g in range(3)]).T
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; R = r * np.sqrt(np.clip(1 - np.clip((l - l[-1] + r * 1.3) / (r * 1.3), 0, 1) ** 2, 1e-4, 1)) * (0.86 + 0.14 * np.clip(l / (3 * r), 0, 1))
    t = unit(np.gradient(P, axis=0)); u = unit(np.cross(t, [[0.02, 1, 0.03]])); w = np.cross(t, u); k = ribs * 6; a = np.arange(k) / k * 2 * np.pi; h = np.abs(np.cos(a * ribs / 2)) ** 0.8
    D = u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]; V = P[:, None] + D * (R[:, None] * (0.74 + 0.26 * h))[..., None]
    C = np.asarray(col) * (0.35 + 0.85 * h)[None, :, None] * rng.uniform(0.93, 1.07, (m, k, 1)); i = np.arange(m - 1)[:, None] * k; j = np.arange(k)[None]; x = (j + 1) % k
    mesh("cactus", V.reshape(-1, 3), np.stack([i + j, i + x, i + k + x, i + k + j], -1).reshape(-1, 4), C.reshape(-1, 3), mat, True)
    if spines is not None:
        e = np.arange(0, k, 6); q = V[2::2][:, e].reshape(-1, 3); d = D[2::2][:, e].reshape(-1, 3); q, d = np.repeat(q, 4, 0), np.repeat(d, 4, 0); leaves(q, d + rng.normal(0, 0.6, q.shape), 0.07, 0.012, spines, smat)


def pole(a, b, r, col, mat, sides=24):
    """Cilindro liscio fra due punti, con le basi chiuse."""
    a, b = np.asarray(a, float), np.asarray(b, float); t = unit(b - a); u = unit(np.cross(t, [0.31, 0.9, 0.2])); w = np.cross(t, u); q = np.arange(sides) / sides * 2 * np.pi
    c = u * np.cos(q)[:, None] + w * np.sin(q)[:, None]; e = min(0.15 * r, 0.02); L = np.linalg.norm(b - a)
    V = np.concatenate([a + c * 1e-4, a + c * (r - e), a + t * e + c * r, a + t * (L - e) + c * r, b + c * (r - e), b + c * 1e-4]); i = np.arange(5)[:, None] * sides; j = np.arange(sides)[None]; x = (j + 1) % sides
    mesh("tubo", V, np.stack([i + j, i + x, i + sides + x, i + sides + j], -1).reshape(-1, 4), np.tile(col, (len(V), 1)), mat)


def slabbox(c, ax, ay, sx, sy, h, col, mat):
    """Pannello: centro, due assi nel piano, misure."""
    ax = unit(np.asarray(ax, float)); ay = np.asarray(ay, float); ay = unit(ay - ax * (ax @ ay)); az = np.cross(ax, ay)
    V = np.array([np.asarray(c) + ax * x * sx / 2 + ay * y * sy / 2 + az * z * h / 2 for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    mesh("pannello", V, np.array([[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]), np.tile(col, (8, 1)), mat)


# ------------------------------------------------------------------ scene
bpy.ops.wm.read_factory_settings(use_empty=True)
rig = camera_rig.setup(W, H, (0, 0), 0.0, samples=samples, px_per_tile=64)
yb = lambda sy: -sy * R2                           # riga sullo schermo (in tile, giu' positivo) -> Y nel mondo
bpy.ops.mesh.primitive_plane_add(size=90); bpy.context.object.is_shadow_catcher = True
ICO = {6: ico(5), 3: ico(3), 5: ico(6) if kind == "rocce" else ico(4)}

if kind == "alberi":
    bk = material("corteccia", 0.95, bump=0.7, scale=9); lf = material("foglie", 0.65, spec=0.3, trans=0.25)
    G = lambda *c: [lin(q) for q in c]; y = yb(2.75)
    xs = [-9.2, -5.6, -1.9, 1.9, 5.6, 9.2]
    if look == "D":                                # foresta aliena: dischi, cappelli, baccelli, code di cavallo
        sk = material("pelle", 0.55, spec=0.4, bump=0.25, scale=5, trans=0.12); stem = lin((168, 146, 118)); cream = lin((224, 204, 164))
        for x, hgt, n, R, top in ((xs[0], 6.6, 5, 1.35, (58, 122, 116)), (xs[3], 5.0, 4, 1.15, (168, 92, 62))):   # dischi sovrapposti
            P, _ = walk([x, y, 0], [0.05, 0, 1], hgt, 14, 0.04, 0.12); paths = [(P, 0.15 * (1.05 - 0.6 * np.linspace(0, 1, 15)) + 0.12 * np.exp(-np.linspace(0, 9, 15)))]
            roots(np.array([x, y, 0.0]), 0.2, 7, 0.3, paths); tubes(paths, stem, bk)
            for i in range(n):
                t = 0.36 + 0.64 * i / (n - 1); q = P[int(t * 14)] + rng.normal(0, 0.07, 3) * [1, 1, 0]
                cap(q - [0, 0, 0.12], R * (1 - 0.6 * (i / (n - 1)) ** 1.3) * rng.uniform(0.92, 1.08), 0.34, lin(top), cream, sk, rng.normal(0, 0.1, 2), 34, hole=0.03)
        for dx, dy, hgt, R in ((0, 0.2, 4.9, 1.3), (-0.95, -0.2, 2.7, 0.75), (0.85, -0.5, 1.9, 0.6), (0.3, -0.9, 1.0, 0.36)):   # cappelli
            P, _ = walk([xs[1] + dx, y + dy, 0], [rng.uniform(-.12, .12), 0, 1], hgt, 12, 0.03, 0.1); tubes([(P, R * (0.15 + 0.12 * np.exp(-np.linspace(0, 7, 13))))], cream * 0.75, bk)
            cap(P[-1] - [0, 0, 0.22 * R], R, 0.62 * R, lin((156, 112, 70)), cream, sk, rng.normal(0, 0.08, 2), 46, 0.05, 0.01)
        T = giant(xs[2], y, 2.4, 0.26, np.linspace(1.3, 0.8, 8), 5, 0.9, 1.1, 2, lin((98, 84, 92)), bk, 7)       # baccelli
        v, f = ICO[5]; pod = material("baccello", 0.3, spec=0.6, trans=0.45)
        for p in T:
            s = rng.uniform(0.15, 0.3); g = np.clip(0.5 + 0.5 * v[:, 2:3], 0, 1); rb = 1 - 0.1 * np.abs(np.sin(np.arctan2(v[:, 1], v[:, 0]) * 4)) ** 6
            mesh("baccello", v * rb[:, None] * [s, s, s * 1.25] + p, f, lin((74, 136, 108)) * (1 - g) + lin((200, 196, 112)) * g, pod, True)
        for dx, dy, hgt in ((-0.7, 0.2, 5.6), (0.2, 0.5, 7.0), (0.75, -0.2, 4.4), (-0.1, -0.5, 3.2)):           # code di cavallo giganti
            P = np.array([[xs[4] + dx, y + dy, z] for z in np.linspace(0, hgt, 60)]); seg = np.abs(np.sin(np.linspace(0, hgt * 2.6, 60) * np.pi / 2)); tubes([(P, (0.10 + 0.035 * (seg < 0.25)) * np.linspace(1.1, 0.5, 60))], lin((92, 128, 84)), bk)
            QP, QD = [], []
            for k in range(2, int(hgt * 2.6)):
                z = k / 2.6; m = 70; a = rng.uniform(0, 6.28, m); QP.append(np.c_[P[0, 0] + np.cos(a) * 0.08, P[0, 1] + np.sin(a) * 0.08, np.full(m, z)]); QD.append(np.c_[np.cos(a), np.sin(a), np.full(m, 0.75)])
            leaves(np.concatenate(QP), np.concatenate(QD), 0.62, 0.045, G((128, 168, 92), (104, 146, 84), (160, 184, 104)), lf)
        T = giant(xs[5], y, 2.6, 0.2, np.linspace(1.4, 0.8, 8), 6, 1.0, 0.8, 2, lin((120, 92, 84)), bk, 6, up=0.0, size=0.55); curtain(T, 2.9, G((170, 126, 142), (146, 104, 124), (192, 154, 162)), lf, bk, lin((120, 84, 90)), 5, (0.15, 0.06))
    elif look == "E":                              # giganti terrestri: baobab, drago, salice, banyan, sequoia
        bab = [1.12, 1.0, 0.98, 1.0, 1.0, 0.96, 0.85, 0.68, 0.5]
        T = giant(xs[0], y, 4.0, 0.62, bab, 9, 0.8, 0.8, 2, lin((156, 130, 108)), bk, 9, 0.8, 0.02, 0.72); tufts(T, 0.27, 60, (0.13, 0.08), G((140, 158, 76), (118, 140, 66), (160, 174, 92)), lf)
        base = np.array([xs[1], y, 0.0]); P, d = walk(base, [0, 0, 1], 2.2, 8, 0.02, 0.1); paths, tips = [(P, 0.27 * np.linspace(1.3, 0.95, 9))], []; roots(base, 0.3, 8, 0.35, paths)   # albero del drago
        for i in range(9):
            a = i * 2.4; w = 0.45 if i % 2 else 0.85; grow(P[-1] - [0, 0, 0.2], [math.cos(a) * w, math.sin(a) * w, 1], 1.0, 0.12, 2, paths, tips, 0.45, 0.10, (1, 3))
        tubes(paths, lin((168, 150, 130)), bk); T = np.array([t[0] for t in tips[::2]]); top = np.percentile(T[:, 2], 80); m = 80
        k = np.hypot(*(T[:, :2] - base[:2]).T); T[:, 2] = np.maximum(T[:, 2], top - 0.35 * k ** 2)
        a, e = rng.uniform(0, 6.28, len(T) * m), rng.uniform(0.0, 1.5, len(T) * m); leaves(np.repeat(T, m, 0), np.c_[np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)], 0.46, 0.06, G((96, 134, 92), (78, 114, 82), (124, 156, 104)), lf, 0.55 + 0.6 * np.sin(e))
        T = giant(xs[2], y, 2.2, 0.34, np.linspace(1.35, 0.85, 8), 7, 1.0, 1.15, 2, lin((104, 88, 70)), bk, 8, up=0.03, size=0.62); curtain(T, 3.1, G((150, 166, 78), (128, 148, 68), (174, 184, 96)), lf, bk, lin((120, 112, 66)), 6)
        T = giant(xs[3], y, 2.4, 0.4, np.linspace(1.3, 0.9, 8), 8, 1.35, 0.8, 2, lin((128, 112, 96)), bk, 10, 0.7, 0.0, 0.6); T[:, 2] = np.maximum(T[:, 2], 2.5 + 0.25 * rng.random(len(T))); tufts(T, 0.42, 85, (0.16, 0.1), G((78, 112, 60), (64, 98, 54), (98, 130, 70)), lf)   # banyan
        paths = []
        for p in T[::4]:
            if np.hypot(p[0] - xs[3], p[1] - y) > 0.45: q = np.linspace(p, [p[0] + rng.normal(0, .06), p[1] + rng.normal(0, .06), -0.05], 9); q[1:-1, :2] += rng.normal(0, 0.025, (7, 2)); paths.append((q, rng.uniform(0.02, 0.06) * np.linspace(0.8, 1.3, 9)))
        tubes(paths, lin((138, 120, 102)), bk)
        conifer(xs[4], y, 8.4, 0.95, lin((158, 92, 62)), G((92, 124, 78), (76, 108, 70), (112, 142, 86)), lf, bk, whorls=15, r=0.40, start=0.45, droop=0.35)
        T = giant(xs[5], y, 3.2, 0.3, [1.5, 1.2, 1.0, 1.1, 0.9, 1.05, 0.85, 0.8], 7, 1.2, 0.6, 2, lin((150, 122, 98)), bk, 8, 0.6, 0.0, 0.62); T[:, 2] = T[:, 2] * 0.35 + T[:, 2].max() * 0.65; tufts(T, 0.36, 80, (0.15, 0.05), G((196, 128, 62), (212, 150, 74), (172, 104, 56)), lf, 0.35)
    elif look == "F":                              # foresta pietrificata: tronchi di basalto, foglie e cristalli metallici
        st = material("pietra", 0.8, bump=0.9, scale=7); dark = lin((104, 100, 98)); pale = lin((168, 160, 148))
        me = lambda n, ro=0.28: material(n, ro, 0.9, 0.5)
        copper, steel, gold, verd = me("rame"), me("acciaio"), me("ottone"), material("verderame", 0.45, 0.45, 0.5)
        broadleaf(xs[0], y, 6.0, 2.0, 0.26, 0.85, dark, G((224, 138, 92), (204, 112, 70), (240, 168, 118)), copper, st, fit=1.35, per=34, clump=0.38, size=(0.24, 0.15))
        conifer(xs[1], y, 6.8, 1.35, dark, G((196, 204, 210), (168, 180, 190), (220, 224, 226)), steel, st, whorls=13, needle=(0.24, 0.045), density=0.62)
        T = giant(xs[2], y, 2.4, 0.3, np.linspace(1.3, 0.85, 8), 6, 0.9, 1.1, 2, pale, st, 8); cr = material("cristallo", 0.15, 0.0, 0.7, trans=0.3, emit=0.06)
        for p in T:
            for _ in range(5): d = unit(rng.standard_normal(3) + [0, 0, 0.7]); q = rng.uniform(0.045, 0.085); prism(p - d * 0.05, q, q * rng.uniform(4, 7), 6, d, G((104, 176, 172), (134, 200, 190), (84, 150, 156)), cr, tip=q * 1.8)
        broadleaf(xs[3], y, 5.4, 1.8, 0.22, 0.8, dark, G((120, 176, 150), (96, 150, 132), (150, 196, 168), (196, 130, 84)), verd, st, fit=1.25, per=40, clump=0.34, size=(0.2, 0.13))
        broadleaf(xs[4], y, 5.8, 2.3, 0.15, 0.6, pale, G((226, 190, 108), (206, 166, 86), (240, 212, 138)), gold, st, fit=0.95, per=30, clump=0.32, size=(0.19, 0.12))
        bare(xs[5], y, 5.2, 0.26, dark, st, 0.9)
        for i in range(9): a = rng.uniform(0, 6.28); prism([xs[5] + math.cos(a) * 0.6, y + math.sin(a) * 0.5, -0.05], rng.uniform(.07, .13), rng.uniform(.3, .9), 6, [math.cos(a) * .4, math.sin(a) * .4, 1], G((104, 176, 172), (134, 200, 190)), cr, tip=0.15)
    elif look == "G":                              # tropicale: palme, banani, bambu'
        wax = material("cera", 0.38, spec=0.5, trans=0.2); trunk = lin((150, 128, 102)); green = G((104, 144, 62), (86, 126, 54), (130, 164, 76))
        def stem(x, yy, h, r, lean, col=trunk, rings=9):   # fusto ad anelli
            n = int(h * rings * 2); t = np.linspace(0, 1, n); P = np.c_[x + lean * t ** 1.8, np.full(n, yy), h * t]; tubes([(P, r * (1 - 0.35 * t + 0.6 * np.exp(-t * 14)) * (1 + 0.10 * (np.arange(n) % 2)))], col, bk); return P[-1]
        for dx, dy, h, ln in ((-0.2, 0.2, 5.6, 0.7), (0.15, -0.2, 3.9, -0.8)):   # cocco
            q = stem(xs[0] + dx, y + dy, h, 0.13, ln); palm(q, 19, 1.75, green, lf, lin((150, 150, 84)), bk)
            for k in range(6): v, f = ICO[3]; mesh("cocco", v * 0.1 + q + [0.17 * math.cos(k), 0.17 * math.sin(k), -0.14], f, np.tile(lin((128, 92, 54)), (len(v), 1)), wax, True)
        q = stem(xs[1], y, 5.0, 0.2, 0.1, lin((128, 106, 84)))   # palma a ventaglio, con la gonna secca
        for b in range(52):
            dry = b < 18; a = b * 2.39996; e = -1.25 + 0.3 * rng.random() if dry else -0.5 + 2.0 * (b - 18) / 34; d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); L = 0.35 if dry else 0.78; c = q + d * L - [0, 0, rng.uniform(0, 0.9) if dry else 0]
            if not dry: tubes([(np.linspace(q, c, 4), np.full(4, 0.016))], lin((140, 150, 80)), bk)
            s = unit(np.cross(d, [0.05, 0.02, 1])); g = np.linspace(-1.9, 1.9, 34); leaves(np.tile(c, (34, 1)), d * np.cos(g)[:, None] + s * np.sin(g)[:, None], 0.55, 0.06, G((172, 140, 92), (148, 118, 78)) if dry else G((118, 152, 84), (98, 134, 72), (140, 170, 98)), lf, np.full(34, 0.75 + 0.4 * max(e, 0) / 1.5), 0.15, np.tile(np.cross(s, d), (34, 1)))
        for dx, dy, h, n in ((-0.65, 0.2, 2.3, 10), (0.55, 0.3, 3.0, 11), (0.1, -0.5, 1.4, 8)):   # banani
            c = np.array([xs[2] + dx, y + dy, h]); tubes([(np.linspace(c * [1, 1, 0], c, 12), np.linspace(0.19, 0.1, 12))], lin((132, 138, 82)), bk)
            for b in range(n): t = b / (n - 1); blade(c - [0, 0, 0.1], b * 2.39996 + rng.uniform(-.2, .2), rng.uniform(1.35, 1.75), 0.3, 0.6 + 1.5 * t, 1.15, lin((104, 152, 62)) * rng.uniform(0.8, 1.25), wax)
        QP, QD = [], []                            # bambu'
        for k in range(26):
            a = k * 2.4; r = 0.62 * math.sqrt(k / 26); h = rng.uniform(4.2, 6.9); n = int(h * 6); t = np.linspace(0, 1, n); P = np.c_[xs[3] + math.cos(a) * r * (1 + 1.5 * t ** 2.4), y + math.sin(a) * r * (1 + 1.2 * t ** 2.4), h * t * (1 - 0.07 * t ** 3)]
            tubes([(P, 0.05 * (1 - 0.65 * t) * (1 + 0.28 * (np.arange(n) % 3 == 0)))], lin((146, 162, 72)) * rng.uniform(0.75, 1.3), wax)
            for j in range(int(n * 0.35), n):
                m = 15; b = rng.uniform(0, 6.28); w = np.array([math.cos(b), math.sin(b), 0.25]); QP.append(P[j] + w * (rng.random(m) * 0.5)[:, None] + rng.normal(0, 0.03, (m, 3))); QD.append(w + rng.normal(0, 0.5, (m, 3)) - [0, 0, 0.45])
        leaves(np.concatenate(QP), np.concatenate(QD), 0.26, 0.045, G((142, 170, 74), (118, 152, 64), (168, 186, 92)), lf)
        q = stem(xs[4], y, 2.3, 0.34, 0.0, lin((112, 88, 66)), 7); palm(q, 46, 1.6, G((88, 128, 84), (74, 112, 74), (110, 148, 98)), lf, lin((130, 140, 92)), bk, (-0.5, 2.3), 1.0, 0.3, 0.03, 60)   # palma bassa e fitta
        q = stem(xs[5], y, 4.6, 0.14, 0.5, lin((140, 124, 106))); palm(q, 9, 1.2, G((164, 132, 88), (140, 110, 74)), lf, lin((140, 112, 80)), bk, (-1.6, 0.2), 1.1, 0.26, 0.03, 34)
    elif look == "H":                              # deserto: saguari, yucche, euforbie, fichi d'India, agavi
        sk = material("pelle", 0.5, spec=0.4, trans=0.08); cg = lin((104, 138, 88)); sp = G((214, 200, 160), (190, 172, 130))
        def arm(b, a, out_, z0, h, r, col=cg, ribs=11):   # braccio che esce e sale
            t = np.linspace(0, 1, 14); e = np.array([math.cos(a), math.sin(a), 0]); k = np.clip(t / 0.4, 0, 1); ribbed(np.array(b) + e * (out_ * np.sin(k * np.pi / 2))[:, None] + np.c_[0 * t, 0 * t, z0 + 0.35 * out_ * (1 - np.cos(k * np.pi / 2)) + h * np.clip((t - 0.3) / 0.7, 0, 1)], r, ribs, col, sk, sp, lf)
        b = [xs[0], y, 0]; ribbed([[*b[:2], 0], [*b[:2], 5.9]], 0.36, 15, cg, sk, sp, lf); arm(b, 0.15, 0.95, 2.0, 2.2, 0.22); arm(b, 3.3, 0.9, 2.7, 1.7, 0.21); arm(b, 4.6, 0.75, 1.7, 1.2, 0.19)
        base = np.array([xs[1], y, 0.0]); P, d = walk(base, [0.05, 0, 1], 2.0, 8, 0.05, 0.1); paths, tips = [(P, 0.26 * np.linspace(1.25, 0.85, 9))], []; roots(base, 0.26, 7, 0.2, paths)   # yucca arborea
        for i in range(6): a = i * 1.05 + 0.3; grow(P[-1 - i % 3] - [0, 0, 0.1], [math.cos(a) * 0.95, math.sin(a) * 0.95, 0.9], 1.05, 0.16, 1, paths, tips, 0.75, 0.12, (1, 2))
        tubes(paths, lin((132, 110, 86)), bk); T = np.array([t[0] for t in tips[::2]]); m = 130; a, e = rng.uniform(0, 6.28, len(T) * m), rng.uniform(-0.7, 1.5, len(T) * m)
        leaves(np.repeat(T, m, 0), np.c_[np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)], 0.42, 0.05, G((140, 160, 112), (118, 142, 98), (164, 178, 128)), lf, 0.7 + 0.35 * np.sin(e))
        tubes([(np.array([[xs[2], y, z] for z in np.linspace(0, 1.5, 6)]), np.full(6, 0.26))], lin((128, 110, 88)), bk)   # euforbia a candelabro
        for i in range(26): a = i * 2.39996; o = 0.2 + 1.15 * math.sqrt(i / 26); arm([xs[2], y, 0], a, o, 1.15 + 0.1 * rng.random(), 3.5 - 1.25 * o + rng.uniform(-.3, .3), 0.115, lin((92, 132, 84)) * rng.uniform(0.85, 1.2), 5)
        v, f = ICO[5]; pads = []                   # fico d'India
        def pad(p, d, s, lev):
            n = unit(np.cross(d, unit(rng.standard_normal(3) * [1, 0.35, 0.3]))); w = np.cross(n, d); c = p + d * s; V = v[:, :1] * s * 0.74 * w + v[:, 1:2] * s * 0.15 * n + v[:, 2:3] * s * d * (1 + 0.0 * v[:, 2:3]); V = V * 1.06 + c
            mesh("pala", V, f, np.tile(lin((116, 148, 88)) * rng.uniform(0.8, 1.2), (len(v), 1)) * (0.85 + 0.25 * np.abs(v[:, :1])), sk, True); g = rng.choice(len(v), 70); leaves(np.repeat(V[g], 3, 0), np.repeat(unit(V[g] - c), 3, 0) + rng.normal(0, .5, (210, 3)), 0.08, 0.013, sp, lf)
            if lev:
                for k in range(rng.integers(2, 4)): q = (k - 0.8) * 0.75 + rng.uniform(-.2, .2); e = unit(d * math.cos(q) + w * math.sin(q) + n * rng.normal(0, .35) + [0, 0, 0.25]); pad(c + (w * math.sin(q) * 0.72 + d * math.cos(q)) * s * 0.95, e, s * rng.uniform(0.78, 0.95), lev - 1)
            else:
                for k in range(3): q = (k - 1) * 0.5; o = c + (w * math.sin(q) * 0.76 + d * math.cos(q)) * s * 1.08; mesh("frutto", v * [0.055, 0.055, 0.085] + o, f, np.tile(lin((176, 62, 70)), (len(v), 1)), sk, True)
        for k in range(4): pad(np.array([xs[3] + (-0.75, 0.05, 0.75, 0.2)[k], y + (0, 0.4, 0.1, -0.6)[k], -0.08]), unit(np.array([(-0.3, 0, 0.35, 0.1)[k], 0, 1.0])), (0.46, 0.55, 0.46, 0.36)[k], 2 if k == 3 else 3)
        for b in range(44): t = b / 43; blade([xs[4], y, 0.12], b * 2.39996, 1.45 - 0.35 * t, 0.15, 0.25 + 2.2 * t ** 1.3, 0.22, lin((132, 158, 138)) * rng.uniform(0.8, 1.15), sk, fold=0.6, spike=True, ribs=False)   # agave in fiore
        P = np.array([[xs[4], y, z] for z in np.linspace(0, 6.2, 12)]); paths = [(P, np.linspace(0.11, 0.04, 12))]; T = []
        for k in range(17): a = k * 2.4; t = k / 16; L = 0.85 * (1 - t) + 0.15; q = arc([xs[4], y, 3.3 + 2.8 * t], a, L, 0.1, -0.4, 6); paths.append((q, np.full(6, 0.022))); T.append(q[-1])
        tubes(paths, lin((142, 138, 88)), bk); tufts(np.array(T), 0.2, 120, (0.11, 0.04), G((222, 188, 78), (204, 164, 62), (232, 206, 110)), lf, 0.5)
        paths, QP, QD = [], [], []                 # ocotillo: verghe con la punta rossa
        for k in range(21):
            a = k * 2.4; P, d = walk([xs[5], y, 0], [math.cos(a) * 0.42 * math.sqrt(k / 21), math.sin(a) * 0.42 * math.sqrt(k / 21), 1], rng.uniform(3.4, 5.0), 14, 0.06, 0.0); paths.append((P, np.linspace(0.045, 0.018, 15))); u = rng.random(150) * 14; QP.append(np.array([np.interp(u, np.arange(15), P[:, g]) for g in range(3)]).T); QD.append(rng.normal(0, 1, (150, 3)) + [0, 0, 0.5])
            leaves(P[-1] - d * (rng.random(60) * 0.4)[:, None], rng.normal(0, 0.4, (60, 3)) + d, 0.13, 0.05, G((204, 70, 46), (222, 96, 58)), lf)
        tubes(paths, lin((126, 112, 88)), bk); leaves(np.concatenate(QP), np.concatenate(QD), 0.09, 0.045, G((128, 152, 80), (108, 134, 70)), lf)
    elif look == "I":                              # alberi artificiali: filtri e captatori di metallo
        st = material("acciaio", 0.32, 0.9, 0.5); al = material("alluminio", 0.42, 0.85, 0.5, bump=0.12, scale=20); pn = material("pannello", 0.12, 0.3, 0.8); pt = material("vernice", 0.45, 0.0, 0.5); ru = material("ruggine", 0.85, 0.3, 0.3, bump=0.8, scale=9)
        grey, light, dark = lin((128, 134, 141)), lin((172, 177, 182)), lin((66, 70, 76)); orange = lin((224, 112, 40)); glow = material("spia", 0.4, emit=2.5)
        def foot(x, r=0.5, mat=st, c=dark):        # plinto imbullonato con nervature
            pole([x, y, 0], [x, y, 0.1], r, c, mat, 8); pole([x, y, 0.1], [x, y, 0.2], r * 0.62, grey if mat is st else c, mat)
            for k in range(8): a = k * np.pi / 4 + 0.39; q = np.array([math.cos(a), math.sin(a), 0]); pole([x + q[0] * r * .8, y + q[1] * r * .8, .1], [x + q[0] * r * .8, y + q[1] * r * .8, .15], 0.035, light, st, 6); slabbox([x + q[0] * r * .42, y + q[1] * r * .42, .3], q + [0, 0, .0], [0, 0, 1], r * 0.5, 0.4, 0.03, dark, mat)
        x = xs[0]; foot(x); pole([x, y, 0], [x, y, 6.5], 0.11, grey, st)   # abete di alette
        for k in range(13):
            t = k / 12; z = 1.25 + 4.9 * t; R = 1.4 * (1 - t) ** 0.9 + 0.2; n = int(26 - 14 * t); pole([x, y, z - .07], [x, y, z + .07], 0.17, dark if k % 4 else orange, pt if k % 4 == 0 else st)
            for j in range(n): blade([x, y, z], j / n * 2 * np.pi + k * 0.21, R, 0.085, 0.12, 0.5, (light if j % 2 else grey) * rng.uniform(.85, 1.1), al, 8, 0.5, 0.55, ribs=False)
        x = xs[1]; foot(x); P = [np.array([x, y, 0.1]), np.array([x, y, 2.5])]; pole(*P, 0.17, grey, st); pole([x, y, 2.3], [x, y, 2.62], 0.27, dark, st)   # chioma di pannelli
        for k in range(30):
            a = k * 2.39996; e = 1.45 - 1.35 * (k / 30) ** 0.8; R = 1.5; d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e) * 1.25]); q = np.array([x, y, 3.35]) + d * R * [1, 1, 1.0]; m = np.array([x, y, 2.5]) + (q - [x, y, 2.5]) * [0.45, 0.45, 0.6]
            pole([x, y, 2.5], m, 0.04, grey, st, 10); pole(m, q, 0.026, grey, st, 10); u = unit(np.cross(d, [0, 0.01, 1])); w = np.cross(u, unit(d)); slabbox(q, u, w, 0.56, 0.5, 0.035, light, al); o = unit(np.cross(u, w)); o = o if o @ d > 0 else -o
            for i in (-1, 1):
                for j in (-1, 1): slabbox(q + o * 0.022 + u * i * 0.13 + w * j * 0.115, u, w, 0.235, 0.205, 0.012, lin((36, 92, 84)) if k % 3 else lin((40, 70, 108)), pn)
        x = xs[2]; foot(x, 0.55)                   # torre a dischi captatori
        for k in range(3): a = k * 2.094 + 0.5; pole([x + .24 * math.cos(a), y + .24 * math.sin(a), 0.1], [x + .12 * math.cos(a), y + .12 * math.sin(a), 5.6], 0.04, grey, st, 10)
        for k in range(22): a = k * 2.094 + 0.5; z = 0.3 + k * 0.235; r0 = 0.24 - 0.12 * z / 5.5; pole([x + r0 * math.cos(a), y + r0 * math.sin(a), z], [x + r0 * math.cos(a + 2.094), y + r0 * math.sin(a + 2.094), z + .23], 0.018, light, st, 6)
        for k in range(6):
            t = k / 5; z = 1.9 + 3.5 * t; R = 1.15 - 0.6 * t; pole([x, y, z - .13], [x, y, z - .02], R * 0.55, dark, st, 32); cap([x, y, z], R, 0.2, light * 0.9, orange if k in (0, 3) else grey, al, (0, 0), 40, 0.0, 0.05)
        pole([x, y, 5.5], [x, y, 6.5], 0.03, light, st, 8); v, f = ICO[3]; mesh("spia", v * 0.07 + [x, y, 6.5], f, np.tile(lin((90, 230, 150)), (len(v), 1)), glow, True)
        x = xs[3]; foot(x); pole([x, y, 0], [x, y, 2.9], 0.14, grey, st); pole([x, y, 2.75], [x, y, 3.2], 0.3, dark, st); pole([x, y, 3.2], [x, y, 3.32], 0.22, orange, pt)   # fiore di lamiera
        for lev, (n, L, r_, c) in enumerate(((11, 1.65, 0.25, grey), (9, 1.35, 0.95, light), (7, 0.95, 1.9, light))):
            for j in range(n): blade([x, y, 3.05], j / n * 2 * np.pi + lev * 0.3, L, 0.36, r_, 0.3, c * rng.uniform(.8, 1.1), al, 16, 0.2, 0.8, ribs=True)
        x = xs[4]; foot(x, 0.6)                    # tubi con cartucce filtranti
        pole([x, y, 0], [x, y, 2.2], 0.26, grey, st)
        for z in (0.7, 1.3, 1.9): pole([x, y, z], [x, y, z + .07], 0.31, dark, st)
        for k in range(17):
            a = k * 2.39996; R = 0.2 + 1.2 * math.sqrt(k / 17); t = np.linspace(0, 1, 14); top = 4.5 - 0.95 * R; q = np.c_[x + math.cos(a) * R * np.sin(t * np.pi / 2) ** 1.3, y + math.sin(a) * R * np.sin(t * np.pi / 2) ** 1.3, 1.9 + (top - 1.9) * (1 - np.cos(t * np.pi / 2)) ** 0.8]
            tubes([(q, np.full(14, 0.05))], light * 0.6, st); c = q[-1]; pole(c, c + [0, 0, .1], .2, dark, st)
            for j in range(9): pole(c + [0, 0, .1 + j * .075], c + [0, 0, .15 + j * .075], .185, light, al, 20); pole(c + [0, 0, .14 + j * .075], c + [0, 0, .18 + j * .075], .14, dark, al, 16)
            pole(c + [0, 0, .78], c + [0, 0, .87], .2, orange if k % 4 == 0 else grey, pt if k % 4 == 0 else st)
        x = xs[5]; rc = lin((124, 84, 58)); foot(x, 0.5, ru, rc); pole([x, y, 0], [x + .25, y, 4.6], 0.11, rc, ru)   # relitto arrugginito
        for k in range(9):
            z = 1.3 + 0.36 * k; c = np.array([x + .054 * z, y, z]); n = 12
            pole(c - [0, 0, .06], c + [0, 0, .06], 0.17, rc * 0.7, ru)
            for j in range(n):
                if rng.random() < 0.38: blade(c, j / n * 6.28 + k, rng.uniform(.5, 1.0) * (1.25 - .1 * k), 0.085, rng.uniform(-.4, .1), rng.uniform(.4, 1.1), rc * rng.uniform(.7, 1.3), ru, 8, 0.5, 0.55, ribs=False)
    elif look == "A":                              # bosco temperato: abeti, querce, betulle, secco
        fir = G((116, 150, 104), (98, 134, 96), (138, 166, 112)); oak = G((146, 164, 80), (124, 148, 72), (166, 178, 94))
        conifer(xs[0], y, 6.4, 1.45, lin((92, 74, 58)), fir, lf, bk)
        conifer(xs[1], y, 5.2, 1.2, lin((92, 74, 58)), G((138, 160, 112), (118, 144, 102), (156, 172, 120)), lf, bk, whorls=14)
        broadleaf(xs[2], y, 5.6, 1.9, 0.24, 0.75, lin((104, 86, 66)), oak, lf, bk, fit=1.15)
        broadleaf(xs[3], y, 5.2, 1.6, 0.2, 0.85, lin((98, 82, 64)), G((190, 160, 78), (206, 172, 84), (168, 148, 74)), lf, bk, fit=1.25)
        broadleaf(xs[4], y, 5.8, 2.3, 0.12, 0.5, lin((186, 182, 170)), G((178, 190, 104), (160, 176, 92), (196, 202, 118)), lf, bk, fit=0.95, clump=0.34, per=46, size=(0.13, 0.095))
        bare(xs[5], y, 5.2, 0.17, lin((122, 110, 96)), bk)
    elif look == "B":                              # rigoglioso e un po' alieno: ombrelli, felci giganti, chiome fitte
        teal = G((84, 152, 112), (66, 134, 102), (112, 174, 122)); lush = G((94, 140, 56), (76, 122, 48), (124, 160, 70))
        broadleaf(xs[0], y, 5.6, 3.2, 0.26, 1.5, lin((112, 82, 62)), teal, lf, bk, fit=1.55, flat=0.35, up=-0.04, per=80, size=(0.2, 0.11), depth=3)
        conifer(xs[1], y, 6.6, 1.55, lin((104, 76, 58)), teal, lf, bk, whorls=10, droop=0.5, needle=(0.2, 0.05), density=0.8)
        broadleaf(xs[2], y, 5.4, 1.6, 0.36, 0.9, lin((118, 88, 64)), lush, lf, bk, fit=1.4, clump=0.5, per=85, size=(0.2, 0.12))
        broadleaf(xs[3], y, 5.2, 2.0, 0.3, 1.0, lin((110, 84, 70)), G((176, 96, 74), (196, 120, 84), (150, 80, 70)), lf, bk, fit=1.3, clump=0.45, per=75, size=(0.17, 0.11))
        for i in range(3):                         # ciuffo di felci arboree
            fx, fh = xs[4] + (-0.75, 0.15, 0.8)[i], (3.4, 4.6, 2.8)[i]; fy = y + (0.3, 0, -0.2)[i]
            P, _ = walk([fx, fy, 0], [0, 0, 1], fh, 10, 0.04, 0.1); paths = [(P, np.linspace(0.13, 0.08, 11))]; QP, QD, QS = [], [], []
            for b in range(15):
                a = b * 2.4; L = rng.uniform(1.0, 1.45); s = np.linspace(0, 1, 12)
                q = P[-1] + np.c_[np.cos(a) * L * s, np.sin(a) * L * s, L * (0.75 * s - 1.05 * s ** 2)]; paths.append((q, np.linspace(0.02, 0.005, 12)))
                u = np.tile(np.linspace(0.08, 1, 46), 2); sd = np.repeat([1, -1], 46); side = np.array([-math.sin(a), math.cos(a), 0])
                QP.append(np.array([np.interp(u, s, q[:, g]) for g in range(3)]).T)
                QD.append(side * sd[:, None] + np.array([math.cos(a), math.sin(a), -0.25]) * 0.45); QS.append(0.7 + 0.5 * u)
            tubes(paths, lin((96, 72, 54)), bk); leaves(np.concatenate(QP), np.concatenate(QD), 0.3, 0.07, G((92, 148, 66), (110, 164, 78)), lf, np.concatenate(QS))
        bare(xs[5], y, 5.0, 0.24, lin((128, 98, 78)), bk, 1.0)
    else:                                          # arido: pini contorti, ginepri, acacie rade, tronchi sbiancati
        sage = G((164, 176, 130), (146, 160, 118), (184, 192, 146)); dry = G((204, 184, 112), (186, 168, 102), (220, 200, 130))
        broadleaf(xs[0], y, 4.6, 2.2, 0.2, 1.5, lin((126, 112, 96)), sage, lf, bk, fit=1.5, flat=0.28, up=-0.02, per=56, clump=0.34, size=(0.13, 0.08))
        broadleaf(xs[1], y, 4.0, 1.0, 0.24, 1.2, lin((140, 124, 106)), G((146, 166, 126), (128, 150, 114)), lf, bk, fit=1.2, flat=0.5, per=70, clump=0.3, size=(0.14, 0.06))
        conifer(xs[2], y, 5.8, 0.75, lin((120, 104, 90)), G((140, 160, 132), (158, 174, 144)), lf, bk, whorls=20, droop=0.05, density=1.1)
        broadleaf(xs[3], y, 4.6, 1.5, 0.15, 0.8, lin((150, 140, 126)), dry, lf, bk, fit=1.1, per=34, clump=0.28, size=(0.13, 0.09))
        bare(xs[4], y, 5.4, 0.2, lin((178, 168, 152)), bk, 0.9); bare(xs[5], y, 4.2, 0.26, lin((150, 138, 122)), bk, 1.2, 3)
elif kind == "rocce":
    xs = [-8.8, -5.0, -1.4, 2.2, 5.6, 8.6]; big = [1.25, 1.1, 0.9, 1.15, 0.8, 0.55]; y = yb(0.7)
    if look == "A":                                # granito grigio a blocchi spaccati
        m = material("roccia", 0.92, bump=0.5, scale=10, edge=0.75); g = (lin((160, 148, 130)), lin((124, 114, 100))); s = (lin((190, 164, 122)), lin((156, 130, 94)))
        for x, b, i in zip(xs, big, range(6)):
            col = s if i in (3, 4) else g
            rock([x, y, 0.42 * b], [b * 0.9, b * 0.75, b], col, m, 22, 0.03, crack=0.24)
            for k in range(6):
                a = k * 1.05 + rng.uniform(-.3, .3); q = b * rng.uniform(0.28, 0.6)
                rock([x + math.cos(a) * b * 0.82, y + math.sin(a) * b * 0.7, q * 0.35], [q, q * 0.85, q * rng.uniform(0.9, 1.7)], col, m, 18, 0.03, crack=0.14)
    elif look == "B":                              # massi arrotondati a strati, con muschio
        m = material("roccia", 0.95, bump=0.4, scale=7, edge=0.5); g = (lin((146, 126, 104)), lin((106, 92, 78))); s = (lin((186, 154, 110)), lin((158, 128, 90)))
        for x, b, i in zip(xs, big, range(6)):
            col = s if i in (3, 4) else g; mo = None if i in (3, 4) else lin((104, 108, 60))
            rock([x, y, 0.35 * b], [b, b * 0.85, b * 0.95], col, m, 8, 0.1, strata=0.07, crack=0.05, moss=mo, hard=(0.7, 0.95))
            for k in range(3):
                a = k * 2.2 + rng.uniform(-.4, .4); q = b * rng.uniform(0.3, 0.55)
                rock([x + math.cos(a) * b, y + math.sin(a) * b * 0.8, q * 0.3], [q, q * 0.9, q * 0.8], col, m, 7, 0.09, strata=0.07, crack=0.05, moss=mo, hard=(0.7, 0.95))
    else:                                          # colonne di basalto e lastre inclinate
        m = material("basalto", 0.85, bump=0.8, scale=7); g = [lin((118, 110, 102)), lin((98, 92, 86)), lin((136, 126, 114))]; s = [lin((176, 160, 134)), lin((156, 140, 116))]
        for x, b, i in zip(xs, big, range(6)):
            col = s if i in (3, 4) else g; q = 0.23 * b; lean = [rng.uniform(-.22, .22), rng.uniform(-.1, .1), 1]
            for a in range(-4, 5):
                for c in range(-4, 5):
                    px, py = (a + 0.5 * (c % 2)) * q * 1.78, c * q * 1.54; d = math.hypot(px / 1.05, py / 0.85) / b
                    if d > 1.0: continue
                    prism([x + px, y + py, -0.1], q * 1.0, 0.1 + b * max(0.12, (1.5 * (1 - d ** 1.5) + rng.uniform(-.28, .28))), 6, lean, col, m)
            for k in range(8):
                a = rng.uniform(0, 6.28); prism([x + math.cos(a) * b * 1.1, y + math.sin(a) * b * 0.95, 0.05], q * 0.6, q * 1.3, 5, [math.cos(a), math.sin(a), 0.2], col, m)
else:
    ORES = [("ferro", (176, 186, 194), (120, 132, 144)), ("rame", (214, 118, 74), (166, 78, 46)), ("carbone", (52, 49, 46), (30, 28, 27)),
            ("pietra", (188, 170, 128), (150, 134, 100)), ("uranio", (116, 206, 52), (50, 124, 26))]
    for i, (name, c1, c2) in enumerate(ORES):
        x0 = -8.8 + i * 4.4; c1, c2 = lin(c1), lin(c2); em = 0.10 if name == "uranio" else 0.0
        met = name in ("ferro", "rame")
        shiny = material(name, 0.32 if met else (0.4 if name == "carbone" else 0.75), 0.75 if met else 0.0, 0.5, edge=0.5, bump=0.25, scale=14, emit=em)
        host = material(name + "-ganga", 0.95, bump=0.5, scale=14, edge=0.5); hc = (lin((130, 116, 98)), lin((98, 88, 75)))
        if look in "DEF":                          # bordo irregolare, piu' povero verso l'esterno come nel gioco
            rich = lambda p: 1.15 - (np.hypot(p[0], p[1] / R2) / 2.15) ** 2.2 + 0.45 * mnoise.noise(Vector((p[0] * 1.3 + i * 7, p[1] * 0.9, 1.7)))
            pts = []; gap = {"D": 0.70, "E": 0.78, "F": 0.30}[look]
            for _ in range(9000 if look == "F" else 2500):
                p = np.array([rng.uniform(-2.3, 2.3), rng.uniform(-2.3, 2.3) * R2])
                g = gap * (1 if look != "F" else 1 + 1.5 * max(0, 0.35 + 1.6 * mnoise.noise(Vector((p[0] * 1.2 + i * 5, p[1], 8.1)))))
                if all(np.hypot(*(p - q)) > g for q in pts): pts.append(p)
            hot = material(name + "-vivo", 0.22 if met else (0.3 if name == "carbone" else 0.5), 0.9 if met else 0.0, 0.6, bump=0.15 if look == "E" else 0.75, scale=9 if look == "E" else 5, emit=0.12 if em else 0.0)
            if look == "D":
                m = material(name + "-vena", 0.92, bump=0.5, scale=9, edge=0.6, vein=(0.9 if met else 0.0, 0.33 if met else 0.45, 0.12 if em else 0.0))
                hc = (lin((122, 112, 98)), lin((92, 85, 76))) if name != "carbone" else (lin((150, 136, 114)), lin((118, 106, 90)))
                for p in pts:
                    k = rich(p)
                    if k < 0.12: continue
                    q = 0.30 + 0.38 * min(k, 1) * rng.uniform(0.6, 1.3)
                    rock([x0 + p[0], p[1], q * 0.12], [q, q * 0.9, q * rng.uniform(0.5, 0.95)], hc, m, 16, 0.04, 6, crack=0.12, vein=c1 * 1.1)
                    for _ in range(3): a = rng.uniform(0, 6.28); t = rng.uniform(.04, .09); rock([x0 + p[0] + math.cos(a) * q * 1.1, p[1] + math.sin(a) * q * 1.1, t * .3], [t, t, t], (c1, c2), hot, 10, 0.0, 3, flat=True)
            elif look == "E":
                for p in pts:
                    k = rich(p)
                    if k < 0.12: continue
                    z = 0.45 + 0.65 * min(k, 1) * rng.uniform(0.75, 1.2); x, yy = x0 + p[0], p[1]; cs = [c1, c2, c1 * 1.2]
                    if name == "ferro":            # cubi d'ematite compenetrati
                        for j in range(5): a = rng.uniform(0, 6.28); q = z * (0.27 if j == 0 else rng.uniform(0.1, 0.19)); box([x + (j > 0) * math.cos(a) * z * 0.3, yy + (j > 0) * math.sin(a) * z * 0.3, q * 0.6], q, rng.uniform(-.5, .5), rng.uniform(-.5, .5), cs, hot)
                    elif name == "rame":           # lame ramificate
                        for j in range(11): a = j * 2.4; t = rng.uniform(0.15, 1.0); prism([x, yy, -0.05], z * rng.uniform(0.07, 0.11), z * rng.uniform(0.55, 1.0), 4, [math.cos(a) * t, math.sin(a) * t, 1], cs, hot, tip=z * 0.35)
                    elif name == "carbone":        # colonne spezzate, nere e lucide
                        for j in range(7): a = j * 1.05; t = z * 0.22 * (j > 0); prism([x + math.cos(a) * t, yy + math.sin(a) * t, -0.05], z * 0.13, z * rng.uniform(0.35, 0.8), 6, [0.1, 0.05, 1], cs, hot)
                    elif name == "pietra":         # lastre affiorate, inclinate tutte allo stesso modo
                        for j in range(4): q = z * rng.uniform(0.6, 1.0); rock([x + (j - 1.5) * z * 0.17, yy + rng.uniform(-.1, .1), q * 0.22], [z * 0.10, z * 0.36, q * 0.5], (c1, c2), shiny, 14, 0.02, 5, turn=0.35, flat=True)
                    else:                          # prismi luminosi a punta
                        for j in range(7): a = j * 2.4; t = 0.0 if j == 0 else rng.uniform(0.25, 0.8); q = z * (0.15 if j == 0 else rng.uniform(0.06, 0.11)); prism([x, yy, -0.05], q, z * (1.15 if j == 0 else rng.uniform(0.45, 0.8)), 6, [math.cos(a) * t, math.sin(a) * t, 1], cs, hot, tip=q * 1.7)
            else:
                plates(pts, lambda p: rich(p) > 0.15 + 0.25 * rng.random(), c1, c2, x0, hot)
            for _ in range(160):
                p = np.array([rng.uniform(-2.2, 2.2), rng.uniform(-2.2, 2.2) * R2]); t = rng.uniform(0.018, 0.045)
                if rich(p) > -0.05: rock([x0 + p[0], p[1], t * 0.3], [t, t, t * 0.8], (c1, c2), hot, 6, 0.0, 3, flat=True)
            continue
        pts = []
        tries, gap = {"A": (2600, 0.27), "B": (900, 0.55), "C": (1800, 0.40)}[look]
        for _ in range(tries):
            p = np.array([rng.uniform(-1.95, 1.95), rng.uniform(-1.95, 1.95) * R2]); k = 0.6 + 1.1 * rng.random() ** 2
            if mnoise.noise(Vector((p[0] * 1.1 + i * 9, p[1] * 0.8, 3.3))) < -0.22: continue   # radure
            if all(np.hypot(*(p - q)) > gap * (k + t) / 2 for q, t in pts): pts.append((p, k))
        for p, k in pts:
            x, y = x0 + p[0], p[1]
            if look == "A":                        # ciottoli spigolosi e fitti, lucidi
                s = 0.17 * k; rock([x, y, s * 0.4], [s, s * 0.85, s * 0.95], (c1, c2), shiny, 16, 0.0, 3, hard=(0.4, 0.75), flat=True)
            elif look == "B":                      # massi di roccia scura con il minerale che affiora
                s = 0.27 * k; rock([x, y, s * 0.25], [s, s * 0.9, s * 0.7], hc, host, 9, 0.06, 5)
                for _ in range(9):
                    a, e = rng.uniform(0, 6.28), rng.uniform(0.35, 1.4); d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); q = s * rng.uniform(0.32, 0.55)
                    rock(np.array([x, y, s * 0.25]) + d * [s, s * .9, s * .7] * 0.72, [q, q, q], (c1, c2), shiny, 14, 0.0, 3, hard=(0.4, 0.75), flat=True)
            else:                                  # ciuffi di cristalli
                for _ in range(rng.integers(3, 6)):
                    a = rng.uniform(0, 6.28); t = rng.uniform(0.1, 0.75); r = 0.078 * k * rng.uniform(0.7, 1.2); h = r * rng.uniform(2.6, 4.8)
                    prism([x + math.cos(a) * 0.05, y + math.sin(a) * 0.05, -0.03], r, h, 6, [math.cos(a) * t, math.sin(a) * t, 1], [c1, c2, c1 * 1.15], shiny, tip=h * 0.3)
        n = 700                                    # graniglia fra un pezzo e l'altro
        for _ in range(n // 4):
            s = rng.uniform(0.018, 0.045); rock([x0 + rng.uniform(-2, 2), rng.uniform(-2, 2) * R2, s * 0.3], [s, s, s * 0.8], (c1, c2), shiny, 6, 0.0, 3, flat=True)

bpy.context.scene.cycles.use_denoising = samples < 200
bpy.context.scene.render.filepath = os.path.join(out, f"{look}-{kind}.png")
bpy.ops.render.render(write_still=True)
