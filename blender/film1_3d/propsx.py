"""Props for the new scenes of film 1. PROPS[kind](name, args, cast, F): times are seconds from the shot start.
HUD objects are hung in front of the camera after it is built (overlay text only; the picture itself shows the thing)."""
import math
import random
import bpy
import fod3d as k
import cast3d as c3
import sets as SETS
import sets_a as SA
import lifekit as L
from fod3d import box, ball, cyl, cone, mat

PI = math.pi
HUD, TO_CAM = [], []


def f(t):
    return int(round(t * 30)) + 1


def hand(ch, which):
    return ch.elbows[1 if which == "hand1" else 0]


def pop(o, t, t1=None, s=1.0):
    """Appears at t with a little overshoot (gone again at t1)."""
    k.key(o, "scale", 1, (0.001,) * 3)
    k.key(o, "scale", f(t), (0.001,) * 3)
    k.key(o, "scale", f(t + 0.16), (1.15 * s,) * 3)
    k.key(o, "scale", f(t + 0.28), (s,) * 3)
    if t1:
        k.key(o, "scale", f(t1), (s,) * 3)
        k.key(o, "scale", f(t1 + 0.12), (0.001,) * 3)


def arc(o, t0, t1, p0, p1, spin=0.0):
    """Thrown: one parabola, real gravity."""
    n = max(2, f(t1) - f(t0))
    T = n / 30
    vz = (p1[2] - p0[2] + 4.905 * T * T) / T
    for q in range(n + 1):
        s = q / 30
        u = q / n
        o.location = (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, p0[2] + vz * s - 4.905 * s * s)
        o.rotation_euler = (spin * u, spin * 0.7 * u, 0)
        o.keyframe_insert("location", frame=f(t0) + q)
        o.keyframe_insert("rotation_euler", frame=f(t0) + q)


def drop(o, t, p, h, seed=0):
    """Falls h metres onto p, one small bounce."""
    T = math.sqrt(2 * h / 9.81)
    f0, n = f(t), max(2, round(T * 30))
    o.location = (p[0], p[1], p[2] + h + 30)
    o.keyframe_insert("location", frame=max(1, f0 - 1))
    for q in range(n + 1):
        o.location = (p[0], p[1], p[2] + h * (1 - (q / n) ** 2))
        o.keyframe_insert("location", frame=f0 + q)
    for q, z in ((2, 0.02), (4, 0.0)):
        o.location = (p[0], p[1], p[2] + z)
        o.keyframe_insert("location", frame=f0 + n + q)


def hud_text(name, a, cast, F):
    """(text, t0, t1, size, (x, y))"""
    s, t0, t1, size, xy = a
    o = SA.text(s, size, (0, 0, 0), mat("hudtext", "#fff4d8", 0.5, emit=1.2), 0.01, (0, 0, 0), name)
    b = SA.text(s, size, (0, 0, 0), mat("hudshade", "#2a1608", 0.9), 0.004, (0, 0, 0), name + "s")
    b.data.offset = size * 0.045
    for q, z in ((o, -2.0), (b, -2.008)):                     # close to the lens, so nobody walks in front of it
        pop(q, t0, t1, 0.4)
        q.visible_shadow = False
        HUD.append((q, (xy[0] * 0.4, xy[1] * 0.4, z)))


def years(name, a, cast, F):
    """(list of texts, t0, step): a calendar that runs backwards."""
    for i, s in enumerate(a[0]):
        t = a[1] + i * a[2]
        hud_text(name + str(i), (s, t, t + a[2] - 0.05 if i + 1 < len(a[0]) else None, 0.62 if len(a) < 4 else a[3], (0, 0.75 if len(a) < 4 else 1.15)), cast, F)


def dots(name, a, cast, F):
    """(from, to, n, t0, t1, colour): a dotted line that draws itself."""
    p, q, n, t0, t1, col = a
    m = mat("dot" + col, col, 0.6)
    for i in range(n):
        u = i / max(1, n - 1)
        o = cyl(f"{name}{i}", 0.2, 0.05, (p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u + 0.5 * math.sin(u * PI) * 0.6, 0.03), m, verts=16)
        pop(o, t0 + (t1 - t0) * u)


