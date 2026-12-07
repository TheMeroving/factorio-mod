"""Scheda di confronto: tre proposte + vanilla alla stessa scala (64 px/casella), con i nostri tubi.

    tools/.venv/bin/python compose.py <out> <entita>
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

REPO = "/Users/meroving/src/factorio-mod"
sys.path.insert(0, REPO + "/tools/sheets")
from sprite_crop import crop_layer  # noqa: E402

T = 64
DATA = os.path.expanduser("~/Library/Application Support/Steam/steamapps/common/Factorio/factorio.app/Contents/data/")
DUMP = json.load(open(os.path.expanduser("~/Library/Application Support/factorio/script-output/data-raw-dump.json")))
LIFT = 0.2263
TOP = 34
# nomi delle varianti da riga di comando: A=nome B=nome (altrimenti quelli delle schede)
NAMES = dict(a.split("=", 1) for a in sys.argv[3:])
pipe = Image.open(REPO + "/graphics/entity/pipe/pipe.png").convert("RGBA")
pshadow = Image.open(REPO + "/graphics/entity/pipe/pipe-shadow.png").convert("RGBA")
ROWS = json.load(open(REPO + "/graphics/entity/pipe/sprites.json"))["grid_rows"]
try:
    FONT = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
    SMALL = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 15)
except OSError:
    FONT = SMALL = ImageFont.load_default()


def hands(e, gx, gy, dx, kind=""):
    """Braccio dell'inserter vanilla teso verso est: braccio e pinza ruotati e allungati."""
    out = []
    for key, x0, x1, z0, z1 in (("hand_base_picture", 0.0, dx * 0.45, 0.0, 0.75), ("hand_open_picture", dx * 0.45, dx, 0.75, 0.15)):
        out.append(dict(e[key], _seg=(gx + x0, gy - z0, gx + x1, gy - z1)))
    return out


def base_of(o, pre):
    """Definizione vanilla del livello base ricavata dal livello veloce (il dump contiene i nostri override)."""
    return json.loads(json.dumps(o).replace(pre, ""))


G1 = "__base__/graphics/entity/assembling-machine-1/assembling-machine-1-"
ASM1 = [dict(filename=G1 + "base.png", width=198, height=184, shift=[0, 4 / 32], scale=0.5), dict(filename=G1 + "anim.png", width=140, height=158, shift=[0, -13.5 / 32], scale=0.5),
        dict(filename=G1 + "shadow.png", width=50, height=166, shift=[44.5 / 32, 0.5 / 32], scale=0.5, draw_as_shadow=True)]


def van_inserters():
    it = []
    for n, gx, gy, dx in INS:
        e = DUMP["inserter"][n] if n != "inserter" else base_of(DUMP["inserter"]["fast-inserter"], "fast-")
        sh = layers_of(e["platform_picture"])[0]
        w = sh["width"]
        it.append(([dict(sh, x=w)], gx, gy)); it.append((hands(e, gx, gy, dx), 0, 0))
    return it


def van_belts():
    it = []
    for t, (p, gy) in enumerate((("", -3), ("fast-", 0), ("express-", 3))):
        q = p or "fast-"
        D = {k: (DUMP[k][q + k] if p else base_of({x: DUMP[k][q + k][x] for x in ("belt_animation_set", "structure", "structure_patch") if x in DUMP[k][q + k]}, "fast-"))
             for k in ("transport-belt", "splitter", "underground-belt")}
        a = D["transport-belt"]["belt_animation_set"]["animation_set"]
        sz = a.get("size", a.get("width"))
        b = dict(filename=a["filename"], width=sz, height=sz, scale=0.5, x=0, y=0)
        for x in range(-3, 3):
            for l in (-0.5, 0.5):
                it.append(([b], x + 0.5, gy + l))
        st = D["splitter"]
        it.append((layers_of(st["structure_patch"]["east"]) + layers_of(st["structure"]["east"]), -0.5, gy))
        ub = D["underground-belt"]["structure"]["direction_in"]["sheet"]
        uw = ub.get("width", ub.get("size")); uh = ub.get("height", ub.get("size"))
        for l in (-0.5, 0.5):
            it.append(([dict(ub, width=uw, height=uh, x=uw)], 2.5, gy + l))
    return it


