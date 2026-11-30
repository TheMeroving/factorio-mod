"""Prova delle passate: serbatoio con le misure del vanilla e una finestra emissiva.

    blender -b -P tools/blender/test_passes.py -- <cartella_output>
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camera_rig  # noqa: E402
import passes  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)
FRAME_SHIFT = (1.0, 0.0)   # centro del fotogramma spostato a est, per far stare l'ombra

bpy.ops.wm.read_factory_settings(use_empty=True)
rig = camera_rig.setup(8, 6, center_shift=FRAME_SHIFT, body_height=1.48, samples=32)

bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=2.67 / 2, depth=1.48, location=(0, 0, 0.74))
tank = bpy.context.active_object
tank.modifiers.new("bevel", "BEVEL").width = 0.06
bpy.ops.object.shade_smooth()
paint = bpy.data.materials.new("vernice")
paint.use_nodes = True
paint.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.81, 0.18, 0.02, 1)
tank.data.materials.append(paint)
tank.parent = rig.stretch

# Finestra luminosa sulla faccia sud (verso la camera).
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -1.33, 0.74))
window = bpy.context.active_object
window.scale = (0.35, 0.06, 0.5)
window.data.materials.append(passes.make_glow_material("schermo", (0.063, 0.578, 1.0)))  # #47c8ff
window.parent = rig.stretch

print("OUT", passes.render_all(os.path.join(OUT, "tank"), rig))
