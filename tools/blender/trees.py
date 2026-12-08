"""Alberi (proposte G e H, docs/brief.md): piante tropicali nelle zone umide, piante del deserto in quelle secche.

Dodici specie vive e cinque di piante morte. Le varianti di una specie stanno in colonna, una per cella, cosi' le
ombre (verso est) non toccano le vicine. Il gioco vuole quattro stadi: gli alberi perdono le foglie e resta il tronco;
i cactus, che foglie non ne hanno, seccano nel fusto.

Passate delle specie vive: tronco (1 fotogramma, 4 per i cactus), foglie (3, con l'ombra che fanno sul tronco), normali
delle foglie (3), ombra a terra (4), ceppo. Il colore e' gia' nelle foglie: le tinte del prototipo lo variano poco.

Uso: Blender -b -P tools/blender/trees.py -- [nomi...] [campioni]      (senza nomi: tutte)
Scrive graphics/trees/<specie>-<passata>.png, <specie>.lua (celle) e graphics/icons/<specie>.png.
"""
import math, os, sys, zlib
import bpy
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import camera_rig
OUT = os.path.join(HERE, "..", "..", "graphics", "trees"); ICONS = os.path.join(HERE, "..", "..", "graphics", "icons")
R2 = math.sqrt(2.0); NV = 8; CW, CH, BASE = 8, 8, 6.2          # varianti, cella in tile, riga del piede nella cella
SX0, SW = -3.0, 12                                             # ombra: bordo sinistro e larghezza
rng = np.random.default_rng(0)


def lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


G = lambda *c: [lin(q) for q in c]


# ------------------------------------------------------------------ materiali e raccolta delle parti
def material(name, rough, spec=0.3, bump=0.0, scale=8.0, trans=0.0, dry=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    a = N.new("ShaderNodeVertexColor"); a.layer_name = "col"; col = a.outputs["Color"]; tc = N.new("ShaderNodeTexCoord")
    if bump:
        t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 7; L.new(tc.outputs["Object"], t.inputs["Vector"])
        r = N.new("ShaderNodeMapRange"); r.inputs["From Min"].default_value, r.inputs["From Max"].default_value, r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = 0.3, 0.7, 0.66, 1.34
        L.new(t.outputs[0], r.inputs["Value"]); k = N.new("ShaderNodeVectorMath"); k.operation = "SCALE"; L.new(col, k.inputs[0]); L.new(r.outputs["Result"], k.inputs["Scale"]); col = k.outputs["Vector"]
        q = N.new("ShaderNodeBump"); q.inputs["Strength"].default_value = bump; q.inputs["Distance"].default_value = 0.05; L.new(t.outputs[0], q.inputs["Height"]); L.new(q.outputs["Normal"], b.inputs["Normal"])
    if dry:                                                    # secco da 0 a 1: macchie marroni che si allargano
        t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = 2.2; t.inputs["Detail"].default_value = 5; L.new(tc.outputs["Object"], t.inputs["Vector"])
        v = N.new("ShaderNodeValue"); v.name = "secco"; s = N.new("ShaderNodeMath"); s.operation = "MULTIPLY_ADD"; L.new(v.outputs[0], s.inputs[0]); s.inputs[1].default_value = 1.7; s.inputs[2].default_value = -1.05
        u = N.new("ShaderNodeMath"); L.new(t.outputs[0], u.inputs[0]); L.new(s.outputs[0], u.inputs[1]); f = N.new("ShaderNodeMapRange"); f.inputs["From Min"].default_value, f.inputs["From Max"].default_value = -0.12, 0.14; L.new(u.outputs[0], f.inputs["Value"])
        bw = N.new("ShaderNodeRGBToBW"); L.new(col, bw.inputs[0]); w = N.new("ShaderNodeVectorMath"); w.operation = "SCALE"; w.inputs[0].default_value = (2.2, 1.65, 1.05); L.new(bw.outputs[0], w.inputs["Scale"])
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; L.new(f.outputs["Result"], x.inputs[0]); L.new(col, x.inputs[6]); L.new(w.outputs["Vector"], x.inputs[7]); col = x.outputs[2]
    L.new(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = spec
    if trans:
        t = N.new("ShaderNodeBsdfTranslucent"); L.new(col, t.inputs["Color"]); s = N.new("ShaderNodeMixShader"); s.inputs["Fac"].default_value = trans
        L.new(b.outputs["BSDF"], s.inputs[1]); L.new(t.outputs["BSDF"], s.inputs[2]); L.new(s.outputs["Shader"], N["Material Output"].inputs["Surface"])
    return m


PARTS = {}                                                     # (tronco o foglie, ultimo stadio, materiale, liscio, lati) -> pezzi


def add(kind, last, mat, V, F, C, smooth):
    V = np.array(V, np.float32); V[:, 2] = np.maximum(V[:, 2], 0.01 + 0.02 * np.arange(len(V)) / len(V))      # niente sotto terra
    PARTS.setdefault((kind, int(last), mat, smooth, F.shape[1]), []).append((np.asarray(V, np.float32), np.asarray(F, np.int32), np.asarray(C, np.float32)))


def flush(mats):
    """Un oggetto per gruppo di pezzi. Restituisce [(oggetto, tronco o foglie, ultimo stadio)]."""
    obs = []
    for (kind, last, mat, smooth, k), L in PARTS.items():
        o = np.cumsum([0] + [len(q[0]) for q in L[:-1]]); V = np.concatenate([q[0] for q in L]); F = np.concatenate([q[1] + i for q, i in zip(L, o)]); C = np.concatenate([q[2] for q in L])
        me = bpy.data.meshes.new(kind); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
        me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, k, dtype=np.int32)); me.update(calc_edges=True)
        a = me.color_attributes.new("col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[np.clip(C, 0, 1), np.ones(len(C))].astype(np.float32).ravel())
        N = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3 if k == 4 else 1]] - V[F[:, 1 if k == 4 else 0]]) @ np.array([[1, 0, 0], [0, 1 / R2, -1 / R2], [0, 1 / R2, 1 / R2]]); N = unit(N) * np.where(N[:, 2:] < 0, -1, 1)   # destra, alto, verso chi guarda
        A = np.zeros((len(V), 3)); [np.add.at(A, F[:, j], N) for j in range(k)]; a = me.color_attributes.new("nor", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[unit(A) * .5 + .5, np.ones(len(V))].astype(np.float32).ravel())
        me.materials.append(mats[mat]); ob = bpy.data.objects.new(kind, me); bpy.context.scene.collection.objects.link(ob)
        if smooth: me.shade_smooth()
        obs.append((ob, kind, last))
    PARTS.clear(); return obs