def big_ball(name, a, cast, F):
    """(p, q, t0, t1, r): a ball that rolls over the map."""
    p, q, t0, t1, r = a
    o = SETS.cuju_ball(name, (p[0], p[1], r), r)
    o.rotation_mode = "QUATERNION"
    from mathutils import Quaternion, Vector
    d = Vector((q[0] - p[0], q[1] - p[1], 0))
    ax = Vector((-d.y, d.x, 0)).normalized()
    for i in range(f(t0), f(t1) + 1):
        u = (i - f(t0)) / max(1, f(t1) - f(t0))
        u = u * u * (3 - 2 * u)
        o.location = (p[0] + d.x * u, p[1] + d.y * u, r)
        o.rotation_quaternion = Quaternion(ax, d.length * u / r)
        o.keyframe_insert("location", frame=i)
        o.keyframe_insert("rotation_quaternion", frame=i)


def sign(name, a, cast, F):
    """(text, loc, t, size[, height]): a wooden sign on a post, put up at t."""
    s, loc, t, size = a[:4]
    z = a[4] if len(a) > 4 else 1.25
    e = k.empty(name, loc)
    w = max(0.5, 0.62 * size * max(len(q) for q in s.split("\n")) + 0.25)
    h = size * 1.3 * (s.count("\n") + 1) + 0.12
    cyl(name + "p", 0.035, z, (0, 0, z / 2), mat("signpost", "#6a4428", 0.8), e, verts=10)
    box(name + "b", (w, 0.06, h), (0, -0.04, z), mat("signboard", "#e8d4a0", 0.8, noise=0.1, nscale=6), e, bevel=0.015)
    o = SA.text(s, size, (0, -0.085, z), mat("inkline", "#3a2414"), 0.006)
    o.parent = e
    if t:
        pop(e, t)


def big_text(name, a, cast, F):
    """(text, loc, t, size, colour)"""
    o = SA.text(a[0], a[3], a[1], mat("big" + a[4], a[4], 0.5), 0.06, (PI / 2, 0, 0), name)
    pop(o, a[2])
    TO_CAM.append(o)


def magnifier(name, a, cast, F):
    e = k.empty(name, (0, -0.06, -0.26))
    e.parent = hand(cast[a[0]], a[1])
    brass = mat("brass", "#c8963a", 0.3)
    cyl(name + "h", 0.022, 0.2, (0, -0.06, 0), mat("maghandle", "#4a2a1a", 0.5), e, rot=(PI / 2, 0, 0), verts=12)
    k.torus(name + "r", 0.15, 0.018, (0, -0.31, 0), brass, e)
    g = cyl(name + "g", 0.145, 0.012, (0, -0.31, 0), bpy.data.materials.get("vitrine") or glass(), e, verts=32)
    g.visible_shadow = False


def glass():
    m = bpy.data.materials.new("vitrine")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Alpha"].default_value, b.inputs["Roughness"].default_value = (0.8, 0.92, 1, 1), 0.14, 0.05
    m.surface_render_method = "BLENDED"
    return m


def deer_ball(name, loc, r=0.13):
    """Kemari ball: pale deerskin, two halves tied with a band around the waist."""
    o = ball(name, r, loc, mat("deerskin", "#c8945a", 0.8, noise=0.08, nscale=10), seg=40)
    k.torus(name + "band", r * 0.98, r * 0.09, (0, 0, 0), mat("deerband", "#6a4428", 0.8), o)
    return o


def rubber_ball(name, loc, r=0.15):
    return ball(name, r, loc, mat("rubber", "#1f1c1a", 0.55, noise=0.1, nscale=6, bump=0.1), seg=40)


