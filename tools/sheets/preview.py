"""Anteprima di un'entita come apparirebbe in gioco, accanto al vanilla.

    tools/.venv/bin/python tools/sheets/preview.py <cartella_frame> <out.png> [--frame N]
        [--vanilla <png> <shift_x> <shift_y>] [--vanilla-shadow <png> <shift_x> <shift_y>]
        [--night]

Compone ombra (alpha 60%), colore e glow (additivo) su un terreno grigio con la
griglia delle caselle, in scala 1:1 con il gioco (64 px per casella) e poi 2x.
Con --night scurisce colore e terreno come di notte e lascia acceso solo il glow.
"""
import json
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_crop import crop_layer  # noqa: E402

TILE = 64
SIZE = (6 * TILE, 5 * TILE)
GROUND = (92, 88, 80, 255)


def compose(layers, night=False):
    canvas = Image.new("RGBA", SIZE, GROUND)
    cx, cy = SIZE[0] // 2 - TILE // 2, SIZE[1] // 2
    for img, shift, mode in layers:
        x = int(round(cx + shift[0] * TILE - img.width / 2))
        y = int(round(cy + shift[1] * TILE - img.height / 2))
        if mode == "shadow":
            a = img.getchannel("A").point(lambda v: int(v * 0.6))
            canvas.paste(Image.new("RGBA", img.size, (0, 0, 0, 255)), (x, y), a)
        elif mode == "glow":
            region = canvas.crop((x, y, x + img.width, y + img.height)).convert("RGB")
            glow = Image.new("RGB", img.size, (0, 0, 0))
            glow.paste(img.convert("RGB"), (0, 0), img.getchannel("A"))
            canvas.paste(ImageChops.add(region, glow), (x, y))
        else:
            if night:
                img = ImageEnhance.Brightness(img).enhance(0.25)
            canvas.alpha_composite(img, (x, y))
        if night and mode == "shadow":
            canvas = ImageEnhance.Brightness(canvas).enhance(0.25)
    draw = ImageDraw.Draw(canvas)
    # griglia: il centro dell'entita (3x3) e al centro di una casella
    ox, oy = (cx - TILE // 2) % TILE, (cy - TILE // 2) % TILE
    for gx in range(ox, SIZE[0], TILE):
        draw.line([(gx, 0), (gx, SIZE[1])], fill=(255, 255, 255, 50))
    for gy in range(oy, SIZE[1], TILE):
        draw.line([(0, gy), (SIZE[0], gy)], fill=(255, 255, 255, 50))
    return canvas


def main():
    args = sys.argv[1:]
    frames_dir, out_path = args[0], args[1]
    frame = int(args[args.index("--frame") + 1]) if "--frame" in args else 0
    night = "--night" in args
    meta = json.load(open(os.path.join(frames_dir, "frames.json")))
    if "parts" in meta or "belt" in meta or "grid" in meta:
        # Entita a pezzi (es. inserter): il gioco le compone da se, si verificano in
        # partita con tests/scenario/visual-check.
        print("anteprima non disponibile per entita a pezzi:", meta["name"])
        return
    fs = meta["frame_shift"]
    layers = []
    for kind, mode in (("shadow", "shadow"), ("color", "normal"), ("glow", "glow")):
        if not meta[kind]:
            continue
        name = meta[kind][min(frame, len(meta[kind]) - 1)]
        imgs, info = crop_layer([os.path.join(frames_dir, name)], fs, kind)
        if info:
            layers.append((imgs[0], info["shift"], mode))
    panels = [("nostro", compose(layers, night))]

    vlayers = []
    for flag, mode in (("--vanilla-shadow", "shadow"), ("--vanilla", "normal")):
        if flag in args:
            i = args.index(flag)
            img = Image.open(args[i + 1]).convert("RGBA")
            vlayers.append((img, (float(args[i + 2]), float(args[i + 3])), mode))
    if vlayers:
        panels.append(("vanilla", compose(vlayers, night)))

    out = Image.new("RGBA", (SIZE[0] * len(panels) + 8 * (len(panels) - 1), SIZE[1] + 16),
                    (30, 30, 30, 255))
    draw = ImageDraw.Draw(out)
    for i, (label, img) in enumerate(panels):
        out.paste(img, (i * (SIZE[0] + 8), 16))
        draw.text((i * (SIZE[0] + 8) + 4, 2), label, fill=(255, 255, 255, 255))
    out = out.resize((out.width * 2, out.height * 2), Image.NEAREST)
    out.save(out_path)
    print("salvato", out_path)


main()
