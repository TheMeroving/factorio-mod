"""Rocce (proposta A, docs/brief.md): blocchi spaccati grigi e color sabbia.

Ogni tipo ha tante varianti quante ne ha il gioco; larghezza e altezza del corpo coprono la stessa gamma
degli sprite vanilla, cosi' collisione e selezione restano giuste. Un foglio per tipo, una cella per
variante. Le rocce grandi hanno l'ombra in un foglio a parte (draw_as_shadow); per i sassi decorativi
l'ombra e' gia' dentro lo sprite, come nel gioco.

Uso: Blender -b -P tools/blender/rocks.py -- [nomi...]      (senza nomi: tutti)
Scrive graphics/rocks/<nome>.png, <nome>-shadow.png, graphics/icons/<nome>.png e graphics/rocks/sheets.lua.
"""
import math, os, sys, zlib
import bpy
import numpy as np
from mathutils import Vector, noise as mnoise
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import camera_rig
OUT = os.path.join(HERE, "..", "..", "graphics", "rocks"); ICONS = os.path.join(HERE, "..", "..", "graphics", "icons")
R2 = math.sqrt(2.0); SAMPLES = 256; BAKED = 0.5      # opacita' dell'ombra dentro gli sprite decorativi

# n varianti, colonne, cella in tile, larghezza e altezza del corpo (min, max), centro del corpo, tinta, sassi attorno
ROCCE = {
    "huge-rock":        dict(n=16, col=4, cell=(8, 5), w=(2.5, 4.2), h=(2.6, 3.6), c=(0, 0), sabbia=False, attorno=7),
    "big-rock":         dict(n=20, col=5, cell=(6, 4), w=(1.5, 2.6), h=(1.5, 2.3), c=(0, 0.05), sabbia=False, attorno=6),
    "big-sand-rock":    dict(n=16, col=4, cell=(6, 4), w=(1.6, 2.5), h=(1.5, 2.1), c=(0, -0.1), sabbia=True, attorno=6),
    "medium-rock":      dict(n=12, col=4, cell=(3, 2), w=(0.95, 1.3), h=(0.8, 1.1), c=(0, 0.1), sabbia=False, attorno=4),
    "small-rock":       dict(n=16, col=4, cell=(2, 1), w=(0.48, 0.78), h=(0.36, 0.52), c=(0, 0.06), sabbia=False, attorno=2),
    "tiny-rock":        dict(n=16, col=8, cell=(1, 1), w=(0.22, 0.36), h=(0.19, 0.27), c=(0, -0.05), sabbia=False, attorno=0),
    "medium-sand-rock": dict(n=16, col=4, cell=(4, 2), w=(1.0, 1.6), h=(0.75, 1.1), c=(0, 0), sabbia=True, attorno=4),
    "small-sand-rock":  dict(n=16, col=4, cell=(2, 1), w=(0.5, 0.85), h=(0.42, 0.58), c=(0, 0), sabbia=True, attorno=2),
}


def lin(c):
    c = np.asarray(c, float) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


GRIGIO = [(lin((164, 149, 128)), lin((127, 115, 98))), (lin((152, 139, 121)), lin((115, 105, 91)))]
SABBIA = [(lin((190, 164, 122)), lin((156, 130, 94))), (lin((180, 152, 112)), lin((146, 122, 90)))]


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def fbm(P, scale, octaves=5):
    return np.array([mnoise.fractal(Vector(p), 1.0, 2.0, octaves) for p in P * scale])


def cells(P, scale):
    """Celle di Voronoi: distanza dal bordo e un numero casuale fisso per cella."""
    e, h = np.zeros(len(P)), np.zeros(len(P))
    for i, p in enumerate(P * scale):
        d, q = mnoise.voronoi(Vector(p)); e[i] = d[1] - d[0]
        h[i] = math.sin(q[0][0] * 127.1 + q[0][1] * 311.7 + q[0][2] * 74.7) * 43758.5 % 1
    return e, h


