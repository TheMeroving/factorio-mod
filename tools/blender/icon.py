"""Icona di un'entita: la stessa vista a 45 gradi del gioco, inquadrata sul modello.

    import icon
    icon.render(os.path.join(OUT, "icon.png"), rig)

Rende a ICON_RENDER px su sfondo trasparente; build_sheet.py la riduce a 64x64 px
(dimensione delle icone di Factorio 2.x). Le parti emissive sono accese, comprese
quelle solo glow (la fiamma), perche l'icona deve mostrare la macchina al lavoro.
"""

import bpy
from mathutils import Vector

ICON_RENDER = 256
MARGIN = 1.06


def _mesh_points():
    deps = bpy.context.evaluated_depsgraph_get()
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH" or obj.hide_render:
            continue
        ev = obj.evaluated_get(deps)
        mesh = ev.to_mesh()
        for v in mesh.vertices:
            yield ev.matrix_world @ v.co
        ev.to_mesh_clear()


def render(path, rig):
    scene = bpy.context.scene
    cam = rig.camera
    glow_only = [o for o in scene.objects
                 if any(s.material is not None and s.material.get("glow_only")
                        for s in getattr(o, "material_slots", []))]
    for o in glow_only:
        o.hide_render = False

    # Inquadratura: proiezione dei vertici sul piano della camera.
    inv = cam.matrix_world.inverted()
    pts = [inv @ p for p in _mesh_points()]
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    size = max(max(xs) - min(xs), max(ys) - min(ys)) * MARGIN
    saved = (cam.location.copy(), cam.data.ortho_scale, scene.render.resolution_x,
             scene.render.resolution_y, scene.render.engine)
    cam.location = cam.matrix_world @ Vector((cx, cy, 0))
    cam.data.ortho_scale = size
    scene.render.resolution_x = scene.render.resolution_y = ICON_RENDER
    scene.render.engine = "CYCLES"
    scene.render.film_transparent = True
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)

    (cam.location, cam.data.ortho_scale, scene.render.resolution_x,
     scene.render.resolution_y, scene.render.engine) = saved
    return path
