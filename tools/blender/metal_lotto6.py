"""Lotto 6: razzo in partenza (nucleo e quattro booster) e capsula in arrivo con i pannelli solari (proposta B).

Il razzo e disegnato con la capsula gia agganciata, nello stesso punto dove il gioco attacca l'entita capsula
(cargo_attachment_offset). I numeri di frame della capsula sono quelli che chiedono le processioni del gioco."""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Vector

import metal_run as mr
from metal_run import OUT, PREVIEW, PI
import camera_rig
import electric_common as ec
import icon
import kit2
import lib
import passes

R = mr.load("razzi")
K = 1.12                         # razzo e capsula ingranditi agli ingombri del gioco base
POD_H = 2.3 * K                  # altezza della capsula: il suo centro e il centro dell'entita
POD_Z = 10.45                    # quota della capsula sul razzo
ATTACH = -1.98                   # cargo_attachment_offset del gioco base
NOZZLES = [(0, 0, 0.05, 0.72)] + [(math.cos(a) * 1.67, math.sin(a) * 1.67, 0.05, 0.5) for a in (PI / 4 + k * PI / 2 for k in range(4))]


def scene(frame, shift, body_h, **sun):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lib.CTX.body_h, lib.CTX.stretch = body_h, 1.0
    rig = camera_rig.setup(*frame, center_shift=shift, body_height=body_h, samples=mr.SAMPLES, **sun)
    root = ec.root_empty(rig)
    m = kit2.more(lib.metal_mats())
    return rig, root, m


def scaled(root, at=(0, 0, 0), rot=(0, 0, 0)):
    e = kit2.pivot(root, at, rot)
    e.scale = (K, K, K)
    return e


def clear(root):
    for o in list(root.children_recursive):
        bpy.data.objects.remove(o, do_unlink=True)


def jet_light(root, nozzles, power):
    """Luce delle fiamme sul fondo: sostituisce sole e cielo nella passata di emissione."""
    out = []
    for k, (x, y, z, r) in enumerate(nozzles):
        d = bpy.data.lights.new(f"jet{k}", "POINT")
        d.energy, d.color, d.shadow_soft_size = power * r * r, (1.0, 0.42, 0.1), r * 0.8
        o = bpy.data.objects.new(f"jet{k}", d)
        bpy.context.collection.objects.link(o)
        o.parent, o.location = root, (x, y, z - 0.7 * r - 0.1)
        o.hide_render = True
        out.append(o)
    return out


class by_jets:
    """Contesto: solo la luce delle fiamme (e le lampade a piena forza)."""

    def __init__(self, rig, lights):
        self.rig, self.lights = rig, lights

    def __enter__(self):
        self.bg = bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"]
        self.old = (self.rig.sun.data.energy, self.bg.default_value, passes.COLOR_PASS_EMISSION)
        self.rig.sun.data.energy = self.bg.default_value = 0.0
        passes.COLOR_PASS_EMISSION = 1.0
        for o in self.lights:
            o.hide_render = False

    def __exit__(self, *a):
        self.rig.sun.data.energy, self.bg.default_value, passes.COLOR_PASS_EMISSION = self.old
        for o in self.lights:
            o.hide_render = True


def pixels(path):
    im = bpy.data.images.load(path)
    w, h = im.size
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[::-1]
    bpy.data.images.remove(im)
    return a


def save(path, a):
    h, w = a.shape[:2]
    im = bpy.data.images.new("jet", w, h, alpha=True)
    im.pixels = np.clip(a[::-1], 0, 1).astype(np.float32).ravel()
    im.filepath_raw, im.file_format = path, "PNG"
    im.save()
    bpy.data.images.remove(im)


