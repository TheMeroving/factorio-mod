"""Motore delle entita in metallo (scelte dei lotti 1-4): dai modelli di proposals/ agli sprite.

    blender -b -P tools/blender/entities/<nome>.py -- <cartella_frame> [--preview]

Ogni orientamento e un render intero (colore, ombra, luci); le parti che si muovono
(ventole e pezzi indicati dalla scheda) diventano una "toppa" animata: build_sheet.py tiene
solo i pixel che cambiano. Nel Lua: base ferma + toppa + ombra, luci a parte.
"""
import json
import math
import os
import re
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "proposals")):
    if p not in sys.path:
        sys.path.insert(0, p)
ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(ARGS[0])
PREVIEW = "--preview" in ARGS
SAMPLES = 24 if PREVIEW else 64

import camera_rig  # noqa: E402
import electric_common as ec  # noqa: E402
import icon  # noqa: E402
import passes  # noqa: E402
import kit2  # noqa: E402
import lib  # noqa: E402

PI = math.pi
R2 = math.sqrt(2)
DIRS = ("north", "east", "south", "west")


def load(name):
    """Funzioni di uno script di proposals/ senza farne partire i render."""
    path = os.path.join(HERE, "proposals", name + ".py")
    src = re.split(r"\n(?:if ENT|vs, fr|if __name__|main\(\)\n)", open(path).read())[0]
    argv, sys.argv = sys.argv, ["x", "--", os.path.join(OUT, "_"), "none"]
    ns = {"__file__": path, "__name__": "produzione"}
    exec(compile(src, path, "exec"), ns)
    sys.argv = argv
    return ns


def rot_game(p, d):
    """Punto o verso del gioco (y in basso) ruotato di d quarti di giro orari."""
    x, y = p
    for _ in range(d):
        x, y = -y, x
    return x, y


def rot_conns(conns, d, mirror=False):
    out = []
    for (x, y), k in conns:
        if mirror:
            x, k = -x, {"E": "W", "W": "E"}.get(k, k)
        out.append((rot_game((x, y), d), "NESW"[("NESW".index(k) + d) % 4]))
    return out


def turned(root, d, c):
    """Corpo modellato lungo Y girato di d quarti orari attorno a (0, c): di traverso la lunghezza
    si accorcia di radice di 2 (il modello allunga la profondita) e le sezioni restano tonde."""
    o = kit2.pivot(root, (0, c, 0))
    if d % 2:
        o.scale = (1 / R2, 1, 1)
    r = kit2.pivot(o, (0, 0, 0), (0, 0, -d * PI / 2))
    return kit2.pivot(r, (0, -c, 0))


