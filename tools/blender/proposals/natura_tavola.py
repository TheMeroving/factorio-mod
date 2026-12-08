"""Schede di confronto per natura.py: vanilla (solo riferimento, letto dal gioco) e proposte A, B, C
sul nostro terreno. Le schede restano in build/, fuori dal repository.
Uso: tools/.venv/bin/python tools/blender/proposals/natura_tavola.py <cartella> [ABC|DEF|GHI]"""
import json, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFont
out = sys.argv[1]; LOOKS = sys.argv[2] if len(sys.argv) > 2 else "ABC"; T = 64; W = 22 * T
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../..")
HOME = os.path.expanduser("~/Library/Application Support")
BASE = HOME + "/Steam/steamapps/common/Factorio/factorio.app/Contents/data/base"
RAW = json.load(open(HOME + "/factorio/script-output/data-raw-dump.json"))
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 30)
img = lambda f: Image.open(f.replace("__base__", BASE)).convert("RGBA")


def ground(name, h):
    t = Image.open(f"{ROOT}/graphics/terrain/{name}.png").convert("RGBA"); g = Image.new("RGBA", (W, h))
    for x in range(0, W, t.width): g.paste(t, (x, 0))
    return g


def put(g, spec, cx, cy, frame=0, tint=None, alpha=1.0):
    s = img(spec["filename"]); w, h = spec["width"], spec["height"]; s = s.crop((w * frame, 0, w * frame + w, h))
    if tint:
        s = Image.merge("RGBA", [c.point(lambda v, k=k: int(v * k)) for c, k in zip(s.split()[:3], tint)] + [s.split()[3]])
    if alpha < 1: s.putalpha(s.split()[3].point(lambda v: int(v * alpha)))
    sh = spec.get("shift", [0, 0]); g.alpha_composite(s, (max(0, int(cx + sh[0] * T - w / 2)), max(0, int(cy + sh[1] * T - h / 2))))


def vanilla(kind, g):
    if kind == "alberi":
        for i, n in enumerate(["tree-01", "tree-02", "tree-04", "tree-07", "tree-08", "tree-06"]):
            t = RAW["tree"][n]; v = t["variations"][0]; c = t["colors"][0]; x = W / 2 + (-9.2, -5.6, -1.9, 1.9, 5.6, 9.2)[i] * T; y = g.height / 2 + 2.75 * T
            c = [c.get(k, 1) for k in "rgb"] if isinstance(c, dict) else c[:3]
            c = [k / 255 for k in c] if max(c) > 1 else c
            put(g, v["shadow"], x, y, 0, None, 0.5); put(g, v["trunk"], x, y); put(g, v["leaves"], x, y, 0, c)
    elif kind == "rocce":
        e = RAW["simple-entity"]
        L = [e["huge-rock"]["pictures"][0], e["huge-rock"]["pictures"][3], e["big-rock"]["pictures"][0], e["big-sand-rock"]["pictures"][0], e["big-sand-rock"]["pictures"][5], e["big-rock"]["pictures"][6]]
        for p, x in zip(L, (-8.8, -5.0, -1.4, 2.2, 5.6, 8.6)): put(g, p, W / 2 + x * T, g.height / 2 + 0.3 * T, 0, p.get("tint"))
    else:
        for i, n in enumerate(["iron-ore", "copper-ore", "coal", "stone", "uranium-ore"]):
            s = img(RAW["resource"][n]["stages"]["sheet"]["filename"])
            for a in range(4):
                for b in range(4):
                    v = (a * 3 + b * 5) % 8; q = s.crop((128, v * 128, 256, v * 128 + 128))
                    g.alpha_composite(q, (int(W / 2 + (-8.8 + i * 4.4 - 2 + b - .5) * T), int(g.height / 2 + (a - 2.5) * T)))


for kind, h, t in (("alberi", 7, "grass-1"), ("rocce", 4, "dirt-4"), ("minerali", 5, "grass-3")):
    rows = []
    if not all(os.path.exists(f"{out}/{l}-{kind}.png") for l in LOOKS): continue
    for l in ("vanilla", *LOOKS):
        g = ground(t, h * T)
        if l == "vanilla": vanilla(kind, g)
        else:                                      # l'ombra e' nera piena: si porta all'intensita' del gioco
            o = Image.open(f"{out}/{l}-{kind}.png").convert("RGBA"); c = o.split()
            k = ImageChops.lighter(ImageChops.lighter(c[0], c[1]), c[2]).point(lambda v: min(255, 140 + v * 8))
            o.putalpha(ImageChops.multiply(c[3], k)); g.alpha_composite(o)
        d = ImageDraw.Draw(g); d.rectangle((0, 0, 18 + d.textlength(l, font), 40), fill=(20, 20, 20, 255)); d.text((9, 4), l, (255, 255, 255), font); rows.append(g)
    S = Image.new("RGB", (W, (h * T + 6) * 4))
    for i, g in enumerate(rows): S.paste(g.convert("RGB"), (0, i * (h * T + 6)))
    S.save(f"{out}/scheda-{kind}-{LOOKS}.png")

