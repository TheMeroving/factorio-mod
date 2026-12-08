"""Fogli dei connettori dei circuiti da build/connectors (tools/blender/connectors.py).

    tools/.venv/bin/python tools/sheets/connectors.py

boxes.png: una centralina per colonna, riga 0 per i piani delle macchine (ombra di contatto gia dipinta, perche il gioco
disegna le ombre sotto le strutture), riga 1 senza. boxes-shadow.png: ombra a terra. belt*.png: 7 varianti x 4 combinazioni
di fili. Luci e fascio di lettura sono disegnati qui.
"""
import json
import math
import os

from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC, OUT = os.path.join(ROOT, "build/connectors"), os.path.join(ROOT, "graphics/connectors")
PX = 64
os.makedirs(OUT, exist_ok=True)
P = json.load(open(os.path.join(SRC, "points.json")))


def load(n, layer):
    return Image.open(os.path.join(SRC, P[n][layer])).convert("RGBA")


def union(ims, pad=2):
    """Ritaglio comune; sotto 12 di alfa e solo rumore del render."""
    b = [999, 999, 0, 0]
    for i in ims:
        c = i.getchannel("A").point(lambda a: 255 if a > 12 else 0).getbbox()
        b = [min(b[0], c[0]), min(b[1], c[1]), max(b[2], c[2]), max(b[3], c[3])]
    w, h = ims[0].size
    b = [max(0, b[0] - pad), max(0, b[1] - pad), min(w, b[2] + pad), min(h, b[3] + pad)]
    b[2] += (b[2] - b[0]) % 2; b[3] += (b[3] - b[1]) % 2
    return b


def cells(name, grid):
    """Griglia di immagini della stessa tela -> foglio ritagliato; restituisce misure e shift."""
    b = union([i for r in grid for i in r])
    w, h = b[2] - b[0], b[3] - b[1]
    o = Image.new("RGBA", (w * len(grid[0]), h * len(grid)))
    for y, r in enumerate(grid):
        for x, i in enumerate(r):
            o.paste(i.crop(b), (x * w, y * h))
    o.save(os.path.join(OUT, name + ".png"))
    W, H = grid[0][0].size
    return dict(width=w, height=h, shift=[((b[0] + b[2]) / 2 - W / 2) / PX, ((b[1] + b[3]) / 2 - H / 2) / PX])


def contact(n):
    """Colore con sotto l'ombra vicina, sfumata con la distanza."""
    col, sh = load(n, "color"), load(n, "shadow").getchannel("A")
    W, H = col.size
    fall = Image.new("L", (W, H)); d = ImageDraw.Draw(fall)
    for r in range(26, 0, -1):
        d.ellipse((W / 2 - r * 1.2, H / 2 - r, W / 2 + r * 1.2, H / 2 + r), fill=int(130 * min(1, (26 - r) / 10)))
    base = Image.new("RGBA", (W, H)); base.putalpha(ImageChops.multiply(sh, fall))
    base.alpha_composite(col)
    return base


def light(name, rgb, r, halo):
    """Spia accesa: nocciolo quasi bianco, colore, alone."""
    n, k = 48, 4
    o = Image.new("RGBA", (n * k, n * k)); px = o.load(); c = n * k / 2
    for y in range(n * k):
        for x in range(n * k):
            d = math.hypot(x + 0.5 - c, y + 0.5 - c) / k
            core = max(0.0, min(1.0, r - d + 0.5))
            a = max(core, halo * math.exp(-(max(0, d - r) / 4.2) ** 1.3)) * (1 if d < n / 2 - 1 else 0)
            w = 0.55 * max(0.0, 1 - d / r) if d < r else 0
            px[x, y] = tuple(int(v + (255 - v) * w) for v in rgb) + (int(255 * a),)
    o.resize((n, n), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))


def beam(draw, p, q, k, lum):
    for w, a in ((9, 26), (5, 60), (2, 190)):
        draw.line((p[0] * k, p[1] * k, q[0] * k, q[1] * k), fill=(90, 220, 255, int(a * lum)), width=w * k // 2)


def scanners():
    """Fascio: 8 fotogrammi dritti (lo gira e lo muove il gioco), 32 in curva attorno all'angolo."""
    k = 4
    o = Image.new("RGBA", (24 * 8, 64))
    for i in range(8):
        c = Image.new("RGBA", (24 * k, 64 * k)); d = ImageDraw.Draw(c, "RGBA")
        beam(d, (12, 12), (12, 52), k, 0.85 + 0.15 * math.cos(i * math.pi / 4))
        o.paste(c.filter(ImageFilter.GaussianBlur(2)).resize((24, 64), Image.LANCZOS), (i * 24, 0))
    o.save(os.path.join(OUT, "scan.png"))
    for name, cx, cy, a0, a1 in (("scan-nw-ne", 0, 0, 72, 18), ("scan-sw-se", 64, 64, 198, 252)):
        # nw-ne: dal bordo ovest a quello nord attorno all'angolo NO; sw-se: dal bordo sud a quello est attorno a SE
        o = Image.new("RGBA", (64 * 8, 64 * 4))
        for i in range(32):
            a = math.radians(a0 + (a1 - a0) * i / 31)
            c = Image.new("RGBA", (64 * k, 64 * k)); d = ImageDraw.Draw(c, "RGBA")
            beam(d, (cx + 12 * math.cos(a), cy + 12 * math.sin(a)), (cx + 52 * math.cos(a), cy + 52 * math.sin(a)), k, 1)
            o.paste(c.filter(ImageFilter.GaussianBlur(2)).resize((64, 64), Image.LANCZOS), (i % 8 * 64, i // 8 * 64))
        o.save(os.path.join(OUT, name + ".png"))


def lua(v, ind=""):
    if isinstance(v, dict):
        return "{\n" + "".join(f"{ind}  {k} = {lua(x, ind + '  ')},\n" for k, x in v.items()) + ind + "}"
    if isinstance(v, (list, tuple)):
        return "{" + ", ".join(lua(x, ind) for x in v) + "}"
    return str(round(v, 5)) if isinstance(v, float) else str(v)


def points(n):
    return {k: P[n][k] for k in ("red", "green", "red_shadow", "green_shadow", "status", "read")}


names = [n for n in P if not n.startswith("belt")]
out = {"boxes": cells("boxes", [[contact(n) for n in names], [load(n, "color") for n in names]]),
       "boxes_shadow": cells("boxes-shadow", [[load(n, "shadow") for n in names]]),
       "kinds": {n: dict(column=i, **points(n)) for i, n in enumerate(names)}}
V, F = range(7), range(4)
out["belt"] = cells("belt", [[load(f"belt_{v}_{f}", "color") for f in F] for v in V])
out["belt_shadow"] = cells("belt-shadow", [[load(f"belt_{v}_{f}", "shadow") for f in F] for v in V])
out["belt_points"] = [points(f"belt_{v}_0") for v in V]
light("light-red", (255, 48, 30), 3.4, 0.34); light("light-green", (70, 255, 70), 3.4, 0.34); light("light-read", (80, 215, 255), 2.4, 0.36)
scanners()
with open(os.path.join(OUT, "sheets.lua"), "w") as fh:
    fh.write("-- Generato da tools/sheets/connectors.py\nreturn " + lua(out) + "\n")
print({k: v for k, v in out.items() if k in ("boxes", "boxes_shadow", "belt", "belt_shadow")})
