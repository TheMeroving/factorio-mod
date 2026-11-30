"""Ritaglio dei render e calcolo di width, height e shift per Factorio.

I render escono dal rig con il centro dell'entita in un punto noto del
fotogramma. Questo modulo ritaglia tutti i frame di un layer allo stesso
riquadro (l'unione dei pixel visibili, piu un margine) e calcola lo shift
del riquadro rispetto al centro dell'entita, in caselle (64 px = 1 casella).

    from sprite_crop import crop_layer
    frames, info = crop_layer(["f1.png", "f2.png"], frame_shift=(0, -0.5), kind="shadow")
    info -> {"width": 140, "height": 158, "shift": [0.0, -0.42], "scale": 0.5}
"""

from PIL import Image

PX_PER_TILE = 64
ALPHA_THRESHOLD = {"color": 2, "glow": 2, "shadow": 16}  # sotto soglia = vuoto
MARGIN = 1            # pixel di margine attorno al contenuto


def _bbox(images, threshold):
    box = None
    for im in images:
        mask = im.getchannel("A").point(lambda a: 255 if a >= threshold else 0)
        b = mask.getbbox()
        if b is None:
            continue
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]),
                                     max(box[2], b[2]), max(box[3], b[3]))
    return box


def _as_shadow(im):
    """Factorio vuole ombre nere: si tiene solo l'alpha, azzerando il rumore
    del catcher sotto soglia."""
    t = ALPHA_THRESHOLD["shadow"]
    black = Image.new("RGBA", im.size, (0, 0, 0, 0))
    black.putalpha(im.getchannel("A").point(lambda a: a if a >= t else 0))
    return black


def crop_layer(paths, frame_shift=(0.0, 0.0), kind="color", px_per_tile=PX_PER_TILE, crop=True):
    """Ritaglia i frame di un layer e restituisce (immagini, info).

    frame_shift: lo `center_shift` passato a camera_rig.setup(), cioe la posizione
    del centro del fotogramma rispetto al centro dell'entita (caselle, y in basso).
    kind: "color", "shadow" o "glow".
    px_per_tile: 64 per scale = 0.5, 128 per scale = 0.25.
    crop: False lascia la tela intera (pezzi con i giunti sui bordi, es. bracci).
    """
    images = [Image.open(p).convert("RGBA") for p in paths]
    if kind == "shadow":
        images = [_as_shadow(im) for im in images]
    w, h = images[0].size
    box = _bbox(images, ALPHA_THRESHOLD[kind])
    if box is None:
        return [], None
    if crop:
        x0 = max(box[0] - MARGIN, 0)
        y0 = max(box[1] - MARGIN, 0)
        x1 = min(box[2] + MARGIN, w)
        y1 = min(box[3] + MARGIN, h)
    else:
        x0, y0, x1, y1 = 0, 0, w, h
    cropped = [im.crop((x0, y0, x1, y1)) for im in images]

    # Centro dell'entita nel fotogramma, in pixel.
    cx = w / 2 - frame_shift[0] * px_per_tile
    cy = h / 2 - frame_shift[1] * px_per_tile
    shift_x = ((x0 + x1) / 2 - cx) / px_per_tile
    shift_y = ((y0 + y1) / 2 - cy) / px_per_tile
    info = {
        "width": x1 - x0,
        "height": y1 - y0,
        "shift": [round(shift_x, 6), round(shift_y, 6)],
        "scale": 32 / px_per_tile,
    }
    if kind == "shadow":
        info["draw_as_shadow"] = True
    if kind == "glow":
        info["draw_as_glow"] = True
        info["blend_mode"] = "additive"
    return cropped, info
