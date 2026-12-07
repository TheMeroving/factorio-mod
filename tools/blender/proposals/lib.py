"""Pezzi comuni per le proposte (render veloci, solo nord, colore e ombra)."""
import json
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import camera_rig  # noqa: E402
import electric_common as ec  # noqa: E402
import passes  # noqa: E402
import pipe_common as pc  # noqa: E402
import style  # noqa: E402

C45 = math.cos(math.radians(45))
INV = 1 / math.sqrt(2)
DIRV = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}   # versi in caselle del gioco (y in basso)


class Ctx:
    body_h = 1.0
    stretch = 1.0


CTX = Ctx()


def mats():
    m = pc.mats()
    m.update({
        "orange": style.paint("paint_orange"), "grey": style.paint("paint_grey"), "concrete": style.paint("concrete"),
        "glow": style.glow("glow_hot"), "hmi": style.glow("hmi"), "hz": style.hazard(0.06),
    })
    g = bpy.data.materials.get("solar_glass")
    if not g:
        g = bpy.data.materials.new("solar_glass")
        g.use_nodes = True
        b = g.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.025, 0.07, 0.2, 1)
        b.inputs["Metallic"].default_value = 0.3
        b.inputs["Roughness"].default_value = 0.25
    m["glass"] = g
    m["lamp"] = style.glow("status_working")
    return m


def my(gy, z=0.0):
    """y del modello che cade sulla y del gioco gy (caselle, verso sud) alla quota z."""
    return (-gy - (z - CTX.body_h / 2) * C45) / (CTX.stretch * C45)


def plinth(root, m, w, h, hz_front=True, mat=None, t=0.06):
    y0, y1 = my(h / 2), my(-h / 2)
    ec.box("plinth", (w - 0.06, y1 - y0 - 0.06, t), (0, (y0 + y1) / 2, t / 2), mat or m["dark"], root, 0.015)
    if hz_front:
        ec.box("plinth_hz", (w - 0.06, 0.06, t * 0.6), (0, y0 + 0.06, t + 0.005), m["hz"], root, 0.004)


def stubs(root, m, conns):
    """conns: [((x, y), 'N'|'E'|'S'|'W')] posizione della casella interna e verso."""
    for k, (pos, d) in enumerate(conns):
        dx, dy = DIRV[d]
        g = (pos[0] + dx * 0.5, pos[1] + dy * 0.5)
        inner = pos[0] if d in ("E", "W") else my(pos[1], pc.Z)
        pc.stub(f"stub_{k}", root, g, d, inner, CTX.body_h, m, stretch=CTX.stretch)


def heat_ports(root, m, conns, z=0.25):
    for k, (pos, d) in enumerate(conns):
        dx, dy = DIRV[d]
        gx, gy = pos[0] + dx * 0.38, pos[1] + dy * 0.38
        y = my(gy, z)
        sx, sy = (0.24, 0.4) if d in ("E", "W") else (0.4, 0.24)
        ec.box(f"hport_{k}", (sx, sy, 2 * z), (gx, y, z), m["dark"], root, 0.02)
        ec.box(f"hport_g_{k}", (sx * 0.6, sy * 0.6, 0.03), (gx, y, 2 * z + 0.01), m["glow"], root, 0.005)


def cyl(name, r, h, loc, mat, root, axis="Z", v=48, bevel=0.02):
    rot = {"Z": (0, 0, 0), "X": (0, math.pi / 2, 0), "Y": (math.pi / 2, 0, 0)}[axis]
    o = ec.cylinder(name, r, h, loc, mat, root, vertices=v, bevel=bevel, rotation=rot)
    if CTX.stretch != 1.0 and axis in ("Z", "X"):
        o.scale = (1, 1 / CTX.stretch, 1) if axis == "Z" else (1, 1 / CTX.stretch, 1)
    return o


def sphere(name, r, loc, mat, root, sz=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24)
    o = bpy.context.active_object
    o.name = name
    o.scale = (1, 1 / CTX.stretch, sz)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    o.parent = root
    return o


def torus(name, R, r, loc, mat, root, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=48, minor_segments=12,
                                     location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = (1, 1 / CTX.stretch, 1)
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat)
    o.parent = root
    return o


def tube(name, p0, p1, r, mat, root, v=24):
    d = Vector(p1) - Vector(p0)
    o = ec.cylinder(name, r, d.length, tuple((Vector(p0) + Vector(p1)) / 2), mat, root, vertices=v, bevel=0.004)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o


