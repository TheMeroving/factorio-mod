"""Affianca lo sprite vanilla del serbatoio ai render di taratura, con il contorno
del render sovrapposto al vanilla, per valutare l'elevazione a colpo d'occhio.

    tools/.venv/bin/python tools/sheets/compare_calibration.py <vanilla.png> <cartella_render> <out.png>
"""
import glob
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

vanilla_path, render_dir, out_path = sys.argv[1:4]
sheet = Image.open(vanilla_path).convert("RGBA")
vanilla = sheet.crop((0, 0, 219, 235))  # primo frame
renders = sorted(glob.glob(os.path.join(render_dir, "tank_elev*.png")))

SCALE = 2
tiles = []
for path in renders:
    r = Image.open(path).convert("RGBA")
    alpha = r.getchannel("A").point(lambda a: 255 if a > 128 else 0)
    edge = ImageChops.subtract(alpha.filter(ImageFilter.MaxFilter(3)), alpha)
    overlay = vanilla.copy()
    red = Image.new("RGBA", overlay.size, (0, 255, 255, 255))
    overlay.paste(red, (0, 0), edge)
    pair = Image.new("RGBA", (219 * 2, 235 + 20), (40, 40, 40, 255))
    pair.paste(r, (0, 20), r)
    pair.paste(overlay, (219, 20), overlay)
    ImageDraw.Draw(pair).text((4, 4), os.path.basename(path), fill=(255, 255, 255, 255))
    tiles.append(pair.resize((pair.width * SCALE, pair.height * SCALE), Image.NEAREST))

out = Image.new("RGBA", (tiles[0].width, sum(t.height for t in tiles)), (40, 40, 40, 255))
y = 0
for t in tiles:
    out.paste(t, (0, y)); y += t.height
out.save(out_path)
print("salvato", out_path)
