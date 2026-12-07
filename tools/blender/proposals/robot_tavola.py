"""Tavole di confronto dei robot: A, B, C e vanilla.  tools/.venv/bin/python robot_tavola.py OUT

robot-proposte.png: tre pose ingrandite (3x) e gli otto versi a grandezza di gioco. robot-contesto.png: attorno al roboport.
Le tavole contengono sprite vanilla: restano fuori dal repository."""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
ENT = os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/Factorio/factorio.app/Contents/data/base/graphics/entity/")
BIG, SMALL = (ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", s) for s in (24, 15))
NAMES = {"A": "A - quadricottero", "B": "B - turbina singola", "C": "C - bimotore", "V": "vanilla"}
BG, LINE = (96, 104, 70, 255), (80, 88, 60, 255)


def sprite(v, row, k, scale):
    """Robot (0 logistico vuoto, 1 col carico, 2 costruzione) nel verso k/8, a scale x 64 px per casella."""
    if v == "V":
        f, w, h, y = (("logistic-robot/logistic-robot.png", 80, 84, 3), ("logistic-robot/logistic-robot.png", 80, 84, 2), ("construction-robot/construction-robot.png", 66, 76, 1))[row]
        im = Image.open(ENT + f).convert("RGBA").crop((k * 2 * w, y * h, k * 2 * w + w, y * h + h))
    else:
        s = SHEET[v]
        c, h = s.width / 8, s.height / 3
        im = s.crop((round(k * c), round(row * h), round(k * c + c), round(row * h + h)))
        scale /= 4
    return im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)


def put(o, im, x, y, shadow=True):
    if shadow:                                      # ombra a terra: sagoma schiacciata, spostata come nel gioco base
        a = im.getchannel("A").resize((im.width, round(im.height * 0.62))).point(lambda v: v // 2)
        o.paste(Image.new("RGBA", a.size, (0, 0, 0, 255)), (round(x - a.width / 2 + 66), round(y - a.height / 2 + 42)), a)
    o.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))


def ground(w, h):
    o = Image.new("RGBA", (w, h), BG)
    d = ImageDraw.Draw(o)
    for x in range(32, w, 64):
        d.line((x, 0, x, h), fill=LINE)
    for y in range(40, h, 64):
        d.line((0, y, w, y), fill=LINE)
    return o, d


def title(d, w, t):
    d.rectangle((0, 0, w, 34), fill=(0, 0, 0, 255)); d.text((10, 4), t, fill="white", font=BIG)


def panel(v):
    W, H = 900, 590
    o, d = ground(W, H)
    for i, (row, t) in enumerate(((0, "logistico, vuoto"), (1, "logistico, col carico"), (2, "costruzione"))):
        put(o, sprite(v, row, 3, 3), 150 + i * 300, 190, False)
        d.text((150 + i * 300, 346), t, fill="white", font=SMALL, anchor="mm")
    for k in range(8):
        put(o, sprite(v, 0, k, 1), 60 + k * 106, 425); put(o, sprite(v, 2, k, 1), 60 + k * 106, 525)
    d.text((8, 366), "grandezza di gioco", fill=(225, 225, 225), font=SMALL)
    title(d, W, NAMES[v])
    return o


def context(v):
    W, H = 900, 520
    o, d = ground(W, H)
    s = json.load(open(REPO + "/graphics/entity/roboport/sprites.json"))
    for kind in ("shadow", "color"):
        for part in PARTS:
            l = s.get("layers", s).get(part, {}).get(kind)
            if l:
                im = Image.open(f"{REPO}/graphics/entity/roboport/{os.path.basename(l['filename'])}").convert("RGBA").crop((0, 0, l["width"], l["height"]))
                x, y = round(W / 2 + l["shift"][0] * 64 - im.width / 2), round(290 + l["shift"][1] * 64 - im.height / 2)
                if kind == "shadow":
                    o.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (x, y), im.getchannel("A").point(lambda a: a // 2))
                else:
                    o.alpha_composite(im, (x, y))
    for row, k, x, y in ((0, 1, 110, 400), (1, 3, 205, 150), (2, 2, 120, 260), (1, 6, 720, 180), (2, 5, 650, 95), (0, 7, 790, 330), (2, 4, 620, 420), (1, 0, 330, 440), (0, 5, 450, 110)):
        put(o, sprite(v, row, k, 1), x, y)
    title(d, W, NAMES[v])
    return o


def grid(ps, name):
    w, h = ps[0].size
    o = Image.new("RGBA", (2 * w + 8, 2 * h + 8), (25, 25, 25, 255))
    for i, p in enumerate(ps):
        o.paste(p, (i % 2 * (w + 8), i // 2 * (h + 8)))
    o.convert("RGB").save(os.path.join(OUT, name))


SHEET = {v: Image.open(os.path.join(OUT, f"robot-{v}_color.png")).convert("RGBA") for v in "ABC"}
PARTS = ("body", "base", "iris", "door")
grid([panel(v) for v in "ABCV"], "robot-proposte.png")
grid([context(v) for v in "ABCV"], "robot-contesto.png")