def wheel(name, loc, m, root, r=0.12):
    x, y, z = loc
    ec.cylinder(name + "_stem", 0.025, 0.12, (x, y, z + 0.06), m["dark"], root, vertices=12, bevel=0)
    torus(name, r, 0.025, (x, y, z + 0.12), m["yellow"], root)


def run(out, entity, variants, frame, shift, body_h, stretch=1.0, samples=20, rich_materials=False):
    """Rende ogni variante (funzione build(root, m)) in out/<entity>-<lettera>_{color,shadow}.png."""
    meta = {}
    for letter, build in variants:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        CTX.body_h, CTX.stretch = body_h, stretch
        rig = camera_rig.setup(*frame, center_shift=shift, body_height=body_h, depth_stretch=stretch,
                               samples=samples)
        root = ec.root_empty(rig)
        m = metal_mats() if rich_materials else mats()
        build(root, m)
        prefix = os.path.join(out, f"{entity}-{letter}")
        passes.render_all(prefix, rig, kinds=("color", "shadow"))
        meta[letter] = {"prefix": prefix, "shift": list(shift), "doc": (build.__doc__ or "").strip()}
        print("PROPOSTA", entity, letter)
    with open(os.path.join(out, f"{entity}.json"), "w") as fh:
        json.dump(meta, fh, indent=1)


# ================================================================ kit di dettagli
def paneled_box(name, size, loc, m, root, mat=None, cols=3, rows=2, gap=0.045, seam=None, bevel=0.04):
    """Cassone con pannellatura: corpo scuro (le fughe) e pannelli in vernice su fronte, fianchi e tetto."""
    sx, sy, sz = size
    x, y, z = loc
    mat = mat or m["orange"]
    ec.box(name + "_core", (sx - 0.02, sy - 0.02, sz - 0.02), loc, seam or m["dark"], root, bevel)
    pw, ph = (sx - gap * (cols + 1)) / cols, (sz - gap * (rows + 1)) / rows
    for i in range(cols):
        for j in range(rows):
            px = x - sx / 2 + gap + pw / 2 + i * (pw + gap)
            pz = z - sz / 2 + gap + ph / 2 + j * (ph + gap)
            ec.box(f"{name}_pf_{i}_{j}", (pw, 0.03, ph), (px, y - sy / 2 + 0.005, pz), mat, root, 0.012)
    dw = (sy - gap * (cols + 1)) / cols
    for side in (-1, 1):
        for i in range(cols):
            for j in range(rows):
                py = y - sy / 2 + gap + dw / 2 + i * (dw + gap)
                pz = z - sz / 2 + gap + ph / 2 + j * (ph + gap)
                ec.box(f"{name}_ps_{side}_{i}_{j}", (0.03, dw, ph), (x + side * (sx / 2 - 0.005), py, pz), mat, root, 0.012)
    ec.box(name + "_top", (sx - gap * 2, sy - gap * 2, 0.03), (x, y, z + sz / 2 - 0.005), mat, root, 0.012)
    # montanti d'angolo scuri, come l'assembler
    for cx in (-1, 1):
        for cy in (-1, 1):
            ec.box(f"{name}_post_{cx}_{cy}", (0.1, 0.1, sz + 0.02), (x + cx * (sx / 2 - 0.03), y + cy * (sy / 2 - 0.03), z),
                   m["dark"], root, 0.015)


def bolts_ring(name, center, r, n, m, root, axis="Z", size=0.045):
    x, y, z = center
    for k in range(n):
        a = 2 * math.pi * k / n
        if axis == "Z":
            p = (x + math.cos(a) * r, y + math.sin(a) * r, z)
        elif axis == "Y":
            p = (x + math.cos(a) * r, y, z + math.sin(a) * r)
        else:
            p = (x, y + math.cos(a) * r, z + math.sin(a) * r)
        ec.box(f"{name}_{k}", (size, size, size), p, m["steel"], root, 0.008)


def flange_z(name, loc, r, m, root, bolts=6):
    cyl(name, r, 0.06, loc, m["dark"], root, v=32, bevel=0.01)
    bolts_ring(name + "_b", (loc[0], loc[1], loc[2] + 0.035), r - 0.04, bolts, m, root)


