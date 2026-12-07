"""Passate di render per uno sprite di Factorio.

- color:  l'entita su sfondo trasparente, illuminata dal rig.
- shadow: solo l'ombra portata sul terreno, nera con alpha (layer draw_as_shadow).
- glow:   solo le parti emissive, con il resto dell'entita come maschera
          (layer draw_as_glow, blend_mode additive).

I materiali con `glow_only = True` (es. una fiamma) compaiono solo nella passata glow:
nella passata colore sono nascosti e non proiettano ombra.

Un materiale e emissivo se ha la proprieta personalizzata `glow = True`
(vedi `make_glow_material`). Tutte le passate usano Cycles, perche il
catcher d'ombra e la maschera holdout servono a entrambe.

Uso, dopo camera_rig.setup() e dopo aver creato gli oggetti:
    import passes
    passes.render_all("build/entita/frame_0001", rig)
produce frame_0001_color.png, frame_0001_shadow.png e, se ci sono parti
emissive, frame_0001_glow.png.
"""

import bpy

GROUND_SIZE = 40.0
COLOR_PASS_EMISSION = 0.25  # quota di emissione nella passata colore


def make_glow_material(name, color, strength=1.0):
    """Materiale emissivo riconosciuto dalla passata glow.

    color in RGB lineare; con strength 1 il canale piu forte arriva a 1 senza saturare.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    bsdf.inputs["Emission Strength"].default_value = strength
    mat["glow"] = True
    return mat


def _is_glow(obj):
    return any(slot.material is not None and slot.material.get("glow")
               for slot in getattr(obj, "material_slots", []))


def _is_glow_only(obj):
    """Oggetti che esistono solo nella passata glow (es. la fiamma di una fornace):
    nella passata colore non si vedono e non proiettano ombra."""
    return any(slot.material is not None and slot.material.get("glow_only")
               for slot in getattr(obj, "material_slots", []))


def _entity_objects(exclude):
    return [o for o in bpy.context.scene.objects
            if o.type in ("MESH", "CURVE", "FONT") and o not in exclude]


def _ground():
    bpy.ops.mesh.primitive_plane_add(size=GROUND_SIZE, location=(0, 0, 0))
    ground = bpy.context.active_object
    ground.name = "ground_shadow_catcher"
    ground.is_shadow_catcher = True
    return ground


def _render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def render_all(prefix, rig, kinds=("color", "shadow", "glow")):
    """Rende le passate richieste in kinds e restituisce {passata: percorso}."""
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.render.film_transparent = True

    ground = _ground()
    objects = _entity_objects(exclude={ground})
    glow_objects = [o for o in objects if _is_glow(o)]
    sun_energy = rig.sun.data.energy
    world_strength = scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value
    outputs = {}

    # 1. Colore: il terreno non si vede; le parti emissive restano accese solo in
    #    parte, la luce piena la aggiunge il layer glow (che resta visibile di notte).
    ground.hide_render = True
    glow_mats = {s.material for o in glow_objects for s in o.material_slots
                 if s.material and not s.material.get("glow_only")}
    full = {}
    for m in glow_mats:
        sock = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        full[m] = sock.default_value
        sock.default_value = full[m] * COLOR_PASS_EMISSION
    glow_only = [o for o in objects if _is_glow_only(o)]
    for o in glow_only:
        o.hide_render = True
    if "color" in kinds:
        _render(f"{prefix}_color.png")
        outputs["color"] = f"{prefix}_color.png"
    for m, v in full.items():
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v

    # 2. Ombra: l'entita e invisibile alla camera ma proietta ombra sul catcher;
    #    niente luce ambiente, cosi l'alpha misura solo l'ombra del sole.
    if "shadow" in kinds:
        ground.hide_render = False
        for o in objects:
            o.visible_camera = False
        scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
        _render(f"{prefix}_shadow.png")
        outputs["shadow"] = f"{prefix}_shadow.png"
        for o in objects:
            o.visible_camera = True
        scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = world_strength

    for o in glow_only:
        o.hide_render = False

    # 3. Glow: solo emissione, il resto dell'entita copre (holdout), nessuna luce.
    if glow_objects and "glow" in kinds:
        ground.hide_render = True
        rig.sun.data.energy = 0.0
        scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
        for o in objects:
            o.is_holdout = o not in glow_objects
        _render(f"{prefix}_glow.png")
        outputs["glow"] = f"{prefix}_glow.png"
        for o in objects:
            o.is_holdout = False
        rig.sun.data.energy = sun_energy
        scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = world_strength

    bpy.data.objects.remove(ground, do_unlink=True)
    return outputs
