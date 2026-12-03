"""Moduli di stoccaggio 1x1 (casse di legno, ferro e acciaio ridisegnate).

Tre varianti che si distinguono per luminosita (test in bianco e nero della guida di
stile) e per un dettaglio di sagoma:
  light   (cassa di legno)  corpo grigio chiaro, coperchio con bordo scuro, targhetta gialla
  steel   (cassa di ferro)  corpo d'acciaio, due costole verticali per lato
  heavy   (cassa d'acciaio) corpo scuro, montanti d'acciaio agli spigoli, banda a strisce
  infinity (cassa infinita, solo scenari/editor) corpo scuro, coperchio e fascia azzurri (hmi)
Ogni script in tools/blender/entities/ chiama render_module(nome, variante, cartella).
"""
import electric_common as ec
import style

W, D, H = 0.8, 0.72, 0.56


def build(root, variant):
    dark, steel, grey = style.dark_metal(), style.steel(), style.paint("paint_grey")
    # "steel" usa l'acciaio verniciato opaco: il materiale metallico riflette il cielo
    # scuro e a 64 px sembrava nero quanto la variante "heavy" (test in bianco e nero)
    body = {"light": grey, "steel": style.paint("steel"), "heavy": dark, "infinity": dark}[variant]
    ec.box("plinth", (W + 0.06, D + 0.06, 0.06), (0, 0, 0.03), dark, root, 0.015)
    ec.box("body", (W, D, H), (0, 0, 0.06 + H / 2), body, root, 0.035)
    top = 0.06 + H
    if variant == "light":
        ec.box("lid_rim", (W + 0.02, D + 0.02, 0.05), (0, 0, top + 0.01), dark, root, 0.015)
        ec.box("lid", (W - 0.1, D - 0.1, 0.03), (0, 0, top + 0.03), grey, root, 0.01)
        ec.box("tag", (0.22, 0.02, 0.1), (0, -D / 2 - 0.01, 0.06 + H * 0.55), style.paint("hazard_yellow"), root, 0.005)
    elif variant == "steel":
        ec.box("lid_rim", (W + 0.02, D + 0.02, 0.04), (0, 0, top + 0.005), dark, root, 0.012)
        ec.box("lid", (W - 0.06, D - 0.06, 0.04), (0, 0, top + 0.03), style.paint("steel"), root, 0.012)
        for sx in (-1, 1):
            for sy in (-1, 1):
                ec.box(f"rib_{sx}_{sy}", (0.05, 0.03, H - 0.06),
                       (sx * W * 0.22, sy * (D / 2 + 0.005), 0.06 + H / 2), dark, root, 0.006)
        ec.box("handle", (0.26, 0.04, 0.04), (0, -D / 2 - 0.02, 0.06 + H * 0.62), dark, root, 0.008)
    elif variant == "infinity":
        cyan = style.paint("hmi")
        ec.box("lid_rim", (W + 0.02, D + 0.02, 0.04), (0, 0, top + 0.005), steel, root, 0.012)
        ec.box("lid", (W - 0.2, D - 0.2, 0.04), (0, 0, top + 0.03), cyan, root, 0.012)
        ec.box("band", (W - 0.1, 0.02, 0.12), (0, -D / 2 - 0.01, 0.06 + H * 0.5), cyan, root, 0.005)
    else:
        ec.box("lid", (W - 0.04, D - 0.04, 0.05), (0, 0, top + 0.01), steel, root, 0.015)
        for sx in (-1, 1):
            for sy in (-1, 1):
                ec.box(f"post_{sx}_{sy}", (0.11, 0.11, H + 0.1), (sx * (W / 2 - 0.03), sy * (D / 2 - 0.03), 0.06 + (H + 0.1) / 2),
                       steel, root, 0.02)
        ec.box("band", (W - 0.14, 0.02, 0.09), (0, -D / 2 - 0.01, 0.06 + H * 0.5), style.hazard(0.05), root, 0.005)


def render_module(name, variant, out):
    def _build(rig):
        build(ec.root_empty(rig), variant)
    ec.render_static(name, out, _build, frame=(2.0, 1.8), center_shift=(0.3, -0.2),
                     body_height=0.06 + H, points={})