def grille(name, loc, w, h, m, root, face="S", slats=4):
    """Griglia di ventilazione sul fronte (S) o sul tetto (U): cornice scura e lamelle d'acciaio."""
    x, y, z = loc
    if face == "S":
        ec.box(name, (w, 0.04, h), (x, y, z), m["dark"], root, 0.01)
        for k in range(slats):
            zz = z - h / 2 + (k + 0.5) * h / slats
            ec.box(f"{name}_s{k}", (w - 0.06, 0.03, h / slats * 0.45), (x, y - 0.025, zz), m["black"], root, 0.004)
    else:
        ec.box(name, (w, h, 0.04), (x, y, z), m["dark"], root, 0.01)
        for k in range(slats):
            yy = y - h / 2 + (k + 0.5) * h / slats
            ec.box(f"{name}_s{k}", (w - 0.06, h / slats * 0.45, 0.03), (x, yy, z + 0.025), m["black"], root, 0.004)


def fan(name, loc, r, m, root, blades=4):
    """Ventola sul tetto come l'assembler: anello scuro, pale chiare, mozzo arancio."""
    x, y, z = loc
    torus(name + "_ring", r, r * 0.16, (x, y, z), m["dark"], root)
    cyl(name + "_well", r, 0.04, (x, y, z - 0.03), m["black"], root, v=32)
    for k in range(blades):
        ec.box(f"{name}_bl{k}", (r * 1.7, r * 0.32, 0.03), (x, y, z), m["grey"], root, 0.008,
               rotation=(0, 0, k * math.pi / blades + 0.2))
    cyl(name + "_hub", r * 0.22, 0.06, (x, y, z + 0.03), m["orange"], root, v=24)


def hmi_panel(name, loc, w, h, m, root):
    x, y, z = loc
    ec.box(name + "_fr", (w + 0.08, 0.05, h + 0.08), (x, y, z), m["dark"], root, 0.01)
    ec.box(name, (w, 0.02, h), (x, y - 0.03, z), m["hmi"], root, 0.003)


def status_lamp(name, loc, m, root):
    x, y, z = loc
    cyl(name + "_post", 0.05, 0.14, (x, y, z + 0.07), m["dark"], root, v=16)
    cyl(name + "_cap", 0.07, 0.09, (x, y, z + 0.18), m["lamp"], root, v=16)


def railing(name, pts, h, m, root, post_every=0.45):
    """Ringhiera gialla lungo la spezzata pts (x, y, z) del piano di calpestio."""
    for k in range(len(pts) - 1):
        a, b = Vector(pts[k]), Vector(pts[k + 1])
        n = max(1, int((b - a).length / post_every))
        for i in range(n + 1):
            p = a + (b - a) * (i / n)
            ec.box(f"{name}_p{k}_{i}", (0.03, 0.03, h), (p.x, p.y, p.z + h / 2), m["yellow"], root, 0)
        for t in (h, h * 0.5):
            tube(f"{name}_r{k}_{t}", (a.x, a.y, a.z + t), (b.x, b.y, b.z + t), 0.018, m["yellow"], root, v=8)


def ladder(name, x, y, z0, z1, m, root, face="S"):
    for s in (-1, 1):
        ec.box(f"{name}_rail{s}", (0.03, 0.03, z1 - z0), (x + s * 0.09, y, (z0 + z1) / 2), m["yellow"], root, 0)
    n = int((z1 - z0) / 0.18)
    for k in range(n):
        ec.box(f"{name}_r{k}", (0.18, 0.025, 0.025), (x, y, z0 + 0.12 + k * 0.18), m["yellow"], root, 0)


def catwalk(name, x0, x1, y0, y1, z, m, root, rail_sides="NSEW"):
    ec.box(name, (x1 - x0, y1 - y0, 0.05), ((x0 + x1) / 2, (y0 + y1) / 2, z), m["dark"], root, 0.01)
    n = int((x1 - x0) / 0.12)
    for k in range(n):
        ec.box(f"{name}_g{k}", (0.03, y1 - y0 - 0.04, 0.02), (x0 + (k + 0.5) * (x1 - x0) / n, (y0 + y1) / 2, z + 0.03),
               m["steel"], root, 0)
    for side in rail_sides:
        p = {"N": [(x0, y1, z), (x1, y1, z)], "S": [(x0, y0, z), (x1, y0, z)],
             "E": [(x1, y0, z), (x1, y1, z)], "W": [(x0, y0, z), (x0, y1, z)]}[side]
        railing(f"{name}_rl{side}", p, 0.28, m, root)