# ------------------------------------------------------------------ forme
def grid(n, s, close=True):
    i = np.arange(n - 1)[:, None] * s; j = np.arange(s if close else s - 1)[None]; k = (j + 1) % s
    return np.stack([i + j, i + k, i + s + k, i + s + j], -1).reshape(-1, 4)


def tube(P, r, col, mat="corteccia", kind="tronco", last=3, ring=0.0):
    """Fusto o ramo con la punta tonda; ring = quanto sporgono gli anelli (un punto si' e uno no)."""
    P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), len(P)).copy(); tone = np.ones(len(P))
    if ring: tone[1::2] = 1.18; tone[::2] = 0.78; r[1::2] *= 1 + ring
    for k in (0.7, 0.02): P = np.concatenate([P, P[-1:] + unit(P[-1] - P[-2]) * r[-1] * 0.4]); r = np.append(r, r[-1] * k); tone = np.append(tone, 1)
    s = 24 if r[0] > 0.1 else (10 if r[0] > 0.03 else 5); t = unit(np.gradient(P, axis=0)); ref = np.where(np.abs(t[:, 2:3]) > 0.9, [[1.0, 0, 0]], [[0, 0, 1.0]]); u = unit(np.cross(t, ref)); w = np.cross(t, u)
    a = np.arange(s) / s * 2 * np.pi; rid = rng.uniform(0.9, 1.1, s) if s == 24 else np.ones(s)
    V = P[:, None] + (r[:, None] * rid * (rng.uniform(0.96, 1.04, (len(P), s)) if s == 24 else 1))[..., None] * (u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None])
    C = np.asarray(col) * (tone[:, None] * rid ** 2 * rng.uniform(0.85, 1.15, (len(P), s)))[..., None]; add(kind, last, mat, V.reshape(-1, 3), grid(len(P), s), C.reshape(-1, 3), True)


