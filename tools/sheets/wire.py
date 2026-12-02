"""Filo di rame e sua ombra (immagini globali copper_wire e wire_shadow di Factorio).

    tools/.venv/bin/python tools/sheets/wire.py [--depth 0..1] [--width px] [--alpha 0..1]

Formato del vanilla: larga 448 px a scale 0.5, con la curva disegnata dentro l'immagine
(il gioco la stira fra i due pali). Il gioco fa coincidere la META ALTEZZA dell'immagine con
la linea fra i due punti d'aggancio: le estremita della curva devono stare li (nel vanilla
a 42 px su 92), altrimenti il filo si aggancia sopra o sotto il palo (errore della prima
versione: estremita in cima, fili che si univano sopra i pali). Per una caduta piu
profonda si allunga la tela: --height (vanilla 92); il fondo della curva tocca sempre
l'ultima riga. width = spessore in px della tela; alpha = opacita del filo;
shadow = opacita della sua ombra sul terreno. Scrive graphics/wire/copper-wire.png e wire-shadow.png.
"""
import argparse
import os

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
OUT = os.path.join(ROOT, "graphics", "wire")
W = 448
SS = 4                                     # supercampionamento per l'antialiasing

ap = argparse.ArgumentParser()
ap.add_argument("--height", type=int, default=128)
ap.add_argument("--width", type=float, default=2.5)
ap.add_argument("--alpha", type=float, default=1.0)
ap.add_argument("--color", default="#b9773a")   # rame spento: si legge come filo, meno acceso del vanilla
ap.add_argument("--shadow", type=float, default=0.35)  # opacita dell'ombra sul terreno
args = ap.parse_args()
H = args.height


def curve_image(rgb, alpha):
    big = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    top = H / 2                                   # estremita: meta altezza
    # Il fondo della curva deve toccare l'ULTIMA riga della tela: per i fili verticali il
    # gioco disegna una linea sottile con le righe piu basse dell'immagine (verificato con
    # un filo di prova a fasce colorate). Se la curva non arriva in fondo, i fili
    # verticali spariscono (errore della versione con sag 0,95).
    bottom = H - 1 - args.width / 2
    pts = []
    for i in range(W * SS + 1):
        t = i / (W * SS) * 2 - 1           # -1 .. 1
        y = top + (bottom - top) * (1 - t * t)
        pts.append((i, y * SS))
    d.line(pts, fill=(*rgb, int(255 * alpha)), width=max(1, int(args.width * SS)))
    return big.resize((W, H), Image.LANCZOS)


os.makedirs(OUT, exist_ok=True)
c = args.color.lstrip("#")
rgb = tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
curve_image(rgb, args.alpha).save(os.path.join(OUT, "copper-wire.png"))
curve_image((0, 0, 0), args.shadow).save(os.path.join(OUT, "wire-shadow.png"))
with open(os.path.join(OUT, "wire.lua"), "w") as fh:
    fh.write("-- Generato da tools/sheets/wire.py: non modificare a mano.\n")
    fh.write(f"return {{height = {H}}}\n")
print("filo", args)
print("altezza tela", H)
