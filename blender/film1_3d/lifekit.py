"""Building blocks for living backgrounds (owner, 2026-11-30: no empty rooms or fields): things that move and details.
Everything is deterministic (seeded). Every block that could get in the way is registered in LIFE, so that clear_view()
can take it out of a shot where it would hide a character, the ball or sit in the camera."""
import math
import random
import bpy
from mathutils import Vector
import fod3d as k
import cast3d as c3
import kit3d as K
from fod3d import mat, box, ball, cyl, cone, hexrgb

LIFE = []            # (object, radius, centre height)
FP = None            # folder of the CC0 fantasy props (kit3d.FP)
_cache = {}
FPS = 30


def reset():
    LIFE.clear()
    _cache.clear()


def reg(o, r=0.5, h=0.7):
    LIFE.append((o, r, h))
    return o


def hide(o):
    for c in [o, *o.children_recursive]:
        c.hide_render = True


def keyl(o, path, frame, v, index=-1, linear=False):
    o.keyframe_insert(path, frame=frame, index=index) if v is None else None
    if v is not None:
        if index >= 0:
            getattr(o, path)[index] = v
            o.keyframe_insert(path, index=index, frame=frame)
        else:
            setattr(o, path, v)
            o.keyframe_insert(path, frame=frame)
    if linear:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def mesh(name, V, Fc, mats, smooth=False):
    """Fc: [(vertex ids, material index)]"""
    me = bpy.data.meshes.new(name)
    me.from_pydata(V, [], [f for f, _ in Fc])
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", [i for _, i in Fc])
    me.polygons.foreach_set("use_smooth", [smooth] * len(Fc))
    me.update()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def copy(o, name, loc, rz=0.0, s=1.0):
    n = o.copy()
    n.animation_data_clear()                  # a copy shares its source's action otherwise
    n.name = name
    bpy.context.scene.collection.objects.link(n)
    n.location, n.rotation_euler = loc, (0, 0, rz)
    n.scale = (s, s, s)
    n.hide_render = False
    return n


def cbox(V, Fc, c, s, mi, rot=0.0):
    """Append a box to a mesh under construction."""
    b = len(V)
    ca, sa = math.cos(rot), math.sin(rot)
    for dx in (-1, 1):
        for dy in (-1, 1):
            for dz in (-1, 1):
                x, y = dx * s[0] / 2, dy * s[1] / 2
                V.append((c[0] + x * ca - y * sa, c[1] + x * sa + y * ca, c[2] + dz * s[2] / 2))
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        Fc.append((tuple(b + i for i in f), mi))


# ------------------------------------------------------------------ kit props
def prop(name, loc, rz=0.0, s=0.72, r=0.5):
    """A CC0 fantasy prop; None when the kit is not on this machine."""
    if not K.props_available():
        return None
    o = K.place(name, loc, rz, scale=s)
    b = [Vector(v) for v in o.bound_box]
    o.location.z = loc[2] - min(v.z for v in b) * s          # stands on loc
    if r:
        reg(o, r, 0.5)
    return o


# ------------------------------------------------------------------ fire, light, air
def flicker_light(L, F, rnd, amt=0.18):
    e = L.energy
    for f in range(1, F + 1, 4):
        L.energy = e * (1 + rnd.uniform(-amt, amt))
        L.keyframe_insert("energy", frame=f)


def flicker_all(F, rnd):
    """Every candle, torch and lamp in the set breathes."""
    n = 0
    for o in list(bpy.data.objects):
        if o.type == "MESH" and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("flame"):
            s = tuple(o.scale)
            for f in range(1 + n % 3, F + 1, 3):
                a = rnd.uniform(0.85, 1.15)
                o.scale = (s[0] * (2 - a), s[1] * (2 - a), s[2] * a)
                o.keyframe_insert("scale", frame=f)
            n += 1
        elif o.type == "LIGHT" and o.data.type == "POINT":
            flicker_light(o.data, F, rnd, 0.12)