BALLS = {"cujuball": SETS.cuju_ball, "leatherball": SETS.leather_ball, "deerball": deer_ball, "rubberball": rubber_ball}


def modern_ball(name, a, cast, F):
    """(loc, r): today's match ball, white with dark patches."""
    e = k.empty(name, a[0])
    r = a[1]
    ball(name + "b", r, (0, 0, 0), mat("mball", "#fafafa", 0.35), e, seg=40)
    g = (1 + 5 ** 0.5) / 2
    for i, v in enumerate([(0, s, t * g) for s in (-1, 1) for t in (-1, 1)] + [(s, t * g, 0) for s in (-1, 1) for t in (-1, 1)] + [(s * g, 0, t) for s in (-1, 1) for t in (-1, 1)]):
        n = math.sqrt(sum(c * c for c in v))
        p = tuple(c / n * r * 0.985 for c in v)
        o = cyl(f"{name}p{i}", r * 0.33, r * 0.06, p, mat("mpatch", "#1d2a5a", 0.4), e, verts=5)
        from mathutils import Vector
        o.rotation_mode = "QUATERNION"
        o.rotation_quaternion = Vector(v).to_track_quat("Z", "Y")
    k.key(e, "rotation_euler", 1, (0, 0, 0))
    k.key(e, "rotation_euler", F, (0.2, 0, 1.6))


def hangscroll(name, a, cast, F):
    """(loc, text, t0, dt): a tall paper where the characters are painted one by one."""
    x, y, z = a[0]
    wood = mat("scrollwood", "#4a2a1a", 0.5)
    box(name + "p", (1.0, 0.02, 1.9), (x, y, z), mat("ricepaper", "#f6ecd2", 0.9, noise=0.06, nscale=12))
    for s in (-1, 1):
        cyl(f"{name}r{s}", 0.05, 1.2, (x, y, z + s * 0.97), wood, rot=(0, PI / 2, 0), verts=12)
        cyl(f"{name}l{s}", 0.04, z + 1.0, (x + s * 0.6, y + 0.05, (z + 1.0) / 2), wood, verts=10)
    for i, c in enumerate(a[1]):
        o = SA.text(c, 0.78, (x, y - 0.03, z + 0.45 - i * 0.9), mat("ink", "#141018", 0.4), 0.008, name=f"{name}c{i}")
        pop(o, a[2] + i * a[3])