INS = [("burner-inserter", -2, -1.2, 1), ("inserter", 0, -1.2, 1), ("fast-inserter", 2, -1.2, 1), ("long-handed-inserter", -1.5, 1.2, 2), ("bulk-inserter", 1.5, 1.2, 1)]


# ---- treni
def frame(s, i, f=0, per=None):
    """Fotogramma f della direzione i di un RotatedSprite (anche su piu file)."""
    n = s["line_length"]
    k = i if per is None else i * per + f
    q = n * s.get("lines_per_file", 10 ** 6)
    fn = s["filenames"][k // q] if "filenames" in s else s["filename"]
    k %= q
    return dict({a: b for a, b in s.items() if a != "filenames"}, filename=fn, x=(k % n) * s["width"], y=(k // n) * s["height"])


RAILK = ("stone_path_background", "stone_path", "ties", "backplates", "metals")


def van_rails(h, v):
    """h, v = centri (x, y) dei pezzi da due caselle, orizzontali e verticali."""
    p = DUMP["straight-rail"]["straight-rail"]["pictures"]
    it = []
    for k in RAILK:
        for d, L in (("east", h), ("north", v)):
            for i, (x, y) in enumerate(L):
                it.append(([dict(p[d][k], x=256 * (i % 8))], x, y))
    return it


TR_H, TR_V = [(x, 1.5) for x in (-4, -2, 0, 2)], [(4.25, y) for y in (-3, -1, 1, 3)]


def van_train(kind, tint):
    e = DUMP[kind][kind]
    it = van_rails(TR_H, TR_V)
    east, south = (64, 128) if kind == "locomotive" else (64, 0)
    W = DUMP["locomotive"]["locomotive"]["wheels"]["rotated"]
    for i, w, x, y, dx, dy in ((east, 64, -1, 1.5, 1, 0), (south, 128, 4.25, 0, 0, 1)):
        it += [([frame(W, w)], x + s * 2 * dx, y + s * 2 * dy) for s in (-1, 1)]
        for l in layers_of(e["pictures"]):
            it.append(([dict(frame(l, i), **({"_tint": tint} if l.get("apply_runtime_tint") else {}))], x, y))
        if i == east and "horizontal_doors" in e:
            for l in layers_of(e["horizontal_doors"]):
                it.append(([dict(l, x=0, y=0, **({"_tint": tint} if l.get("apply_runtime_tint") else {}))], x, y))
    return it


def van_signals():
    a = layers_of(DUMP["rail-signal"]["rail-signal"]["ground_picture_set"]["structure"])
    b = layers_of(DUMP["rail-chain-signal"]["rail-chain-signal"]["ground_picture_set"]["structure"])
    return [([frame(a[0], 0, f, 3)], -1.5 + 1.5 * f, -0.75) for f in range(3)] + [([frame(b[0], 0, f, 4)], -2.25 + 1.5 * f, 1.25) for f in range(4)]


def van_stop():
    e = DUMP["train-stop"]["train-stop"]
    it = van_rails([], [(-2, y) for y in (-4, -2, 0, 2, 4)])
    L = layers_of(e["rail_overlay_animations"]["north"]) + layers_of(e["animations"]["north"]) + layers_of(e["top_animations"]["north"])
    return it + [([dict(l, **({"_tint": (0.95, 0.1, 0.05)} if l.get("apply_runtime_tint") else {}))], 0, 0) for l in L]


def van_rocket():
    g = {x["index"]: x.get("sprite") for x in DUMP["cargo-pod"]["cargo-pod"]["procession_graphic_catalogue"]}
    rk = dict(layers_of(DUMP["rocket-silo-rocket"]["rocket-silo-rocket"]["rocket_sprite"])[0], shift=[0, 0])
    return [([rk], -1.6, 0.3), ([g[0]], 2.5, -2.2), ([g[4]], 2.5, 2.8)]


def prow(name, img):
    i = ROWS.index(name)
    return img.crop((0, i * 128, 128, i * 128 + 128))


def get(path):
    o = DUMP
    for k in path:
        o = o[k]
    return o


def layers_of(o):
    """Sprite (dict con filename) contenuti in o, nell'ordine."""
    if isinstance(o, dict):
        if "filename" in o or "filenames" in o:
            return [o]
        for key in ("layers", "sheets"):
            if key in o:
                return [s for x in o[key] for s in layers_of(x)]
        if "sheet" in o:
            return layers_of(o["sheet"])
        return [s for v in o.values() for s in layers_of(v)]
    if isinstance(o, list):
        return [s for x in o for s in layers_of(x)]
    return []


def vanilla_img(s):
    fn = s["filename"] if "filename" in s else s["filenames"][0]
    im = Image.open(DATA + fn.replace("__base__", "base").replace("__core__", "core")).convert("RGBA")
    x, y = s.get("x", 0), s.get("y", 0)
    w, h = s.get("width", s.get("size")), s.get("height", s.get("size"))
    if isinstance(w, list):
        w, h = w
    im = im.crop((x, y, x + w, y + h))
    if "_tint" in s:
        ch = im.split()
        im = Image.merge("RGBA", [c.point(lambda v, t=t: min(255, int(v * t * 1.25))) for c, t in zip(ch[:3], s["_tint"])] + [ch[3]])
    sc = s.get("scale", 1) * 2
    if "_seg" in s:
        import math
        x0, y0, x1, y1 = s["_seg"]
        L = math.hypot(x1 - x0, y1 - y0) * T
        im = im.resize((round(w * sc), max(1, round(L))), Image.LANCZOS).rotate(-90 - math.degrees(math.atan2(y1 - y0, x1 - x0)), expand=True, resample=Image.BICUBIC)
        return im, [(x0 + x1) / 2, (y0 + y1) / 2]
    if sc != 1:
        im = im.resize((round(w * sc), round(h * sc)), Image.LANCZOS)
    return im, s.get("shift", [0, 0])


class Canvas:
    def __init__(self, wt, ht):
        self.W, self.H = int(wt * T), int(ht * T) + TOP
        self.c = Image.new("RGBA", (self.W, self.H), (96, 104, 70, 255))
        d = ImageDraw.Draw(self.c)
        ox, oy = (self.W / 2) % T, (self.H / 2 + TOP / 2) % T
        x = ox
        while x < self.W:
            d.line((x, 0, x, self.H), fill=(80, 88, 60, 255)); x += T
        y = oy
        while y < self.H:
            d.line((0, y, self.W, y), fill=(80, 88, 60, 255)); y += T

    def put(self, im, gx, gy, sx=0, sy=0, shadow=False):
        cx, cy = self.W / 2 + (gx + sx) * T, self.H / 2 + TOP / 2 + (gy + sy) * T
        x, y = int(round(cx - im.width / 2)), int(round(cy - im.height / 2))
        if shadow:
            a = im.getchannel("A").point(lambda v: int(v * 0.5))
            self.c.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (x, y), a)
        else:
            self.c.alpha_composite(im, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))

    def label(self, title, sub=None):
        d = ImageDraw.Draw(self.c)
        d.rectangle((0, 0, self.W, 30 if not sub else 52), fill=(0, 0, 0, 150))
        d.text((10, 4), title, fill=(255, 255, 255, 255), font=FONT)
        if sub:
            d.text((10, 31), sub, fill=(220, 220, 220, 255), font=SMALL)


def pipes_for(conns):
    out = []
    for (x, y), d in conns:
        dx, dy = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}[d]
        name = "straight_vertical" if d in "NS" else "straight_horizontal"
        out.append((name, x + dx, y + dy))
    return out