def ico(sub):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=1); o = bpy.context.object
    v = np.array([q.co[:] for q in o.data.vertices]); f = np.array([p.vertices[:] for p in o.data.polygons])
    bpy.data.objects.remove(o); return v, f


def rock(rng, c, size, cols, sub, cuts, crack):
    """Sfera tagliata da piani casuali, divisa in blocchi sfalsati con fessure scure."""
    v, f = ico(sub)
    for _ in range(cuts):
        d = unit(rng.standard_normal(3)); t = rng.uniform(0.55, 0.85); v -= np.maximum(v @ d - t, 0)[:, None] * d
    n = unit(v); seed = rng.uniform(0, 90, 3); N1 = fbm(v + seed, 1.7)
    v = v + n * (0.03 * N1 + 0.011 * fbm(v + seed, 6))[:, None]
    dark = 1.0; q = (v + 0.05 * N1[:, None] + seed) * [1, 1, 0.55]
    for sc, k, w in ((1.35, 1.0, 0.09), (3.1, 0.22, 0.05)):
        e, h = cells(q, sc); g = np.clip(e / w, 0, 1); g = g * g * (3 - 2 * g)
        v = v + n * (crack * k * (1.3 * (h - 0.5) * g + 0.4 * (g - 1)))[:, None]
        dark = dark * (1 - 0.6 * k ** 0.5 * (1 - g)) * (1 + 0.3 * k ** 0.5 * (h - 0.5))
    v = v * size; a = rng.uniform(0, 6.28)
    v = np.c_[v[:, 0] * math.cos(a) - v[:, 1] * math.sin(a), v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a), v[:, 2]] + c
    k = np.clip(0.5 + 0.9 * fbm(v + seed, 1.1), 0, 1)[:, None]
    return v, f, (cols[0] * (1 - k) + cols[1] * k) * np.reshape(dark, (-1, 1)) * rng.uniform(0.9, 1.1)


def cluster(rng, spec, t, small):
    """Un masso con blocchi attorno, portato alle misure volute sullo schermo."""
    cols = (SABBIA if spec["sabbia"] else GRIGIO)[rng.integers(0, 2)]; S1, S2 = (5, 4) if small else (6, 5)
    parts = [rock(rng, [0, 0, 0.42], [0.9, 0.75, rng.uniform(0.8, 1.15)], cols, S1, 22, 0.24)]
    if rng.random() < 0.45 and spec["attorno"] > 3:   # secondo masso di spalla
        a = rng.choice([0.2, 2.9]) + rng.uniform(-.3, .3)
        parts.append(rock(rng, [math.cos(a) * 0.75, math.sin(a) * 0.5, 0.3], [0.62, 0.55, rng.uniform(0.6, 0.95)], cols, S1, 20, 0.22))
    m = spec["attorno"]
    for k in range(m):
        a = k / m * 2 * math.pi + rng.uniform(-.35, .35); q = rng.uniform(0.24, 0.55)
        parts.append(rock(rng, [math.cos(a) * 0.85, math.sin(a) * 0.72, q * 0.35], [q, q * 0.85, q * rng.uniform(0.8, 1.6)], cols, S2, 18, 0.14))
    for _ in range(m * 2):                            # schegge ai piedi
        a = rng.uniform(0, 6.28); q = rng.uniform(0.05, 0.12); r = rng.uniform(1.0, 1.3)
        parts.append(rock(rng, [math.cos(a) * r, math.sin(a) * r * 0.85, q * 0.3], [q, q, q], cols, 3, 12, 0.05))
    V, F, C, n = [], [], [], 0
    for v, f, c in parts: V.append(v); F.append(f + n); C.append(c); n += len(v)
    V, F, C = np.concatenate(V), np.concatenate(F), np.concatenate(C)
    V[:, 2] = np.maximum(V[:, 2], 0)
    C = C * np.clip(0.62 + 1.1 * V[:, 2:3], 0, 1)     # base piu' scura, sporca di terra
    u = np.clip(t + rng.uniform(-.12, .12), 0, 1); w = spec["w"][0] + (spec["w"][1] - spec["w"][0]) * u
    h = spec["h"][0] + (spec["h"][1] - spec["h"][0]) * np.clip(u + rng.uniform(-.25, .25), 0, 1)
    V[:, 0] *= w / np.ptp(V[:, 0]); s = lambda: (V[:, 1] + V[:, 2]) / R2
    V[:, 1:] *= h / np.ptp(s())
    V[:, 0] -= (V[:, 0].max() + V[:, 0].min()) / 2
    V[:, 1] -= (s().max() + s().min()) / 2 * R2       # centro del corpo nel centro della cella
    return V, F, C