def fire(loc, F, rnd, w=0.5, light=80):
    x, y, z = loc
    logm = mat("firelog", "#3a2416", noise=0.2, nscale=8)
    for i in range(4):
        cyl(f"log{x}{i}", 0.05 * w * 2, w * 1.3, (x + rnd.uniform(-0.1, 0.1), y + (i - 1.5) * 0.06, z + 0.06 + 0.05 * (i % 2)), logm,
            rot=(0, math.pi / 2, rnd.uniform(-0.4, 0.4)), verts=8)
    cols = [mat("fl_o", "#ff6a1a", 0.5, emit=5), mat("fl_y", "#ffb63a", 0.5, emit=7), mat("fl_w", "#ffe9a0", 0.5, emit=8)]
    for i in range(9):
        m = i % 3
        h = w * (0.95 - 0.22 * m) * rnd.uniform(0.7, 1.1)
        o = cone(f"tongue{x}{i}", w * (0.2 - 0.04 * m), h, (x + rnd.uniform(-0.38, 0.38) * w, y + rnd.uniform(-0.1, 0.1) - 0.03 * m, z + 0.08), cols[m], verts=10)
        for v in o.data.vertices:
            v.co.z += h / 2
        for f in range(1 + i % 3, F + 1, 3):
            o.scale = (rnd.uniform(0.8, 1.1), rnd.uniform(0.8, 1.1), rnd.uniform(0.6, 1.25))
            o.rotation_euler = (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.2, 0.2), 0)
            o.keyframe_insert("scale", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    for i in range(8):           # embers
        o = ball(f"ember{x}{i}", 0.009, loc, cols[1], seg=6)
        _loop_rise(o, F, rnd, (x, y, z + 0.1), (0.25 * w, 0.06, 1.0 * w + 0.4), 45)
    L = bpy.data.lights.new("firelight", "POINT")
    L.energy, L.color, L.shadow_soft_size = light * 0.18, (1, 0.62, 0.36), 0.3
    lo = bpy.data.objects.new("firelight", L)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (x, y - 0.5, z + 0.5)
    flicker_light(L, F, rnd, 0.25)
    lo.location = (x, y - 0.9, z + 0.9)


def _loop_rise(o, F, rnd, base, d, period, grow=None):
    f = -rnd.randrange(period)
    while f < F:
        x, y = base[0] + rnd.uniform(-1, 1) * d[0] * 0.3, base[1] + rnd.uniform(-1, 1) * d[1] * 0.3
        for u in (0, 0.5, 1):
            o.location = (x + d[0] * u * rnd.uniform(-1, 1), y + d[1] * u * rnd.uniform(-1, 1), base[2] + d[2] * u)
            s = (math.sin(math.pi * max(0.02, min(0.98, u * 0.95 + 0.03))) * (1 + (grow or 0) * u))
            o.scale = (s, s, s)
            q = f + int(period * u) - (1 if u == 1 else 0)
            o.keyframe_insert("location", frame=q)
            o.keyframe_insert("scale", frame=q)
        f += period


def smoke(loc, F, rnd, size=0.4, height=4.0, n=6, col="#d8d2c8", drift=1.0, period=120):
    m = mat("smoke" + col, col, 1.0, emit=0.12)
    n = max(12, int(height / size * 1.1))        # enough puffs to make one plume
    for i in range(n):
        o = ball(f"smoke{loc[0]:.1f}{loc[1]:.1f}{i}", size, loc, m, seg=12)
        f = -int(period * i / n) - rnd.randrange(max(2, period // n))
        jx, jy, js = rnd.uniform(-0.75, 0.75) * size, rnd.uniform(-0.6, 0.6) * size, rnd.uniform(0.7, 1.35)
        while f < F:
            for u in (0, 0.25, 0.6, 1.0):
                o.location = (loc[0] + drift * u * u * height * 0.3 + jx * min(1, 2 * u), loc[1] + jy * min(1, 2 * u), loc[2] + height * u)
                s = {0: 0.0, 0.25: 0.75, 0.6: 1.1, 1.0: 0.0}[u]
                s *= js
                o.scale = (s * (1 + 0.15 * (i % 3)), s, s * 0.95)
                q = f + int(period * u) - (1 if u == 1 else 0)
                o.keyframe_insert("location", frame=q)
                o.keyframe_insert("scale", frame=q)
            f += period


def floaters(name, F, rnd, n, lo, hi, size, m, fall, period, spin=True, shape="quad"):
    """Dust, snow, petals, leaves, confetti: small things drifting in a box. fall < 0 = sinking."""
    if shape == "quad":
        src = mesh(name, [(-size, 0, -size * 0.6), (size, 0, -size * 0.6), (size, 0.2 * size, size * 0.6), (-size, 0.2 * size, size * 0.6)], [((0, 1, 2, 3), 0)], [m])
    else:
        src = ball(name, size, (0, 0, 0), m, seg=8)
    H = hi[2] - lo[2]
    for i in range(n):
        o = src if i == 0 else copy(src, f"{name}{i}", (0, 0, 0))
        x, y = rnd.uniform(lo[0], hi[0]), rnd.uniform(lo[1], hi[1])
        ph = rnd.random()
        f = -int(period * ph)
        while f < F:
            for u, sz in ((0, 0.0), (0.05, 1.0), (0.94, 1.0), (1, 0.0)):       # vanish at the loop point (a jump became a streak)
                o.scale = (sz, sz, sz)
                o.keyframe_insert("scale", frame=f + int(period * u) - (2 if u == 1 else 0))
            for u in (0, 0.33, 0.66, 1):
                z = (hi[2] + (hi[2] - lo[2]) * -u) if fall < 0 else lo[2] + H * u
                o.location = (x + 0.25 * math.sin(u * 7 + i), y + 0.2 * math.cos(u * 5 + i), z)
                if spin:
                    o.rotation_euler = (u * 5 + i, u * 3, u * 4 + i)
                    o.keyframe_insert("rotation_euler", frame=f + int(period * u) - (1 if u == 1 else 0))
                o.keyframe_insert("location", frame=f + int(period * u) - (1 if u == 1 else 0))
            f += period
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def motes(F, rnd, lo, hi, n=45):
    floaters("mote", F, rnd, n, (lo[0], max(lo[1], 1.6), lo[2]), hi, 0.0042, mat("mote", "#ffe9b8", 0.8, emit=1.2), -1, 330, False, "ball")


# ------------------------------------------------------------------ cloth
def waving(name, w, h, loc, m, F, rnd, rot=(0, 0, 0), pin="left", amp=0.12):
    """A cloth of w x h in its local XZ plane that waves in the wind. pin: 'left' (flag on a pole) or 'top' (banner)."""
    nx, nz = 14, 10
    V = [(i / nx * w, 0, j / nz * h) for i in range(nx + 1) for j in range(nz + 1)]
    Fc = [((i * (nz + 1) + j, (i + 1) * (nz + 1) + j, (i + 1) * (nz + 1) + j + 1, i * (nz + 1) + j + 1), 0) for i in range(nx) for j in range(nz)]
    o = mesh(name, V, Fc, [m], True)
    o.location, o.rotation_euler = loc, rot
    # shape keys: two phases of a travelling wave, blended by drivers-free keyframes
    o.shape_key_add(name="Basis")
    ph = rnd.uniform(0, math.tau)
    ks = []
    for q in range(2):
        kb = o.shape_key_add(name=f"w{q}")
        for i, v in enumerate(V):
            u = v[0] / w if pin == "left" else 1 - v[2] / h
            a = amp * u * math.sin(5.5 * u + (1.2 * v[2] / h if pin == "left" else 1.5 * v[0] / w) + q * math.pi / 2 + ph)
            kb.data[i].co = (v[0], a, v[2])
        ks.append(kb)
    for f in range(1, F + 6, 5):
        t = f / FPS * (4.2 if pin == "left" else 2.2)
        for q, kb in enumerate(ks):
            kb.slider_min = -1
            kb.value = math.sin(t + q * math.pi / 2)
            kb.keyframe_insert("value", frame=f)
    return o


def wave_boxes(prefixes, F, rnd, pin="left"):
    """Replace stiff flag/banner boxes of a set by waving cloth of the same size and colour."""
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not any(o.name.startswith(p) for p in prefixes) or o.hide_render:
            continue
        d = o.dimensions
        l = o.matrix_world.translation
        m = o.data.materials[0]
        hide(o)
        if d.x >= d.y:
            waving(o.name + "_w", d.x, d.z, (l.x - d.x / 2, l.y - 0.02, l.z - d.z / 2), m, F, rnd, pin=pin, amp=0.1 * max(d.x, 0.8))
        else:
            waving(o.name + "_w", d.y, d.z, (l.x, l.y - d.y / 2, l.z - d.z / 2), m, F, rnd, rot=(0, 0, math.pi / 2), pin=pin, amp=0.1 * max(d.y, 0.8))


def flagpole(loc, h, m, F, rnd, w=1.2, fh=0.8):
    cyl(f"fpole{loc[0]:.1f}{loc[1]:.1f}", 0.035, h, (loc[0], loc[1], loc[2] + h / 2), mat("polewood", "#5a3a22"), verts=8)
    waving(f"pflag{loc[0]:.1f}{loc[1]:.1f}", w, fh, (loc[0] + 0.03, loc[1], loc[2] + h - fh), m, F, rnd, amp=0.14 * w)


# ------------------------------------------------------------------ indoors
def lattice(prefix, F, strength=0.75, n=(2, 3)):
    """Glazing bars and a softer sky on the flat white windows of a room."""
    bar = mat("glazing", "#3a2a1c", 0.6)
    for o in list(bpy.data.objects):
        if o.type != "MESH" or not o.name.startswith(prefix) or o.name.startswith(prefix + "f") or not o.data.materials:
            continue
        d, l = o.dimensions, o.matrix_world.translation.copy()
        if d.z < 0.6 or d.x < 0.4:
            continue
        for i in range(n[0] + 1):
            box(f"lv{o.name}{i}", (0.045, 0.06, d.z), (l.x - d.x / 2 + d.x * i / n[0], l.y - 0.07, l.z), bar)
        for j in range(n[1] + 1):
            box(f"lh{o.name}{j}", (d.x, 0.06, 0.045), (l.x, l.y - 0.07, l.z - d.z / 2 + d.z * j / n[1]), bar)
        b = o.data.materials[0].node_tree.nodes.get("Principled BSDF")
        if b and b.inputs["Emission Strength"].default_value > strength:
            b.inputs["Emission Strength"].default_value = strength


def curtains(x, y, z, w, h, col, F, rnd):
    m = mat("curtain" + col, col, 0.9, noise=0.1, nscale=6)
    for s in (-1, 1):
        waving(f"curt{x}{s}", 0.42, h, (x + s * (w / 2 + 0.1) - 0.21, y, z - h / 2), m, F, rnd, pin="top", amp=0.06)
    cyl(f"rod{x}{z}", 0.025, w + 1.1, (x, y, z + h / 2 + 0.03), mat("brass", "#c8963a", 0.3), rot=(0, math.pi / 2, 0), verts=8)


def books(x0, x1, y, zs, rnd, d=0.24, hmax=0.34):
    """Rows of individual books (one mesh)."""
    cols = ("#6a2a22", "#2a3a5a", "#3a4a2a", "#7a5a2a", "#4a2a3a", "#8a6a4a", "#2a4a4a", "#a88a4a")
    ms = [mat(f"bk{i}", c, 0.7) for i, c in enumerate(cols)] + [mat("bkgold", "#c8a24a", 0.4)]
    V, Fc = [], []
    for z in zs:
        x = x0
        while x < x1:
            if rnd.random() < 0.06:
                x += rnd.uniform(0.08, 0.25)
                continue
            w, h = rnd.uniform(0.035, 0.085), hmax * rnd.uniform(0.68, 1.0)
            dd = d * rnd.uniform(0.75, 1)
            cbox(V, Fc, (x + w / 2, y + (d - dd) / 2, z + h / 2), (w * 0.94, dd, h), rnd.randrange(8))
            if rnd.random() < 0.6:
                for q in (0.2, 0.78):
                    cbox(V, Fc, (x + w / 2, y + (d - dd) / 2 - 0.003, z + h * q), (w * 0.96, dd, 0.012), 8)
            x += w + 0.002
    return mesh(f"books{x0:.1f}{y:.1f}{zs[0]:.1f}", V, Fc, ms)


def bookcase(x, y, w, h, rnd, n=4, depth=0.36):
    """Back on y, opens towards -y."""
    m = mat("casewood", "#4a2e1a", 0.7, noise=0.15, nscale=6)
    box(f"bc_back{x}", (w, 0.04, h), (x, y, h / 2), m)
    for s in (-1, 1):
        box(f"bc_s{x}{s}", (0.06, depth, h), (x + s * w / 2, y - depth / 2, h / 2), m)
    step = (h - 0.14) / n
    for i in range(n + 1):
        box(f"bc_sh{x}{i}", (w, depth, 0.045), (x, y - depth / 2, 0.06 + i * step), m)
    box(f"bc_top{x}", (w + 0.14, depth + 0.06, 0.08), (x, y - depth / 2, h + 0.02), m)
    books(x - w / 2 + 0.05, x + w / 2 - 0.05, y - depth / 2 + 0.02, [0.085 + i * step for i in range(n)], rnd, hmax=step * 0.82)


def rug(x, y, w, d, c1, c2):
    box(f"rug{x}{y}", (w, d, 0.015), (x, y, 0.012), mat("rug" + c1, c1, 0.95, noise=0.12, nscale=20))
    box(f"rugi{x}{y}", (w - 0.3, d - 0.3, 0.017), (x, y, 0.013), mat("rug" + c2, c2, 0.95, noise=0.12, nscale=20))
    box(f"rugc{x}{y}", (w - 0.6, d - 0.6, 0.019), (x, y, 0.014), mat("rug" + c1, c1, 0.95, noise=0.12, nscale=20))
    V, Fc = [], []
    for i in range(int(w / 0.06)):
        for s in (-1, 1):
            cbox(V, Fc, (x - w / 2 + 0.03 + i * 0.06, y + s * (d / 2 + 0.04), 0.008), (0.02, 0.09, 0.008), 0)
    mesh(f"rugf{x}{y}", V, Fc, [mat("fringe", "#e8d8b0", 0.9)])


def painting(x, y, z, w, h, kind, rot=0.0):
    """A framed picture on the back wall (faces -y): 'land', 'ship' or 'map'."""
    box(f"pf{x}{z}", (w + 0.16, 0.06, h + 0.16), (x, y, z), mat("gilt", "#b8893a", 0.35))
    box(f"pc{x}{z}", (w, 0.065, h), (x, y - 0.003, z), mat("pc" + kind, {"land": "#a8c4d8", "ship": "#b8c8d0", "map": "#e2cf9c"}[kind], 0.8))
    yy = y - 0.04
    if kind == "land":
        ball(f"ph1{x}{z}", w * 0.4, (x - w * 0.15, yy + 0.02, z - h * 0.45), mat("phill", "#6a8a4a", 0.8), scale=(0.75, 0.04, 0.55))
        box(f"pg{x}{z}", (w, 0.008, h * 0.25), (x, yy, z - h * 0.375), mat("phill2", "#8aa05a", 0.8))
        cone(f"pt{x}{z}", w * 0.07, h * 0.4, (x + w * 0.25, yy, z - h * 0.08), mat("ptree", "#3a5a2a", 0.8), verts=6)
    elif kind == "ship":
        box(f"ps{x}{z}", (w, 0.008, h * 0.3), (x, yy, z - h * 0.35), mat("psea", "#3a6a8a", 0.6))
        box(f"pb{x}{z}", (w * 0.4, 0.012, h * 0.1), (x, yy, z - h * 0.17), mat("pboat", "#4a2e1a", 0.7))
        box(f"psl{x}{z}", (w * 0.22, 0.01, h * 0.36), (x + w * 0.02, yy, z + h * 0.08), mat("psail", "#f0e8d4", 0.8))
    else:
        for i, (dx, dz, sx, sz) in enumerate(((-0.22, 0.1, 0.2, 0.2), (-0.15, -0.2, 0.12, 0.2), (0.12, 0.12, 0.28, 0.22), (0.1, -0.18, 0.14, 0.18), (0.34, -0.2, 0.08, 0.08))):
            ball(f"pl{x}{z}{i}", 1, (x + dx * w, yy + 0.02, z + dz * h), mat("pland", "#8a9a5a", 0.8), scale=(sx * w * 0.5, 0.012, sz * h * 0.7), seg=12)


def clock(x, y, F):
    """Tall case clock with a swinging pendulum (faces -y)."""
    m = mat("clockwood", "#5a321a", 0.5, noise=0.1, nscale=5)
    box(f"ck{x}", (0.46, 0.3, 0.5), (x, y, 0.25), m, bevel=0.02)
    box(f"ck2{x}", (0.36, 0.26, 0.95), (x, y, 0.95), m)
    box(f"ck3{x}", (0.48, 0.3, 0.5), (x, y, 1.68), m, bevel=0.02)
    cone(f"ck4{x}", 0.36, 0.24, (x, y, 2.04), m, verts=4, rot=(0, 0, math.pi / 4))
    box(f"ckg{x}", (0.24, 0.02, 0.78), (x, y - 0.13, 0.95), mat("ckdark", "#1c1008", 0.4))
    cyl(f"ckf{x}", 0.18, 0.02, (x, y - 0.155, 1.68), mat("ckface", "#f4ecd8", 0.5), rot=(math.pi / 2, 0, 0), verts=32)
    for a, l in ((0.9, 0.09), (-0.5, 0.14)):
        o = box(f"ckh{x}{a}", (0.014, 0.01, l), (x + math.sin(a) * l / 2, y - 0.17, 1.68 + math.cos(a) * l / 2), mat("ckhand", "#141210"), rot=(0, a, 0))
    p = k.empty(f"ckp{x}", (x, y - 0.15, 1.3))
    brass = mat("brass", "#c8963a", 0.3)
    cyl(f"ckr{x}", 0.008, 0.6, (0, 0, -0.3), brass, p, verts=6)
    cyl(f"ckb{x}", 0.07, 0.02, (0, 0, -0.6), brass, p, rot=(math.pi / 2, 0, 0), verts=20)
    for i, f in enumerate(range(1, F + 20, 15)):
        p.rotation_euler = (0, 0.12 * (1 if i % 2 else -1), 0)
        p.keyframe_insert("rotation_euler", frame=f)


def swinging(o_build, pivot, F, rnd, amp=0.06, period=48):
    """Something hanging from a pivot: o_build(parent) adds its parts below the pivot."""
    p = k.empty(f"swing{pivot[0]:.1f}{pivot[1]:.1f}{pivot[2]:.1f}", pivot)
    o_build(p)
    ph = rnd.randrange(period)
    for i, f in enumerate(range(1 - ph, F + period, period // 2)):
        p.rotation_euler = (amp * 0.4 * (1 if (i // 2) % 2 else -1), amp * (1 if i % 2 else -1), 0)
        p.keyframe_insert("rotation_euler", frame=f)
    return p


def hang_lantern(pivot, F, rnd, e=25, col="#ffc870", l=0.5):
    iron = mat("iron", "#2a2522", 0.5)

    def b(p):
        cyl("hlr", 0.01, l, (0, 0, -l / 2), iron, p, verts=6)
        box("hlt", (0.2, 0.2, 0.03), (0, 0, -l), iron, p)
        box("hlg", (0.15, 0.15, 0.22), (0, 0, -l - 0.13), mat("lanternglow" + col, col, 0.4, emit=4), p)
        box("hlb", (0.2, 0.2, 0.03), (0, 0, -l - 0.25), iron, p)
        if e:
            L = bpy.data.lights.new("hl", "POINT")
            L.energy, L.color, L.shadow_soft_size = e, hexrgb(col), 0.1
            lo = bpy.data.objects.new("hl", L)
            bpy.context.scene.collection.objects.link(lo)
            lo.parent, lo.location = p, (0, -0.15, -l - 0.1)
    return swinging(b, pivot, F, rnd)


def chandelier(x, y, z, F, rnd, top):
    iron = mat("iron", "#2a2522", 0.5)

    def b(p):
        cyl("chc", 0.02, top - z, (0, 0, -(top - z) / 2), iron, p, verts=6)
        k.torus("chr", 0.75, 0.035, (0, 0, -(top - z)), iron, p)
        for i in range(8):
            a = i * math.tau / 8
            c = (0.75 * math.cos(a), 0.75 * math.sin(a), -(top - z) + 0.12)
            cyl(f"chw{i}", 0.035, 0.18, c, mat("wax2", "#f4ead0", 0.6), p, verts=8)
            ball(f"chf{i}", 0.03, (c[0], c[1], c[2] + 0.13), mat("flame", "#ffb040", 0.5, emit=12), p, scale=(1, 1, 1.8), seg=10)
    swinging(b, (x, y, top), F, rnd, 0.015, 90)
    L = bpy.data.lights.new("chl", "POINT")
    L.energy, L.color, L.shadow_soft_size = 120, (1, 0.8, 0.5), 0.5
    lo = bpy.data.objects.new("chl", L)
    bpy.context.scene.collection.objects.link(lo)
    lo.location = (x, y, z + 0.1)


# ------------------------------------------------------------------ outdoors
def scatter_mesh(name, rnd, n, area, build, mats, exclude=None):
    """One mesh with n small things: build(V, F, x, y, rnd). area = (x0, x1, y0, y1)."""
    V, Fc = [], []
    for _ in range(n):
        x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
        if exclude and exclude(x, y):
            continue
        build(V, Fc, x, y, rnd)
    return mesh(name, V, Fc, mats) if V else None


def _tuft(V, Fc, x, y, r, h=0.16, mi=0, z=0.0):
    for _ in range(6):
        a = r.uniform(0, math.tau)
        q, l, hh = r.uniform(0, 0.06), r.uniform(0.04, 0.12), h * r.uniform(0.6, 1.2)
        bx, by = x + q * math.cos(a), y + q * math.sin(a)
        b = len(V)
        V += [(bx - 0.014 * math.sin(a), by + 0.014 * math.cos(a), z), (bx + 0.014 * math.sin(a), by - 0.014 * math.cos(a), z),
              (bx + l * math.cos(a), by + l * math.sin(a), z + hh)]
        Fc.append(((b, b + 1, b + 2), mi + r.randrange(2)))


def grass(rnd, n, area, cols=("#5f8f3a", "#86b050"), h=0.16, exclude=None, z=0.0):
    ms = [mat("gr" + c, c, 0.9) for c in cols]
    return scatter_mesh(f"grass{area[0]}{area[2]}", rnd, n, area, lambda V, Fc, x, y, r: _tuft(V, Fc, x, y, r, h, 0, z), ms, exclude)


def flowers(rnd, n, area, cols=("#f4f0e4", "#e8c83a", "#d86a8a", "#8a6ac8"), exclude=None):
    ms = [mat("stem", "#5f8f3a", 0.9)] + [mat("fw" + c, c, 0.8) for c in cols]

    def b(V, Fc, x, y, r):
        h = r.uniform(0.1, 0.2)
        cbox(V, Fc, (x, y, h / 2), (0.012, 0.012, h), 0)
        c = 1 + r.randrange(len(cols))
        for a in range(5):
            t = a * math.tau / 5
            q = len(V)
            V.extend([(x, y, h), (x + 0.05 * math.cos(t - 0.5), y + 0.05 * math.sin(t - 0.5), h + 0.015), (x + 0.05 * math.cos(t + 0.5), y + 0.05 * math.sin(t + 0.5), h + 0.015)])
            Fc.append(((q, q + 1, q + 2), c))
    return scatter_mesh(f"flowers{area[0]}{area[2]}", rnd, n, area, b, ms, exclude)


def stones(rnd, n, area, col="#a8a090", exclude=None, smax=0.16):
    for i in range(n):
        x, y = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3])
        if exclude and exclude(x, y):
            continue
        s = rnd.uniform(0.05, smax)
        o = k.ico(f"stone{area[0]}{i}", s, (x, y, s * 0.3), mat("stone" + col, col, 0.95, noise=0.15, nscale=4))
        o.scale, o.rotation_euler = (1, rnd.uniform(0.7, 1.1), 0.65), (0, 0, rnd.uniform(0, 6))


def bushes(rnd, spots, cols=("#4f7a36", "#5f8a3c"), s=0.6):
    for i, (x, y) in enumerate(spots):
        for j in range(4):
            q = s * rnd.uniform(0.6, 1)
            k.ico(f"bush{x}{y}{j}", q, (x + rnd.uniform(-0.6, 0.6) * s, y + rnd.uniform(-0.4, 0.4) * s, q * 0.6), mat("bush" + cols[j % 2], cols[j % 2], 0.95, noise=0.12, nscale=3), sub=2)


def _wing(name, m, span, chord):
    return mesh(name, [(0, -chord / 2, 0), (0, chord / 2, 0), (span * 0.5, chord * 0.55, 0.03), (span, chord * 0.9, 0), (span * 0.5, -chord * 0.3, 0.03)], [((0, 1, 2, 4), 0), ((4, 2, 3), 0)], [m])


def birds(F, rnd, n=6, start=(-18, 30, 10), speed=3.0, col="#2a2a30", span=0.5, spread=5.0, heading=0.0):
    """A small flock crossing the sky, wings beating."""
    m = mat("bird" + col, col, 0.8)
    for i in range(n):
        key = ("wing", col, span)
        r = k.empty(f"bird{start[0]}{i}", (0, 0, 0))
        b = ball(f"birdb{start[0]}{i}", span * 0.18, (0, 0, 0), m, r, scale=(2.2, 0.8, 0.8), seg=8)
        for s in (-1, 1):
            w = _wing(f"birdw{start[0]}{i}{s}", m, span * 1.25, span * 0.36)
            if s < 0:
                w.scale = (1, -1, 1)                  # both wings sweep back
            w.parent = r
            w.rotation_euler = (0, 0, s * math.pi / 2)
            ph = rnd.randrange(8)
            for q, f in enumerate(range(1 - ph, F + 8, 5)):
                w.rotation_euler = (0, (-0.7 if q % 2 else 0.35), s * math.pi / 2)
                w.keyframe_insert("rotation_euler", frame=f)
        x0, y0, z0 = start[0] + rnd.uniform(-1, 1) * spread, start[1] + rnd.uniform(-1, 1) * spread, start[2] + rnd.uniform(-1, 1) * spread * 0.3
        r.rotation_euler = (0, 0, heading)
        T = F / FPS
        for f, u in ((1, 0), (F // 2, 0.5), (F, 1)):
            r.location = (x0 + math.cos(heading) * speed * T * u, y0 + math.sin(heading) * speed * T * u, z0 + 0.5 * math.sin(u * 6 + i))
            r.keyframe_insert("location", frame=f)
        for fc in r.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def butterflies(F, rnd, n, area, cols=("#e8a03a", "#f4f0e4", "#6a8ad8")):
    for i in range(n):
        m = mat("bfly" + cols[i % len(cols)], cols[i % len(cols)], 0.7)
        r = k.empty(f"bfly{i}", (0, 0, 0))
        for s in (-1, 1):
            w = _wing(f"bflyw{i}{s}", m, 0.07, 0.09)
            w.parent = r
            for q, f in enumerate(range(1, F + 6, 4)):
                w.rotation_euler = (0, (-1.1 if q % 2 else -0.1), s * math.pi / 2)
                w.keyframe_insert("rotation_euler", frame=f)
        x, y, z = rnd.uniform(area[0], area[1]), rnd.uniform(area[2], area[3]), rnd.uniform(0.4, 1.0)
        for f in range(1, F + 15, 14):
            x, y, z = x + rnd.uniform(-0.35, 0.35), y + rnd.uniform(-0.35, 0.35), max(0.3, min(1.3, z + rnd.uniform(-0.25, 0.25)))
            r.location, r.rotation_euler = (x, y, z), (0, 0, rnd.uniform(0, 6))
            r.keyframe_insert("location", frame=f)


def kite(loc, F, rnd, cols=("#c8282a", "#e8c83a")):
    r = k.empty(f"kite{loc[0]}", loc)
    o = mesh(f"kitem{loc[0]}", [(0, 0, 1), (0.7, 0, 0.2), (0, 0, -1), (-0.7, 0, 0.2)], [((0, 1, 2), 0), ((0, 2, 3), 1)], [mat("kt" + c, c, 0.7) for c in cols])
    o.parent = r
    for j in range(5):
        b = ball(f"kitet{loc[0]}{j}", 0.1, (0.15 * math.sin(j * 1.5), 0, -1.3 - j * 0.35), mat("kt" + cols[j % 2], cols[j % 2], 0.7), r, scale=(1.4, 0.3, 0.6), seg=8)
    for i, f in enumerate(range(1, F + 30, 22)):
        r.location = (loc[0] + rnd.uniform(-0.7, 0.7), loc[1], loc[2] + rnd.uniform(-0.5, 0.5))
        r.rotation_euler = (0, rnd.uniform(-0.35, 0.35), 0.2)
        r.keyframe_insert("location", frame=f)
        r.keyframe_insert("rotation_euler", frame=f)


# ------------------------------------------------------------------ animals
ANIMALS = {
    "dog": dict(c="#8a5a32", L=0.42, h=0.3, r=0.13, head=0.12, ear="#5a3a22", tail=0.22),
    "cat": dict(c="#4a4540", L=0.28, h=0.18, r=0.09, head=0.085, ear="#4a4540", tail=0.26),
    "sheep": dict(c="#eee8d8", L=0.5, h=0.34, r=0.24, head=0.12, ear="#3a3430", tail=0.06, headc="#3a3430"),
    "goat": dict(c="#d8c8a8", L=0.45, h=0.38, r=0.16, head=0.11, ear="#8a7a5a", tail=0.08),
    "horse": dict(c="#6a4426", L=0.95, h=0.85, r=0.3, head=0.2, ear="#4a2e1a", tail=0.5, neck=0.55),
    "ox": dict(c="#7a5a3a", L=0.95, h=0.65, r=0.36, head=0.22, ear="#5a3a22", tail=0.45),
    "chicken": dict(c="#f4f0e4", L=0.14, h=0.14, r=0.1, head=0.055, ear="#c8282a", tail=0.1),
}


def animal(kind, loc, rz, F, rnd, act=None, s=1.0):
    """Faces -y at rz = 0. Head moves (grazing, pecking, looking), the tail wags."""
    a = ANIMALS[kind]
    root = k.empty(f"{kind}{loc[0]:.1f}{loc[1]:.1f}", loc)
    root.rotation_euler = (0, 0, rz)
    root.scale = (s, s, s)
    m, dark = mat("an" + kind, a["c"], 0.9, noise=0.08, nscale=6), mat("aneye", "#141210", 0.4)
    hm = mat("anh" + kind, a.get("headc", a["c"]), 0.9)
    L, h, r = a["L"], a["h"], a["r"]
    ball(root.name + "b", r, (0, 0, h + r * 0.5), m, root, scale=(0.85, L / r * 0.62, 0.9), seg=20)
    if kind == "sheep":
        for j in range(12):
            ball(root.name + f"w{j}", 0.11, (0.17 * math.cos(j * 2.4), -0.28 + 0.05 * j, h + r * 0.55 + 0.16 * abs(math.sin(j * 2.4))), m, root, seg=10)
    two = kind == "chicken"
    for lx in (-1, 1):
        for ly in ((0,) if two else (-1, 1)):
            cyl(root.name + f"l{lx}{ly}", max(0.012, r * 0.2), h + r * 0.3, (lx * r * 0.45, ly * L * 0.42, (h + r * 0.3) / 2), hm if kind in ("sheep",) else (mat("beak", "#e8a83a") if two else m), root, verts=8)
    neck = k.empty(root.name + "n", (0, -L * 0.5, h + r * 0.8), root)
    nl = a.get("neck", 0.0)
    if nl:
        o = cyl(root.name + "nk", r * 0.4, nl, (0, -nl * 0.3, nl * 0.4), m, neck, rot=(0.6, 0, 0), verts=12)
    hp = (0, -0.08 - nl * 0.6, 0.06 + nl * 0.8)
    hr = a["head"]
    ball(root.name + "h", hr, hp, hm, neck, scale=(0.85, 1.25 if not two else 1, 0.95), seg=16)
    for sx in (-1, 1):
        ball(root.name + f"e{sx}", hr * 0.16, (hp[0] + sx * hr * 0.55, hp[1] - hr * 0.7, hp[2] + hr * 0.35), dark, neck, seg=8)
        if not two:
            cone(root.name + f"er{sx}", hr * 0.32, hr * 0.8, (sx * hr * 0.6, hp[1] + hr * 0.2, hp[2] + hr * 0.9), mat("anear" + a["ear"], a["ear"], 0.9), neck, verts=8, rot=(0, sx * 0.3, 0))
        if kind in ("ox", "goat"):
            cone(root.name + f"hn{sx}", hr * 0.18, hr * 1.1, (sx * hr * 0.5, hp[1] + hr * 0.1, hp[2] + hr * 1.2), mat("horn", "#e8dcc0", 0.5), neck, verts=8, rot=(0, sx * 0.5, 0))
    if two:
        cone(root.name + "bk", 0.02, 0.05, (0, hp[1] - 0.07, hp[2]), mat("beak", "#e8a83a"), neck, verts=6, rot=(math.pi / 2, 0, 0))
        ball(root.name + "cb", 0.025, (0, hp[1], hp[2] + 0.06), mat("comb", "#c8282a"), neck, scale=(0.4, 1.2, 1), seg=8)
    else:
        ball(root.name + "nz", hr * 0.28, (0, hp[1] - hr * 1.15, hp[2] - hr * 0.1), dark, neck, seg=8)
    t = k.empty(root.name + "t", (0, L * 0.55, h + r * 0.8), root)
    tl = a["tail"]
    cyl(root.name + "tl", max(0.015, r * 0.14), tl, (0, tl * 0.3, (tl * 0.35 if kind in ("dog", "cat", "chicken") else -tl * 0.4)), m, t,
        rot=(-0.7 if kind in ("dog", "cat", "chicken") else 0.35, 0, 0), verts=8)
    act = act or {"sheep": "graze", "goat": "graze", "ox": "graze", "horse": "look", "chicken": "peck"}.get(kind, "look")
    f = 1 - rnd.randrange(20)
    i = 0
    while f < F + 20:
        if act == "graze":
            neck.rotation_euler = ((0.75 if (i // 3) % 2 == 0 else 0.1) + 0.08 * (i % 2), 0, rnd.uniform(-0.2, 0.2))
            st = 16
        elif act == "peck":
            neck.rotation_euler = ((1.1 if i % 3 else 0.0), 0, rnd.uniform(-0.3, 0.3))
            st = 7
        else:
            neck.rotation_euler = (rnd.uniform(-0.1, 0.15), 0, rnd.uniform(-0.5, 0.5))
            st = 26
        neck.keyframe_insert("rotation_euler", frame=f)
        t.rotation_euler = (0, 0, 0.5 * (1 if i % 2 else -1))
        t.keyframe_insert("rotation_euler", frame=f if kind != "dog" else f // 2)
        f += st
        i += 1
    reg(root, max(L, 0.35) * s, h)
    return root


# ------------------------------------------------------------------ extras: light people for the background
ERA = {
    "medieval": dict(t=("#7a5a3a", "#5a6a4a", "#6a4a5a", "#8a7a5a", "#4a5a6a", "#9a6a3a"), hat=("hood", None, "coif", None), hem=0.28, leg="#3a3030"),
    "court": dict(t=("#6a2a4a", "#2a4a6a", "#4a5a2a", "#8a5a2a"), hat=("flat", None, "flat"), hem=0.12, leg="#2a2420", trim="#d8b24a"),
    "guard": dict(t=("#8a1a1e",), hat=("helmet",), hem=0.3, leg="#3a3030", trim="#e0b23a"),
    "han": dict(t=("#5a6a7a", "#7a4a3a", "#6a6a4a", "#8a7a5a", "#4a5a5a"), hat=("bun", "bun", "straw"), hem=0.12, leg="#2a2420", trim="#d8cbb0"),
    "hanguard": dict(t=("#8a2a24",), hat=("han",), hem=0.3, leg="#3a3030"),
    "song": dict(t=("#4a6a8a", "#8a6a4a", "#6a8a6a", "#9a5a5a", "#7a6a8a"), hat=("futou", "bun", "straw"), hem=0.12, leg="#2a2420", trim="#e8dcc0"),
    "greek": dict(t=("#f4efe4", "#e8dcc0", "#d8a87a", "#a8b8c8"), hat=(None, "band"), hem=0.2, leg="#efe2cf", trim="#b8603a"),
    "heian": dict(t=("#e8d8f0", "#c8d8e8", "#f0d8c8", "#d8e8c8"), hat=("eboshi",), hem=0.1, leg="#2a2420", trim="#9a6ac8"),
    "maya": dict(t=("#c8482a", "#2a8a6a", "#e8c83a", "#3a6ab8"), hat=("feathers", "feathers", "band"), hem=0.3, leg="#efe2cf", trim="#e8c83a"),
    "school": dict(t=("#2a3a6a",), hat=("cap", None), hem=0.36, leg="#3a3a44", trim="#f0ead8"),
    "victorian": dict(t=("#26262e", "#3a3430", "#2a3438", "#4a3a34"), hat=("top", "bowler"), hem=0.26, leg="#3a3a40"),
    "gent": dict(t=("#26262e", "#3a3430", "#2a3438", "#4a3a34"), hat=("top", "bowler", None, "top", None), hem=0.26, leg="#3a3a40"),
    "winter": dict(t=("#5a4a3a", "#3a4450", "#4a3a3a"), hat=("bowler", "cap"), hem=0.24, leg="#3a3030", trim="#b84a3a"),
    "red": dict(t=("#c8282a",), hat=(None,), hem=0.44, leg="#f2efe6"),
    "blue": dict(t=("#2a5ac8",), hat=(None,), hem=0.44, leg="#f2efe6"),
    "cricket": dict(t=("#f2efe6",), hat=("cap",), hem=0.4, leg="#f2efe6"),
    "1930": dict(t=("#5a5a60", "#7a6a54", "#3a4450", "#8a8478"), hat=("fedora", "cap", None), hem=0.3, leg="#3a3a40"),
    "modern": dict(t=("#c83a2a", "#2a5ac8", "#e8c83a", "#f4f4f4", "#ef7a1d"), hat=(None, "cap"), hem=0.42, leg="#2a2a3a"),
}


def _join(objs, name):
    V, Fc, ms, sm = [], [], [], []              # merged by hand: bpy.ops would update the whole scene every time
    for o in objs:
        M = o.matrix_basis
        ids = []
        for m in o.data.materials:
            if m not in ms:
                ms.append(m)
            ids.append(ms.index(m))
        me = o.data
        b = len(V)
        V += [tuple(M @ v.co) for v in me.vertices]
        for p in me.polygons:
            Fc.append((tuple(b + i for i in p.vertices), ids[p.material_index] if ids else 0))
            sm.append(p.use_smooth)
        bpy.data.objects.remove(o)
    n = mesh(name, V, Fc, ms)
    n.data.polygons.foreach_set("use_smooth", sm)
    return n


def _body(era, v):
    """One joined mesh: boots, coat, belt, head with eyes, brows, mouth and hair/hat. Same proportions as the cast."""
    key = (era, v)
    if key in _cache:
        return _cache[key]
    e = ERA[era]
    r = random.Random(hash_s(era) + v * 17)
    tun = mat(f"x{e['t'][v % len(e['t'])]}", e["t"][v % len(e["t"])], 0.9, noise=0.06, nscale=20)
    skin = mat("xskin" + str(v % 3), ("#f7f5f0", "#f4ece0", "#e2c8a8")[v % 3] if era not in ("maya", "greek") else ("#d8a878", "#e2bc90", "#c8966a")[v % 3], 0.6)
    hairc = r.choice(("#3a2618", "#5a3a22", "#2a1a10", "#8a5a2a", "#c8a060", "#9a9a9a")) if era not in ("han", "hanguard", "song", "heian", "maya") else "#1c1612"
    hair, dark = mat("xh" + hairc, hairc, 0.85), mat("xdark", "#17120e", 0.5)
    boot, leg = mat("xboot", "#2e2018", 0.6), mat("xleg" + e["leg"], e["leg"], 0.85)
    tr = mat("xtr" + e.get("trim", "#3a2618"), e.get("trim", "#3a2618"), 0.7)
    P = []
    wide = r.uniform(0.95, 1.2)
    h = e["hem"]
    P.append(c3.lathe("xt", [(0, h), (0.25 * wide, h), (0.255 * wide, h + 0.03), (0.235 * wide, 0.55), (0.22, 0.75), (0.2, 0.9), (0.13, 0.96), (0, 0.98)], tun, sy=0.85, segs=20))
    P.append(k.torus("xbelt", 0.235 * wide, 0.018, (0, 0, 0.53), tr, scale=(1, 0.86, 1)))
    for s in (-1, 1):
        P.append(cyl("xl", 0.055, 0.36, (s * 0.095, 0, 0.3), leg, verts=10))
        P.append(ball("xb", 0.085, (s * 0.095, -0.045, 0.06), boot, scale=(0.95, 1.5, 0.7), seg=12))
    z = 1.3
    P.append(ball("xhd", 0.33, (0, 0, z), skin, seg=24))
    y = -0.315
    for s in (-1, 1):
        P.append(ball("xe", 0.034, (s * 0.1, y, z + 0.03), dark, scale=(0.85, 0.5, 1.25), seg=10))
        P.append(box("xbr", (0.1, 0.03, 0.022), (s * 0.11, y + 0.005, z + 0.12 + 0.01 * (v % 2)), hair, rot=(0, s * r.uniform(-0.25, 0.25), 0)))
        if r.random() < 0.35:
            P.append(ball("xck", 0.04, (s * 0.19, y + 0.05, z - 0.06), mat("xcheek", "#eaa0a0", 0.8), scale=(1, 0.3, 0.7), seg=8))
    P.append(box("xm", (r.uniform(0.06, 0.11), 0.02, 0.018), (0, y + 0.02, z - 0.12), dark))
    f = r.random()
    woman = v % 3 == 2 and era in ("medieval", "court", "han", "song", "greek", "heian", "victorian", "1930", "modern", "maya")
    if not woman and f < 0.3:
        P.append(ball("xms", 0.07, (0, y + 0.005, z - 0.07), hair, scale=(1.6, 0.4, 0.4), seg=10))
    elif not woman and f < 0.5:
        P.append(ball("xbd", 0.2, (0, -0.14, z - 0.2), hair, scale=(1.05, 0.95, 0.75), seg=14))
    P.append(ball("xha", 0.345, (0, 0.045, z + 0.035), hair, scale=(1, 0.98, 1), seg=20))
    if woman:
        P.append(ball("xhb", 0.3, (0, 0.14, z - 0.12), hair, scale=(1, 0.75, 1.25), seg=16))
    hat = e["hat"][v % len(e["hat"])]
    if era == "victorian" and woman:
        hat = "bonnet"
    hm = mat("xhat" + era + str(v % 4), {"hood": ("#5a4a3a", "#4a5a3a", "#5a3a4a", "#6a5a3a")[v % 4], "coif": "#e8e0cc", "flat": ("#8a1a2e", "#2a3a6a")[v % 2], "helmet": "#8a8a88", "han": "#a8743a",
                                         "straw": "#d8b860", "futou": "#1c1a1c", "eboshi": "#1c1a1c", "cap": "#2a3a6a", "top": "#17161a", "bowler": "#221c18", "bonnet": ("#4a3a30", "#2e3a4a", "#5a4a3a", "#3a4438")[v % 4], "fedora": "#4a443c",
                                         "band": "#c8482a", "bun": "#1c1612", "feathers": "#2a8a6a"}.get(hat, "#333333"), 0.75)
    if hat in ("hood", "coif"):
        P.append(ball("xhat", 0.375, (0, 0.085, z + 0.02), hm, scale=(1, 0.95, 1.03), seg=20))
        if hat == "hood":
            P.append(k.torus("xhc", 0.2, 0.07, (0, 0, 0.97), hm))
    elif hat == "flat":
        P.append(ball("xhat", 0.36, (0.04, 0.03, z + 0.24), hm, scale=(1.1, 1.1, 0.4), seg=16))
    elif hat in ("helmet", "han"):
        P.append(ball("xhat", 0.37, (0, 0.02, z + 0.12), hm, scale=(1, 1, 0.75), seg=20))
        P.append(k.torus("xhr", 0.37, 0.025, (0, 0.02, z + 0.12), hm))
        P.append(cone("xhp", 0.05, 0.18, (0, 0.02, z + 0.45), hm, verts=10))
    elif hat == "straw":
        P.append(cone("xhat", 0.55, 0.28, (0, 0, z + 0.33), hm, verts=20))
    elif hat == "futou":
        P.append(box("xhat", (0.5, 0.42, 0.24), (0, 0.04, z + 0.3), hm, bevel=0.06))
        P.append(box("xh2", (0.9, 0.03, 0.06), (0, 0.22, z + 0.26), hm))
    elif hat == "eboshi":
        P.append(cyl("xhat", 0.2, 0.42, (0, 0.06, z + 0.46), hm, verts=14))
    elif hat == "cap":
        P.append(ball("xhat", 0.355, (0, 0.02, z + 0.13), hm, scale=(1, 1, 0.75), seg=18))
        P.append(box("xcp", (0.3, 0.2, 0.03), (0, -0.36, z + 0.15), hm, bevel=0.01))
    elif hat == "top":
        P.append(cyl("xhat", 0.27, 0.42, (0, 0.02, z + 0.46), hm, verts=20))
        P.append(cyl("xhb2", 0.42, 0.035, (0, 0.02, z + 0.26), hm, verts=24))
    elif hat in ("bowler", "fedora"):
        P.append(ball("xhat", 0.31, (0, 0.02, z + 0.24), hm, scale=(1, 1, 0.85), seg=18))
        P.append(cyl("xhb2", 0.44, 0.03, (0, 0.02, z + 0.22), hm, verts=24))
    elif hat == "bonnet":
        P.append(ball("xhat", 0.38, (0, 0.09, z + 0.06), hm, scale=(1.02, 0.95, 1.02), seg=18))
    elif hat == "band":
        P.append(k.torus("xhat", 0.335, 0.025, (0, 0.01, z + 0.14), hm))
    elif hat == "bun":
        P.append(ball("xhat", 0.11, (0, 0.04, z + 0.4), hm, seg=12))
    elif hat == "feathers":
        for j in range(7):
            a = (j - 3) * 0.34
            P.append(ball("xfe", 0.09, (math.sin(a) * 0.5, 0.12, z + math.cos(a) * 0.5), mat("xfe" + str(j % 3), ("#2a8a6a", "#c8482a", "#e8c83a")[j % 3], 0.8), scale=(0.6, 0.25, 2.6), seg=10, rot=(0, a, 0)))
    o = _join(P, f"XBODY_{era}{v}")
    arm = []
    a = c3.lathe("xa", c3.capsule(0.2, 0.06, 0.052), tun if era not in ("greek", "maya") else skin, segs=12)
    a2 = c3.lathe("xa2", c3.capsule(0.2, 0.053, 0.05), tun if era not in ("greek", "maya") else skin, segs=12)
    a2.location = (0, 0, -0.18)
    hnd = ball("xhn", 0.068, (0, 0, -0.42), mat("mitten", "#fbfaf7", 0.5), seg=12)
    ao = _join([a, a2, hnd], f"XARM_{era}{v}")
    for q in (o, ao):
        for c in list(q.users_collection):
            c.objects.unlink(q)
        K._libcol().objects.link(q)
    _cache[key] = (o, ao)
    return _cache[key]


def hash_s(s):
    return sum((i + 1) * ord(c) for i, c in enumerate(s)) % 9973


def extra(loc, rz, era, v, F, act="chat", held=None, s=None):
    """A background person: stands, watches, chats, cheers, claps or works. Feet never move, so they never slide."""
    r = random.Random(hash_s(era) + v * 131 + int(abs(loc[0]) * 10) + int(abs(loc[1]) * 7))
    b, a = _body(era, v % 12)
    root = k.empty(f"X{era}{loc[0]:.1f}_{loc[1]:.1f}", loc)
    sc = s or r.uniform(0.93, 1.05)
    root.rotation_euler, root.scale = (0, 0, rz), (sc, sc, sc)
    bo = copy(b, root.name + "b", (0, 0, 0))
    bo.parent = root
    arms = []
    for sd in (-1, 1):
        p = k.empty(root.name + f"a{sd}", (sd * 0.215, 0, 0.88), root)
        ar = copy(a, root.name + f"ar{sd}", (0, 0, 0))
        ar.parent = p
        p.rotation_euler = (0, -sd * 0.25, 0)
        arms.append(p)
    if held == "spear":
        cyl(root.name + "sp", 0.018, 2.0, (0, -0.08, 0.15), mat("spearwood", "#7a5a3a"), arms[1], verts=6)
        cone(root.name + "spt", 0.05, 0.2, (0, -0.08, 1.23), mat("steel", "#b8bcc0", 0.3), arms[1], verts=6)
        arms[1].rotation_euler = (0, -0.25, 0)
    elif held == "mug":
        cyl(root.name + "mg", 0.06, 0.12, (0, -0.07, -0.42), mat("pewter", "#8a8a88", 0.35), arms[1], verts=12)
    elif held == "broom":
        cyl(root.name + "br", 0.016, 1.1, (0, -0.1, -0.3), mat("spearwood", "#7a5a3a"), arms[1], verts=6)
        cone(root.name + "brh", 0.12, 0.28, (0, -0.1, -0.9), mat("straw", "#d8b860"), arms[1], verts=8)
    elif held == "paper":
        box(root.name + "pp", (0.24, 0.01, 0.3), (0, -0.08, -0.46), mat("paper", "#f1e4c4", 0.8, noise=0.1, nscale=12), arms[1])
    elif held == "flag":
        cyl(root.name + "fp", 0.012, 0.8, (0, -0.05, -0.1), mat("spearwood", "#7a5a3a"), arms[1], verts=6)
        fl = box(root.name + "fl", (0.36, 0.01, 0.24), (0.18, -0.05, -0.36), mat(f"xf{v % 4}", ("#c8282a", "#2a5ac8", "#e8c83a", "#f4f4f4")[v % 4], 0.8), arms[1])

    def kr(o, f, e):
        o.rotation_euler = e
        o.keyframe_insert("rotation_euler", frame=f)
    f = 1 - r.randrange(24)
    i = r.randrange(4)
    while f < F + 24:
        if act in ("cheer", "clap"):
            up = 2.5 if act == "cheer" else 1.0
            st = 9 + r.randrange(3)
            for p, sd in zip(arms, (-1, 1)):
                if act == "cheer":
                    kr(p, f, (0, -sd * (2.35 + 0.35 * (i % 2)), 0))
                else:
                    kr(p, f, (-1.35, sd * (0.42 if i % 2 else 0.12), 0))
            bo.location.z = 0
            if act == "cheer":
                root.scale = (sc * (1.03 if i % 2 else 1), sc * (1.03 if i % 2 else 1), sc * (0.95 if i % 2 else 1.02))     # bounces in the knees, feet stay down
                root.keyframe_insert("scale", frame=f)
        elif act == "work":
            st = 13
            kr(arms[1], f, (-0.5 if i % 2 else -1.5, -0.15, 0))
            kr(arms[0], f, (-0.7 if i % 2 else -1.2, 0.15, 0))
            kr(bo, f, (0.04 if i % 2 else 0.14, 0, 0))
        elif act == "guard":
            st = 60
            kr(bo, f, (0, 0, r.uniform(-0.12, 0.12)))
        elif act == "drink":
            st = 18
            kr(arms[1], f, ((-2.0 if i % 3 == 0 else -0.9), 0.25 if i % 3 == 0 else -0.1, 0))
            kr(bo, f, (0, 0, r.uniform(-0.25, 0.25)))
        else:
            st = 16 + r.randrange(8)
            talk = act == "chat"
            kr(arms[1], f, ((r.uniform(-1.5, -0.4) if talk and i % 2 else -0.1), -0.25, 0))
            if talk and i % 3 == 0:
                kr(arms[0], f, (r.uniform(-1.1, -0.2), 0.25, 0))
            kr(bo, f, (r.uniform(-0.03, 0.05), 0, r.uniform(-0.16, 0.16)))
        f += st
        i += 1
    reg(root, 0.42, 0.9)
    return root


def group(era, c, n, F, rnd, act="chat", radius=0.75, v0=0, held=None, z=0.0):
    """People in a half circle that stays open towards the camera (-y), so every face can be seen."""
    for i in range(n):
        a = math.pi * (0.1 + 0.8 * (i / max(1, n - 1)))
        x, y = c[0] + math.cos(a) * radius, c[1] + math.sin(a) * radius * 0.7
        rz = (c[0] - x) / radius * -0.75
        extra((x, y, z), rz, era, v0 + i, F, act, held)


def row(era, x0, x1, y, n, F, rnd, act="cheer", v0=0, z=0.0, face=0.0, held=None, jitter=0.2):
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n + rnd.uniform(-jitter, jitter)
        extra((x, y + rnd.uniform(-jitter, jitter), z), face + rnd.uniform(-0.2, 0.2), era, v0 + i, F, act if not isinstance(act, (list, tuple)) else act[i % len(act)], held)


def file_x(era, x, y0, y1, n, F, rnd, act="clap", v0=0, z=0.0, held=None):
    """A line along y at x, turned towards x = 0 but with the face still open to the camera."""
    for i in range(n):
        y = y0 + (y1 - y0) * (i + 0.5) / n + rnd.uniform(-0.15, 0.15)
        extra((x + rnd.uniform(-0.15, 0.15), y, z), (0.85 if x < 0 else -0.85) + rnd.uniform(-0.15, 0.15), era, v0 + i, F, act if not isinstance(act, (list, tuple)) else act[i % len(act)], held)


def walker(era, p0, p1, t0, t1, F, seed, acting, run=False):
    """A real cast3d extra with planted feet (legs.py) walking from p0 to p1."""
    ch = c3.Character("npc", (p0[0], p0[1], p0[2] if len(p0) > 2 else 0), 0, name=f"walk{era}{seed}", spec=c3.npc_spec(seed, era))
    d = math.atan2(p1[0] - p0[0], -(p1[1] - p0[1]))
    ch.root.rotation_euler = (0, 0, d)
    acting.idle(ch, F, seed=seed)
    acting.walk(ch, t0, t1, p1[:2], run)
    acting.L.solve(ch, F)
    reg(ch.root, 0.5, 0.9)
    return ch


# ------------------------------------------------------------------ big crowds
def crowd(name, seats, F, rnd, pal, groups=6, scale=1.0):
    """Thousands of tiny spectators: one mesh per group, the groups bounce out of step. seats: [(x, y, z, yaw)]"""
    ms = [mat("cr" + c, c, 0.9) for c in pal] + [mat("crs0", "#f2e2cc", 0.8), mat("crs1", "#c89a70", 0.8), mat("crs2", "#8a5a3a", 0.8), mat("crh0", "#2a1c12", 0.9), mat("crh1", "#8a6a3a", 0.9)]
    np_ = len(pal)
    G = [([], []) for _ in range(groups)]
    for x, y, z, yaw in seats:
        V, Fc = G[rnd.randrange(groups)]
        s = scale * rnd.uniform(0.9, 1.1)
        c = rnd.randrange(np_)
        sk = np_ + rnd.choice((0, 0, 0, 1, 2))
        cbox(V, Fc, (x, y, z + 0.35 * s), (0.46 * s, 0.3 * s, 0.7 * s), c, yaw)
        cbox(V, Fc, (x, y, z + 0.9 * s), (0.3 * s, 0.28 * s, 0.32 * s), sk, yaw)
        cbox(V, Fc, (x, y, z + 1.08 * s), (0.32 * s, 0.3 * s, 0.12 * s), np_ + 3 + rnd.randrange(2), yaw)
        if rnd.random() < 0.35:
            for q in (-1, 1):
                cbox(V, Fc, (x + math.cos(yaw) * q * 0.28 * s, y + math.sin(yaw) * q * 0.28 * s, z + 0.95 * s), (0.11 * s, 0.11 * s, 0.6 * s), c, yaw)
    for g, (V, Fc) in enumerate(G):
        if not V:
            continue
        o = mesh(f"{name}{g}", V, Fc, ms)
        per = 14 + g * 2
        for i, f in enumerate(range(1 - g * 3, F + per, per // 2)):
            o.location = (0, 0, 0.16 * scale * (i % 2))
            o.keyframe_insert("location", frame=f)


def net(x, y, w, h, d, along="x", sgn=1):
    """A goal net as thin strings (one mesh)."""
    V, Fc = [], []
    st = 0.3
    t = 0.014

    def P(u, dd, z):
        return (x + u, y + sgn * dd, z) if along == "x" else (x + sgn * dd, y + u, z)

    def seg(a, b):
        a, b = Vector(a), Vector(b)
        m, l = (a + b) / 2, (b - a)
        s = [abs(l[q]) + t for q in range(3)]
        cbox(V, Fc, m, s, 0)
    nu, nz, nd = int(w / st), int(h / st), int(d / st)
    for i in range(nu + 1):
        u = -w / 2 + w * i / nu
        seg(P(u, d, 0), P(u, d, h))
        seg(P(u, 0, h), P(u, d, h))
    for j in range(nz + 1):
        z = h * j / nz
        seg(P(-w / 2, d, z), P(w / 2, d, z))
        for sd in (-1, 1):
            seg(P(sd * w / 2, 0, z), P(sd * w / 2, d, z))
    for q in range(nd + 1):
        dd = d * q / max(1, nd)
        for sd in (-1, 1):
            seg(P(sd * w / 2, dd, 0), P(sd * w / 2, dd, h))
        seg(P(-w / 2, dd, h), P(w / 2, dd, h))
    return mesh(f"net{x}{y}", V, Fc, [mat("netstr", "#eeeeee", 0.8)])


# ------------------------------------------------------------------ keeping the view clear
def clear_view(seg, cast, F):
    """Hide background life that would stand in the camera, in front of a character, in a character's way or in the ball's path."""
    sc = bpy.context.scene
    cam = sc.camera
    samples = sorted({1, F // 4, F // 2, 3 * F // 4, F})
    balls = [Vector(p) for pr in seg.get("props", []) if pr[0].endswith("_path") for _, p in pr[2]]
    ways = []
    for a in seg.get("acts", []):
        if a[1] == "walk" and a[0] in cast:
            p0 = Vector((*cast[a[0]].motion.pos[1], 0.7))
            ways.append((p0, Vector((a[4][0], a[4][1], 0.7))))
    for c in seg.get("cast", []):
        ways.append((Vector((c["loc"][0], c["loc"][1], c["loc"][2] + 0.7)),) * 2)
    gone, half = {}, {}

    def dist(p, a, b):
        d = b - a
        l = d.length_squared
        u = 0 if l < 1e-9 else max(0, min(1, (p - a).dot(d) / l))
        return (p - (a + d * u)).length
    for f in samples:
        sc.frame_set(f)
        cp = cam.matrix_world.translation.copy()
        heads = [ch.head.matrix_world.translation + Vector((0, 0, 0.3)) for ch in cast.values()]
        heads += [ch.torso.matrix_world.translation + Vector((0, 0, 0.2)) for ch in cast.values()]
        for o, r, h in LIFE:
            if o in gone:
                continue
            p = o.matrix_world.translation + Vector((0, 0, h))
            why = None
            if (p - cp).length < r + 0.7:
                why = "in the camera"
            for t in heads:
                if why:
                    break
                if (p - cp).length < (t - cp).length - 0.2 and dist(p, cp, t) < r + 0.12:
                    why = "in front of a character"
            if not why and o.name.startswith("X"):       # a face half hidden behind a head looks like a mistake
                d1 = p + Vector((0, 0, 0.4)) - cp
                for ch in cast.values():
                    d2 = ch.head.matrix_world.translation + Vector((0, 0, 0.32)) - cp
                    if d2.length < d1.length < d2.length + 4.0 and d1.angle(d2) < (math.atan(0.42 / d2.length) + math.atan(0.34 / d1.length)) * 0.85:
                        half[o] = half.get(o, 0) + 1
                        break
            if not why and any(dist(p, a, b) < r + 0.42 for a, b in ways):
                why = "in a character's way"
            if not why and any(dist(p, a, b) < r + 0.25 for a, b in zip(balls, balls[1:])):
                why = "in the ball's path"
            if why:
                gone[o] = why
    for o, n in half.items():
        if n >= 2 and o not in gone:
            gone[o] = "half hidden behind a head"
    for o, why in gone.items():
        hide(o)
    if gone:
        print(f"  life: {len(gone)} of {len(LIFE)} background things taken out ({', '.join(sorted(set(gone.values())))})")
    sc.frame_set(1)