def add_pipes(cv, pipes, shadow):
    for n, gx, gy in pipes:
        cv.put(prow(n, pshadow if shadow else pipe), gx, gy, 0, LIFT, shadow)


def sheet(out, entity, size, vanilla_paths=(), conns=(), extra_shadow_first=True, short=None, items=None, cols=0):
    short = NAMES or short
    mp = os.path.join(out, f"{entity}.json")
    meta = json.load(open(mp)) if os.path.exists(mp) else {}
    short = short or {k: v["doc"] for k, v in meta.items()}      # nome = docstring della variante
    pipes = pipes_for(conns)
    panels = []
    for letter in sorted(meta):
        p = meta[letter]
        cv = Canvas(*size)
        ims = {}
        for kind in ("shadow", "color"):
            imgs, info = crop_layer([p["prefix"] + f"_{kind}.png"], p["shift"], kind)
            ims[kind] = (imgs[0], info["shift"])
        cv.put(ims["shadow"][0], 0, 0, *ims["shadow"][1], shadow=True)
        add_pipes(cv, pipes, True)
        add_pipes(cv, pipes, False)
        cv.put(ims["color"][0], 0, 0, *ims["color"][1])
        cv.label(letter + " - " + (short or {}).get(letter, ""))
        panels.append(cv.c)
    cv = Canvas(*size)
    items = items() if callable(items) else items
    sprites = [(s, gx, gy) for paths, gx, gy in (items or [(vanilla_paths, 0, 0)])
               for path in paths for s in (layers_of(get(path)) if isinstance(path, list) else [path])]
    for s, gx, gy in sprites:
        if s.get("draw_as_shadow"):
            im, sh = vanilla_img(s); cv.put(im, gx, gy, *sh, shadow=True)
    add_pipes(cv, pipes, True)
    add_pipes(cv, pipes, False)
    for s, gx, gy in sprites:
        if not s.get("draw_as_shadow") and not s.get("draw_as_light") and (items or not s.get("draw_as_glow")):
            im, sh = vanilla_img(s); cv.put(im, gx, gy, *sh)
    cv.label("vanilla")
    panels.append(cv.c)
    cols = cols or len(panels)
    rows = -(-len(panels) // cols)
    pw, ph = panels[0].size
    o = Image.new("RGBA", (cols * (pw + 8) - 8, rows * (ph + 8) - 8), (30, 30, 30, 255))
    for i, p in enumerate(panels):
        o.paste(p, (i % cols * (pw + 8), i // cols * (ph + 8)))
    path = os.path.join(out, f"{entity}-proposte.png")
    o.save(path)
    print(path, o.size)


SHEETS = {
    "rocket": dict(size=(8.6, 13), items=van_rocket),
    "solar-panel": dict(size=(5, 5), vanilla_paths=[["solar-panel", "solar-panel", "picture"]],
                        short={"A": "file inclinate", "B": "inseguitore", "C": "piastra raffreddata"}),
    "accumulator": dict(size=(4, 4.5), vanilla_paths=[["accumulator", "accumulator", "chargable_graphics", "picture"]],
                        short={"A": "quattro celle", "B": "armadio", "C": "con bobina"}),
    "steam-turbine": dict(size=(5.5, 8), vanilla_paths=[["generator", "steam-turbine", "pictures", "north", "animation"]],
                          conns=[((0, -2), "N"), ((0, 2), "S")],
                          short={"A": "girante a vista", "B": "carenata", "C": "doppio stadio"}),
    "heat-exchanger": dict(size=(6, 4.5), vanilla_paths=[["boiler", "heat-exchanger", "pictures", "north", "structure"]],
                           conns=[((-1, 0.5), "W"), ((1, 0.5), "E"), ((0, -0.5), "N")],
                           short={"A": "tamburo", "B": "due colonne", "C": "a piastre"}),
    "nuclear-reactor": dict(size=(8, 8), vanilla_paths=[["reactor", "nuclear-reactor", "lower_layer_picture"],
                                                         ["reactor", "nuclear-reactor", "picture"]],
                            short={"A": "cupola", "B": "torre", "C": "vasca con barre"}),
    "pump": dict(size=(3, 4), vanilla_paths=[["pump", "pump", "animations", "north"]],
                 conns=[((0, -0.5), "N"), ((0, 0.5), "S")],
                 short={"A": "centrifuga", "B": "due pistoni", "C": "in linea"}),
    "pumpjack": dict(size=(5, 6), vanilla_paths=[["mining-drill", "pumpjack", "graphics_set", "working_visualisations", 0,
                                                   "north_animation"],
                                                  ["mining-drill", "pumpjack", "graphics_set", "animation", "north"]],
                     conns=[((1, -1), "N")],
                     short={"A": "bilanciere", "B": "martinetto", "C": "testa di pozzo"}),
    "oil-refinery": dict(size=(8, 9.5), vanilla_paths=[["assembling-machine", "oil-refinery", "graphics_set", "animation",
                                                        "north"]],
                         conns=[((-1, 2), "S"), ((1, 2), "S"), ((-2, -2), "N"), ((0, -2), "N"), ((2, -2), "N")],
                         short={"A": "colonna", "B": "due colonne", "C": "blocco compatto"}),
    "chemical-plant": dict(size=(5, 6), vanilla_paths=[["assembling-machine", "chemical-plant", "graphics_set",
                                                        "animation", "north"]],
                           conns=[((-1, -1), "N"), ((1, -1), "N"), ((-1, 1), "S"), ((1, 1), "S")],
                           short={"A": "due reattori", "B": "sfera", "C": "vasche"}),
    "steel-furnace": dict(size=(4, 4.6), vanilla_paths=[["furnace", "steel-furnace", "graphics_set", "animation"]]),
    "electric-furnace": dict(size=(5, 5), vanilla_paths=[["furnace", "electric-furnace", "graphics_set", "animation"],
                                                         ["furnace", "electric-furnace", "graphics_set", "working_visualisations", 2],
                                                         ["furnace", "electric-furnace", "graphics_set", "working_visualisations", 3]]),
    "centrifuge": dict(size=(5, 6), vanilla_paths=[["assembling-machine", "centrifuge", "graphics_set", "idle_animation"]]),
    "lab": dict(size=(5, 5), vanilla_paths=[["lab", "lab", "off_animation"]]),
    "radar": dict(size=(5, 6), vanilla_paths=[["radar", "radar", "pictures"]]),
    "beacon": dict(size=(5, 5.5), vanilla_paths=[["beacon", "beacon", "graphics_set", "animation_list", 0],
                                               ["beacon", "beacon", "graphics_set", "animation_list", 1]]),
    "roboport": dict(size=(6, 7), vanilla_paths=[["roboport", "roboport", k] for k in
                                                 ("base", "base_patch", "base_animation", "door_animation_up", "door_animation_down")]),
    "small-lamp": dict(size=(3, 3), vanilla_paths=[["lamp", "small-lamp", "picture_off"]]),
    "rocket-silo": dict(size=(11, 14.5), vanilla_paths=[["rocket-silo", "rocket-silo", k] for k in
                                                      ("shadow_sprite", "hole_sprite", "door_back_sprite", "door_front_sprite", "base_day_sprite",
                                                       "arm_01_back_animation", "arm_02_right_animation", "arm_03_front_animation",
                                                       "base_front_sprite", "satellite_animation")]),
    "combinators": dict(size=(6.5, 3.5), cols=2, items=[([[k, k, "sprites", "north"]] + ([[k, k, g, "north"]] if g else []), x, y) for k, g, x, y in
                                            (("arithmetic-combinator", "plus_symbol_sprites", -2.25, 0), ("decider-combinator", "greater_symbol_sprites", -0.75, 0),
                                             ("selector-combinator", "max_symbol_sprites", 0.75, 0), ("constant-combinator", None, 2.25, 0.5))]),
    "belts": dict(size=(7, 9), items=van_belts),
    "inserters": dict(size=(7, 5.5), items=van_inserters, cols=2),
    "assemblers": dict(size=(11, 5), cols=2, items=[(ASM1 if k == 1 else [["assembling-machine", f"assembling-machine-{k}", "graphics_set", "animation"]], -3.5 + 3.5 * (k - 1), 0) for k in (1, 2, 3)]),
    "logistic-chests": dict(size=(7, 4.5), cols=2, items=[([["logistic-container", n + "-chest", "robot_door", "animation"]], x, y) for n, x, y in
                            (("passive-provider", -2, -0.9), ("active-provider", 0, -0.9), ("storage", 2, -0.9), ("buffer", -1, 1.1), ("requester", 1, 1.1))]),
    "power-switch": dict(size=(4, 4), vanilla_paths=[["power-switch", "power-switch", "power_on_animation"]]),
    "programmable-speaker": dict(size=(4, 6), vanilla_paths=[["programmable-speaker", "programmable-speaker", "sprite"]]),
    "display-panel": dict(size=(3.5, 3.5), vanilla_paths=[["display-panel", "display-panel", "sprites", "north"]]),
    "rails": dict(size=(9, 6), cols=2, items=lambda: van_rails([(x, 0) for x in (-3, -1, 1)], [(3.25, y) for y in (-2, 0, 2)])),
    "rail-signals": dict(size=(6.5, 4.5), cols=2, items=van_signals),
    "train-stop": dict(size=(6, 7.5), items=van_stop),
    "locomotive": dict(size=(11, 9), cols=2, items=lambda: van_train("locomotive", (0.92, 0.2, 0.1))),
    "cargo-wagon": dict(size=(11, 9), cols=2, items=lambda: van_train("cargo-wagon", (0.55, 0.33, 0.12))),
    "fluid-wagon": dict(size=(11, 9), cols=2, items=lambda: van_train("fluid-wagon", (0.55, 0.33, 0.12))),
    "cargo-landing-pad": dict(size=(10, 12.5), vanilla_paths=[["cargo-landing-pad", "cargo-landing-pad", "graphics_set", "picture"]]),
}

HP_LAYOUT = [("x", 0, 0), ("h", -1, 0), ("h", 1, 0), ("v", 0, -1), ("v", 0, 1), ("h", -2, 0), ("v", 0, 2)]
HP_LAYOUT.sort(key=lambda t: (t[2], t[1]))
HP_VAN = {"x": "cross", "h": "straight_horizontal", "v": "straight_vertical"}
HP_SHORT = {"A": "alettato", "B": "canalina", "C": "doppio"}


def heat_pipe(out):
    panels = []
    for letter in (sorted(NAMES) if NAMES else "ABC"):
        cv = Canvas(5, 5)
        pcs = {}
        for pname in "hvx":
            pref = os.path.join(out, f"heat-pipe-{letter}-{pname}-{pname}")
            pcs[pname] = {}
            for kind in ("shadow", "color"):
                imgs, info = crop_layer([pref + f"_{kind}.png"], (0, 0), kind)
                pcs[pname][kind] = (imgs[0], info["shift"])
        for kind in ("shadow", "color"):
            for pname, gx, gy in HP_LAYOUT:
                im, sh = pcs[pname][kind]
                cv.put(im, gx, gy, *sh, shadow=(kind == "shadow"))
        cv.label(letter + " - " + (NAMES or HP_SHORT)[letter])
        panels.append(cv.c)
    cv = Canvas(5, 5)
    cs = DUMP["heat-pipe"]["heat-pipe"]["connection_sprites"]
    for pname, gx, gy in HP_LAYOUT:
        im, sh = vanilla_img(layers_of(cs[HP_VAN[pname]])[0])
        cv.put(im, gx, gy, *sh)
    cv.label("vanilla")
    panels.append(cv.c)
    W = sum(p.width for p in panels) + 8 * (len(panels) - 1)
    o = Image.new("RGBA", (W, panels[0].height), (30, 30, 30, 255))
    x = 0
    for p in panels:
        o.paste(p, (x, 0)); x += p.width + 8
    o.save(os.path.join(out, "heat-pipe-proposte.png"))
    print("heat-pipe", o.size)


if __name__ == "__main__":
    out, ent = sys.argv[1], sys.argv[2]
    if ent == "heat-pipe":
        heat_pipe(out)
    else:
        sheet(out, ent, **SHEETS[ent])
