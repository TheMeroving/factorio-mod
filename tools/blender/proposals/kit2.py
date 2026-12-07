"""Componenti aggiunti per il lotto 2: tornio, tubi corrugati, bracci, tamburi forati, vetro, rame, luci."""
from kit import *  # noqa: F401,F403
import bmesh
from mathutils import Vector


def emit(name, hexc, strength=3.0):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    col = (*style.srgb_to_linear(hexc), 1)
    b.inputs["Base Color"].default_value = col
    b.inputs["Emission Color"].default_value = col
    b.inputs["Emission Strength"].default_value = strength
    return mat


def more(m):
    """Materiali in piu: rame, vetro trasparente, grafite, luci verde e ciano, strisce larghe."""
    m["copper"] = rich("m_copper", "#b9703f", 1.0, 0.34, seams=False, edge=0.35, cavity=0.6)
    m["graph"] = rich("m_graph", "#33353a", 0.5, 0.5, seams=False, edge=0.3, cavity=0.5)
    m["green"] = emit("e_green", "#5dff4a", 2.2)
    m["cyan"] = emit("e_cyan", "#4fd8ff", 2.2)
    m["red"] = emit("e_red", "#ff3524", 2.5)
    m["warm"] = emit("e_warm", "#ffe9b8", 2.6)
    hb = bpy.data.materials.get("hazard_big")
    if not hb:                                                                       # style.hazard e in cache: copia con strisce larghe
        hb = m["hz"].copy(); hb.name = "hazard_big"
        for nd in hb.node_tree.nodes:
            if nd.type == "MATH" and nd.operation == "DIVIDE":
                nd.inputs[1].default_value = 0.5
    m["hzb"] = hb
    vd = bpy.data.materials.get("void")
    if not vd:
        vd = bpy.data.materials.new("void"); vd.use_nodes = True
        q = vd.node_tree.nodes["Principled BSDF"]
        q.inputs["Base Color"].default_value = (0.002, 0.002, 0.003, 1); q.inputs["Roughness"].default_value = 1; q.inputs["Specular IOR Level"].default_value = 0
    m["void"] = vd
    g = bpy.data.materials.get("clear")
    if not g:
        g = bpy.data.materials.new("clear"); g.use_nodes = True
        nt = g.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.25, 0.42, 0.5, 1)
        b.inputs["Metallic"].default_value = 0.6; b.inputs["Roughness"].default_value = 0.08
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        mx.inputs[0].default_value = 0.34
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(b.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m["clear"] = g
    return m


def mesh_obj(name, v, f, mat, root, smooth=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if smooth:
        me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = root
    return o


def lathe(name, prof, c, mat, root, v=64, closed=False, a0=0.0, a1=2 * PI, phase=0.0):
    """Solido di rivoluzione da un profilo (r, z); closed = profilo ad anello (corpo cavo)."""
    full = abs(a1 - a0 - 2 * PI) < 1e-6
    n = v if full else v + 1
    vs, fs = [], []
    k = len(prof)
    for i in range(n):
        a = a0 + (a1 - a0) * i / v + phase
        for r, z in prof:
            vs.append((c[0] + math.cos(a) * r, c[1] + math.sin(a) * r, c[2] + z))
    for i in range(v if full else v):
        j = (i + 1) % n
        for q in range(k if closed else k - 1):
            p = (q + 1) % k
            fs.append((i * k + q, j * k + q, j * k + p, i * k + p))
    if not full and closed:
        fs += [tuple(range(k)), tuple(range((n - 1) * k, n * k))]
    return mesh_obj(name, vs, fs, mat, root, smooth=32 if v > 12 else None)


def tube_wall(name, c, r0, r1, h, mat, root, v=64, phase=0.0):
    """Parete ad anello (cava) fra r0 e r1."""
    return lathe(name, [(r0, 0), (r1, 0), (r1, h - 0.03), (r1 - 0.03, h), (r0 + 0.03, h), (r0, h - 0.03)], c, mat, root, v, closed=True, phase=phase)


def prism(name, pts, w, mat, par, loc=(0, 0, 0)):
    """Solido estruso lungo Y (larghezza w) da un profilo (x, z)."""
    n = len(pts); X, Y, Zz = loc
    v = [(X + x, Y - w / 2, Zz + z) for x, z in pts] + [(X + x, Y + w / 2, Zz + z) for x, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    return mesh_obj(name, v, f, mat, par)


def prism_x(name, pts, w, mat, par, loc=(0, 0, 0)):
    """Solido estruso lungo X da un profilo (y, z)."""
    n = len(pts); X, Y, Zz = loc
    v = [(X - w / 2, Y + y, Zz + z) for y, z in pts] + [(X + w / 2, Y + y, Zz + z) for y, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    return mesh_obj(name, v, f, mat, par)


def rpath(pts, bend, step=0.05):
    """Punti equidistanti lungo una spezzata con gomiti arrotondati."""
    P = [Vector(p) for p in pts]; path = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        d1, d2 = (b - a).normalized(), (c - b).normalized()
        rr = min(bend, (b - a).length / 2, (c - b).length / 2)
        p0, p1 = b - d1 * rr, b + d2 * rr
        path += [(1 - u) ** 2 * p0 + 2 * (1 - u) * u * b + u * u * p1 for u in [t / 10 for t in range(11)]]
    path.append(P[-1])
    out, acc = [], 0.0
    for a, b in zip(path, path[1:]):
        L = (b - a).length
        if L < 1e-6:
            continue
        d = (b - a) / L; t = step - acc
        while t <= L:
            out.append((a + d * t, d)); t += step
        acc = (acc + L) % step
    return out


def hose(name, pts, r, m, root, bend=0.3, mat=None, step=None):
    """Tubo corrugato: anima e anelli fitti, flange agli estremi."""
    mat = mat or m["graph"]
    pipe_round(name, pts, r * 0.86, m, root, bend=bend, mat=mat)
    st = step or r * 0.55
    for k, (p, d) in enumerate(rpath(pts, bend, st)):
        tube(f"{name}_c{k}", tuple(p - d * st * 0.28), tuple(p + d * st * 0.28), r, mat, root, v=18)


def arm(name, base, yaw, pts, m, root, k=1.0, mat=None):
    """Braccio robotico: base girevole, giunti d'acciaio, bracci verniciati, pistoni cromati, pinza.
    pts = [(distanza, quota)] nel piano del braccio."""
    mat = mat or m["orange"]
    u = Vector((math.cos(yaw), math.sin(yaw), 0)); w = Vector((-u.y, u.x, 0)); B = Vector(base)
    ring(name + "_b0", (B.x, B.y, B.z + 0.06 * k), 0.34 * k, 0.12 * k, m["iron"], root)
    bolts_ring(name + "_bb", (B.x, B.y, B.z + 0.13 * k), 0.29 * k, 10, m, root, size=0.045 * k)
    ring(name + "_b1", (B.x, B.y, B.z + 0.2 * k), 0.24 * k, 0.18 * k, mat, root)
    P = [B + u * d * k + Vector((0, 0, z * k)) for d, z in pts]
    for i, p in enumerate(P):
        r = (0.15 - 0.03 * i) * k
        tube(f"{name}_j{i}", tuple(p - w * r * 1.5), tuple(p + w * r * 1.5), r, m["plain"], root)
        tube(f"{name}_jc{i}", tuple(p - w * r * 1.7), tuple(p + w * r * 1.7), r * 0.5, m["iron"], root)
        if i:
            a = P[i - 1]; d = (p - a).normalized(); th = (0.11 - 0.02 * i) * k
            for s in (-1, 1):
                tube(f"{name}_l{i}{s}", tuple(a + w * s * th * 0.8), tuple(p + w * s * th * 0.8), th * 0.8, mat, root, v=8)
            n = d.cross(w)
            n = n if n.z > 0 else -n
            tube(f"{name}_h{i}", tuple(a + n * th * 1.6 + d * 0.06 * k), tuple(a.lerp(p, 0.6) + n * th * 1.4), th * 0.45, m["graph"], root, v=12)
            tube(f"{name}_p{i}", tuple(a.lerp(p, 0.55) + n * th * 1.4), tuple(a.lerp(p, 0.92) + n * th * 1.1), th * 0.28, m["chrome"], root, v=12)
    e = P[-1]
    ec.box(name + "_g", (0.18 * k,) * 3, tuple(e + Vector((0, 0, -0.12 * k))), m["iron"], root, 0.02)
    for s in (-1, 1):
        tube(f"{name}_f{s}", tuple(e + w * s * 0.08 * k + Vector((0, 0, -0.18 * k))), tuple(e + w * s * 0.05 * k + Vector((0, 0, -0.42 * k))), 0.03 * k, m["chrome"], root, v=8)


def perforated(name, x, y, z0, r, h, m, root, rows=3, n=22, mat=None, hole=0.045):
    """Cestello forato: mantello e fori scuri sulla meta visibile."""
    lathe(name, [(0, 0), (r, 0), (r, h - 0.05), (r - 0.05, h), (0, h)], (x, y, z0), mat or m["satin"], root)
    for j in range(rows):
        zz = z0 + h * (j + 0.7) / (rows + 0.4)
        for i in range(n):
            a = PI + PI * (i + (0.5 if j % 2 else 0)) / n
            d = Vector((math.cos(a), math.sin(a), 0)); p = Vector((x, y, zz)) + d * r
            tube(f"{name}_h{j}_{i}", tuple(p - d * 0.02), tuple(p + d * 0.004), hole, m["black"], root, v=10)


def mouth(name, x, y, z, w, h, m, root, bars=4, glow=None, round_=True):
    """Bocca del forno sul fronte: cornice bullonata, brace, sbarre."""
    ec.box(name + "_f", (w + 0.16, 0.12, h + 0.16), (x, y, z), m["iron"], root, 0.05 if round_ else 0.01)
    ec.box(name + "_f2", (w + 0.06, 0.05, h + 0.06), (x, y - 0.06, z), m["plain"], root, 0.02)
    ec.box(name + "_g", (w - 0.04, 0.03, h - 0.04), (x, y - 0.085, z), glow or m["glow"], root, 0.003)
    for k in range(bars):
        ec.box(f"{name}_b{k}", (0.04, 0.04, h), (x - w / 2 + (k + 0.5) * w / bars, y - 0.105, z), m["graph"], root, 0.006)
    for sz in (-1, 1):
        rivets(f"{name}_r{sz}", (x - w / 2 - 0.05, y - 0.07, z + sz * (h / 2 + 0.055)), (x + w / 2 + 0.05, y - 0.07, z + sz * (h / 2 + 0.055)), int(w / 0.09), m, root, 0.035)


def module_slot(name, x, y, z, m, root, led=None):
    """Culla per modulo del trasmettitore: telaio di ferro, scheda bianca con spie."""
    ec.box(name, (0.52, 0.46, 0.3), (x, y, z + 0.15), m["iron"], root, 0.03)
    ec.box(name + "_c", (0.36, 0.3, 0.14), (x, y, z + 0.34), m["white"], root, 0.02)
    ec.box(name + "_s", (0.36, 0.06, 0.145), (x, y - 0.05, z + 0.343), m["orange"], root, 0.004)
    for s in (-1, 1):
        ec.box(f"{name}_k{s}", (0.05, 0.38, 0.2), (x + s * 0.21, y, z + 0.36), m["chrome"], root, 0.01)
        ec.box(f"{name}_l{s}", (0.06, 0.05, 0.02), (x + s * 0.08, y + 0.08, z + 0.42), led or m["green"], root, 0.003)


def dish(name, par, r, depth, m, mat=None, ribs=12):
    """Parabola con asse +Z locale: guscio, bordo, nervature sul retro, illuminatore su tre aste."""
    N = 10
    prof = [(r * i / N, depth * (i / N) ** 2) for i in range(N + 1)]
    lathe(name, prof + [(r * i / N, depth * (i / N) ** 2 - 0.04) for i in range(N, -1, -1)], (0, 0, 0), mat or m["alu"], par)
    torus(name + "_e", r, 0.035, (0, 0, depth), m["orange"], par)
    for t in (0.35, 0.68):
        torus(f"{name}_t{t}", r * t, 0.012, (0, 0, depth * t * t + 0.012), m["iron"], par)
    for k in range(ribs):
        a = 2 * PI * k / ribs
        for i in range(2, N):
            p, q = prof[i], prof[i + 1]
            tube(f"{name}_r{k}{i}", (math.cos(a) * p[0], math.sin(a) * p[0], p[1] + 0.008), (math.cos(a) * q[0], math.sin(a) * q[0], q[1] + 0.008), 0.01, m["iron"], par, v=6)
            tube(f"{name}_q{k}{i}", (math.cos(a) * p[0], math.sin(a) * p[0], p[1] - 0.06), (math.cos(a) * q[0], math.sin(a) * q[0], q[1] - 0.06), 0.03, m["iron"], par, v=6)
    fz = r * 0.8
    for k in range(3):
        a = 2 * PI * k / 3 + PI / 2
        tube(f"{name}_s{k}", (math.cos(a) * r * 0.8, math.sin(a) * r * 0.8, depth * 0.64), (0, 0, fz), 0.018, m["chrome"], par, v=8)
    ring(name + "_fd", (0, 0, fz), 0.09, 0.16, m["white"], par, v=20)
    ring(name + "_fo", (0, 0, fz - 0.09), 0.06, 0.06, m["orange"], par, v=20)
    ring(name + "_hb", (0, 0, 0.03), r * 0.16, 0.05, m["iron"], par, v=28)


def pivot(root, loc, rot=(0, 0, 0)):
    bpy.ops.object.empty_add(location=loc)
    e = bpy.context.active_object; e.parent = root; e.rotation_euler = rot
    return e


def seg(i, n, r, x=0.0, y=0.0, ph=0.0):
    a = 2 * PI * i / n + ph
    return x + math.cos(a) * r, y + math.sin(a) * r, a


def start(root, m, w, h, hz=True):
    more(m); deck(root, m, w, h)
    return span(h)


# ---------------------------------------------------------------- riempimento del basamento
def dress(root, m, w, h):
    """Pavimento tecnico: condotti lungo i fianchi con staffe, grigliati e pozzetti davanti e dietro."""
    f, c, b = span(h)
    for s in (-1, 1):
        for k, mt in enumerate(("copper", "pipe")):
            x = s * (w / 2 - 0.2 - 0.085 * k)
            tube(f"dp{s}{k}", (x, f + 0.32, 0.11), (x, b - 0.3, 0.11), 0.032, m[mt], root, v=10)
        n = int((b - f) / 0.6)
        for j in range(n):
            ec.box(f"dc{s}{j}", (0.2, 0.06, 0.07), (s * (w / 2 - 0.24), f + 0.5 + j * (b - f - 0.9) / max(1, n - 1), 0.12), m["plain"], root, 0.01)
    nx = int(w / 0.5)
    for j, y in enumerate((f + 0.34, f + 0.78, b - 0.4)):
        for i in range(nx):
            x = -w / 2 + 0.42 + (i + 0.5) * (w - 0.84) / nx
            gw = (w - 0.84) / nx - 0.05
            ec.box(f"dg{j}{i}", (gw, 0.38, 0.03), (x, y, 0.07), m["iron"], root, 0.008)
            for q in range(5):
                ec.box(f"dq{j}{i}{q}", (gw - 0.08, 0.035, 0.02), (x, y - 0.14 + q * 0.07, 0.087), m["black"], root, 0)


def start(root, m, w, h, hz=True, clutter=True):
    more(m); deck(root, m, w, h)
    if clutter:
        dress(root, m, w, h)
    return span(h)


def cabinet(name, x, y, z, w, d, h, m, root, mat=None, lamp=True):
    """Quadro di comando, tetto d'acciaio con filo arancio sul fronte."""
    paneled_box(name, (w, d, h), (x, y, z + h / 2), m, root, cols=2, rows=1, mat=mat or m["white"], gap=0.03)
    f = y - d / 2
    hmi_panel(name + "_h", (x - w * 0.12, f - 0.015, z + h * 0.68), w * 0.42, h * 0.2, m, root)
    grille(name + "_g", (x, f - 0.01, z + h * 0.26), w * 0.62, h * 0.24, m, root, slats=3)
    ec.box(name + "_hd", (0.03, 0.04, h * 0.2), (x + w * 0.34, f - 0.03, z + h * 0.6), m["chrome"], root, 0.005)
    ec.box(name + "_tp", (w + 0.06, d + 0.06, 0.05), (x, y, z + h + 0.025), m["plain"], root, 0.012)
    ec.box(name + "_to", (w + 0.07, 0.07, 0.055), (x, f, z + h + 0.025), m["orange"], root, 0.008)
    grille(name + "_tg", (x - w * 0.16, y + 0.03, z + h + 0.06), w * 0.5, d * 0.55, m, root, face="U", slats=3)
    if lamp:
        status_lamp(name + "_l", (x + w * 0.3, y, z + h + 0.04), m, root)


def skid(name, x, y, s, m, root, k=1.0, to=None):
    """Gruppo pompa con valvola e mandata verso la macchina (to = y di arrivo)."""
    t = pump_unit(name, x, y, 0.08, s, m, root, k=k)
    if to:
        pipe_round(name + "_d", [(t[0], y, t[2] - 0.05), (t[0], y, t[2] + 0.14), (t[0], to, t[2] + 0.14)], 0.06 * k, m, root, bend=0.12, mat=m["chrome"])
        wheel(name + "_w", (t[0], y + (to - y) * 0.5, t[2] + 0.16), m, root, r=0.09)


def manifold(name, x, y, w, m, root, n=4):
    """Collettore basso con n volantini."""
    tube(name, (x - w / 2, y, 0.24), (x + w / 2, y, 0.24), 0.075, m["pipe"], root)
    for s in (-1, 1):
        ring(f"{name}_e{s}", (x + s * w / 2, y, 0.24), 0.12, 0.05, m["iron"], root, "X", 24)
    for k in range(n):
        xx = x - w / 2 + (k + 0.5) * w / n
        ec.box(f"{name}_b{k}", (0.13, 0.17, 0.2), (xx, y, 0.22), m["orange"] if k % 2 else m["white"], root, 0.015)
        wheel(f"{name}_w{k}", (xx, y, 0.32), m, root, r=0.075)


def greeble(name, x0, x1, y0, y1, m, root, skip=None, seed=1, cell=0.46):
    """Impianti minuti a terra su una griglia: quadri, valvole, bombole, filtri, gomiti, scatole.
    skip(x, y) = True dove c'e gia qualcosa."""
    import random
    R_ = random.Random(seed)
    nx, ny = max(1, int((x1 - x0) / cell)), max(1, int((y1 - y0) / (cell * 1.15)))
    dx, dy = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (i + 0.5) * dx, y0 + (j + 0.5) * dy
            if skip and skip(x, y):
                continue
            n, t, w, d = f"{name}{i}_{j}", R_.random(), dx * 0.8, dy * 0.8
            ec.box(n + "p", (w, d, 0.05), (x, y, 0.09), m["iron"], root, 0.01)
            if t < 0.16:
                h = R_.uniform(0.2, 0.4)
                jbox(n, (x, y, 0.1 + h / 2), m, root, size=(w * 0.8, d * 0.6, h), mat=R_.choice((m["white"], m["satin"], m["alu"])))
                grille(n + "g", (x, y, 0.12 + h), w * 0.55, d * 0.4, m, root, face="U", slats=3)
            elif t < 0.3:
                for q in (-1, 0, 1):
                    cyl(f"{n}b{q}", w * 0.14, 0.34, (x + q * w * 0.31, y, 0.28), m["plain"], root, v=16)
                    ring(f"{n}c{q}", (x + q * w * 0.31, y, 0.42), w * 0.145, 0.05, m["orange"] if q else m["white"], root, v=16)
                    sphere(f"{n}d{q}", w * 0.13, (x + q * w * 0.31, y, 0.45), m["chrome"], root, sz=0.6)
            elif t < 0.46:
                pipe_round(n, [(x - w * 0.35, y - d * 0.35, 0.1), (x - w * 0.35, y - d * 0.35, 0.28), (x - w * 0.35, y + d * 0.3, 0.28), (x + w * 0.35, y + d * 0.3, 0.28), (x + w * 0.35, y + d * 0.3, 0.1)], 0.05, m, root, bend=0.09, mat=R_.choice((m["chrome"], m["copper"], m["pipe"])))
                valve(n + "v", (x + w * 0.2, y - d * 0.2, 0.2), m, root, r=0.09)
            elif t < 0.6:
                motor(n, (x, y, 0.26), w * 0.3, w * 0.7, m, root, "X", R_.choice((-1, 1)), mat=R_.choice((m["orange"], m["alu"], m["alu"])))
            elif t < 0.74:
                for q in range(4):
                    ec.box(f"{n}f{q}", (w * 0.9, 0.05, 0.22), (x, y - d * 0.33 + q * d * 0.22, 0.2), m["alu"], root, 0.008)
                tube(n + "t", (x - w * 0.46, y, 0.2), (x + w * 0.46, y, 0.2), 0.05, m["copper"], root, v=12)
            elif t < 0.86:
                ring(n, (x, y, 0.17), w * 0.42, 0.14, m["satin"], root, v=32); fan(n + "f", (x, y, 0.28), w * 0.33, m, root, blades=5)
            else:
                hatch(n, (x, y, 0.13), w * 0.4, m, root)
    for j in range(ny - 1):                                                         # condotti nelle corsie
        y = y0 + (j + 1) * dy
        a = None
        for i in range(nx + 1):
            x = x0 + (i + 0.5) * dx
            bad = i == nx or (skip and (skip(x, y) or skip(x, y - dy * 0.4) or skip(x, y + dy * 0.4)))
            if not bad and a is None:
                a = x - dx * 0.45
            if bad and a is not None:
                tube(f"{name}k{j}_{i}", (a, y, 0.12), (x - dx * 0.55, y, 0.12), 0.036, (m["copper"], m["pipe"], m["black"])[j % 3], root, v=10)
                a = None


def off(circles=(), rects=()):
    """Zone occupate: cerchi (x, y, r) e rettangoli (x0, x1, y0, y1)."""
    return lambda x, y: any((x - a) ** 2 + (y - b) ** 2 < r * r for a, b, r in circles) or any(p <= x <= q and s <= y <= t for p, q, s, t in rects)