def gauge(name, loc, m, root, r=0.08, face="S"):
    x, y, z = loc
    cyl(name + "_rim", r, 0.04, (x, y, z), m["dark"], root, axis="Y", v=24)
    cyl(name + "_dial", r * 0.75, 0.02, (x, y - 0.02, z), m["grey"], root, axis="Y", v=24)


def pipe_path(name, pts, r, m, root, mat=None):
    """Tubazione per punti con giunti scuri (sfera) a ogni gomito e flange alle estremita."""
    mat = mat or m["pipe"]
    for k in range(len(pts) - 1):
        tube(f"{name}_{k}", pts[k], pts[k + 1], r, mat, root)
    for k, p in enumerate(pts[1:-1]):
        sphere(f"{name}_j{k}", r * 1.25, p, m["dark"], root)


def valve(name, loc, m, root, axis="X", r=0.12):
    x, y, z = loc
    ec.box(name, (0.18, 0.18, 0.18), loc, m["dark"], root, 0.02)
    wheel(name + "_w", (x, y, z + 0.09), m, root, r=r)


def tank_v(name, loc, r, h, m, root, mat=None, bands=2, dome=0.35):
    """Recipiente verticale con fondo a gonna, fasce scure, calotta e flangia del passo d'uomo."""
    x, y, z = loc
    mat = mat or m["grey"]
    cyl(name + "_skirt", r * 0.95, 0.2, (x, y, z + 0.1), m["dark"], root)
    cyl(name, r, h, (x, y, z + 0.2 + h / 2), mat, root, v=48)
    for k in range(bands):
        zz = z + 0.2 + (k + 1) * h / (bands + 1)
        cyl(f"{name}_band{k}", r + 0.015, 0.05, (x, y, zz), m["dark"], root, v=48)
    sphere(name + "_dome", r, (x, y, z + 0.2 + h), mat, root, sz=dome)
    flange_z(name + "_mh", (x, y, z + 0.2 + h + r * dome - 0.02), r * 0.32, m, root)