def flames(tag, frame, shift, jets, n, mask=None, ppt=64, power=1.0):
    """Getti: jets = [(x, y della bocca, raggio, lunghezza)] in caselle sullo schermo; il rumore scende e si
    richiude in n frame. mask(x, y) = quanto del getto si vede (1 - sagoma del razzo)."""
    w, h = int(frame[0] * ppt), int(frame[1] * ppt)
    X, Y = np.meshgrid((np.arange(w) + 0.5) / ppt - frame[0] / 2 + shift[0], (np.arange(h) + 0.5) / ppt - frame[1] / 2 + shift[1])
    vis = 1.0 if mask is None else mask(X, Y)
    files = []
    for f in range(n):
        ph = 2 * PI * f / n
        rgb = np.zeros((h, w, 3), np.float32)
        for q, (x0, y0, r, L) in enumerate(jets):
            t = np.clip((Y - y0) / L, 0, 1)
            wob = 0.05 * np.sin(9 * t * L / 2 - ph + q) + 0.035 * np.sin(17 * t * L / 2 - 2 * ph + 2 * q)
            wid = r * (0.9 + 0.35 * t - 1.22 * t ** 2.2) * (1 + wob * (0.4 + t))
            u = np.abs(X - x0 - 0.05 * r * t * np.sin(7 * t - ph + q)) / np.maximum(wid, 1e-3)
            core = np.clip(1 - u ** 2, 0, 1) ** 0.7
            halo = np.exp(-np.maximum(u - 0.55, 0) ** 2 * 5.0) * 0.45
            streak = 0.86 + 0.14 * np.sin((X - x0) / r * 11 + 3 * np.sin(5 * t * L / 2 - ph) + q)
            knots = 1 + 0.22 * np.cos(2 * PI * t * L / (1.5 * r)) * np.exp(-3 * t)      # nodi d'urto vicino alla bocca
            fade = np.clip((1 - t) * 1.5, 0, 1) ** 1.2 * (wid > 0.01)
            top = np.clip((Y - y0) * 14 + 1, 0, 1)
            i = (core * streak * knots + halo) * fade * top * power
            hot = np.clip(core * (1 - 1.25 * t) * knots, 0, 1) ** 1.3
            rgb += np.stack([i, i * (0.17 + 0.6 * hot), i * (0.015 + 0.5 * hot ** 2)], -1)
        rgb = 1 - np.exp(-1.5 * rgb)
        rgb *= np.asarray(vis)[..., None] if mask is not None else 1
        a = rgb.max(-1, keepdims=True)
        path = os.path.join(OUT, f"{tag}_{f:02d}.png")
        save(path, np.concatenate([rgb / np.maximum(a, 1e-4), a], -1))
        files.append(os.path.basename(path))
    return files


def write(name, parts, extra):
    with open(os.path.join(OUT, "frames.json"), "w") as fh:
        json.dump({"name": name, "parts": parts, "icon": "icon.png" if os.path.exists(os.path.join(OUT, "icon.png")) else None,
                   "extra": extra, "lights": []}, fh, indent=1)


# ---------------------------------------------------------------- razzo
def run_rocket(name):
    os.makedirs(OUT, exist_ok=True)
    s45 = math.sqrt(0.5)
    drop = ATTACH + (POD_Z * K + POD_H / 2) * s45      # quanto scende sullo schermo il piede del razzo
    fr, sh = (6, 13), (0.0, 2.7)
    cam = (sh[0], sh[1] - drop)                        # modello nell'origine, spostamento nella camera
    rig, root, m = scene(fr, cam, 0.0)
    e = scaled(root)
    R["rk_b"](e, m)
    for k in range(10):                                # luci di posizione sulla fascia arancione
        a = 2 * PI * (k + 0.5) / 10
        ec.box(f"nl{k}", (0.05, 0.14, 0.08), (math.cos(a) * 1.1, math.sin(a) * 1.1, 8.33), m["warm"], e, 0.0, rotation=(0, 0, a))
    mr.mark_glow(0.25)
    lights = jet_light(e, NOZZLES, 260)
    parts = {"body": mr.shot("body", rig, sh)}
    with by_jets(rig, lights):
        parts["hot"] = mr.shot("hot", rig, sh)
    body = pixels(os.path.join(OUT, parts["body"]["color"][0]))

    def mask(X, Y):
        i = np.round((X - sh[0] + fr[0] / 2) * 64 - 0.5).astype(int)
        j = np.round((Y - sh[1] + fr[1] / 2) * 64 - 0.5).astype(int)
        ok = (i >= 0) & (i < body.shape[1]) & (j >= 0) & (j < body.shape[0])
        a = np.zeros(X.shape, np.float32)
        a[ok] = body[..., 3][j[ok], i[ok]]
        return 1 - a

    jets = []
    for k, (x, y, z, r) in enumerate(NOZZLES):
        jets.append((x * K, drop - (y + z) * K * s45, r * K, 5.2 if k == 0 else 4.0))
    ffr, fsh = (6, 8), (0.0, drop + 2.3)
    parts["flame"] = {"color": flames("flame", ffr, fsh, jets, 2 if PREVIEW else 8, mask), "frame_shift": list(fsh)}
    # ombra: come nel gioco base e distesa in orizzontale, perche il gioco la fa scorrere verso est
    rig, root, m = scene((17, 8), (5.0, 0.0), 0.0, sun_azimuth=0.0, sun_elevation=57.0)
    R["rk_b"](scaled(root), m)
    o = passes.render_all(os.path.join(OUT, "ground"), rig, kinds=("shadow",))
    parts["ground"] = {"shadow": [os.path.basename(o["shadow"])], "frame_shift": [5.0 - 1.4, 0.73]}
    write(name, parts, {"bottom": round(drop, 3)})