def objs(pattern):
    rx = re.compile(pattern)
    return [o for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT") and rx.match(o.name)]


def spin_fans(t):
    """Ventole del kit: pale <nome>_bl<k>, girano su se stesse. t in [0, 1) = un passo di pala."""
    groups = {}
    for o in objs(r".+_bl\d+(\.\d+)?$"):
        base = re.sub(r"_bl\d+", "", o.name)
        groups.setdefault((base, o.parent), []).append(o)
    for g in groups.values():
        step = PI / len(g)
        for o in g:
            if "r0" not in o:
                o["r0"] = o.rotation_euler.z
            o.rotation_euler.z = o["r0"] + step * t
    return [o for g in groups.values() for o in g]


def mark_glow(idle=0.25):
    """Segna per la passata luci ogni materiale che emette; il rosso caldo spento e scuro."""
    for mat in bpy.data.materials:
        if not mat.use_nodes:
            continue
        b = mat.node_tree.nodes.get("Principled BSDF")
        if not b or b.inputs["Emission Strength"].default_value <= 0.05 or b.inputs["Emission Strength"].is_linked:
            continue
        c = b.inputs["Emission Color"].default_value
        if max(c[:3]) <= 0.01:
            continue
        mat["glow"] = True
        if mat.get("lens"):                            # vetro scuro da spento: la luce la mette il gioco
            b.inputs["Base Color"].default_value = (0.05, 0.055, 0.065, 1)
        if mat.get("hot") or mat.name.startswith("glow_hot"):
            b.inputs["Base Color"].default_value = (0.06, 0.022, 0.014, 1)
    passes.COLOR_PASS_EMISSION = idle


def project(rig, p, shift):
    """Punto del modello -> posizione sullo schermo in caselle dal centro dell'entita."""
    from mathutils import Vector
    bpy.context.view_layer.update()
    q = rig.camera.matrix_world.inverted() @ Vector(p)
    return [round(q.x + shift[0], 3), round(shift[1] - q.y, 3)]


class only:
    """Contesto: rende solo questi oggetti; gli altri spariscono o, con holdout, coprono."""

    def __init__(self, keep, holdout=()):
        self.keep, self.hold = set(keep), set(holdout)

    def __enter__(self):
        self.old = {o: (o.hide_render, o.is_holdout) for o in bpy.data.objects if o.type in ("MESH", "CURVE", "FONT")}
        for o in self.old:
            o.hide_render = o not in self.keep and o not in self.hold
            o.is_holdout = o in self.hold

    def __exit__(self, *a):
        for o, (h, k) in self.old.items():
            o.hide_render, o.is_holdout = h, k


def regroup(root, obs, at):
    """Nuovo perno in `at` che porta con se oggetti gia figli di root (con trasformazioni locali)."""
    e = kit2.pivot(root, at)
    for o in obs:
        o.location = (o.location[0] - at[0], o.location[1] - at[1], o.location[2] - at[2])
        o.parent = e
    return e


def shot(tag, rig, spec_shift, kinds=("color",), **opt):
    """Una passata con il nome di un pezzo -> voce di parts."""
    out = passes.render_all(os.path.join(OUT, tag), rig, kinds=kinds)
    d = {k: [os.path.basename(v)] for k, v in out.items()}
    d.update(frame_shift=list(spec_shift), **opt)
    return d


def border(rig, obs, frame):
    """Finestra di render attorno agli oggetti mobili (con margine), per non rifare il resto."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    inv = rig.camera.matrix_world.inverted()
    pts = [inv @ (o.matrix_world @ __import__("mathutils").Vector(c)) for o in obs for c in o.bound_box]
    w, h = frame
    u = [p.x / w + 0.5 for p in pts]
    v = [p.y / h + 0.5 for p in pts]
    sc.render.use_border = True
    sc.render.use_crop_to_border = False
    sc.render.border_min_x, sc.render.border_max_x = max(0, min(u) - 0.3 / w), min(1, max(u) + 0.3 / w)
    sc.render.border_min_y, sc.render.border_max_y = max(0, min(v) - 0.3 / h), min(1, max(v) + 0.3 / h)


def scene(spec, d="north"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lib.CTX.body_h, lib.CTX.stretch = spec["body_h"], 1.0
    fr = spec["frame"]
    side = max(fr)
    # tela quadrata: la camera ortografica misura il lato maggiore
    rig = camera_rig.setup(*fr, center_shift=spec["shift"], body_height=spec["body_h"], samples=SAMPLES)
    root = ec.root_empty(rig)
    m = kit2.more(lib.metal_mats())
    m["glow"]["hot"] = True                            # da freddo e quasi nero
    spec["build"](root, m, d)
    mark_glow(spec.get("idle", 0.25))
    return rig, root, m


def run(name, spec):
    """spec: build(root, m, dir), frame, shift, body_h; facoltativi dirs, frames, anim(t) -> oggetti
    mossi, glow, icon_dir, anim_dirs ('all' = una toppa per orientamento, 'first' = una sola)."""
    os.makedirs(OUT, exist_ok=True)
    dirs = spec.get("dirs") or ("body",)
    n = 2 if PREVIEW else spec.get("frames", 0)
    parts, extra = {}, dict(spec.get("extra") or {})
    for i, d in enumerate(dirs):
        rig, root, m = scene(spec, d)
        kinds = ("color", "shadow", "glow") if spec.get("glow", True) else ("color", "shadow")
        mover = spec.get("anim", spin_fans)
        if n:
            mover(0.0)
        out = passes.render_all(os.path.join(OUT, d), rig, kinds=kinds)
        parts[d] = {k: [os.path.basename(v)] for k, v in out.items()}
        parts[d]["frame_shift"] = list(spec["shift"])
        if spec.get("pulse"):
            parts[d]["pulse"] = spec["pulse"]
        if n and (i == 0 or spec.get("anim_dirs") == "all"):
            files = []
            moved = mover(0.0)
            if moved:
                env = [o for o in moved]
                border(rig, env, spec["frame"])
                for k in range(n):
                    mover(k / n)
                    r = passes.render_all(os.path.join(OUT, f"{d}_a{k:02d}"), rig, kinds=("color",))
                    files.append(os.path.basename(r["color"]))
                bpy.context.scene.render.use_border = False
                mover(0.0)
                parts[d + "_anim"] = {"color": files, "frame_shift": list(spec["shift"]), "patch_of": parts[d]["color"][0]}
        if spec.get("prepare_icon"):
            spec["prepare_icon"]()
        if d == spec.get("icon_dir", dirs[0]):
            icon.render(os.path.join(OUT, "icon.png"), rig)
        if spec.get("after"):
            spec["after"](rig, root, m, d, parts, extra)
        print("ORIENTAMENTO", name, d)
        if PREVIEW and not spec.get("preview_all"):
            break
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump({"name": name, "parts": parts, "icon": "icon.png", "extra": extra, "lights": spec.get("lights", [])}, fh, indent=1)