# ================================================================ materiali a densita vanilla
def rich(name, hex_color, metallic=0.0, rough=0.5, seams=True, plate=0.5, edge=0.35, cavity=0.55):
    """Vernice/metallo con fughe delle lamiere (mattoni in coordinate oggetto), bordi consumati piu chiari
    (nodo Bevel) e cavita scurite (Ambient Occlusion)."""
    if bpy.data.materials.get(name):
        return bpy.data.materials[name]
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    base = (*style.srgb_to_linear(hex_color), 1)
    bsdf.inputs["Metallic"].default_value = metallic
    tc = nt.nodes.new("ShaderNodeTexCoord")
    col = nt.nodes.new("ShaderNodeRGB"); col.outputs[0].default_value = base
    cur = col.outputs[0]
    # variazione di tono a grana larga
    noise = nt.nodes.new("ShaderNodeTexNoise"); noise.inputs["Scale"].default_value = 6; noise.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    nmap = nt.nodes.new("ShaderNodeMapRange"); nmap.inputs["To Min"].default_value = 0.82; nmap.inputs["To Max"].default_value = 1.05
    nt.links.new(noise.outputs["Fac"], nmap.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"; mul.inputs["Factor"].default_value = 1
    nt.links.new(cur, mul.inputs["A"]); nt.links.new(nmap.outputs["Result"], mul.inputs["B"]); cur = mul.outputs["Result"]
    if seams:
        # fughe su tre piani scelti con la normale: tetto (x, y), fronte (x, z), fianchi (y, z)
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Object"], sep.inputs[0])
        gn = nt.nodes.new("ShaderNodeNewGeometry")
        sn = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(gn.outputs["Normal"], sn.inputs[0])
        def brick(a, b):
            c = nt.nodes.new("ShaderNodeCombineXYZ")
            nt.links.new(sep.outputs[a], c.inputs[0]); nt.links.new(sep.outputs[b], c.inputs[1])
            br = nt.nodes.new("ShaderNodeTexBrick")
            br.inputs["Scale"].default_value = 1 / plate
            br.inputs["Mortar Size"].default_value = 0.008
            br.inputs["Brick Width"].default_value = 1.0
            br.inputs["Row Height"].default_value = 0.5
            br.offset = 0.0
            br.inputs["Color1"].default_value = (1, 1, 1, 1); br.inputs["Color2"].default_value = (0.93, 0.93, 0.93, 1)
            br.inputs["Mortar"].default_value = (0.3, 0.3, 0.3, 1)
            nt.links.new(c.outputs[0], br.inputs["Vector"])
            return br.outputs["Color"]
        top, front, side = brick("X", "Y"), brick("X", "Z"), brick("Y", "Z")
        def absn(k):
            a = nt.nodes.new("ShaderNodeMath"); a.operation = "ABSOLUTE"; nt.links.new(sn.outputs[k], a.inputs[0]); return a.outputs[0]
        gt = nt.nodes.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 0.6
        nt.links.new(absn("Z"), gt.inputs[0])
        fy = nt.nodes.new("ShaderNodeMath"); fy.operation = "GREATER_THAN"
        nt.links.new(absn("Y"), fy.inputs[0]); nt.links.new(absn("X"), fy.inputs[1])
        mv = nt.nodes.new("ShaderNodeMix"); mv.data_type = "RGBA"
        nt.links.new(fy.outputs[0], mv.inputs["Factor"]); nt.links.new(side, mv.inputs["A"]); nt.links.new(front, mv.inputs["B"])
        mt = nt.nodes.new("ShaderNodeMix"); mt.data_type = "RGBA"
        nt.links.new(gt.outputs[0], mt.inputs["Factor"]); nt.links.new(mv.outputs["Result"], mt.inputs["A"]); nt.links.new(top, mt.inputs["B"])
        m2 = nt.nodes.new("ShaderNodeMix"); m2.data_type = "RGBA"; m2.blend_type = "MULTIPLY"; m2.inputs["Factor"].default_value = 1
        nt.links.new(cur, m2.inputs["A"]); nt.links.new(mt.outputs["Result"], m2.inputs["B"]); cur = m2.outputs["Result"]
    # bordi: differenza fra normale smussata e normale vera
    bev = nt.nodes.new("ShaderNodeBevel"); bev.inputs["Radius"].default_value = 0.03
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    nt.links.new(bev.outputs["Normal"], dot.inputs[0]); nt.links.new(geo.outputs["Normal"], dot.inputs[1])
    em = nt.nodes.new("ShaderNodeMapRange"); em.inputs["From Min"].default_value = 0.9; em.inputs["From Max"].default_value = 1.0
    em.inputs["To Min"].default_value = edge; em.inputs["To Max"].default_value = 0.0
    nt.links.new(dot.outputs["Value"], em.inputs["Value"])
    m3 = nt.nodes.new("ShaderNodeMix"); m3.data_type = "RGBA"; m3.blend_type = "SCREEN"
    m3.inputs["B"].default_value = (0.8, 0.8, 0.78, 1)
    nt.links.new(em.outputs["Result"], m3.inputs["Factor"]); nt.links.new(cur, m3.inputs["A"]); cur = m3.outputs["Result"]
    # cavita
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.25; ao.samples = 8
    am = nt.nodes.new("ShaderNodeMapRange"); am.inputs["To Min"].default_value = 1 - cavity; am.inputs["To Max"].default_value = 1.0
    nt.links.new(ao.outputs["AO"], am.inputs["Value"])
    m4 = nt.nodes.new("ShaderNodeMix"); m4.data_type = "RGBA"; m4.blend_type = "MULTIPLY"; m4.inputs["Factor"].default_value = 1
    nt.links.new(cur, m4.inputs["A"]); nt.links.new(am.outputs["Result"], m4.inputs["B"]); cur = m4.outputs["Result"]
    nt.links.new(cur, bsdf.inputs["Base Color"])
    rn = nt.nodes.new("ShaderNodeMapRange"); rn.inputs["To Min"].default_value = rough - 0.12; rn.inputs["To Max"].default_value = rough + 0.12
    nt.links.new(noise.outputs["Fac"], rn.inputs["Value"]); nt.links.new(rn.outputs["Result"], bsdf.inputs["Roughness"])
    return mat


def rich_mats():
    m = mats()
    P = style.PALETTE
    m.update({
        "orange": rich("r_orange", P["paint_orange"], 0.0, 0.5, plate=0.9),
        "grey": rich("r_grey", P["paint_grey"], 0.0, 0.5, seams=False),
        "dark": rich("r_dark", P["dark_metal"], 0.5, 0.5, plate=0.7, edge=0.3),
        "steel": rich("r_steel", P["steel"], 1.0, 0.35, seams=False, edge=0.2),
        "pipe": rich("r_pipe", P["steel"], 0.6, 0.4, seams=False, edge=0.25),
        "concrete": rich("r_concrete", P["concrete"], 0.0, 0.85, plate=0.5, edge=0.15),
        "yellow": rich("r_yellow", P["hazard_yellow"], 0.0, 0.5, seams=False, edge=0.2),
    })
    return m


# ================================================================ greeble
def nozzle(name, center, r_vessel, angle, z, r, m, root, length=0.18):
    """Bocchello radiale su un recipiente verticale: tubo corto, flangia, bulloni."""
    cx, cy = center[0], center[1]
    d = Vector((math.cos(angle), math.sin(angle), 0))
    p0 = Vector((cx, cy, z)) + d * (r_vessel - 0.02)
    p1 = p0 + d * length
    tube(name, tuple(p0), tuple(p1), r, m["pipe"], root, v=16)
    f = tube(name + "_fl", tuple(p1 - d * 0.02), tuple(p1 + d * 0.03), r * 1.6, m["dark"], root, v=20)
    return tuple(p1 + d * 0.03)


def rivets(name, p0, p1, n, m, root, size=0.03):
    a, b = Vector(p0), Vector(p1)
    for k in range(n):
        p = a + (b - a) * ((k + 0.5) / n)
        ec.box(f"{name}_{k}", (size, size, size), tuple(p), m["steel"], root, 0.006)


def cable(name, pts, m, root, r=0.025):
    for k in range(len(pts) - 1):
        tube(f"{name}_{k}", pts[k], pts[k + 1], r, m["black"], root, v=8)


def jbox(name, loc, m, root, size=(0.18, 0.1, 0.22), mat=None):
    x, y, z = loc
    ec.box(name, size, loc, mat or m["grey"], root, 0.015)
    ec.box(name + "_lid", (size[0] * 0.8, 0.02, size[2] * 0.8), (x, y - size[1] / 2 - 0.005, z), m["dark"], root, 0.005)


def hatch(name, center, r, m, root):
    """Passo d'uomo a vista sul tetto: coperchio bullonato con maniglia e cerniera."""
    x, y, z = center
    cyl(name, r, 0.06, (x, y, z), m["dark"], root, v=32)
    cyl(name + "_lid", r * 0.85, 0.04, (x, y, z + 0.04), m["steel"], root, v=32)
    bolts_ring(name + "_b", (x, y, z + 0.04), r * 0.92, 10, m, root, size=0.035)
    ec.box(name + "_h", (r * 0.8, 0.04, 0.04), (x, y, z + 0.08), m["yellow"], root, 0.005)


def level_tube(name, x, y, z0, z1, m, root):
    """Indicatore di livello esterno: tubo di vetro scuro fra due attacchi."""
    for z in (z0, z1):
        ec.box(f"{name}_a{z}", (0.06, 0.1, 0.06), (x, y, z), m["dark"], root, 0.008)
    cyl(name, 0.025, z1 - z0, (x, y - 0.04, (z0 + z1) / 2), m["glass"], root, v=12)


def pipe_round(name, pts, r, m, root, bend=0.14, mat=None, flanges=True):
    """Tubazione con curve vere (raggio bend) e flange scure alle estremita e a meta dei tratti lunghi."""
    mat = mat or m["pipe"]
    P = [Vector(p) for p in pts]
    path = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        d1, d2 = (b - a).normalized(), (c - b).normalized()
        rr = min(bend, (b - a).length / 2, (c - b).length / 2)
        p0, p1 = b - d1 * rr, b + d2 * rr
        for t in range(9):
            u = t / 8
            path.append((1 - u) ** 2 * p0 + 2 * (1 - u) * u * b + u * u * p1)
    path.append(P[-1])
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("POLY"); sp.points.add(len(path) - 1)
    for i, p in enumerate(path):
        sp.points[i].co = (p.x, p.y, p.z, 1)
    o = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(o)
    cu.materials.append(mat)
    o.parent = root
    if flanges:
        for k, (a, b) in enumerate(((P[0], P[1]), (P[-1], P[-2]))):
            d = (b - a).normalized()
            tube(f"{name}_fl{k}", tuple(a), tuple(a + d * 0.05), r * 1.55, m["dark"], root, v=20)
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]
            if (b - a).length > 0.7:
                mid, d = (a + b) / 2, (b - a).normalized()
                tube(f"{name}_mf{i}", tuple(mid - d * 0.025), tuple(mid + d * 0.025), r * 1.5, m["dark"], root, v=20)
    return o