# ---------------------------------------------------------------- capsula
def run_pod(name):
    os.makedirs(OUT, exist_ok=True)
    fr, sh = (5, 4), (0.0, 0.0)
    rig, root, m = scene(fr, sh, POD_H)
    parts, pw = {}, 420
    noz = [(0, 0, -0.02, 0.27)]

    def pose(tag, op, lg, hot=True):
        clear(root)
        e = scaled(root)
        R["pod_b"](e, m, op, lg)
        mr.mark_glow(0.25)
        lights = jet_light(e, noz, pw)
        c = mr.shot(tag, rig, sh)["color"]
        h = []
        if hot:
            with by_jets(rig, lights):
                h = mr.shot(tag + "_hot", rig, sh)["color"]
        return c, h

    c, h = pose("closed", 0, 0)
    parts["closed"], parts["closed_hot"] = ({"color": f, "frame_shift": list(sh)} for f in (c, h))
    icon.render(os.path.join(OUT, "icon.png"), rig)
    seq = {"opening": [(min(1, max(0, (k - 3) / 27)), 0) for k in range(34)],           # 0 chiusa, 33 aperta
           "landing": [(1, min(1, k / 11)) for k in range(13)]}                         # pannelli stesi, escono le zampe
    for tag, poses in seq.items():
        C, H, done = [], [], {}
        for k, p in enumerate(poses):
            if PREVIEW and k not in (0, 12, 17, 22, 33):
                continue
            if p not in done:
                done[p] = pose(f"{tag}{k:02d}", *p)
            C += done[p][0]
            H += done[p][1]
        parts[tag] = {"color": C, "frame_shift": list(sh)}
        parts[tag + "_hot"] = {"color": H, "frame_shift": list(sh)}
    # posata a terra: ultimo frame dell'atterraggio, con la sua ombra
    wide = (1.5, 0.5)
    rig, root, m = scene((9, 5), wide, POD_H)
    R["pod_b"](scaled(root), m, 1, 1)
    mr.mark_glow(0.25)
    o = passes.render_all(os.path.join(OUT, "landed"), rig, kinds=("color", "shadow"))
    parts["landed"] = {k: [os.path.basename(v)] for k, v in o.items()}
    parts["landed"]["frame_shift"] = list(wide)
    # smontata: richiude tutto e si corica verso ovest
    C, S, n = [], [], 18
    rig, root, m = scene((8, 5), (-0.5, 0.0), POD_H)
    for k in range(n):
        if PREVIEW and k not in (0, 8, 17):
            continue
        t = k / (n - 1)
        clear(root)
        fall = min(1.0, max(0.0, (t - 0.15) / 0.6)) ** 2
        bump = 0.07 * math.sin(PI * min(1, max(0, (t - 0.75) / 0.25)))                  # rimbalzo
        e = scaled(root, (-0.6 * K, 0, 0), (0, -PI / 2 * (fall - bump), 0))
        R["pod_b"](kit2.pivot(e, (0.6, 0, 0)), m, max(0, 1 - t / 0.5), max(0, 1 - t / 0.35))
        o = passes.render_all(os.path.join(OUT, f"fall{k:02d}"), rig, kinds=("color", "shadow"))
        C.append(os.path.basename(o["color"])); S.append(os.path.basename(o["shadow"]))
    parts["fall"] = {"color": C, "shadow": S, "frame_shift": [-0.5, 0.0]}
    parts["wreck"] = {"color": C[-1:], "shadow": S[-1:], "frame_shift": [-0.5, 0.0]}
    # ombra in volo, orizzontale come quella del razzo
    rig, root, m = scene((9, 4), (1.5, 0.5), POD_H, sun_azimuth=0.0, sun_elevation=45.0)
    R["pod_b"](scaled(root), m, 0, 0)
    o = passes.render_all(os.path.join(OUT, "ground"), rig, kinds=("shadow",))
    parts["ground"] = {"shadow": [os.path.basename(o["shadow"])], "frame_shift": [1.5, 0.5]}
    # getto: acceso (ciclo) e in accensione (frame 9 = pieno, come chiedono le processioni)
    s45 = math.sqrt(0.5)
    y0 = (POD_H / 2 + 0.02 * K) * s45 + 0.27 * K * s45 * 0.75
    jet = lambda q: [(0.0, y0, 0.27 * K * (0.6 + 0.4 * q), 0.15 + 1.75 * q)]
    ffr, fsh = (2, 3), (0.0, y0 + 1.1)
    parts["jet"] = {"color": flames("jet", ffr, fsh, jet(1.0), 10), "frame_shift": list(fsh)}
    ign = []
    for k in range(10):
        ign += [flames(f"ign{k}", ffr, fsh, jet((k / 9) ** 0.8), 1, power=0.35 + 0.65 * k / 9)[0]]
    parts["ignition"] = {"color": ign, "frame_shift": list(fsh)}
    write(name, parts, {"pod_base": round(y0, 3)})


SPECS = {
    "rocket-silo-rocket": dict(run=run_rocket),
    "cargo-pod": dict(run=run_pod),
}