def material():
    m = bpy.data.materials.new("roccia"); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N["Principled BSDF"]
    a = N.new("ShaderNodeVertexColor"); a.layer_name = "col"; col = a.outputs["Color"]
    xy = N.new("ShaderNodeTexCoord").outputs["Object"]

    def scaled(col, value, lo, hi, a, b):
        r = N.new("ShaderNodeMapRange"); k = N.new("ShaderNodeVectorMath"); k.operation = "SCALE"
        for n, v in (("From Min", lo), ("From Max", hi), ("To Min", a), ("To Max", b)): r.inputs[n].default_value = v
        L.new(value, r.inputs["Value"]); L.new(col, k.inputs[0]); L.new(r.outputs["Result"], k.inputs["Scale"]); return k.outputs["Vector"]

    def noise(scale, detail):
        t = N.new("ShaderNodeTexNoise"); t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = detail
        L.new(xy, t.inputs["Vector"]); return t.outputs[0]
    col = scaled(col, N.new("ShaderNodeNewGeometry").outputs["Pointiness"], 0.44, 0.58, 0.25, 1.75)   # spigoli chiari
    col = scaled(col, noise(8, 8), 0.3, 0.7, 0.62, 1.38)
    q = N.new("ShaderNodeBump"); q.inputs["Strength"].default_value = 0.5; q.inputs["Distance"].default_value = 0.05
    L.new(noise(10, 6), q.inputs["Height"]); L.new(q.outputs["Normal"], b.inputs["Normal"]); L.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.92; b.inputs["Specular IOR Level"].default_value = 0.2
    return m


