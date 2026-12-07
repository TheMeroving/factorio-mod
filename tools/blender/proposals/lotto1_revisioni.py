"""Revisioni lotto 1: solare con inclinazione visibile, tubo di calore con meno alette.  -- OUT solar-panel|heat-pipe"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ENT_ = sys.argv[-1]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lotto1_energia.py")).read()
exec(src[:src.index("# ------------------------------------------------------------------ accumulatore")])


def tilted_columns(n, deg, w):
    def build(root, m):
        """file inclinate verso il sole"""
        solar_mats(m); deck(root, m, 3, 3)
        f, c, b = span(3)
        th = math.radians(deg)
        step = 2.72 / n
        L = b - f - 0.95
        yc = c - 0.12
        for k in range(n):
            x = -1.36 + step * (k + 0.5)
            h0 = 0.2
            zc = h0 + w / 2 * math.sin(th)
            bpy.ops.object.empty_add(location=(x, yc, zc)); e = bpy.context.active_object
            e.parent = root; e.rotation_euler = (0, -th, 0)          # bordo est in alto, faccia a ovest
            nm = 3
            for j in range(nm):
                q = empty(e, (0, -L / 2 + L / nm * (j + 0.5), 0))
                module(f"m{k}{j}", w, L / nm - 0.03, 2 if n > 3 else 3, 3, m, q, corners=False)
            for s in (-1, 1):
                ec.box(f"rail{k}{s}", (0.06, L + 0.05, 0.1), (s * w / 2, 0, 0), m["plain"], e, 0.012)
            ec.box(f"fr{k}", (w + 0.06, 0.07, 0.12), (0, -L / 2 - 0.03, 0), m["orange"], e, 0.012)
            ec.box(f"bk{k}", (w + 0.06, 0.07, 0.12), (0, L / 2 + 0.03, 0), m["orange"], e, 0.012)
            xe, xw = x + w / 2 * math.cos(th), x - w / 2 * math.cos(th)
            zt = h0 + w * math.sin(th)
            for j, y in enumerate((yc - L / 2 - 0.02, yc, yc + L / 2)):
                tube(f"lg{k}{j}", (xe - 0.03, y, 0.06), (xe - 0.03, y, zt), 0.04, m["plain"], root, v=12)      # gamba alta
                tube(f"ls{k}{j}", (xw + 0.04, y, 0.06), (xw + 0.04, y, h0), 0.04, m["plain"], root, v=12)        # gamba bassa
                tube(f"br{k}{j}", (xw + 0.04, y, 0.1), (xe - 0.03, y, 0.1), 0.03, m["iron"], root, v=10)
                tube(f"st{k}{j}", (x, y, 0.1), (xe - 0.08, y, zt * 0.8), 0.028, m["chrome"], root, v=10)         # martinetto
                ec.box(f"ft{k}{j}", (0.16, 0.16, 0.05), (xe - 0.03, y, 0.08), m["iron"], root, 0.01)
            jbox(f"jb{k}", (x + 0.05, yc - L / 2 - 0.1, 0.2), m, root, size=(0.18, 0.1, 0.16), mat=m["white"])
        cable("cb", [(-1.2, f + 0.2, 0.1), (1.2, f + 0.2, 0.1)], m, root, 0.03)
        cabinet("inv", 1.1, f + 0.22, 0.06, 0.4, 0.22, 0.32, m, root)
    return build


def hp(fins):
    def mk(conns):
        def piece(root, m):
            """tubo alettato"""
            z = 0.2
            for d in conns:
                dx, dy = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}[d]
                k = R2 if dy else 1.0
                e = 0.5 * k
                axis = "X" if dx else "Y"
                tube(f"c{d}", (0, 0, z), (dx * e, dy * e, z), 0.13, m["plain"], root, v=28)
                tube(f"g{d}", (0, 0, z + 0.105), (dx * e, dy * e, z + 0.105), 0.042, m["glow"], root, v=10)
                for i, t in enumerate(fins):
                    ring(f"f{d}{i}", (dx * e * t, dy * e * t, z), 0.2, 0.05 * k, m["iron"], root, axis, 32)
                ring(f"j{d}", (dx * (e - 0.03 * k), dy * (e - 0.03 * k), z), 0.22, 0.06 * k, m["chrome"], root, axis, 32)
            if len(conns) > 2:
                ring("hub", (0, 0, 0.2), 0.25, 0.36, m["satin"], root)
                ring("hubf", (0, 0, 0.39), 0.28, 0.05, m["iron"], root)
                ring("hubg", (0, 0, 0.42), 0.13, 0.02, m["glow"], root)
                bolts_ring("hb", (0, 0, 0.42), 0.21, 8, m, root, size=0.045)
        return piece
    return mk


if ENT_ == "solar-panel":
    run_metal(OUT, "solar-panel", [("A", tilted_columns(3, 35, 0.98)), ("B", tilted_columns(4, 45, 0.82))], (6, 6), (0.6, -0.4), 0.5, samples=64)
else:
    for L, fins in (("A", (0.2, 0.6)), ("B", (0.4,))):
        for pn, cn in (("h", "EW"), ("v", "NS"), ("x", "NESW")):
            run_metal(OUT, f"heat-pipe-{L}-{pn}", [(pn, hp(fins)(cn))], (2, 2), (0, 0), 0.0, samples=64)
