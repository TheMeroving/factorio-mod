"""Parti comuni dei pali elettrici (docs/rete-elettrica.md, decisione del 2026-12-03).

Ogni script in tools/blender/entities/ costruisce il modello con build(rig) e chiama
render_static(): un frame di colore, l'ombra, l'icona e frames.json con i punti
notevoli (attacchi dei fili) gia proiettati in coordinate di gioco:
- "screen": spostamento sullo schermo in caselle rispetto al centro dell'entita, y in
  basso, come `shift` e `connection_points.wire` di Factorio;
- "shadow": dove cade sul terreno l'ombra del punto, come `connection_points.shadow`.
"""

import json
import math
import os

import bpy
from mathutils import Vector

import camera_rig
import icon
import passes


def box(name, size, location, material, parent, bevel=0.02, rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    # solo la scala: posizione e rotazione restano dell'oggetto, cosi le rotazioni
    # avvengono attorno al centro del pezzo (con i default si applicava anche la
    # posizione e le rotazioni giravano attorno all'origine del modello)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = rotation
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = 2
        m.limit_method = "ANGLE"
    o.data.materials.append(material)
    o.parent = parent
    return o


def cylinder(name, radius, depth, location, material, parent, bevel=0.01, vertices=32,
             rotation=(0, 0, 0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth,
                                        location=location, rotation=rotation)
    o = bpy.context.active_object
    o.name = name
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = 2
        m.limit_method = "ANGLE"
    bpy.ops.object.shade_smooth()
    o.data.materials.append(material)
    o.parent = parent
    return o


def cone(name, r_bottom, r_top, depth, location, material, parent, vertices=8, bevel=0.01):
    """Fusto rastremato (ottagonale con vertices=8), dal basso verso l'alto."""
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r_bottom, radius2=r_top,
                                    depth=depth, location=location)
    o = bpy.context.active_object
    o.name = name
    if bevel:
        m = o.modifiers.new("bevel", "BEVEL")
        m.width = bevel
        m.segments = 2
        m.limit_method = "ANGLE"
    o.data.materials.append(material)
    o.parent = parent
    return o


def insulator(name, top, discs, radius, material, parent, hanging=False):
    """Isolatore a dischi impilati. top = punto di aggancio in alto (o in basso se
    hanging): restituisce il punto all'altra estremita, dove si aggancia il filo."""
    x, y, z = top
    step = radius * 0.55
    for i in range(discs):
        dz = -(i + 0.5) * step if hanging else (i + 0.5) * step
        cylinder(f"{name}_disc_{i}", radius, step * 0.6, (x, y, z + dz), material, parent, bevel=0.006)
    cylinder(f"{name}_core", radius * 0.35, step * discs, (x, y, z + (-1 if hanging else 1) * step * discs / 2),
             material, parent, bevel=0)
    return (x, y, z + (-1 if hanging else 1) * step * discs)


def root_empty(rig):
    bpy.ops.object.empty_add()
    root = bpy.context.active_object
    root.parent = rig.stretch
    return root


def beam(name, p0, p1, thickness, material, parent):
    """Asta a sezione quadrata da p0 a p1 (traliccio)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    o = box(name, (thickness, thickness, d.length), (0, 0, 0), material, parent, bevel=0)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    o.location = (p0 + p1) / 2
    return o


def project(point, body_height, elevation=None, sun_azimuth=None, sun_elevation=None):
    """Punto 3D del modello -> (schermo, ombra) in caselle rispetto al centro dell'entita."""
    e = math.radians(elevation if elevation is not None else camera_rig.ELEVATION)
    p = Vector(point)

    def to_screen(q):
        r = q - Vector((0, 0, body_height / 2))
        return [round(r.x, 4), round(-(r.y * math.sin(e) + r.z * math.cos(e)), 4)]

    az = math.radians(sun_azimuth if sun_azimuth is not None else camera_rig.SUN_AZIMUTH)
    se = math.radians(sun_elevation if sun_elevation is not None else camera_rig.SUN_ELEVATION)
    to_sun = Vector((-math.cos(se) * math.cos(az), math.cos(se) * math.sin(az), math.sin(se)))
    ground = p - to_sun * (p.z / to_sun.z)
    return {"screen": to_screen(p), "shadow": to_screen(ground)}


def render_static(name, out, build, frame, center_shift, body_height, points,
                  samples=64, top_cut_z=None):
    """Rende colore e ombra (un frame), l'icona e scrive frames.json.

    points: {nome: (x, y, z)} nel sistema del modello (casella, z in alto).
    top_cut_z: se dato, build_sheet.py produce anche lo sprite "top" con la sola parte
    sopra questa quota (per l'integration_patch disegnata sopra i bracci degli inserter).
    """
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(*frame, center_shift=center_shift, body_height=body_height,
                           samples=samples)
    build(rig)
    res = passes.render_all(os.path.join(out, "frame_00"), rig, kinds=("color", "shadow"))
    icon.render(os.path.join(out, "icon.png"), rig)
    meta = {"name": name, "frames": 1, "frame_shift": list(center_shift),
            "color": [os.path.basename(res["color"])],
            "shadow": [os.path.basename(res["shadow"])], "glow": [],
            "icon": "icon.png",
            "extra": {"points": {k: project(v, body_height) for k, v in points.items()}}}
    if top_cut_z is not None:
        # parte del palo sopra questa quota: ridisegnata sopra i bracci degli inserter
        meta["top_cut"] = project((0, 0, top_cut_z), body_height)["screen"][1]
    with open(os.path.join(out, "frames.json"), "w") as fh:
        json.dump(meta, fh, indent=2)
    print("PUNTI", json.dumps(meta["extra"]["points"]))


def auger(name, root, center, z0, height, radius, turns, material):
    """Coclea: lama a elica attorno a un asse verticale (modificatore Screw)."""
    import bmesh
    import math
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    v = [bm.verts.new((r, 0.0, 0.0)) for r in (0.07, radius)]
    bm.edges.new(v)
    bm.to_mesh(mesh)
    bm.free()
    o = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(o)
    o.location = (center[0], center[1], z0)
    scr = o.modifiers.new("screw", "SCREW")
    scr.axis = "Z"
    scr.angle = 2 * math.pi * turns
    scr.screw_offset = height
    scr.steps = int(48 * turns)
    scr.render_steps = int(48 * turns)
    scr.use_smooth_shade = True
    sol = o.modifiers.new("solid", "SOLIDIFY")
    sol.thickness = 0.03
    o.data.materials.append(material)
    o.parent = root
    return o
