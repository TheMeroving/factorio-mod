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
from sprite_crop import crop_layer, _as_shadow  # noqa: E402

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


def radial_light(radius_tiles, color):
    """Luce morbida: intensita (1 - d)^2 dal centro al bordo, colore pieno."""
    size = int(radius_tiles * 2 * 64)
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    c = size / 2
    for y in range(size):
        for x in range(size):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c) / c
            a = max(0.0, 1.0 - d) ** 2
            px[x, y] = (int(color[0] * a), int(color[1] * a), int(color[2] * a), int(255 * a))
    return img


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


def build_layers(part, file_stem, frames_dir, gfx_dir, rel):
    """Ritaglia e assembla color/shadow/glow di un pezzo. Opzioni del pezzo:
    frame_shift, px_per_tile (64), crop (True), shadow_from_color (False: l'ombra
    e la sagoma del colore, per i pezzi che il gioco sposta da se, es. bracci)."""
    fs = part.get("frame_shift", [0, 0])
    ppt = part.get("px_per_tile", 64)
    crop = part.get("crop", True)
    frame_count = len(part["color"])
    sources = {k: part.get(k, []) for k in ("color", "shadow", "glow")}
    if part.get("shadow_from_color"):
        sources["shadow"] = sources["color"]
    layers = {}
    for kind in ("color", "shadow", "glow"):
        files = [os.path.join(frames_dir, f) for f in sources[kind]]
        if not files:
            continue
        images, info = crop_layer(files, fs, kind, px_per_tile=ppt, crop=crop)
        if info is None:
            continue
        img, cols = sheet(images, LINE_LENGTH)
        filename = f"{file_stem}{SUFFIX[kind]}.png"
        img.save(os.path.join(gfx_dir, filename), optimize=True)
        layer = {"filename": f"__{MOD_NAME}__/{rel}/{filename}", "priority": "high"}
        layer.update(info)
        layer["frame_count"] = len(images)
        layer["line_length"] = cols
        if len(images) == 1 and frame_count > 1:
            layer["repeat_count"] = frame_count
        layers[kind] = layer
        print(file_stem, kind, {k: v for k, v in layer.items() if k != "filename"})
    return layers