def craft(name, a, cast, F):
    """(loc on the table): an open leather ball, panels, thread and feathers floating down into it."""
    x, y, z = a[0]
    lea = SETS.ball_mat("cujuleather3", "#6e4424", panels=2.0)
    c3.lathe(name + "bowl", [(0.0, 0.0), (0.1, 0.012), (0.17, 0.06), (0.2, 0.14), (0.205, 0.2), (0.19, 0.2), (0.18, 0.14), (0.15, 0.07), (0.0, 0.03)], lea, loc=(x, y, z))
    for i in range(7):
        o = ball(f"{name}pn{i}", 0.12, (x - 0.5 - 0.13 * (i % 3), y - 0.2 + 0.16 * (i // 3), z + 0.012 + 0.012 * (i % 2)), lea, scale=(1, 0.75, 0.1), rot=(0, 0, i * 0.8))
    c3.tube(name + "thread", [(x + 0.2, y - 0.05, z + 0.2), (x + 0.32, y - 0.15, z + 0.12), (x + 0.45, y - 0.2, z + 0.02)], 0.006, mat("thread", "#e8dcc4", 0.7))
    rnd = random.Random(4)
    fm = [mat(f"feather{i}", c, 0.95) for i, c in enumerate(("#ffffff", "#f2e8d8", "#e0d4c4"))]
    for i in range(26):                                       # the heap inside and beside
        a_ = rnd.uniform(0, 2 * PI)
        r = rnd.uniform(0, 0.13) if i < 14 else rnd.uniform(0.0, 0.22)
        cx, cz = (x, z + 0.14 + rnd.uniform(0, 0.08)) if i < 14 else (x + 0.6, z + 0.03 + rnd.uniform(0, 0.1))
        ball(f"{name}hf{i}", 0.07, (cx + math.cos(a_) * r, y + math.sin(a_) * r, cz), fm[i % 3], scale=(0.35, 1, 0.12), rot=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), a_), seg=12)
    for i in range(12):                                       # floating feathers (air drag: slow, swaying)
        o = ball(f"{name}ff{i}", 0.07, (x, y, z + 2), fm[i % 3], scale=(0.35, 1, 0.12), seg=12)
        t0, sx, sy = i * 0.28 - 0.6, rnd.uniform(-0.28, 0.28), rnd.uniform(-0.15, 0.15)
        for q in range(0, 12):
            u = q / 11
            o.location = (x + sx * (1 - u) + 0.1 * math.sin(q * 1.3 + i), y + sy * (1 - u), z + 0.22 + 1.1 * (1 - u))
            o.rotation_euler = (0.5 * math.sin(q * 1.1 + i), 0.5 * math.cos(q * 0.9 + i), i + q * 0.2)
            o.keyframe_insert("location", frame=f(t0 + q * 0.17))
            o.keyframe_insert("rotation_euler", frame=f(t0 + q * 0.17))


def bricks(name, a, cast, F):
    """(x0, x1, y, rows, t0, t1): a low wall that grows brick by brick, each one set down and settling."""
    x0, x1, y, rows, t0, t1 = a
    rnd = random.Random(8)
    ms = [mat(f"brk{i}", c, 0.9, noise=0.15, nscale=5) for i, c in enumerate(("#b8966a", "#a8845a", "#c4a478"))]
    w, n = 0.5, int((x1 - x0) / 0.52)
    tot = n * rows
    for j in range(tot):
        r, i = divmod(j, n)
        o = box(f"{name}{j}", (w, 0.3, 0.24), (0, 0, 0), ms[j % 3], rot=(0, 0, rnd.uniform(-0.03, 0.03)), bevel=0.02)
        p = (x0 + 0.26 + i * 0.52 + (0.2 if r % 2 else 0), y, 0.12 + r * 0.245)
        if j < tot * 0.35:
            o.location = p
        else:
            drop(o, t0 + (t1 - t0) * (j - tot * 0.35) / (tot * 0.65), p, 0.35)


def city_gate(name, a, cast, F):
    """(y, text): a city gate with its name above the opening."""
    y = a[0]
    wall, red = mat("rammed", "#b8966a", noise=0.18, nscale=0.6, bump=0.3), mat("lacquer", "#a82a22", 0.4)
    for s in (-1, 1):
        box(f"{name}w{s}", (2.2, 1.6, 4.2), (s * 3.0, y, 2.1), wall)
        cyl(f"{name}c{s}", 0.16, 3.4, (s * 1.8, y - 0.9, 1.7), red, verts=14)
    box(name + "t", (8.4, 1.6, 1.1), (0, y, 3.9), wall)
    SETS.chinese_roof(name + "r", 8.6, 2.0, 1.4, (0, y, 4.5), k.mat_pattern("ctile", "#3a3a40", "#1d1d22", "tiles", scale=10, bump=0.3), eave=0.9)
    box(name + "b", (3.4, 0.1, 1.0), (0, y - 0.86, 3.75), mat("signred", "#7a1a16", 0.5))
    SA.text(a[1], 0.85, (0, y - 0.94, 3.75), mat("gold", "#e0b23a", 0.25))
    L.reg  # the gate is far behind the actors


def team_cart(name, a, cast, F):
    """(p0, p1, t0, t1): a touring team's cart with banners rolls in."""
    p0, p1, t0, t1 = a
    wood = mat("cartwood", "#8a5a32", noise=0.15, nscale=6)
    c = k.empty(name, p0)
    box(name + "bed", (1.8, 1.0, 0.25), (0, 0, 0.65), wood, c)
    box(name + "s", (1.8, 0.06, 0.35), (0, 0.5, 0.9), wood, c)
    d = p1[0] - p0[0]
    for sy in (-1, 1):
        for sx in (-0.6, 0.6):
            w = k.empty(f"{name}we{sy}{sx}", (sx, sy * 0.58, 0.38), c)
            k.torus(f"{name}w{sy}{sx}", 0.33, 0.05, (0, 0, 0), mat("wheel", "#3a2a1a"), w, rot=(PI / 2, 0, 0))
            for q in range(3):
                box(f"{name}sp{sy}{sx}{q}", (0.62, 0.04, 0.05), (0, 0, 0), mat("wheel", "#3a2a1a"), w, rot=(0, q * PI / 3, 0))
            k.key(w, "rotation_euler", f(t0), (0, 0, 0), "LINEAR")
            k.key(w, "rotation_euler", f(t1), (0, d / 0.38, 0), "LINEAR")
    rnd = random.Random(2)
    for i in range(6):
        ball(f"{name}b{i}", 0.14, (-0.6 + i * 0.24, rnd.uniform(-0.25, 0.25), 0.9), SETS.ball_mat("cujuleather3", "#6e4424", panels=2.0), c)
    for s, col in ((-1, "#c8282a"), (1, "#2a6a4a")):
        cyl(f"{name}p{s}", 0.03, 2.2, (s * 0.75, 0.45, 1.8), wood, c, verts=8)
        o = box(f"{name}f{s}", (0.05 + 0.6, 0.03, 0.9), (s * 0.75 + 0.34, 0.45, 2.4), mat("ban" + col, col, 0.8), c)
    k.key(c, "location", f(t0), p0)
    k.key(c, "location", f(t1), p1)


def coins(name, a, cast, F):
    """(giver, hand, receiver, hand, t0, n): coins lie in the giver's palm, are tossed one by one and land in the receiver's open palm,
    where they stay and follow the hand (owner 2026-12-01: nothing stops in mid-air)."""
    from mathutils import Vector
    import body as B
    gold = mat("gold", "#e0b23a", 0.25)
    g, r, t0, n = cast[a[0]], cast[a[2]], a[4], a[5]
    gi, ri = (1 if a[1] == "hand1" else 0), (1 if a[3] == "hand1" else 0)

    def palm(ch, i, fr, lvl, j):
        k_ = 0.016 * (1 if j % 2 else -1)
        return B.hand_world(ch, i, fr) + Vector((k_, k_ * 0.6, B.MITT + 0.008 + 0.019 * lvl))
    for j in range(n):
        o = cyl(f"{name}{j}", 0.062, 0.018, (0, 0, 0), gold, verts=24)
        f0 = f(t0 + j * 0.42)
        f1 = f0 + 13
        p0, p1 = palm(g, gi, f0, n - 1 - j, j), palm(r, ri, f1, j, j)
        T = (f1 - f0) / 30
        vz = (p1.z - p0.z + 4.905 * T * T) / T
        for q in range(1, F + 1):
            if q < f0:
                o.location, o.rotation_euler = palm(g, gi, q, n - 1 - j, j), (0, 0, 0)
            elif q < f1:
                u, sec = (q - f0) / (f1 - f0), (q - f0) / 30
                o.location = (p0.x + (p1.x - p0.x) * u, p0.y + (p1.y - p0.y) * u, p0.z + vz * sec - 4.905 * sec * sec)
                o.rotation_euler = (u * 4 * PI, 0, 0)
            else:
                o.location, o.rotation_euler = palm(r, ri, q, j, j), (0, 0, 0)
            o.keyframe_insert("location", frame=q)
            o.keyframe_insert("rotation_euler", frame=q)
    for o in bpy.data.objects:
        if o.name.startswith(name) and o.animation_data and o.animation_data.action:
            for fc in o.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def seal(name, a, cast, F):
    """(cast id, hand): the golden marshal's seal."""
    gold = mat("gold", "#e0b23a", 0.25)
    e = k.empty(name, (0, -0.05, -0.36))
    e.parent = hand(cast[a[0]], a[1])
    box(name + "b", (0.2, 0.2, 0.12), (0, 0, 0), gold, e, bevel=0.02)
    ball(name + "k", 0.07, (0, 0, -0.1), gold, e)
    box(name + "r", (0.17, 0.17, 0.02), (0, 0, 0.07), mat("wax", "#a8141a", 0.3), e)


def red_card(name, a, cast, F):
    """(cast id, hand, t): pulled out of the sleeve at t."""
    e = k.empty(name, (0, -0.05, -0.1))
    e.parent = hand(cast[a[0]], a[1])
    c = box(name + "c", (0.34, 0.015, 0.46), (0, 0, 0), mat("redcard", "#e01820", 0.4, emit=0.15), e, bevel=0.02)
    k.key(e, "location", 1, (0, 0, 0.02)); k.key(e, "location", f(a[2]), (0, 0, 0.02)); k.key(e, "location", f(a[2] + 0.3), (0, -0.05, -0.44))
    pop(e, a[2] - 0.05)
    TO_CAM.append(c)


def lone_boot(name, a, cast, F):
    """(loc, rz, cast id, leg): one empty boot; its owner stands there with a bare foot."""
    if len(a) > 3:
        ch, sd = cast[a[2]], (-1 if a[3] == 0 else 1)
        for q in ("bootshaft", "toe", "sole"):
            o = bpy.data.objects.get(f"{ch.n}-{q}{sd}")
            if o:
                o.hide_render = True
        c3.sphere(name + "foot", 0.062, (0, -0.06, -0.075), mat("barefoot", "#f1dcc4", 0.6), ch.ankles[a[3]], scale=(0.95, 1.6, 0.6))
        cyl(name + "shin", 0.045, 0.16, (0, 0, 0.0), mat("barefoot", "#f1dcc4", 0.6), ch.ankles[a[3]], verts=16)
    lea = mat("lboot", "#2e2018", 0.6)
    e = k.empty(name, a[0])
    e.rotation_euler = (0, 0, a[1])
    c3.lathe(name + "s", [(0.075, 0.1), (0.08, 0.14), (0.085, 0.3), (0.09, 0.33), (0.075, 0.33), (0.07, 0.14), (0.0, 0.12)], lea, e)
    c3.sphere(name + "t", 0.095, (0, -0.07, 0.075), lea, e, scale=(0.9, 1.6, 0.75))
    c3.slab(name + "sole", (0.17, 0.36, 0.04), (0, -0.05, 0.02), mat("sole", "#1d1612", 0.8), e)


def desk(name, a, cast, F):
    """(loc, t): a desk where the papers pile up until the heap slides."""
    x, y, z = a[0]
    top = SETS.table(name + "t", (x, y, z), 1.6, 0.8, 0.7)
    pm = mat("paper", "#f1e4c4", 0.8, noise=0.05, nscale=8)
    rnd = random.Random(6)
    for i in range(34):
        o = box(f"{name}p{i}", (0.36, 0.28, 0.02), (0, 0, 0), pm, rot=(0, 0, rnd.uniform(-0.5, 0.5)))
        p = (x - 0.35 + 0.7 * (i % 2) + rnd.uniform(-0.05, 0.05), y + rnd.uniform(-0.06, 0.06), top + 0.012 + (i // 2) * 0.022)
        if i < 18:
            o.location = p
        else:
            drop(o, a[1] + (i - 18) * 0.13, p, 0.5)


PROPS = {"bigball": big_ball, "hud": hud_text, "years": years, "dots": dots, "sign": sign, "bigtext": big_text, "magnifier": magnifier, "modernball": modern_ball, "hangscroll": hangscroll,
         "craft": craft, "bricks": bricks, "citygate": city_gate, "teamcart": team_cart, "coins": coins, "seal": seal, "redcard": red_card, "loneboot": lone_boot, "desk": desk}
