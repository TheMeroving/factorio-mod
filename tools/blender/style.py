"""Palette e materiali della guida di stile (docs/style-guide.md, sezioni 2 e 3).

I colori sono scritti in esadecimale sRGB come nella guida e convertiti in RGB
lineare per Blender. Ogni funzione restituisce un materiale riusabile (uno per nome).
"""

import bpy

import passes

PALETTE = {
    "paint_orange": "#e8771e",
    "paint_grey": "#d9d6cf",
    "steel": "#8a9097",
    "dark_metal": "#3a3e44",
    "rubber": "#1f2124",
    "concrete": "#8e8b84",
    "hazard_yellow": "#f2b705",
    "hazard_black": "#1c1c1c",
    "glow_hot": "#ff6a10",
    "hmi": "#47c8ff",
    "status_working": "#2bff6a",
    "status_waiting": "#ffb020",
    "status_problem": "#ff3b30",
    "status_off": "#55585c",
}


def srgb_to_linear(hex_color):
    hex_color = hex_color.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(hex_color[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def _cached(name):
    return bpy.data.materials.get(name)


def _principled(name, color, metallic=0.0, roughness=0.5):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*srgb_to_linear(color), 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat, bsdf


def _wear(mat, bsdf, amount):
    """Usura leggera: variazione di tono a grana larga, niente graffi (guida 3)."""
    nt = mat.node_tree
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    noise.inputs["Detail"].default_value = 2.0
    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["To Min"].default_value = 1.0 - amount
    ramp.inputs["To Max"].default_value = 1.0
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs["A"].default_value = bsdf.inputs["Base Color"].default_value[:]
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], mix.inputs["B"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])


def paint(color_key="paint_orange"):
    name = f"paint_{color_key}"
    if _cached(name):
        return _cached(name)
    mat, bsdf = _principled(name, PALETTE[color_key], metallic=0.0, roughness=0.5)
    _wear(mat, bsdf, 0.12)
    return mat


def steel():
    if _cached("steel"):
        return _cached("steel")
    mat, _ = _principled("steel", PALETTE["steel"], metallic=1.0, roughness=0.35)
    return mat


def dark_metal():
    if _cached("dark_metal"):
        return _cached("dark_metal")
    mat, bsdf = _principled("dark_metal", PALETTE["dark_metal"], metallic=0.6, roughness=0.5)
    _wear(mat, bsdf, 0.08)
    return mat


def rubber():
    if _cached("rubber"):
        return _cached("rubber")
    mat, _ = _principled("rubber", PALETTE["rubber"], metallic=0.0, roughness=0.9)
    return mat


def hazard(stripe_width=0.12):
    """Strisce giallo-nere a 45 gradi, larghe abbastanza da leggersi a 64 px."""
    if _cached("hazard"):
        return _cached("hazard")
    mat, bsdf = _principled("hazard", PALETTE["hazard_yellow"], metallic=0.0, roughness=0.55)
    nt = mat.node_tree
    coord = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add1 = nt.nodes.new("ShaderNodeMath"); add1.operation = "ADD"
    add2 = nt.nodes.new("ShaderNodeMath"); add2.operation = "ADD"
    scale = nt.nodes.new("ShaderNodeMath"); scale.operation = "DIVIDE"
    scale.inputs[1].default_value = stripe_width * 2
    frac = nt.nodes.new("ShaderNodeMath"); frac.operation = "FRACT"
    step = nt.nodes.new("ShaderNodeMath"); step.operation = "GREATER_THAN"
    step.inputs[1].default_value = 0.5
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*srgb_to_linear(PALETTE["hazard_yellow"]), 1)
    mix.inputs["B"].default_value = (*srgb_to_linear(PALETTE["hazard_black"]), 1)
    nt.links.new(coord.outputs["Object"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], add1.inputs[0])
    nt.links.new(sep.outputs["Y"], add1.inputs[1])
    nt.links.new(add1.outputs[0], add2.inputs[0])
    nt.links.new(sep.outputs["Z"], add2.inputs[1])
    nt.links.new(add2.outputs[0], scale.inputs[0])
    nt.links.new(scale.outputs[0], frac.inputs[0])
    nt.links.new(frac.outputs[0], step.inputs[0])
    nt.links.new(step.outputs[0], mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    return mat


def glow(color_key):
    name = f"glow_{color_key}"
    if _cached(name):
        return _cached(name)
    return passes.make_glow_material(name, srgb_to_linear(PALETTE[color_key]))