def main():
    frames_dir, gfx_dir = sys.argv[1], sys.argv[2]
    meta = json.load(open(os.path.join(frames_dir, "frames.json")))
    name = meta["name"]
    os.makedirs(gfx_dir, exist_ok=True)
    rel = os.path.relpath(gfx_dir, os.path.join(os.path.dirname(__file__), "..", ".."))
    if "belt" in meta:
        # Nastro: foglio a righe (una per variante) e colonne (frame), tele fisse
        # senza ritaglio, come belt_animation_set.animation_set del vanilla.
        b = meta["belt"]
        size, nf, nv = b["size"], b["frames"], len(b["variants"])
        img = Image.new("RGBA", (size * nf, size * nv), (0, 0, 0, 0))
        for i, f in enumerate(b["files"]):
            img.paste(Image.open(os.path.join(frames_dir, f)).convert("RGBA"),
                      ((i % nf) * size, (i // nf) * size))
        filename = f"{name}.png"
        img.save(os.path.join(gfx_dir, filename), optimize=True)
        layers = {"belt": {"filename": f"__{MOD_NAME}__/{rel}/{filename}", "priority": "extra-high",
                           "size": size, "scale": 0.5, "frame_count": nf, "direction_count": nv}}
        print("belt", img.size, nv, "varianti x", nf, "frame")
    elif "grid" in meta:
        # Foglio a righe (varianti) e colonne (direzioni) su tele fisse, colore e ombra
        # separati (es. cofano dei nastri sotterranei).
        g = meta["grid"]
        size, cols, nrows = g["size"], g["cols"], len(g["rows"])
        layers = {"grid_rows": g["rows"]}
        for kind in ("color", "shadow"):
            files = g.get(kind, [])
            if not files:
                continue
            img = Image.new("RGBA", (size * cols, size * nrows), (0, 0, 0, 0))
            for i, f in enumerate(files):
                frame = Image.open(os.path.join(frames_dir, f)).convert("RGBA")
                if kind == "shadow":
                    frame = _as_shadow(frame)
                img.paste(frame, ((i % cols) * size, (i // cols) * size))
            filename = f"{name}{SUFFIX[kind]}.png"
            img.save(os.path.join(gfx_dir, filename), optimize=True)
            layers[kind] = {"filename": f"__{MOD_NAME}__/{rel}/{filename}", "size": size, "scale": 0.5}
            print("grid", kind, img.size)
    elif "parts" in meta:
        # Entita a pezzi (es. inserter): sprites.lua = {pezzo = {color, shadow, ...}}
        layers = {pname: build_layers(part, f"{name}-{pname}", frames_dir, gfx_dir, rel)
                  for pname, part in meta["parts"].items()}
    else:
        layers = build_layers(meta, name, frames_dir, gfx_dir, rel)

    # Parte alta dello sprite (sopra meta["top_cut"], y sullo schermo in caselle): stessa
    # tela e stesso shift del colore, righe sotto il taglio trasparenti.
    if meta.get("top_cut") is not None and "color" in layers:
        col = layers["color"]
        img = Image.open(os.path.join(gfx_dir, os.path.basename(col["filename"]))).convert("RGBA")
        cut_row = int(round(img.height / 2 + (meta["top_cut"] - col["shift"][1]) * 64))
        cut_row = max(0, min(img.height, cut_row))
        px = img.load()
        for y in range(cut_row, img.height):
            for x in range(img.width):
                px[x, y] = (0, 0, 0, 0)
        filename = f"{name}-top.png"
        img.save(os.path.join(gfx_dir, filename), optimize=True)
        layers["top"] = dict(col, filename=f"__{MOD_NAME}__/{rel}/{filename}")
        print("top", "taglio alla riga", cut_row, "di", img.height)

    # Dati aggiuntivi dello script Blender (es. punti di spia e fili) passati al Lua.
    layers.update(meta.get("extra", {}))

    # Icona 64x64 (oggetto ed entita): render a 256 px ridotto con Lanczos.
    if meta.get("icon"):
        icons_dir = os.path.join(os.path.dirname(os.path.dirname(gfx_dir.rstrip("/"))), "icons")
        os.makedirs(icons_dir, exist_ok=True)
        img = Image.open(os.path.join(frames_dir, meta["icon"])).convert("RGBA")
        img = img.resize((64, 64), Image.LANCZOS)
        img.save(os.path.join(icons_dir, f"{name}.png"), optimize=True)
        icon_rel = os.path.relpath(os.path.join(icons_dir, f"{name}.png"),
                                   os.path.join(os.path.dirname(__file__), "..", ".."))
        layers["icon"] = {"filename": f"__{MOD_NAME}__/{icon_rel}", "size": 64}
        print("icon", icon_rel)

    # Luci sul terreno (draw_as_light): sfumatura radiale generata qui, non dal render.
    for light in meta.get("lights", []):
        img = radial_light(light["radius"], light["color"])
        filename = f"{light['name']}.png"
        img.save(os.path.join(gfx_dir, filename), optimize=True)
        layers["light"] = {
            "filename": f"__{MOD_NAME}__/{rel}/{filename}", "priority": "high",
            "width": img.width, "height": img.height, "shift": light["shift"], "scale": 0.5,
            "draw_as_light": True, "blend_mode": "additive",
        }
        print("light", img.size)

    with open(os.path.join(gfx_dir, "sprites.json"), "w") as fh:
        json.dump(layers, fh, indent=2)
    with open(os.path.join(gfx_dir, "sprites.lua"), "w") as fh:
        fh.write(f"-- Generato da tools/sheets/build_sheet.py per {name}: non modificare a mano.\n")
        fh.write("return " + to_lua(layers) + "\n")
    print("scritto", gfx_dir)


main()
