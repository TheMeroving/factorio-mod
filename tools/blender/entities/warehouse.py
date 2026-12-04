"""warehouse (magazzino): deposito 3x3 da 400 slot, entita nuova del mod.

    blender -b -P tools/blender/entities/warehouse.py -- <cartella_output>

Stesso linguaggio dei moduli di stoccaggio (tools/blender/storage_common.py) in grande:
basamento di cemento, capannone in metallo scuro con montanti d'acciaio agli spigoli,
tetto d'acciaio verniciato con nervature e due sfiati, portone a serranda sul fronte
incorniciato da strisce di pericolo, pannello azzurro (hmi) accanto al portone.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import electric_common as ec  # noqa: E402
import style  # noqa: E402

W, D, H = 2.66, 2.4, 1.05      # capannone
Y0 = 0.08                      # spostato un po' indietro: davanti resta la piazzola
BASE = 0.08


def build(root):
    dark, steel, roofp = style.dark_metal(), style.steel(), style.paint("steel")
    concrete = style.paint("concrete")
    hz, cyan, rubber = style.hazard(0.08), style.paint("hmi"), style.rubber()
    ec.box("plinth", (2.9, 2.9, BASE), (0, 0, BASE / 2), concrete, root, 0.02)
    ec.box("body", (W, D, H), (0, Y0, BASE + H / 2), dark, root, 0.04)
    top = BASE + H
    # tetto: lastra chiara con nervature scure, due sfiati
    ec.box("roof", (W + 0.08, D + 0.08, 0.08), (0, Y0, top + 0.04), roofp, root, 0.02)
    for i in range(-3, 4):
        ec.box(f"rib_{i}", (0.035, D + 0.04, 0.03), (i * W / 7, Y0, top + 0.09), dark, root, 0.006)
    for sx in (-1, 1):
        ec.box(f"vent_{sx}", (0.42, 0.42, 0.16), (sx * 0.72, Y0 + 0.35, top + 0.16), dark, root, 0.02)
        ec.box(f"vent_cap_{sx}", (0.5, 0.5, 0.04), (sx * 0.72, Y0 + 0.35, top + 0.26), steel, root, 0.01)
    # montanti agli spigoli
    for sx in (-1, 1):
        for sy in (-1, 1):
            ec.box(f"post_{sx}_{sy}", (0.16, 0.16, H + 0.16),
                   (sx * (W / 2 + 0.02), Y0 + sy * (D / 2 + 0.02), BASE + (H + 0.16) / 2), steel, root, 0.025)
    # portone a serranda sul fronte (sud), cornice a strisce
    fy = Y0 - D / 2
    dw, dh = 1.3, 0.78
    ec.box("door_frame_top", (dw + 0.24, 0.06, 0.1), (0, fy - 0.03, BASE + dh + 0.05), hz, root, 0.008)
    for sx in (-1, 1):
        ec.box(f"door_frame_{sx}", (0.1, 0.06, dh), (sx * (dw / 2 + 0.07), fy - 0.03, BASE + dh / 2), hz, root, 0.008)
    ec.box("door", (dw, 0.03, dh), (0, fy - 0.015, BASE + dh / 2), roofp, root, 0.004)
    for k in range(1, 7):
        ec.box(f"slat_{k}", (dw - 0.02, 0.035, 0.02), (0, fy - 0.03, BASE + k * dh / 7), dark, root, 0)
    ec.box("door_sill", (dw + 0.3, 0.3, 0.03), (0, fy - 0.17, BASE + 0.015), rubber, root, 0.005)
    # pannello azzurro accanto al portone
    ec.box("hmi", (0.22, 0.03, 0.3), (dw / 2 + 0.42, fy - 0.015, BASE + 0.62), cyan, root, 0.005)


def main():
    out = sys.argv[sys.argv.index("--") + 1]
    ec.render_static("warehouse", out, lambda rig: build(ec.root_empty(rig)),
                     frame=(4.6, 4.4), center_shift=(0.6, -0.4), body_height=BASE + H, points={})


main()
