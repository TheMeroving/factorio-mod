"""Icone delle schede del menu (prototipi item-group, 128x128 px).

    tools/.venv/bin/python tools/sheets/group_icons.py

Per ogni scheda in GROUPS prende il render a 256 px dell'icona di un'entita
(build/<entita>/frames/icon.png, prodotto da tools/build_entity.sh) e lo riduce a
128 px in graphics/item-group/<scheda>.png. Le schede non elencate restano vanilla.
"""
import os

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
GROUPS = {
    "production": "assembling-machine-1",
    "logistics": "transport-belt",
}

out_dir = os.path.join(ROOT, "graphics", "item-group")
os.makedirs(out_dir, exist_ok=True)
for group, entity in GROUPS.items():
    src = os.path.join(ROOT, "build", entity, "frames", "icon.png")
    img = Image.open(src).convert("RGBA").resize((128, 128), Image.LANCZOS)
    img.save(os.path.join(out_dir, f"{group}.png"), optimize=True)
    print(group, "<-", entity)
