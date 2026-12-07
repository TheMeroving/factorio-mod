"""Quanto si muove ogni entita fra i tre scatti di metal-check (a 21 e 26 tick dal primo).

    tools/.venv/bin/python tools/sheets/motion_check.py [cartella degli scatti]

Per ogni nome e stato: percentuale massima di pixel cambiati dentro il riquadro dell'entita.
Una macchina "working" con lo 0% ha l'animazione ferma. Il riquadro sale di 1,3 caselle: puo prendere
anche chi sta subito sopra, quindi nei dubbi guardare i ritagli."""
import json
import os
import sys

from PIL import Image, ImageChops

D = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Library/Application Support/factorio/script-output/metal-check")
data = json.load(open(os.path.join(D, "entities.json")))
PX = 48                                                # 32 px per casella a zoom 1,5
best = {}
for zn, z in data["zones"].items():
    a, b, c = (Image.open(os.path.join(D, zn + t)).convert("RGB") for t in (".png", "-b.png", "-c.png"))
    diff = ImageChops.lighter(ImageChops.difference(a, b), ImageChops.difference(b, c)).convert("L").point(lambda v: 255 if v > 10 else 0)
    for e in data["entities"]:
        if not (z["x"] <= e["x"] < z["x"] + z["w"] and z["y"] <= e["y"] < z["y"] + z["h"]):
            continue
        q = e["box"]
        up = {("left_top", "y"): 1.3}                   # le parti alte escono dal riquadro di selezione
        c = diff.crop([int((q[k][i] - z[i] - up.get((k, i), 0)) * PX) for k, i in (("left_top", "x"), ("left_top", "y"), ("right_bottom", "x"), ("right_bottom", "y"))])
        if c.width * c.height:
            k = (e["name"], e["status"])
            best.setdefault(k, []).append(100 * c.histogram()[255] / (c.width * c.height))
for (n, st), v in sorted(best.items()):
    print(f"{n:28s} {st:34s} x{len(v):<3d} {min(v):5.1f}% - {max(v):5.1f}%")