# ================================================================ metalli (regola 2026-12-07)
def studio_env():
    """Ambiente visto solo dai riflessi (la luce diffusa non cambia): terreno scuro, orizzonte chiaro,
    cielo medio e due fasce luminose, cosi acciaio e cromo hanno qualcosa da riflettere."""
    nt = bpy.context.scene.world.node_tree
    bg = nt.nodes["Background"]
    flat = tuple(bg.inputs["Color"].default_value)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    zr = nt.nodes.new("ShaderNodeMapRange"); zr.inputs["From Min"].default_value = -1; zr.inputs["From Max"].default_value = 1
    nt.links.new(sep.outputs["Z"], zr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.10, 0.09, 0.08, 1)
    e[1].position, e[1].color = 1.0, (0.55, 0.62, 0.72, 1)
    for p, c in ((0.46, (0.16, 0.15, 0.14, 1)), (0.52, (1.0, 0.98, 0.94, 1)), (0.64, (0.62, 0.68, 0.76, 1)),
                 (0.80, (0.35, 0.41, 0.50, 1)), (0.88, (1.0, 1.0, 1.0, 1))):
        el = e.new(p); el.color = c
    nt.links.new(zr.outputs["Result"], ramp.inputs["Fac"])
    gain = nt.nodes.new("ShaderNodeMix"); gain.data_type = "RGBA"; gain.blend_type = "MULTIPLY"
    gain.inputs["Factor"].default_value = 1; gain.clamp_result = False
    gain.inputs["B"].default_value = (3.2, 3.2, 3.2, 1)
    nt.links.new(ramp.outputs["Color"], gain.inputs["A"])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs["A"].default_value = flat
    nt.links.new(lp.outputs["Is Glossy Ray"], mix.inputs["Factor"])
    nt.links.new(gain.outputs["Result"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bg.inputs["Color"])


def metal_mats():
    """Metallo dominante: satin (acciaio), alu, iron (brunito), chrome; orange e white solo accenti."""
    studio_env()
    m = mats()
    P = style.PALETTE
    satin = rich("m_satin", "#a3a9b0", 1.0, 0.36, plate=0.8, edge=0.45, cavity=0.65)
    plain = rich("m_plain", "#a3a9b0", 1.0, 0.33, seams=False, edge=0.45, cavity=0.65)
    iron = rich("m_iron", "#63676d", 0.9, 0.46, plate=0.7, edge=0.40, cavity=0.65)
    m.update({
        "satin": satin, "plain": plain, "iron": iron, "dark": iron,
        "alu": rich("m_alu", "#c6cacd", 0.9, 0.45, plate=0.6, edge=0.35, cavity=0.6),
        "chrome": rich("m_chrome", "#e2e6ea", 1.0, 0.14, seams=False, edge=0.2, cavity=0.5),
        "steel": rich("m_bolt", "#c0c5ca", 1.0, 0.28, seams=False, edge=0.3, cavity=0.4),
        "pipe": rich("m_pipe", "#989ea5", 0.95, 0.34, seams=False, edge=0.3, cavity=0.6),
        "deck": rich("m_deck", P["dark_metal"], 0.6, 0.55, plate=0.5, edge=0.25, cavity=0.6),
        "orange": rich("m_orange", P["paint_orange"], 0.0, 0.42, seams=False, edge=0.3, cavity=0.6),
        "white": rich("m_white", P["paint_grey"], 0.0, 0.45, seams=False, edge=0.2, cavity=0.6),
        "concrete": rich("m_concrete", P["concrete"], 0.0, 0.85, plate=0.6, edge=0.12, cavity=0.6),
        "yellow": rich("m_yellow", P["hazard_yellow"], 0.0, 0.5, seams=False, edge=0.2),
    })
    m["grey"] = m["plain"]       # i pezzi del kit che usavano la vernice chiara diventano d'acciaio
    return m