def mesh(V, F, C, mat):
    me = bpy.data.meshes.new("roccia"); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype=np.int32)); me.update(calc_edges=True)
    me.color_attributes.new("col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[np.clip(C, 0, 1), np.ones(len(C))].astype(np.float32).ravel())
    me.materials.append(mat); me.shade_smooth()
    ob = bpy.data.objects.new("roccia", me); bpy.context.scene.collection.objects.link(ob); return ob


def shot(name):
    sc = bpy.context.scene; p = os.path.join(bpy.app.tempdir, name + ".png"); sc.render.filepath = p
    bpy.ops.render.render(write_still=True); im = bpy.data.images.load(p); w, h = im.size
    a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy(); bpy.data.images.remove(im); return a


def save(a, path):
    a = np.clip(a, 0, 1); h, w = a.shape[:2]; im = bpy.data.images.new("o", w, h, alpha=True)
    im.alpha_mode = "STRAIGHT"; im.pixels = a[::-1].astype(np.float32).ravel(); im.filepath_raw, im.file_format = path, "PNG"; im.save()


def render(name, s):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    cw, ch = s["cell"]; rows = math.ceil(s["n"] / s["col"]); W, Ht = cw * s["col"], ch * rows
    rng = np.random.default_rng(zlib.crc32(name.encode())); mat = material(); small = s["w"][1] < 0.9
    camera_rig.setup(W, Ht, (0, 0), 0.0, samples=SAMPLES); obs = []
    for i in range(s["n"]):
        V, F, C = cluster(rng, s, i / (s["n"] - 1), small)
        # la roccia sta a sinistra nella cella: l'ombra va verso destra
        x = (i % s["col"] + 0.5) * cw - W / 2 - cw * 0.12; y = Ht / 2 - (i // s["col"] + 0.5) * ch
        ob = mesh(V, F, C, mat); ob.location = (x, y * R2, 0); obs.append(ob)
    bpy.ops.mesh.primitive_plane_add(size=max(W, Ht) * 4); ground = bpy.context.object
    bpy.context.scene.cycles.use_denoising = False
    ground.visible_camera = False; body = shot("corpo")
    ground.visible_camera = True; ground.is_shadow_catcher = True
    for o in obs: o.visible_camera = False
    sh = shot("ombra"); sh[..., :3] = 0; sh[..., 3] = np.clip((sh[..., 3] - 0.03) / 0.75, 0, 1)
    pw, ph = cw * 64, ch * 64
    for i in range(s["n"]):                            # niente deve toccare il bordo della cella
        r, c = i // s["col"], i % s["col"]
        for k, a in (("corpo", body), ("ombra", sh)):
            q = a[r * ph:(r + 1) * ph, c * pw:(c + 1) * pw, 3]
            m = max(q[0].max(), q[-1].max(), q[:, 0].max(), q[:, -1].max())
            if m > 0.1: print("BORDO", name, i, k, round(float(m), 2))
    if s["attorno"] > 5:
        save(body, os.path.join(OUT, name + ".png")); save(sh, os.path.join(OUT, name + "-shadow.png"))
        q = body[ph * (rows // 2):ph * (rows // 2 + 1), pw:2 * pw]   # icona: una variante di mezzo, ritagliata
        ys, xs = np.where(q[..., 3] > 0.3); n = max(np.ptp(ys), np.ptp(xs)) + 5
        cy, cx = (ys.max() + ys.min()) // 2, (xs.max() + xs.min()) // 2
        u = (np.arange(64 * 4) + 0.5) / 256 * n - n / 2; yy = np.clip(np.round(cy + u).astype(int), 0, ph - 1); xx = np.clip(np.round(cx + u).astype(int), 0, pw - 1)
        p = q[yy][:, xx]; p = np.dstack([p[..., :3] * p[..., 3:], p[..., 3]]).reshape(64, 4, 64, 4, 4).mean((1, 3))
        p[..., :3] /= np.maximum(p[..., 3:], 1e-4); save(p, os.path.join(ICONS, name + ".png"))
    else:
        A = body[..., 3:]; B = sh[..., 3:] * BAKED * (1 - A); T = A + B
        save(np.dstack([body[..., :3] * A / np.maximum(T, 1e-4), T]), os.path.join(OUT, name + ".png"))
    m = body[..., 3] > 0.9; col = (body[..., :3][m].mean(0) * 255).astype(int)
    print("ROCCE", name, "colore medio", col, "ombra massima", round(float(sh[..., 3].max()), 2))


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    os.makedirs(OUT, exist_ok=True)
    for name in args or ROCCE: render(name, ROCCE[name])
    with open(os.path.join(OUT, "sheets.lua"), "w") as f:
        f.write("-- Generato da tools/blender/rocks.py: n varianti, colonne, cella in pixel, shift, ombra a parte.\nreturn {\n")
        for name, s in ROCCE.items():
            f.write('  ["%s"] = {n = %d, columns = %d, width = %d, height = %d, shift = {%.3f, %.3f}, shadow = %s},\n' % (
                name, s["n"], s["col"], s["cell"][0] * 64, s["cell"][1] * 64, s["cell"][0] * 0.12 + s["c"][0], s["c"][1], str(s["attorno"] > 5).lower()))
        f.write("}\n")
