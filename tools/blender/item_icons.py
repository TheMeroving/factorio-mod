"""Icone degli oggetti che non sono strutture: mattone di pietra e discarica.

Mattone: tre blocchi squadrati impilati, nel colore della pavimentazione di pietra.
Discarica: cassone d'acciaio colmo di terra e sassi, nel colore del terreno di riporto.

Uso: Blender -b -P tools/blender/item_icons.py -- [stone-brick|landfill ...]
Scrive graphics/icons/<nome>.png (64 px, ridotta da un render a 512).
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector, noise
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import camera_rig, icon

ICONS = os.path.join(HERE, "..", "..", "graphics", "icons")
BIG = 512


def lin(rgb):
    return tuple(((v / 255 + 0.055) / 1.055) ** 2.4 if v > 10 else v / 3294.6 for v in rgb) + (1.0,)


def material(name, dark, light, scale, rough, metal=0.0, bump=0.3):
    """Due toni mescolati da un rumore, con lo stesso rumore nel rilievo."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    co = nt.nodes.new("ShaderNodeTexCoord")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 6
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.36, lin(dark), 0.62, lin(light)
    u = nt.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = bump; u.inputs["Distance"].default_value = 0.02
    nt.links.new(co.outputs["Object"], n.inputs["Vector"])
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(n.outputs["Fac"], u.inputs["Height"]); nt.links.new(u.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metal
    return m


def box(size, loc, mat, parent=None, bevel=0.015, turn=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=(0, 0, turn))
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    w = o.modifiers.new("b", "BEVEL"); w.width, w.segments = bevel, 2
    o.data.materials.append(mat); o.parent = parent
    return o


def roughen(o, seed, amount, scale):
    """Suddivide e sposta i vertici: spigoli scheggiati e facce non perfettamente piane."""
    r = o.modifiers.new("r", "REMESH"); r.mode, r.voxel_size = "VOXEL", 0.012
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    off = Vector((seed * 7.3, seed * 3.1, seed * 5.7))
    half = [max(abs(v.co[i]) for v in o.data.vertices) for i in range(3)]
    for v in o.data.vertices:
        edge = sorted(half[i] - abs(v.co[i]) for i in range(3))[1]          # distanza dallo spigolo piu' vicino
        k = noise.fractal(v.co * scale + off, 1.0, 2.0, 4)
        chip = max(0.0, 1 - edge / 0.09) * max(0.0, noise.noise(v.co * 6 + off) - 0.12)
        inner = Vector([max(-half[i] + 0.06, min(half[i] - 0.06, v.co[i])) for i in range(3)])
        d = v.co - inner
        if d.length > 1e-6:                                                  # solo verso l'interno o di poco in fuori
            v.co = inner + d * (1 + amount * k / d.length) * (1 - min(0.75, 2.6 * chip))
    for p in o.data.polygons:
        p.use_smooth = True


def stone_brick(root):
    tones = [((118, 112, 101), (160, 152, 138)), ((134, 127, 115), (176, 168, 153)), ((158, 151, 138), (206, 198, 183))]
    place = [((-0.33, 0, 0.21), 1.571), ((0.33, 0.02, 0.21), 1.60), ((0.0, 0.0, 0.64), 0.06)]
    for i, (loc, turn) in enumerate(place):
        o = box((1.16, 0.54, 0.42), loc, material("pietra%d" % i, *tones[i], 9, 0.9, bump=0.5), root, 0.03, turn)
        roughen(o, i + 1, 0.010, 5)


def landfill(root):
    steel = material("acciaio", (112, 117, 122), (158, 163, 168), 5, 0.42, 0.75, 0.08)
    rim = material("bordo", (176, 181, 186), (206, 210, 214), 5, 0.32, 0.8, 0.05)
    orange = material("arancio", (206, 98, 22), (236, 124, 34), 6, 0.5, 0.0, 0.1)
    earth = material("terra", (98, 78, 55), (162, 132, 97), 7, 0.95, bump=0.8)
    L, W, H, t = 1.3, 1.1, 0.5, 0.05
    for s in (-1, 1):
        box((L, t, H), (0, s * W / 2, H / 2), steel, root); box((t, W, H), (s * L / 2, 0, H / 2), steel, root)
        box((L + 0.16, 0.11, 0.08), (0, s * (W / 2 + 0.01), H + 0.006), rim, root, 0.02)
        box((0.11, W + 0.02, 0.08), (s * (L / 2 + 0.01), 0, H), rim, root, 0.02)
        for k in (-0.5, -0.17, 0.17, 0.5):                                  # nervature
            box((0.07, 0.07, H - 0.04), (k * L * 0.94, s * (W / 2 + 0.045), H / 2), rim, root)
            box((0.07, 0.07, H - 0.04), (s * (L / 2 + 0.045), k * W * 0.94, H / 2), rim, root)
        box((L * 0.28, 0.03, 0.2), (0, s * (W / 2 + 0.05), 0.26), orange, root)
        box((0.03, W * 0.28, 0.2), (s * (L / 2 + 0.05), 0, 0.26), orange, root)
    n = 90; V, F = [], []
    def top(x, y):
        a = max(0.0, 1 - (abs(x) / (L / 2)) ** 2.6) * max(0.0, 1 - (abs(y) / (W / 2)) ** 2.6)
        return H - 0.06 + 0.56 * a ** 0.7 + 0.07 * noise.fractal(Vector((x * 4, y * 4, 1.7)), 1.0, 2.0, 4) * min(1, a * 3)
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = (i / n - 0.5) * L, (j / n - 0.5) * W; V.append((x, y, top(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i; F.append((a, a + 1, a + n + 2, a + n + 1))
    me = bpy.data.meshes.new("terra"); me.from_pydata(V, [], F); me.materials.append(earth)
    o = bpy.data.objects.new("terra", me); bpy.context.scene.collection.objects.link(o); o.parent = root
    for p in me.polygons:
        p.use_smooth = True
    rng = np.random.default_rng(5)
    greys = [material("sasso%d" % i, d, l, 8, 0.9, bump=0.4) for i, (d, l) in enumerate([((120, 112, 100), (164, 155, 140)), ((92, 84, 74), (136, 126, 112))])]
    big = [(-0.28, -0.2, 0.15), (0.22, -0.3, 0.12), (0.1, 0.12, 0.16), (-0.12, 0.3, 0.11), (0.42, 0.1, 0.11), (-0.46, 0.14, 0.1)]
    small = [(rng.uniform(-0.55, 0.55), rng.uniform(-0.45, 0.45), rng.uniform(0.03, 0.06)) for _ in range(40)]
    for q, (x, y, r) in enumerate(big + small):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(x, y, top(x, y) + r * 0.25), rotation=tuple(rng.uniform(0, 6, 3)))
        s = bpy.context.object; s.parent = root; s.data.materials.append(greys[q % 2])
        for v in s.data.vertices:
            v.co *= 1 + 0.5 * noise.noise(v.co * (1.3 / r) + Vector((q * 3.7, 0, 0)))


def shrink(path):
    """512 -> 64 px: media dei blocchi con alfa premoltiplicato, poi un filo di nitidezza."""
    im = bpy.data.images.load(path); im.alpha_mode = "CHANNEL_PACKED"
    a = np.array(im.pixels[:], np.float32).reshape(BIG, BIG, 4); k = BIG // 64
    a[..., :3] *= a[..., 3:]
    s = a.reshape(64, k, 64, k, 4).mean((1, 3))
    rgb = s[..., :3] / np.maximum(s[..., 3:], 1e-4)
    p = np.pad(s, ((1, 1), (1, 1), (0, 0)))
    blur = sum(p[1 + j:65 + j, 1 + i:65 + i] for j in (-1, 0, 1) for i in (-1, 0, 1)) / 9
    soft = blur[..., :3] / np.maximum(blur[..., 3:], 1e-4)
    out = np.dstack([np.clip(rgb + 0.45 * (rgb - soft), 0, 1), s[..., 3]]).astype(np.float32)
    o = bpy.data.images.new("o", 64, 64, alpha=True); o.alpha_mode = "CHANNEL_PACKED"
    o.pixels = out.ravel(); o.filepath_raw, o.file_format = path, "PNG"; o.save()


MODELS = {"stone-brick": (stone_brick, 0.38), "landfill": (landfill, 0.5)}

if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    icon.ICON_RENDER = BIG
    for name in args or list(MODELS):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        build, turn = MODELS[name]
        root = bpy.data.objects.new("root", None); bpy.context.scene.collection.objects.link(root)
        build(root)
        root.rotation_euler.z = turn
        rig = camera_rig.setup(2, 2, samples=256)
        bpy.context.view_layer.update()
        path = os.path.abspath(os.path.join(ICONS, name + ".png"))
        icon.render(path, rig)
        if os.environ.get("ICON_BIG"):                  # copia del render grande, per guardarlo
            bpy.data.images.load(path).save(filepath=os.path.join(os.environ["ICON_BIG"], name + "-512.png"))
        shrink(path)
        print("FATTO", name)
