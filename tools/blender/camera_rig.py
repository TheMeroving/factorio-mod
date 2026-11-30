"""Rig di camera e luce comune a tutte le entita.

Convenzioni:
- 1 unita di Blender = 1 casella di Factorio. +X = est, +Y = nord, +Z = alto.
- L'entita e centrata nell'origine e appoggiata sul piano z = 0.
- Camera ortografica da sud, inclinata di ELEVATION gradi sull'orizzonte.
- Proiezione misurata sugli sprite vanilla (coperchio rotondo del serbatoio): 45 gradi
  con il modello in proporzioni reali. Una profondita di 1 casella appare di
  sin(45) = 0,71 caselle sullo schermo, un'altezza di 1 casella di cos(45) = 0,71.
  La griglia del gioco e quadrata sullo schermo: il modello riempie la sua casella
  con profondita piu altezza, non con la sola impronta a terra.
- Il modello va messo sotto l'empty `stretch`; DEPTH_STRETCH = 1 riproduce il vanilla,
  valori maggiori allungano la profondita (es. 1,41 per un'impronta che riempie la casella).
- 64 pixel per casella; in Factorio gli sprite si usano con scale = 0.5.

Uso da uno script lanciato con `blender -b -P script.py -- ...`:
    import camera_rig
    rig = camera_rig.setup(width_tiles=3, height_tiles=3.5)
    oggetto.parent = rig.stretch
"""

import math
from dataclasses import dataclass

import bpy
from mathutils import Vector

PX_PER_TILE = 64
ELEVATION = 45.0          # gradi sopra l orizzonte, misurati sul serbatoio vanilla (43-47)
DEPTH_STRETCH = 1.0       # allungamento in Y del modello (1 = come il vanilla)
SUN_AZIMUTH = 20.0        # luce da ovest, 20 gradi verso nord (ombre a est-sud-est)
SUN_ELEVATION = 38.0      # tarata sull'ombra del serbatoio vanilla
SUN_STRENGTH = 4.0


@dataclass
class Rig:
    camera: bpy.types.Object
    sun: bpy.types.Object
    stretch: bpy.types.Object


def screen_y_per_world_z(elevation=None):
    """Di quante caselle sale sullo schermo un oggetto alto 1 casella."""
    return math.cos(math.radians(elevation if elevation is not None else ELEVATION))


def setup(width_tiles, height_tiles, center_shift=(0.0, 0.0), body_height=0.0,
          elevation=None, depth_stretch=None, sun_azimuth=None, sun_elevation=None,
          engine="CYCLES", samples=64, px_per_tile=PX_PER_TILE):
    """Crea camera, sole ed empty di allungamento nella scena corrente.

    width_tiles, height_tiles: dimensioni dell'immagine in caselle sullo schermo.
    center_shift: (x, y) in caselle sullo schermo del centro dell'immagine rispetto
    al centro dell'entita, con y positivo verso il basso come lo `shift` di Factorio.
    body_height: altezza del corpo principale in caselle. Come nel vanilla, il punto a
    meta altezza del corpo cade sul centro dell'entita, cosi la sagoma (profondita piu
    altezza) e centrata sulla casella; il punto d'appoggio scende di
    body_height * cos(elevazione) / 2. Per entita piatte (nastri) si lascia 0.
    """
    elev = math.radians(elevation if elevation is not None else ELEVATION)
    scene = bpy.context.scene

    # Empty che allunga il modello in profondita.
    stretch = bpy.data.objects.new("stretch", None)
    stretch.scale = (1.0, depth_stretch if depth_stretch is not None else DEPTH_STRETCH, 1.0)
    scene.collection.objects.link(stretch)

    # Camera: guarda verso nord e verso il basso. Direzione di vista e vettore "su".
    cam_data = bpy.data.cameras.new("camera")
    cam_data.type = "ORTHO"
    cam_data.ortho_scale = max(width_tiles, height_tiles)
    cam_data.clip_start = 0.1
    cam_data.clip_end = 200.0
    camera = bpy.data.objects.new("camera", cam_data)
    camera.rotation_euler = (math.pi / 2 - elev, 0.0, 0.0)
    forward = Vector((0.0, math.cos(elev), -math.sin(elev)))
    up = Vector((0.0, math.sin(elev), math.cos(elev)))
    right = Vector((1.0, 0.0, 0.0))
    # Lo shift di Factorio ha y verso il basso: il centro immagine va spostato
    # di -y lungo il vettore "su" della camera.
    target = (right * center_shift[0] - up * center_shift[1]
              + Vector((0.0, 0.0, body_height / 2)))
    camera.location = target - forward * 50.0
    scene.collection.objects.link(camera)
    scene.camera = camera

    # Sole.
    az = math.radians(sun_azimuth if sun_azimuth is not None else SUN_AZIMUTH)
    se = math.radians(sun_elevation if sun_elevation is not None else SUN_ELEVATION)
    sun_data = bpy.data.lights.new("sun", "SUN")
    sun_data.energy = SUN_STRENGTH
    sun_data.angle = math.radians(1.0)
    sun = bpy.data.objects.new("sun", sun_data)
    # Direzione da cui arriva la luce (verso la sorgente): da ovest (-X), ruotata
    # di az verso nord, alzata di se.
    to_sun = Vector((-math.cos(se) * math.cos(az), math.cos(se) * math.sin(az), math.sin(se)))
    sun.rotation_euler = to_sun.to_track_quat("Z", "Y").to_euler()
    scene.collection.objects.link(sun)

    # Mondo: luce ambiente fredda e debole.
    world = bpy.data.worlds.new("world")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.55, 0.62, 0.75, 1.0)
    bg.inputs["Strength"].default_value = 0.35
    scene.world = world

    # Render.
    r = scene.render
    r.engine = engine
    # px_per_tile = 128 per i pezzi con scale = 0.25 (bracci degli inserter).
    r.resolution_x = round(width_tiles * px_per_tile)
    r.resolution_y = round(height_tiles * px_per_tile)
    r.resolution_percentage = 100
    r.film_transparent = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Standard"
    if engine == "CYCLES":
        scene.cycles.samples = samples
        scene.cycles.use_denoising = True
        try:
            prefs = bpy.context.preferences.addons["cycles"].preferences
            prefs.compute_device_type = "METAL"
            prefs.get_devices()
            for d in prefs.devices:
                d.use = True
            scene.cycles.device = "GPU"
        except Exception:
            scene.cycles.device = "CPU"

    return Rig(camera=camera, sun=sun, stretch=stretch)