# Giacimenti a distanza di gioco (zoom 1, 32 px per tile) con un nastro sopra, e una trivella su due di essi.
src = f"{out}/scheda-minerali-{LOOKS}.png"
if os.path.exists(src):
    S = Image.open(src).convert("RGBA"); G = f"{ROOT}/graphics/entity/"
    D = RAW["mining-drill"]["electric-mining-drill"]["graphics_set"]["animation"]["north"]["layers"]
    belt = Image.open(G + "transport-belt/transport-belt.png").convert("RGBA").crop((0, 0, 128, 128))   # prima riga: verso est
    for r in range(len(LOOKS) + 1):
        y0 = r * (5 * T + 6) + 2.5 * T
        for i in range(5):
            x0 = W / 2 + (-8.8 + i * 4.4) * T
            for b in range(-2, 3): S.alpha_composite(belt, (max(0, int(x0 + (b - 1) * T)), int(y0 + 0.55 * T)))
            for l in (D[2], D[0], D[1]) if i in (1, 3) else ():   # le altre restano scoperte
                s = Image.open(l["filename"].replace("__industrial-reskin__", ROOT)).convert("RGBA").crop((0, 0, l["width"], l["height"]))
                if l.get("draw_as_shadow"): s.putalpha(s.split()[3].point(lambda v: v // 2))
                S.alpha_composite(s, (int(x0 + (l["shift"][0] - 0.3) * T - l["width"] / 2), int(y0 + (l["shift"][1] - 0.45) * T - l["height"] / 2)))
    S.convert("RGB").resize((S.width // 2, S.height // 2), Image.LANCZOS).save(f"{out}/scheda-minerali-{LOOKS}-gioco.png")

# Boschi a distanza di gioco (zoom 1): gli stessi alberi ritagliati e sparsi, per vedere l'effetto d'insieme.
if all(os.path.exists(f"{out}/{l}-alberi.png") for l in LOOKS):
    import random
    h = 14 * T; S = Image.new("RGB", (W + 6, h + 6)); xs = (-9.2, -5.6, -1.9, 1.9, 5.6, 9.2)
    for r, l in enumerate(("vanilla", *LOOKS)):
        base = Image.new("RGBA", (W, 7 * T))
        if l == "vanilla": vanilla("alberi", base)
        else:
            base = Image.open(f"{out}/{l}-alberi.png").convert("RGBA"); c = base.split()
            k = ImageChops.lighter(ImageChops.lighter(c[0], c[1]), c[2]).point(lambda v: min(255, 140 + v * 8)); base.putalpha(ImageChops.multiply(c[3], k))
        cut = [base.crop((int(W / 2 + (x - 1.95) * T), 0, int(W / 2 + (x - 1.95) * T) + 250, 7 * T)) for x in xs]
        fade = Image.new("L", cut[0].size, 0); n = 26; e = ImageDraw.Draw(fade)          # bordi sfumati: niente ombre tagliate di netto
        for q in range(n): e.rectangle((q, 0, fade.width - 1 - q, fade.height - 1 - q), fill=255 * (q + 1) // n)
        for q in cut: q.putalpha(ImageChops.multiply(q.split()[3], fade))
        g = ground("sand-1" if l == "H" else "grass-1", 7 * T); g2 = Image.new("RGBA", (W, h)); g2.paste(g, (0, 0)); g2.paste(g, (0, 7 * T)); rnd = random.Random(4); P = []
        while len(P) < 70:
            x, y = rnd.uniform(0, W), rnd.uniform(1.5 * T, h + T)
            if (x / W - 0.62) ** 2 / 0.2 + (y / h - 0.55) ** 2 / 0.3 < 1 and all((x - a) ** 2 + 2 * (y - b) ** 2 < 1e9 and abs(x - a) + abs(y - b) > 70 for a, b in P): P.append((x, y))
        for x, y in sorted(P, key=lambda q: q[1]):
            i = min(5, int(rnd.random() * 5.4)); layer = Image.new("RGBA", g2.size); layer.paste(cut[i], (int(x - 1.95 * T), int(y - 6.25 * T))); g2.alpha_composite(layer)
        g2 = g2.convert("RGB").resize((W // 2, h // 2), Image.LANCZOS); d = ImageDraw.Draw(g2); d.rectangle((0, 0, 18 + d.textlength(l, font), 40), fill=(20, 20, 20)); d.text((9, 4), l, (255, 255, 255), font)
        S.paste(g2, ((r % 2) * (W // 2 + 6), (r // 2) * (h // 2 + 6)))
    S.save(f"{out}/bosco-{LOOKS}.png")