def leaves(P, D, length, width, cols, shade=None, last=0, mat="foglia", normal=None, kind="foglie"):
    """Foglioline: rombi piegati lungo la nervatura."""
    n = len(P); L = length * rng.uniform(0.75, 1.2, n)[:, None] * (np.linalg.norm(D, axis=1)[:, None].clip(0.3, 1.3) if normal is None else 1); w = width * rng.uniform(0.8, 1.2, n)[:, None]
    q = rng.standard_normal((n, 3)) if normal is None else unit(normal + 0.25 * rng.standard_normal((n, 3))); D = unit(D); s = unit(np.cross(D, q)); u = np.cross(s, D)
    V = np.stack([P, P + D * L * 0.45 + s * w / 2 + u * w * 0.18, P + D * L, P + D * L * 0.45 - s * w / 2 + u * w * 0.18], 1); c = np.asarray(cols)[rng.integers(0, len(cols), n)] * rng.uniform(0.75, 1.25, (n, 1)) * (1 if shade is None else np.broadcast_to(shade, n)[:, None])
    b = np.arange(n)[:, None] * 4; F = np.concatenate([b + [0, 1, 2], b + [0, 2, 3]]); last = np.broadcast_to(last, n)
    for k in np.unique(last):
        m = last == k; idx = np.cumsum(m) - 1; f = F[np.tile(m, 2)]; add(kind, k, mat, V[m].reshape(-1, 3), idx[f // 4] * 4 + f % 4, np.repeat(c[m], 4, 0), False)


def arc(p, a, L, rise, fall, n=14):
    s = np.linspace(0, 1, n); return np.asarray(p) + np.c_[np.cos(a) * L * s, np.sin(a) * L * s, L * (rise * s - fall * s ** 2)]


def stages(n, low_first=True):
    """Ultimo stadio di ogni fronda: a ogni stadio ne cade circa un terzo, prima le piu' basse."""
    t = np.arange(n) / n + (rng.uniform(-0.25, 0.25, n) if low_first else rng.permutation(n) / n - np.arange(n) / n); r = np.argsort(np.argsort(t)) / n
    return np.where(r < 0.38, 0, np.where(r < 0.72, 1, 2))


def crown(p, count, L, cols, rib, rise=(-0.5, 1.5), fall=1.0, leaf=0.42, width=0.035, per=56, kind="foglie", fixed=None):
    """Chioma di fronde pennate."""
    st = stages(count) if fixed is None else np.full(count, fixed); off = rng.uniform(0, 6.28)
    for b in range(count):
        a = off + b * 2.39996 + rng.uniform(-.15, .15); t = (b + 0.5) / count; q = arc(p, a, L * rng.uniform(0.85, 1.12), rise[0] + (rise[1] - rise[0]) * t, fall * rng.uniform(0.9, 1.1))
        tube(q, np.linspace(0.026, 0.006, 14), rib, "corteccia", kind, st[b]); u = np.repeat(np.linspace(0.12, 1, per), 2); sd = np.tile([1, -1], per); s = np.linspace(0, 1, 14); side = np.array([-math.sin(a), math.cos(a), 0])
        d = np.array([np.interp(u, s, np.gradient(q[:, g])) for g in range(3)]).T; k = np.sin(np.pi * np.clip(u * 0.9 + 0.1, 0, 1)) ** 0.5
        leaves(np.array([np.interp(u, s, q[:, g]) for g in range(3)]).T, (side * sd[:, None] + unit(d) * 0.75 + [0, 0, -0.28]) * (0.3 + k)[:, None], leaf, width, cols, (0.6 + 0.5 * t) * (0.8 + 0.4 * u) * rng.uniform(0.85, 1.15), st[b], kind=kind)


def blade(p, a, L, w, rise, fall, col, last, n=18, fold=0.25, spike=False, mat="cera", kind="foglie"):
    """Foglia larga in un pezzo solo (banano, agave)."""
    q = arc(p, a, L, rise, fall, n); s = np.linspace(0, 1, n); side = np.array([-math.sin(a), math.cos(a), 0]); v = np.linspace(-1, 1, 9)
    k = (1 - s) ** 0.7 * (0.75 + 0.5 * s) if spike else np.sin(np.pi * np.clip(s * 0.96 + 0.04, 0, 1) ** 0.6) ** 0.6
    wv = w * k[:, None] * v[None] * (1 if spike else rng.uniform(0.82, 1.05, (n, 1))); V = q[:, None] + side * wv[..., None] + np.array([0, 0, 1.0]) * (fold * np.abs(wv) - (0 if spike else 0.35 * wv ** 2 / w))[..., None]
    C = np.asarray(col) * (np.ones(n) if spike else 0.82 + 0.28 * (np.arange(n) % 2))[:, None, None] * (1.0 + 0.5 * (np.abs(v) < 0.1))[None, :, None] * (0.7 + 0.45 * s)[:, None, None]; add(kind, last, mat, V.reshape(-1, 3), grid(n, 9, False), C.reshape(-1, 3), True)


def ribbed(P, r, ribs, col, last=3, spines=True):
    """Fusto a coste con la punta tonda (cactus)."""
    P = np.asarray(P, float); m = 56; s = np.linspace(0, len(P) - 1, m); P = np.array([np.interp(s, np.arange(len(P)), P[:, g]) for g in range(3)]).T; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    R = r * np.sqrt(np.clip(1 - np.clip((l - l[-1] + r * 1.3) / (r * 1.3), 0, 1) ** 2, 1e-4, 1)) * (0.86 + 0.14 * np.clip(l / (3 * r), 0, 1)) * (1 + 0.04 * np.sin(l * 3 + rng.uniform(0, 6)))
    t = unit(np.gradient(P, axis=0)); u = unit(np.cross(t, [[0.02, 1, 0.03]])); w = np.cross(t, u); k = ribs * 6; a = np.arange(k) / k * 2 * np.pi; h = np.abs(np.cos(a * ribs / 2)) ** 0.8
    D = u[:, None] * np.cos(a)[None, :, None] + w[:, None] * np.sin(a)[None, :, None]; V = P[:, None] + D * (R[:, None] * (0.74 + 0.26 * h))[..., None]
    C = np.asarray(col) * (0.35 + 0.85 * h)[None, :, None] * rng.uniform(0.93, 1.07, (m, k, 1)); add("tronco", last, "pelle", V.reshape(-1, 3), grid(m, k), C.reshape(-1, 3), True)
    if spines: e = np.arange(0, k, 6); q = np.repeat(V[2::2][:, e].reshape(-1, 3), 3, 0); d = np.repeat(D[2::2][:, e].reshape(-1, 3), 3, 0); leaves(q, unit(d + rng.normal(0, 0.6, q.shape)), 0.07, 0.012, SPINE, None, last, "foglia", kind="tronco")
    return P[-1]


def blob(c, s, col, mat="pelle", kind="foglie", last=0):
    v, f = ICO; add(kind, last, mat, v * s + c, f, np.tile(col, (len(v), 1)) * (0.8 + 0.25 * v[:, 2:3]), True)


def stem(x, y, h, r, lean, col, rings=9, az=0.0, kind="tronco"):
    """Fusto di palma ad anelli. Restituisce la cima."""
    n = max(6, int(h * rings * 2)); t = np.linspace(0, 1, n); P = np.c_[x + math.cos(az) * lean * t ** 1.8, y + math.sin(az) * lean * t ** 1.8, h * t]
    tube(P, r * (1 - 0.35 * t + 0.6 * np.exp(-t * 14)), col, ring=0.10, kind=kind)
    for k in range(9): a = k * 0.7 + rng.uniform(-.2, .2); e = np.array([math.cos(a), math.sin(a), 0]); tube(np.array([[x, y, 0.12]] * 4) + e * np.array([0.8, 1.15, 1.5, 1.8])[:, None] * r + np.array([0, -.05, -.10, -.15])[:, None] * [0, 0, 1], np.array([.3, .25, .18, .06]) * r, col * 0.7, kind=kind)
    return P[-1]


def flat_fan(c, d, size, cols, last, shade, n=34):
    s = unit(np.cross(d, [0.05, 0.02, 1])); g = np.linspace(-1.9, 1.9, n); leaves(np.tile(c, (n, 1)), d * np.cos(g)[:, None] + s * np.sin(g)[:, None] - [0, 0, 0.12], size, 0.065, cols, shade, last, normal=np.tile(np.cross(s, d), (n, 1)))


def skirt(q, n, length, size=0.5):
    """Fronde secche appese sotto la chioma: restano anche senza foglie."""
    for b in range(n):
        a = b * 2.4; e = np.array([math.cos(a), math.sin(a), 0]); c = q + e * 0.14 - [0, 0, rng.uniform(0.05, length)]; m = 16; leaves(np.tile(c, (m, 1)), e * 0.45 + [0, 0, -1] + rng.normal(0, 0.22, (m, 3)), size, 0.05, DRY, rng.uniform(0.7, 1.15), 3, kind="tronco")


BROWN, SPINE, DRY = lin((150, 128, 102)), G((214, 200, 160), (190, 172, 130)), G((172, 140, 92), (148, 118, 78), (190, 160, 110))


# ------------------------------------------------------------------ specie vive: x, y, variante, misura
def bambu(x, y, v, k):
    n = (24, 20, 26, 16, 22, 28, 12, 18)[v]; QP, QD, QL = [], [], []
    for i in range(n):
        a = i * 2.4 + v; r = 0.5 * math.sqrt(i / n); h = rng.uniform(4.0, 6.6) * k; m = int(h * 6); t = np.linspace(0, 1, m); P = np.c_[x + math.cos(a) * r * (1 + 1.7 * t ** 2.4), y + math.sin(a) * r * (1 + 1.3 * t ** 2.4), h * t * (1 - 0.07 * t ** 3)]
        tube(P, 0.05 * (1 - 0.65 * t) * (1 + 0.28 * (np.arange(m) % 3 == 0)), lin((146, 162, 72)) * rng.uniform(0.75, 1.3), "cera")
        for j in range(int(m * 0.35), m):
            b = rng.uniform(0, 6.28); w = np.array([math.cos(b), math.sin(b), 0.25]); QP.append(P[j] + w * (rng.random(15) * 0.5)[:, None] + rng.normal(0, 0.03, (15, 3))); QD.append(unit(w + rng.normal(0, 0.5, (15, 3)) - [0, 0, 0.45])); QL.append(np.full(15, rng.choice(3, p=(0.4, 0.34, 0.26))))
    leaves(np.concatenate(QP), np.concatenate(QD), 0.26, 0.045, G((142, 170, 74), (118, 152, 64), (168, 186, 92)), None, np.concatenate(QL))


def ventaglio(x, y, v, k):
    q = stem(x, y, rng.uniform(3.6, 5.2) * k, 0.2, rng.uniform(0, 0.4), lin((128, 106, 84)), az=rng.uniform(0, 6.28)); skirt(q, 16, 0.9 * rng.uniform(0.4, 1.3)); n = 36; st = stages(n)
    for b in range(n):
        a = b * 2.39996; e = -0.55 + 2.0 * b / n; d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); c = q + d * 0.8 * k; tube(np.linspace(q, c, 4), 0.016, lin((140, 150, 80)), kind="foglie", last=st[b]); flat_fan(c, d, 0.58 * k, G((118, 152, 84), (98, 134, 72), (140, 170, 98)), st[b], 0.78 + 0.28 * max(e, 0))


def dattero(x, y, v, k):
    q = stem(x, y, rng.uniform(1.2, 3.0) * k, 0.32 * k, rng.uniform(0, 0.15), lin((112, 88, 66)), 7, rng.uniform(0, 6.28)); crown(q, 44, 1.55 * k, G((106, 140, 84), (90, 124, 74), (130, 160, 98)), lin((130, 140, 92)), (-0.5, 2.3), 1.0, 0.3, 0.032, 52); skirt(q, 8, 0.3, 0.35)
    for i in range(5 if v % 2 else 0): a = i * 1.26; c = q + [0.42 * math.cos(a), 0.42 * math.sin(a), -0.3]; [blob(c + rng.normal(0, 0.07, 3) * [1, 1, 1.5], 0.045, lin((206, 132, 48)), "cera", last=1) for _ in range(14)]


def banano(x, y, v, k):
    for dx, dy, h, n in (((-.4, .25, 2.2, 10), (.4, .2, 2.9, 11), (.05, -.4, 1.3, 8)), ((0, 0, 3.1, 12),), ((-.35, 0, 2.7, 11), (.4, -.15, 1.8, 9)), ((.3, .3, 2.5, 10), (-.35, -.2, 1.6, 9), (.4, -.4, 1.0, 7)))[v % 4]:
        c = np.array([x + dx, y + dy, h * k]); tube(np.linspace(c * [1, 1, 0], c, 12), np.linspace(0.2, 0.1, 12) * k, lin((132, 138, 82)), "corteccia"); st = stages(n); off = rng.uniform(0, 6.28)
        for b in range(n): t = b / (n - 1); blade(c - [0, 0, 0.1], off + b * 2.39996 + rng.uniform(-.2, .2), rng.uniform(1.25, 1.65) * k, 0.3 * k, 0.6 + 1.5 * t, 1.15, lin((104, 148, 62)) * rng.uniform(0.75, 1.2), st[b])
        for b in range(4): blade(c - [0, 0, 0.15], off + 1 + b * 1.7, 0.95 * k, 0.11, -0.8, 1.0, DRY[b % 3] * 0.8, 3, kind="tronco", mat="corteccia")


def cocco(x, y, v, k):
    for dx, dy, h, ln, az in (((-.15, .15, 5.6, .7, 0), (.15, -.15, 3.8, .8, 3.0)), ((0, 0, 5.4, .9, 2.6),), ((0, 0, 4.4, .6, .5),), ((-.1, 0, 5.0, .8, 3.5), (.15, .1, 5.7, .5, .6)))[v % 4]:
        q = stem(x + dx, y + dy, h * k * rng.uniform(.93, 1.07), 0.13, ln, BROWN, az=az); crown(q, 20, 1.65 * k, G((104, 144, 62), (86, 126, 54), (130, 164, 76)), lin((150, 150, 84)))
        for i in range(7): blob(q + [0.17 * math.cos(i), 0.17 * math.sin(i), -0.14], 0.1, lin((150, 112, 62)), "cera", last=1)


def areca(x, y, v, k):
    n = (5, 4, 6, 3, 5, 7, 4, 6)[v]
    for i in range(n):
        a = i * 2.4 + v; r = 0.42 * math.sqrt(i / n); q = stem(x + math.cos(a) * r, y + math.sin(a) * r, rng.uniform(2.0, 4.6) * k, 0.07, rng.uniform(0.2, 0.6), lin((146, 158, 96)), 5, a); tube(np.array([q, q + [0, 0, 0.5]]), 0.075, lin((118, 160, 84)), "cera"); crown(q + [0, 0, 0.45], 9, 1.15 * k, G((124, 158, 70), (104, 142, 62), (150, 176, 86)), lin((176, 170, 88)), (0.1, 2.0), 1.1, 0.34, 0.045, 34)


def yucca(x, y, v, k):
    h = rng.uniform(1.4, 2.4) * k; n = 10; t = np.linspace(0, 1, n); ln = rng.normal(0, .25, 2); P = np.c_[x + ln[0] * t ** 2, y + ln[1] * t ** 2, h * t]; tube(P, 0.25 * k * (1 - 0.3 * t + 0.5 * np.exp(-t * 8)), lin((132, 110, 86)), ring=0.06); T = []

    def branch(p, d, L, r, lev):
        s = np.linspace(0, 1, 7)[:, None]; e = unit(d + [0, 0, 0.7]); q = p + (d * s + (e - d) * s ** 2 / 2) * L; tube(q, np.linspace(r, r * .8, 7), lin((138, 116, 90)), ring=0.07)
        if lev == 0 or rng.random() < 0.2: T.append((q[-1], e)); return
        o = rng.uniform(0, 6.28)
        for i in range(2): a = o + i * np.pi + rng.uniform(-.4, .4); branch(q[-1] - e * r * .5, unit(e + 0.95 * np.array([math.cos(a), math.sin(a), 0.1])), L * .8, r * .85, lev - 1)
    m = 4 + v % 3
    for i in range(m): a = i / m * 6.28 + v; branch(P[-1 - i % 3] - [0, 0, 0.05], unit(np.array([math.cos(a), math.sin(a), 0.8])), 0.85 * k, 0.15 * k, 1)
    for (p, e), s in zip(T, stages(len(T), False)):
        m = 150; a, b = rng.uniform(0, 6.28, m), rng.uniform(-0.6, 1.5, m); leaves(np.tile(p, (m, 1)), np.c_[np.cos(a) * np.cos(b), np.sin(a) * np.cos(b), np.sin(b)] + e * 0.2, 0.44 * k, 0.05, G((156, 174, 118), (136, 158, 104), (180, 192, 136)), 0.9 + 0.35 * np.sin(b), s); skirt(p, 4, 0.25, 0.28)
        if v % 3 == 0 and s < 2: [blob(p + e * rng.uniform(.4, .75) + rng.normal(0, .05, 3), 0.045, lin((232, 224, 196)), "cera", last=0) for _ in range(22)]


def agave(x, y, v, k):
    n = 46; L = 1.35 * k; off = rng.uniform(0, 6.28)
    for b in range(n): t = b / n; blade([x, y, 0.12], off + b * 2.39996, L * (1.05 - 0.3 * t), 0.15 * k, 0.25 + 2.2 * t ** 1.3, 0.22, lin((132, 158, 138)) * rng.uniform(0.8, 1.15), 2 if t > 0.62 else 3, fold=0.6, spike=True, mat="pelle", kind="tronco")
    if v % 4 == 3: return
    h = rng.uniform(4.2, 6.2) * k; P = np.c_[np.full(12, x), np.full(12, y), np.linspace(0, h, 12)]; tube(P, np.linspace(0.11, 0.04, 12), lin((142, 138, 88))); m = 17; st = stages(m)
    for i in range(m):
        a = i * 2.4; t = i / (m - 1); q = arc([x, y, h * (0.53 + 0.45 * t)], a, 0.8 * k * (1 - t) + 0.15, 0.1, -0.4, 6); tube(q, 0.022, lin((142, 138, 88))); c = 120; d = unit(rng.standard_normal((c, 3))); leaves(q[-1] + d * (0.2 * k * rng.random(c) ** .45)[:, None] * [1, 1, .5], d + rng.standard_normal((c, 3)), 0.1, 0.04, G((222, 188, 78), (204, 164, 62), (232, 206, 110)), 0.95 + 0.4 * d[:, 2], st[i])


def fico(x, y, v, k):
    sv, f = ICO

    def pad(p, d, s, lev, last):
        n = unit(np.cross(d, unit(rng.standard_normal(3) * [1, 0.35, 0.3]))); w = np.cross(n, d); c = p + d * s; V = (sv[:, :1] * 0.74 * w + sv[:, 1:2] * 0.15 * n + sv[:, 2:3] * d) * s * 1.06 + c
        add("tronco", last, "pelle", V, f, np.tile(lin((128, 162, 92)) * rng.uniform(0.8, 1.2), (len(sv), 1)) * (0.85 + 0.25 * np.abs(sv[:, :1])), True); g = rng.choice(len(sv), 46); leaves(np.repeat(V[g], 3, 0), unit(np.repeat(unit(V[g] - c), 3, 0) + rng.normal(0, .5, (138, 3))), 0.08, 0.013, SPINE, None, last, kind="tronco")
        if lev:
            for i in range(rng.integers(2, 4)): q = (i - 0.8) * 0.75 + rng.uniform(-.2, .2); e = unit(d * math.cos(q) + w * math.sin(q) + n * rng.normal(0, .35) + [0, 0, 0.3]); pad(c + (w * math.sin(q) * 0.72 + d * math.cos(q)) * s * 0.95, e, s * rng.uniform(0.76, 0.93), lev - 1, min(last, (3, 3, 2, 1)[rng.integers(0, 4)] if lev < 2 else last))
        else:
            for i in range(3): q = (i - 1) * 0.5; blob(c + (w * math.sin(q) * 0.76 + d * math.cos(q)) * s * 1.08, np.array([.055, .055, .085]), lin((186, 66, 70)) if v % 3 else lin((226, 176, 66)), last=min(last, 2, rng.integers(0, 3)))
    for dx, dy, t, s, lev in ((0, .25, 0, .52, 3), (-.5, 0, -.3, .44, 2 + v % 2), (.5, .05, .3, .44, 3 - v % 2), (.15, -.45, .1, .34, 2))[:3 + (v % 3 > 0)]: pad(np.array([x + dx, y + dy, -0.08]), unit(np.array([t, 0, 1.0])), s * k, lev, 3)


def ocotillo(x, y, v, k):
    n = (19, 15, 22, 13, 17, 20, 24, 16)[v]; st = stages(n, False)
    for i in range(n):
        a = i * 2.4 + v; r = 0.42 * math.sqrt(i / n); d = unit(np.array([math.cos(a) * r, math.sin(a) * r, 1])); P = [np.array([x, y, 0.0])]; L = rng.uniform(3.0, 4.7) * k
        for _ in range(14): d = unit(d + 0.06 * rng.standard_normal(3)); P.append(P[-1] + d * L / 14)
        P = np.array(P); tube(P, np.linspace(0.05, 0.02, 15), lin((136, 118, 90))); u = rng.random(230) * 14; leaves(np.array([np.interp(u, np.arange(15), P[:, g]) for g in range(3)]).T, unit(rng.normal(0, 1, (230, 3)) + [0, 0, 0.5]), 0.1, 0.05, G((128, 152, 80), (108, 134, 70)), None, rng.choice(3, 230, p=(.45, .33, .22)))
        leaves(P[-1] - d * (rng.random(60) * 0.4)[:, None], unit(rng.normal(0, 0.4, (60, 3)) + d), 0.14, 0.055, G((214, 78, 48), (228, 104, 62)), None, st[i])


def arm(x, y, a, o, z0, h, r, col, ribs, last=3):
    """Braccio di cactus: esce dal fusto e sale."""
    t = np.linspace(0, 1, 14); s = np.clip(t / 0.4, 0, 1) * np.pi / 2; e = np.array([math.cos(a), math.sin(a), 0]); return ribbed(np.array([x, y, 0]) + e * (o * np.sin(s))[:, None] + np.c_[0 * t, 0 * t, z0 + 0.35 * o * (1 - np.cos(s)) + h * np.clip((t - 0.3) / 0.7, 0, 1)], r, ribs, col, last)


def bloom(p, r, n, cols, last):
    for i in range(n): a = i * 2.4; leaves(np.tile(p + [math.cos(a) * r * .7, math.sin(a) * r * .7, -r * .15], (14, 1)), unit(rng.normal(0, .5, (14, 3)) + [math.cos(a) * .5, math.sin(a) * .5, 1]), 0.14, 0.07, cols, None, last)


def euforbia(x, y, v, k):
    n = (26, 20, 24, 16, 28, 22, 18, 25)[v]; R = (1.1, .9, 1.0, .8, 1.15, .95, .85, 1.05)[v] * k; tube(np.c_[np.full(6, x), np.full(6, y), np.linspace(0, 1.4 * k, 6)], 0.26 * k, lin((128, 110, 88))); st = np.where(stages(n, False) == 0, 2, 3)
    for i in range(n): o = 0.15 + R * math.sqrt(i / n); q = arm(x, y, i * 2.39996 + v, o, 1.05 * k, (3.5 - 1.25 * o + rng.uniform(-.35, .35)) * k, 0.115, lin((106, 148, 90)) * rng.uniform(0.85, 1.2), 5, st[i]); bloom(q, 0.1, 3, G((214, 178, 70), (196, 150, 60)), rng.integers(0, 3)) if i % 2 else None


def saguaro(x, y, v, k):
    h = (5.8, 5.0, 6.2, 3.4, 5.4, 4.4, 5.9, 2.4)[v] * k; col = lin((116, 152, 92)) * rng.uniform(.9, 1.1); fl = G((240, 232, 208), (226, 206, 150)); bloom(ribbed([[x, y, 0], [x + .02, y, h * .5], [x, y, h]], 0.35 * k, 15, col), 0.26, 7, fl, 2); o = rng.uniform(0, 6.28)
    for i in range((3, 2, 4, 0, 3, 1, 2, 0)[v]): z = h * rng.uniform(.3, .45); bloom(arm(x, y, (.15, 3.3, 4.6, 1.9)[i] + (0 if v == 0 else rng.uniform(-.5, .5)), rng.uniform(.7, .95) * k, z, h * rng.uniform(.2, .4), rng.uniform(.18, .22) * k, col * rng.uniform(.9, 1.1), 11, (3, 2, 3, 2)[i]), 0.16, 4, fl, i % 3)


# ------------------------------------------------------------------ piante morte
def secca_palma(x, y, v, k):                                   # in piedi, con poche fronde che pendono
    q = stem(x, y, rng.uniform(2.6, 4.6) * k, 0.14, rng.uniform(0.2, 0.8), lin((178, 156, 130)), az=rng.uniform(0, 6.28)); crown(q, 5 + v % 5, 1.1 * k, DRY, lin((140, 112, 80)), (-1.6, 0.1), 1.1, 0.26, 0.035, 34, "tronco", 3); skirt(q, 5, 0.4, 0.4)


def palma_caduta(x, y, v, k):                                  # tronco a terra, spezzato
    a = v * 0.9 + 0.3; e = np.array([math.cos(a), math.sin(a), 0]); L = rng.uniform(2.0, 3.0) * k; n = 34; t = np.linspace(-.5, .5, n); P = np.array([x, y, 0.13]) + e * (t * L)[:, None] + np.c_[0 * t, 0 * t, 0.05 * np.sin(t * 9)]; tube(P, 0.15 * (1 - 0.35 * (t + .5)), lin((172, 150, 122)), ring=0.1)
    crown(P[-1], 8, 0.95 * k, DRY, lin((140, 112, 80)), (-0.1, 0.35), 0.35, 0.24, 0.035, 30, "tronco", 3); [tube(P[0] + np.linspace(0, 1, 5)[:, None] * (-e * .25 + rng.normal(0, .2, 3) * [1, 1, .6]), np.linspace(.05, .01, 5), lin((110, 88, 68))) for _ in range(12)]


def palma_mozza(x, y, v, k):                                   # moncone in piedi con la cima sfrangiata
    q = stem(x, y, rng.uniform(0.9, 2.2) * k, 0.2 * k, rng.uniform(0, .3), lin((184, 166, 142)), az=rng.uniform(0, 6.28)); [tube(q + rng.normal(0, .07, 3) * [1, 1, 0] + np.linspace(0, 1, 4)[:, None] * (rng.normal(0, .1, 3) + [0, 0, rng.uniform(.12, .4)]), np.linspace(.035, .006, 4), lin((166, 146, 118))) for _ in range(22)]; skirt(q, 3, .2, .3)


def scheletro(x, y, v, k):                                     # saguaro morto: restano le coste di legno
    h = rng.uniform(2.4, 4.4) * k; col = lin((196, 172, 136))

    def ribs(P, r, n):
        P = np.asarray(P, float); e = np.linspace(0, len(P) - 1, 16); Q = np.array([np.interp(e, np.arange(len(P)), P[:, g]) for g in range(3)]).T
        for i in range(n): a = i / n * 6.28; m = rng.integers(10, 17); s = np.arange(m) / 15; tube(Q[:m] + np.array([math.cos(a), math.sin(a), 0]) * (r * (1 + (.9 * np.clip(s - .75, 0, 1) if i % 3 == 0 else 0 * s)))[:, None] + rng.normal(0, .008, (m, 3)), 0.03 * k, col * rng.uniform(.75, 1.2))
    ribs([[x, y, 0], [x, y, h]], 0.2 * k, 11)
    for i in range(v % 3): a = (.2, 3.3)[i] + rng.uniform(-.4, .4); o = .7 * k; e = np.array([math.cos(a), math.sin(a), 0]) * o; z = h * .42; ribs([[x, y, z], [x + e[0] * .7, y + e[1] * .7, z + .05], [x + e[0], y + e[1], z + .35], [x + e[0], y + e[1], z + .35 + h * .22]], 0.1 * k, 7)


def sterpo(x, y, v, k):                                        # agave o cespuglio secco, basso
    if v % 2:
        for b in range(26): t = b / 26; blade([x, y, 0.08], b * 2.39996, .85 * k * (1.05 - .4 * t), 0.09, 0.2 + 1.5 * t, 0.75, DRY[b % 3] * rng.uniform(.9, 1.35), 3, fold=0.6, spike=True, mat="corteccia", kind="tronco")
        h = rng.uniform(1.2, 2.2) * k; tube(np.c_[x + np.linspace(0, .25, 8), np.full(8, y), np.linspace(0, h, 8)], np.linspace(.07, .03, 8), lin((140, 116, 84)))
    else:
        for i in range(15):
            a = i * 2.4; d = unit(np.array([math.cos(a) * .55, math.sin(a) * .55, 1])); P = [np.array([x, y, 0.0])]
            for _ in range(9): d = unit(d + .2 * rng.standard_normal(3)); P.append(P[-1] + d * rng.uniform(.12, .2) * k)
            P = np.array(P); tube(P, np.linspace(.035, .012, 10), lin((176, 150, 116)) * rng.uniform(.8, 1.2)); [tube(P[j] + np.linspace(0, 1, 4)[:, None] * unit(rng.standard_normal(3) + d) * .35, np.linspace(.014, .005, 4), lin((138, 114, 86))) for j in (4, 5, 6, 7, 8)]


# ------------------------------------------------------------------ ceppi: fusti (distanza, raggio, colore), altezza
def stump(x, y, v, s):
    n, spread, r, col, h = s
    for i in range(n):
        a = i * 2.4 + v; d = spread * math.sqrt(i / n); c = np.array([x + math.cos(a) * d, y + math.sin(a) * d, 0]); z = h * rng.uniform(.6, 1.2); m = 24 if r > .1 else 10; t = np.arange(m) / m * 2 * np.pi; w = rng.uniform(.92, 1.08, m); tl = rng.normal(0, .15, 2); u = np.c_[np.cos(t) * w, np.sin(t) * w]
        lev = [(0, 1.45), (.25 * z, 1.12), (z, 1.0), (z, .86), (z * .97, .8), (z * .97, .02)]; V = np.concatenate([c + np.c_[u * r * q, np.full(m, g) + (u @ tl * r if g >= z * .9 else 0)] for g, q in lev]); tone = np.repeat([.6, .9, 1.0, 0, 0, 0], m)[:, None]
        C = np.asarray(lin(col)) * tone + np.repeat([0, 0, 0, .8, 1, .75], m)[:, None] * lin((206, 176, 122)); add("tronco", 3, "corteccia", V, grid(6, m), C, True)
    if r > .1 and n == 1 and col[0] > col[1] + 10: [tube(np.array([[x, y, .1]] * 4) + np.array([math.cos(b), math.sin(b), 0]) * np.array([.9, 1.25, 1.6, 1.9])[:, None] * r + np.array([0, -.03, -.07, -.13])[:, None] * [0, 0, 1], np.array([.3, .25, .17, .05]) * r, lin(col) * .7) for b in np.arange(8) * .8 + v]


SPECIE = {   # costruzione, cactus (4 fusti), ceppo
    "bamboo": (bambu, False, (20, .5, .05, (146, 162, 72), .22)), "fan-palm": (ventaglio, False, (1, 0, .24, (128, 106, 84), .3)), "date-palm": (dattero, False, (1, 0, .34, (112, 88, 66), .35)),
    "banana": (banano, False, (3, .45, .17, (132, 138, 82), .25)), "coconut-palm": (cocco, False, (1, 0, .18, (150, 128, 102), .3)), "areca-palm": (areca, False, (5, .42, .08, (146, 158, 96), .25)),
    "joshua-tree": (yucca, False, (1, 0, .28, (132, 110, 86), .3)), "agave": (agave, True, (1, 0, .2, (150, 150, 110), .2)), "prickly-pear": (fico, True, (3, .45, .16, (140, 146, 96), .22)),
    "ocotillo": (ocotillo, False, (9, .16, .05, (136, 118, 90), .22)), "euphorbia": (euforbia, True, (1, 0, .27, (128, 110, 88), .35)), "saguaro": (saguaro, True, (1, 0, .32, (116, 136, 92), .3)),
}
DIRT = {"bamboo": .7, "banana": .68, "areca-palm": .62, "prickly-pear": .85, "agave": .5, "date-palm": .6, "saguaro": .55, "fallen-palm": .6, "broken-palm": .45}   # raggio della terra smossa
MORTE = {"dead-palm": secca_palma, "fallen-palm": palma_caduta, "broken-palm": palma_mozza, "saguaro-skeleton": scheletro, "dry-shrub": sterpo}


# ------------------------------------------------------------------ render
def view(rig, x0, w):
    """Inquadra una striscia larga w tile a partire da x0."""
    bpy.context.scene.render.resolution_x = round(w * 64); rig.camera.location.x = x0 + w / 2


def shot(raw=False):
    sc = bpy.context.scene; p = os.path.join(bpy.app.tempdir, "s.png"); sc.render.filepath = p; sc.view_settings.view_transform = "Raw" if raw else "Standard"; sc.view_settings.exposure = 0 if raw else 0.2; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(p, check_existing=False); w, h = im.size; a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy(); bpy.data.images.remove(im); return a


def save(a, path):
    h, w = a.shape[:2]; im = bpy.data.images.new("o", w, h, alpha=True); im.alpha_mode = "STRAIGHT"; im.pixels = np.clip(a, 0, 1)[::-1].astype(np.float32).ravel(); im.filepath_raw, im.file_format = path, "PNG"; im.save(); bpy.data.images.remove(im)


def over(a, b):
    A, B = a[..., 3:], b[..., 3:] * (1 - a[..., 3:]); T = A + B; return np.concatenate([(a[..., :3] * A + b[..., :3] * B) / np.maximum(T, 1e-4), T], -1)


def dirt(a, R, seed):
    """Terra smossa sotto ogni piede: grani scuri che si diradano."""
    n = CH * 64; w = a.shape[1]; g = np.random.default_rng(seed); Y, X = np.mgrid[0:n, 0:w]; d = np.hypot((X + .5 - w / 2) / 64, ((Y + .5) / 64 - BASE) * R2); out = a.copy()
    for v in range(NV):
        e = np.arctan2(Y / 64 - BASE, (X - w / 2) / 64); t = np.clip(1.15 - d / (R * (1 + .12 * np.sin(3 * e + v) + .08 * np.sin(7 * e + 2 * v))), 0, 1); k = np.where(g.random((n, w)) < t ** 1.3, .35 + .4 * t, t * .3)
        q = np.concatenate([np.array([52, 42, 32]) / 255 * g.uniform(.7, 1.35, (n, w, 1)), k[..., None]], -1); out[v * n:(v + 1) * n] = over(a[v * n:(v + 1) * n], q)
    return out


def pack(name, part, frames, x0):
    """Una riga per variante, una colonna per fotogramma, ritagliate sullo stesso riquadro."""
    n = CH * 64; w = frames[0].shape[1]; A = np.stack([f.reshape(NV, n, w, 4) for f in frames], 1); A[A[..., 3] < 0.012] = 0; m = A[..., 3].max((0, 1)) > 0
    ys, xs = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]; y0, y1, l, r = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    if y0 == 0 or y1 == n or l == 0 or r == w: print("BORDO", name, part, y0, n - y1, l, w - r)
    y1 += (y1 - y0) % 2; r += (r - l) % 2; y0, l = y0 - (2 if y1 > n else 0), l - (2 if r > w else 0); y1, r = min(y1, n), min(r, w)
    if (y1 - y0) % 2: y0 += 1
    if (r - l) % 2: l += 1
    C = A[:, :, y0:y1, l:r]; save(np.concatenate([np.concatenate(list(q), 1) for q in C], 0), os.path.join(OUT, f"{name}-{part}.png"))
    return '  ["%s"] = {frames = %d, width = %d, height = %d, shift = {%.4f, %.4f}},\n' % (part, len(frames), r - l, y1 - y0, x0 + (l + r) / 128, (y0 + y1) / 128 - BASE)


