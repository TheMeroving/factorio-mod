"""Taratura della camera: rende un cilindro con le misure del serbatoio vanilla a
diverse elevazioni, nelle stesse dimensioni e con lo stesso shift dello sprite.

    blender -b -P tools/blender/calibrate.py -- <cartella_output>

Il confronto con lo sprite vanilla lo fa tools/sheets/compare_calibration.py.
"""

import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import camera_rig  # noqa: E402

OUT = sys.argv[sys.argv.index("--") + 1]
os.makedirs(OUT, exist_ok=True)

# Sprite vanilla storage-tank: 219 x 235 px, shift (-0.0078, -0.039) caselle.
FRAME_W, FRAME_H = 219 / 64, 235 / 64
SHIFT = (-0.0078125, -0.0390625)
DIAMETER, HEIGHT = 2.67, 1.48  # misurati sullo sprite vanilla, in caselle

for elevation in (40, 45, 50):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = camera_rig.setup(FRAME_W, FRAME_H, center_shift=SHIFT, elevation=elevation,
                           engine="BLENDER_EEVEE")
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=DIAMETER / 2, depth=HEIGHT,
                                        location=(0, 0, HEIGHT / 2))
    tank = bpy.context.active_object
    bevel = tank.modifiers.new("bevel", "BEVEL")
    bevel.width = 0.06
    bevel.segments = 3
    bpy.ops.object.shade_smooth()
    tank.parent = rig.stretch
    mat = bpy.data.materials.new("vernice")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.8, 0.45, 0.15, 1)
    tank.data.materials.append(mat)
    bpy.context.scene.render.filepath = os.path.join(OUT, f"tank_elev{elevation}.png")
    bpy.ops.render.render(write_still=True)
    print("OK", elevation)
