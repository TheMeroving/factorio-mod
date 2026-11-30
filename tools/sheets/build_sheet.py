"""Assembla i frame di un'entita in sprite sheet e genera il file Lua dei layer.

    tools/.venv/bin/python tools/sheets/build_sheet.py <cartella_frame> <cartella_grafica>

Legge <cartella_frame>/frames.json (scritto dallo script Blender dell'entita) e scrive
in <cartella_grafica> (es. graphics/entity/assembling-machine-1/):
  <nome>.png, <nome>-shadow.png, <nome>-glow.png   sprite sheet
  sprites.lua                                       definizioni dei layer per data stage
  sprites.json                                      gli stessi valori, per controllo

Le passate con un solo frame (ombra, glow) ricevono repeat_count pari al numero di
frame del colore, cosi possono stare nella stessa animazione a layer.
"""
import json
import math
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_crop import crop_layer  # noqa: E402

MOD_NAME = "industrial-reskin"
LINE_LENGTH = 8
SUFFIX = {"color": "", "shadow": "-shadow", "glow": "-glow"}


def sheet(images, line_length):
    w, h = images[0].size
    cols = min(line_length, len(images))
    rows = math.ceil(len(images) / cols)
    out = Image.new("RGBA", (w * cols, h * rows), (0, 0, 0, 0))
    for i, im in enumerate(images):
        out.paste(im, ((i % cols) * w, (i // cols) * h))
    return out, cols


def to_lua(value, indent=0):
    pad = "  " * indent
    if isinstance(value, dict):
        items = [f'{pad}  {k} = {to_lua(v, indent + 1)},' for k, v in value.items()]
        return "{\n" + "\n".join(items) + f"\n{pad}}}"
    if isinstance(value, list):
        return "{" + ", ".join(to_lua(v, indent) for v in value) + "}"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return f'"{value}"'
    return repr(value)


def main():
    frames_dir, gfx_dir = sys.argv[1], sys.argv[2]
    meta = json.load(open(os.path.join(frames_dir, "frames.json")))
    name, fs = meta["name"], meta["frame_shift"]
    os.makedirs(gfx_dir, exist_ok=True)
    rel = os.path.relpath(gfx_dir, os.path.join(os.path.dirname(__file__), "..", ".."))
    frame_count = len(meta["color"])
    layers = {}
    for kind in ("color", "shadow", "glow"):
        files = [os.path.join(frames_dir, f) for f in meta[kind]]
        if not files:
            continue
        images, info = crop_layer(files, fs, kind)
        if info is None:
            continue
        img, cols = sheet(images, LINE_LENGTH)
        filename = f"{name}{SUFFIX[kind]}.png"
        img.save(os.path.join(gfx_dir, filename), optimize=True)
        layer = {"filename": f"__{MOD_NAME}__/{rel}/{filename}", "priority": "high"}
        layer.update(info)
        layer["frame_count"] = len(images)
        layer["line_length"] = cols
        if len(images) == 1 and frame_count > 1:
            layer["repeat_count"] = frame_count
        layers[kind] = layer
        print(kind, {k: v for k, v in layer.items() if k != "filename"})

    with open(os.path.join(gfx_dir, "sprites.json"), "w") as fh:
        json.dump(layers, fh, indent=2)
    with open(os.path.join(gfx_dir, "sprites.lua"), "w") as fh:
        fh.write(f"-- Generato da tools/sheets/build_sheet.py per {name}: non modificare a mano.\n")
        fh.write("return " + to_lua(layers) + "\n")
    print("scritto", gfx_dir)


main()