def render(name, samples):
    global rng, ICO
    live = name in SPECIE; fn, cactus, st = SPECIE[name] if live else (MORTE[name], False, None); H = CH * NV
    bpy.ops.wm.read_factory_settings(use_empty=True); rig = camera_rig.setup(CW, H, (0, 0), 0.0, samples=samples); sc = bpy.context.scene; sc.render.use_persistent_data = True; seed = zlib.crc32(name.encode()); rng = np.random.default_rng(seed)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3); o = bpy.context.object; ICO = (np.array([q.co[:] for q in o.data.vertices]), np.array([f.vertices[:] for f in o.data.polygons])); bpy.data.objects.remove(o)
    mats = {"corteccia": material("corteccia", 0.95, 0.2, 0.7, 9), "foglia": material("foglia", 0.65, 0.3, trans=0.25), "cera": material("cera", 0.42, 0.45, trans=0.2), "pelle": material("pelle", 0.5, 0.4, trans=0.08, dry=True)}
    pos = [(0.0, (H / 2 - i * CH - BASE) * R2) for i in range(NV)]
    for v, (x, y) in enumerate(pos): rng = np.random.default_rng(seed + v); fn(x, y, v, (1.0, .93, 1.05, .9, 1.0, .96, 1.07, .86)[v] * .96)
    obs = flush(mats)
    bpy.ops.mesh.primitive_plane_add(size=400); soil = bpy.context.object; soil.data.materials.append(m := bpy.data.materials.new("suolo")); m.use_nodes = True; m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.07, .07, .05, 1); soil.visible_camera = False

    def show(stage, trunk, leaf):                              # ognuno: "vista", "buco" (copre ma non si vede), "luce" (solo ombre), None
        for ob, kind, last in obs:
            m = trunk if kind == "tronco" else leaf; ob.hide_render = m is None or last < stage; ob.is_holdout = m == "buco"; ob.visible_camera = m != "luce"
        d = mats["pelle"].node_tree.nodes["secco"].outputs[0]; d.default_value = (0, .28, .37, 1.2)[stage]
    view(rig, -CW / 2, CW); rows = []; fl = [0, 1, 2]
    trunk = []
    for s in range(4) if cactus else [3]: show(s, "vista", None); trunk.append(shot())
    if not live: full = trunk[0]
    else:
        L = []
        for s in fl:
            show(s, "buco", "vista"); a = shot()
            if not cactus:                                     # l'ombra della chioma sul tronco: nero che si scurisce quanto serve
                show(s, "vista", "luce"); d = shot(); T = trunk[0]; k = np.where(T[..., 3] > .3, np.clip(1 - (d[..., :3].sum(-1) + .02) / (T[..., :3].sum(-1) + .02), 0, .85), 0) * T[..., 3]
                a = over(a, np.concatenate([np.zeros_like(a[..., :3]), k[..., None]], -1))
            L.append(a)
        full = over(L[0], trunk[0])
    R = DIRT.get(name, .42); trunk = [dirt(q, R, seed) for q in trunk]; rows.append(pack(name, "trunk", trunk, -CW / 2))
    if live:
        rows.append(pack(name, "leaves", L, -CW / 2))
        if not cactus:                                         # normali viste dalla camera: rosso a destra, verde in alto, blu verso chi guarda
            m = bpy.data.materials.new("normali"); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; g = N.new("ShaderNodeVertexColor"); g.layer_name = "nor"; e = N.new("ShaderNodeEmission"); K.new(g.outputs["Color"], e.inputs["Color"]); K.new(e.outputs[0], N["Material Output"].inputs["Surface"])
            own = [(ob, ob.data.materials[0]) for ob, *_ in obs]; [ob.data.materials.__setitem__(0, m) for ob, _ in own]; sc.cycles.samples = 16; sc.cycles.use_denoising = False; F = []
            for s in fl: show(s, "buco", "vista"); F.append(shot(True))
            [ob.data.materials.__setitem__(0, q) for ob, q in own]; k = F[0][F[0][..., 3] > .9][:, :3]; print("NORMALI", name, k.mean(0).round(2), k.std(0).round(2)); rows.append(pack(name, "normal", F, -CW / 2))
    # ombra a terra: verso est come nel gioco, piu' corta di quella delle strutture
    soil.visible_camera = True; soil.is_shadow_catcher = True; sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0; keep = rig.sun.rotation_euler.copy(); se = math.radians(48)
    from mathutils import Vector
    rig.sun.rotation_euler = Vector((-math.cos(se), 0, math.sin(se))).to_track_quat("Z", "Y").to_euler(); view(rig, SX0, SW); sc.cycles.samples = 32; sc.cycles.use_denoising = False; F = []
    for s in range(4) if live else [3]:
        show(s, "luce", "luce" if s < 3 else None); a = shot(); a[..., :3] = 0; a[..., 3] = np.clip((a[..., 3] - .04) / .9, 0, 1); F.append(a)
    rows.append(pack(name, "shadow", F, SX0))
    if live:                                                   # ceppi
        for ob, *_ in obs: bpy.data.objects.remove(ob)
        for v, (x, y) in enumerate(pos): rng = np.random.default_rng(seed + 50 + v); stump(x, y, v, st)
        obs[:] = flush(mats); soil.visible_camera = False; soil.is_shadow_catcher = False; sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .35; rig.sun.rotation_euler = keep; view(rig, -CW / 2, CW); sc.cycles.samples = samples; sc.cycles.use_denoising = True
        show(0, "vista", None); rows.append(pack(name, "stump", [dirt(shot(), R, seed)], -CW / 2))
    open(os.path.join(OUT, name + ".lua"), "w").write("-- Generato da tools/blender/trees.py\nreturn {\n" + "".join(rows) + "}\n")
    a = full[:CH * 64]; ys, xs = np.nonzero(a[..., 3] > .1); n = max(np.ptp(ys), np.ptp(xs)) + 8; cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2; u = (np.arange(256) + .5) / 256 * n - n / 2   # icona 64x64
    yy, xx = np.round(cy + u).astype(int), np.round(cx + u).astype(int); ok = ((yy >= 0) & (yy < a.shape[0]))[:, None] & ((xx >= 0) & (xx < a.shape[1]))[None]; q = a[yy.clip(0, a.shape[0] - 1)][:, xx.clip(0, a.shape[1] - 1)] * ok[..., None]; q[..., :3] *= q[..., 3:]; q = q.reshape(64, 4, 64, 4, 4).mean((1, 3)); q[..., :3] /= np.maximum(q[..., 3:], 1e-4); save(q, os.path.join(ICONS, name + ".png"))
    print("ALBERO", name)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; os.makedirs(OUT, exist_ok=True); samples = next((int(a) for a in args if a.isdigit()), 128)
    for name in [a for a in args if not a.isdigit()] or [*SPECIE, *MORTE]: render(name, samples)
