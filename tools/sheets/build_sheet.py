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


LUA_WORDS = {"and", "break", "do", "else", "elseif", "end", "false", "for", "function", "goto", "if", "in", "local",
             "nil", "not", "or", "repeat", "return", "then", "true", "until", "while"}


def lua_key(k):
    return f'["{k}"]' if k in LUA_WORDS else k


def to_lua(value, indent=0):
    pad = "  " * indent
    if isinstance(value, dict):
        items = [f'{pad}  {lua_key(k)} = {to_lua(v, indent + 1)},' for k, v in value.items()]
        return "{\n" + "\n".join(items) + f"\n{pad}}}"
    if isinstance(value, list):
        return "{" + ", ".join(to_lua(v, indent) for v in value) + "}"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return f'"{value}"'
    return repr(value)


def moving_patch(images, base):
    """Dei frame animati tiene solo i pixel che cambiano rispetto agli altri frame (con un
    margine): la parte ferma resta nello sprite di base, il foglio animato e piccolo."""
    from PIL import ImageChops, ImageFilter
    mask = Image.new("L", base.size, 0)
    for im in images:
        for other in (images[0], base):
            d = ImageChops.difference(im, other)
            for ch in d.split():
                mask = ImageChops.lighter(mask, ch)
    mask = mask.point(lambda v: 255 if v > 26 else 0).filter(ImageFilter.MedianFilter(3))
    mask = mask.filter(ImageFilter.MaxFilter(5))
    out = []
    for im in images:
        k = im.copy()
        k.putalpha(ImageChops.multiply(im.getchannel("A"), mask))
        out.append(k)
    return out


def pulsing(im, n, low=0.5):
    """n copie della luce con intensita che respira (per i layer additivi)."""
    out = []
    for k in range(n):
        q = low + (1 - low) * (0.5 + 0.5 * math.cos(2 * math.pi * k / n))
        c = im.copy()
        c.putalpha(im.getchannel("A").point(lambda v, q=q: int(v * q)))
        out.append(c)
    return out


def keep_rows(files, fs, ppt, above, below):
    """Tiene solo le righe con y sullo schermo (in caselle) oltre `above` e prima di `below`."""
    out = []
    for f in files:
        im = Image.open(f).convert("RGBA")
        row = lambda y: max(0, min(im.height, int(round(im.height / 2 + (y - fs[1]) * ppt))))
        if above is not None:
            im.paste((0, 0, 0, 0), (0, 0, im.width, row(above)))
        if below is not None:
            im.paste((0, 0, 0, 0), (0, row(below), im.width, im.height))
        g = f"{f}.{above}_{below}.png"
        im.save(g)
        out.append(g)
    return out


def cut_ends(files, fs, ppt, cuts):
    """Taglia i pixel oltre una o piu rette [x, y, nx, ny, eps] (caselle sullo schermo): resta il lato
    opposto alla normale, piu eps. I pezzi di binario vicini tagliano sulla stessa retta."""
    out = []
    for f in files:
        im = Image.open(f).convert("RGBA")
        px = im.load()
        for x0, y0, nx, ny, eps in cuts:
            for j in range(im.height):
                y = (j + 0.5 - im.height / 2) / ppt + fs[1]
                for i in range(im.width):
                    if ((i + 0.5 - im.width / 2) / ppt + fs[0] - x0) * nx + (y - y0) * ny > eps:
                        px[i, j] = (0, 0, 0, 0)
        im.save(f + ".cut.png")
        out.append(f + ".cut.png")
    return out


def build_layers(part, file_stem, frames_dir, gfx_dir, rel):
    """Ritaglia e assembla color/shadow/glow di un pezzo. Opzioni del pezzo:
    frame_shift, px_per_tile (64), crop (True), shadow_from_color (False: l'ombra
    e la sagoma del colore, per i pezzi che il gioco sposta da se, es. bracci)."""
    fs = part.get("frame_shift", [0, 0])
    ppt = part.get("px_per_tile", 64)
    crop = part.get("crop", True)
    frame_count = len(part.get("color", []))
    sources = {k: part.get(k, []) for k in ("color", "shadow", "glow")}
    if part.get("shadow_from_color"):
        sources["shadow"] = sources["color"]
    layers = {}
    for kind in ("color", "shadow", "glow"):
        files = [os.path.join(frames_dir, f) for f in sources[kind]]
        if not files:
            continue
        if kind == "color" and part.get("patch_of"):
            ims = [Image.open(f).convert("RGBA") for f in files]
            ims = moving_patch(ims, Image.open(os.path.join(frames_dir, part["patch_of"])).convert("RGBA"))
            for f, im in zip(files, ims):
                im.save(f + ".patch.png")
            files = [f + ".patch.png" for f in files]
        if part.get("from_y") is not None or part.get("to_y") is not None:
            files = keep_rows(files, fs, ppt, part.get("from_y"), part.get("to_y"))
        if part.get("cut"):
            files = cut_ends(files, fs, ppt, part["cut"])
        if part.get("ground"):
            # ombra a terra fusa sotto il pezzo, a meta forza come le ombre del gioco
            g = Image.open(cut_ends([os.path.join(frames_dir, part["ground"])], fs, ppt, part["ground_cut"])[0]).convert("RGBA")
            under = Image.new("RGBA", g.size, (0, 0, 0, 0))
            under.putalpha(_as_shadow(g).getchannel("A").point(lambda v: v // 2))
            under.alpha_composite(Image.open(files[0]).convert("RGBA"))
            under.save(files[0] + ".ground.png")
            files = [files[0] + ".ground.png"]
        images, info = crop_layer(files, fs, kind, px_per_tile=ppt, crop=crop)
        if info is None:
            continue
        if kind == "glow" and part.get("pulse") and len(images) == 1:
            images = pulsing(images[0], part["pulse"])
        if part.get("lines_per_file"):
            # tanti versi (treni): piu file da lines_per_file righe
            lpf = part["lines_per_file"]
            names = []
            for q in range(0, len(images), lpf * LINE_LENGTH):
                names.append(f"{file_stem}{SUFFIX[kind]}-{len(names) + 1}.png")
                img, cols = sheet(images[q:q + lpf * LINE_LENGTH], LINE_LENGTH)
                img.save(os.path.join(gfx_dir, names[-1]), optimize=True)
            layers[kind] = dict(info, filenames=[f"__{MOD_NAME}__/{rel}/{n}" for n in names], priority="high",
                                lines_per_file=lpf, line_length=LINE_LENGTH, frame_count=len(images))
            print(file_stem, kind, len(images), "versi in", len(names), "file", info)
            continue
        img, cols = sheet(images, part.get("line", LINE_LENGTH))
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
