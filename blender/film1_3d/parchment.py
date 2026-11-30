"""Decrees that really fall (owner, 2026-11-30): every parchment is its own rolled object, dropped from a height with
Blender's rigid-body physics. Some stay on the table, some slide off. The simulation is baked to plain keyframes, so the
picture is the same in every render."""
import math
import random
import bpy
from mathutils import Vector
import fod3d as k

FPS = 30


def _mesh(name, verts, faces, mats):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], [f for f, _ in faces])
    me.update()
    for m in mats:
        me.materials.append(m)
    for p, (_, i) in zip(me.polygons, faces):
        p.material_index = i
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


def rolled(name, rnd, mats):
    """One rolled parchment along local Z: a paper spiral (open ends), ribbon and wax seal, all in one mesh so the seal
    takes part in the collision too. No two are alike."""
    L, r = rnd.uniform(0.34, 0.56), rnd.uniform(0.034, 0.05)
    turns, inner = rnd.uniform(1.8, 2.7), rnd.uniform(0.35, 0.55)
    bow = rnd.uniform(-0.018, 0.018)               # old parchment is never quite straight
    cone = rnd.uniform(-0.1, 0.1)                  # rolled a little tighter at one end
    nu, nv = 56, 9
    th = 0.0022
    V, Fc = [], []

    def pt(u, v, off):
        a = turns * math.tau * u
        rr = r * (inner + (1 - inner) * u)
        rr *= 1 + cone * v
        if u > 0.95:
            rr += r * 0.12 * (u - 0.95) / 0.05     # the loose outer edge lifts
        rr += off
        z = v * L + (0.012 * math.sin(5 * u + 1) if abs(v) > 0.45 else 0)      # uneven ends
        return (rr * math.cos(a) + bow * (1 - 4 * v * v), rr * math.sin(a), z)
    for off in (0.0, th):
        for i in range(nu + 1):
            for j in range(nv):
                V.append(pt(i / nu, j / (nv - 1) - 0.5, off))
    n = (nu + 1) * nv

    def q(s, i, j):
        return s * n + i * nv + j
    for i in range(nu):
        for j in range(nv - 1):
            Fc.append(((q(1, i, j), q(1, i + 1, j), q(1, i + 1, j + 1), q(1, i, j + 1)), 0))
            Fc.append(((q(0, i, j + 1), q(0, i + 1, j + 1), q(0, i + 1, j), q(0, i, j)), 0))
        for j in (0, nv - 1):
            Fc.append(((q(0, i, j), q(0, i + 1, j), q(1, i + 1, j), q(1, i, j)), 3))
    # ribbon
    zc, w = rnd.uniform(-0.06, 0.06), 0.011
    b0 = len(V)
    N = 28
    for s in (-1, 1):
        for i in range(N):
            u = 1 - (1 - i / N) / turns            # follows the outermost turn of the paper
            x, y, _ = pt(u, (zc + s * w) / L, th + 0.0012)
            V.append((x, y, zc + s * w))
    for i in range(N):
        Fc.append(((b0 + i, b0 + (i + 1) % N, b0 + N + (i + 1) % N, b0 + N + i), 1))
    # wax seal: an uneven little disc on the ribbon
    u0 = 1 - rnd.uniform(0.25, 0.75) / turns
    a0 = turns * math.tau * u0
    ex, ey = Vector((math.cos(a0), math.sin(a0), 0)), Vector((-math.sin(a0), math.cos(a0), 0))
    x, y, _ = pt(u0, zc / L, th + 0.0012)
    c0 = Vector((x, y, zc))
    s0 = len(V)
    rs = rnd.uniform(0.02, 0.026)
    wob = [rs * rnd.uniform(0.9, 1.12) for _ in range(18)]
    for h, f in ((-0.004, 1.0), (0.006, 1.0), (0.009, 0.78), (0.0065, 0.6)):
        for i in range(18):
            a = math.tau * i / 18
            V.append(tuple(c0 + ex * h + ey * (wob[i] * f * math.cos(a)) + Vector((0, 0, wob[i] * f * math.sin(a)))))
    for ring in range(3):
        for i in range(18):
            j = (i + 1) % 18
            Fc.append(((s0 + ring * 18 + i, s0 + ring * 18 + j, s0 + ring * 18 + 18 + j, s0 + ring * 18 + 18 + i), 2))
    Fc.append((tuple(s0 + 54 + i for i in range(18)), 2))
    o = _mesh(name, V, Fc, mats)
    o["L"], o["r"] = L, r
    return o


def _passive(o, shape="BOX", friction=0.6, bounce=0.12):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.ops.rigidbody.object_add(type="PASSIVE")
    b = o.rigid_body
    b.collision_shape, b.friction, b.restitution = shape, friction, bounce
    b.use_margin, b.collision_margin = True, 0.001


DRAG = 0.8                                     # light parchment in air: falls at about 6 m/s at most
_K = -math.log(1 - DRAG)
_VT = 9.81 / _K


def height(t):
    """How far a decree falls in t seconds (gravity + air drag): where it must start to land at time t."""
    return _VT * (t - (1 - math.exp(-_K * t)) / _K)


def _active(o, mass, shape="CONVEX_HULL", friction=0.5, bounce=0.2, lin=DRAG, ang=0.35, release=1):
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.ops.rigidbody.object_add(type="ACTIVE")
    b = o.rigid_body
    b.mass, b.collision_shape, b.friction, b.restitution = mass, shape, friction, bounce
    b.linear_damping, b.angular_damping = lin, ang
    b.use_margin, b.collision_margin = True, 0.001
    if release > 2:                            # held still until it is let go
        b.kinematic = True
        b.keyframe_insert("kinematic", frame=release - 1)
        b.kinematic = False
        b.keyframe_insert("kinematic", frame=release)


def _bake(objs, F):
    sc = bpy.context.scene
    rec = {o: [] for o in objs}
    for f in range(1, F + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        for o in objs:
            rec[o].append(o.evaluated_get(dg).matrix_world.copy())
    bpy.ops.object.select_all(action="DESELECT")
    for o in list(sc.rigidbody_world.collection.objects):
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.rigidbody.object_remove()
        o.select_set(False)
    bpy.ops.rigidbody.world_remove()
    for o in objs:
        o.animation_data_clear()
        o.rotation_mode = "QUATERNION"
        prev = None
        for f, m in enumerate(rec[o], 1):
            loc, qt, _ = m.decompose()
            if prev is not None and prev.dot(qt) < 0:
                qt.negate()
            prev = qt
            o.location, o.rotation_quaternion = loc, qt
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_quaternion", frame=f)
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
    sc.frame_set(1)
    return rec


def drop(F, top, table_parts, floor_parts, times, ball=None, ball_at=None, ball_bounce=0.55, ball_ang=0.12, first_x=None, seed=4, centre=(0.0, 1.0), spread=(0.27, 0.15)):
    """times: second each decree reaches the table. ball: (object, radius), let go from where it stands at second ball_at,
    or, with ball_at=None, already falling. Returns {object: [matrix per frame]}."""
    sc = bpy.context.scene
    rnd = random.Random(seed)
    sc.frame_set(1)
    bpy.ops.rigidbody.world_add()
    rw = sc.rigidbody_world
    rw.substeps_per_frame, rw.solver_iterations = 30, 60
    rw.point_cache.frame_start, rw.point_cache.frame_end = 1, F
    for o in table_parts:
        _passive(o, friction=0.45)
    for o in floor_parts:
        _passive(o, friction=0.7)
    tones = [k.mat(f"parch{i}", c, 0.85, noise=0.16, nscale=14) for i, c in enumerate(("#dcc48c", "#d2b577", "#e3cf9f", "#c9ab6c"))]
    ribbons = [k.mat("ribbon0", "#8a1c1c", 0.7), k.mat("ribbon1", "#5a2430", 0.7), k.mat("ribbon2", "#7a5a2a", 0.7)]
    wax, edge = k.mat("waxseal", "#a8141a", 0.35), k.mat("parchedge", "#b8985a", 0.9)
    objs = []
    for i, t in enumerate(times):
        o = rolled(f"decree{i}", rnd, [tones[rnd.randrange(4)], ribbons[rnd.randrange(3)], wax, edge])
        # poured onto the middle of the table, one after another; neighbours fall on different sides of the stream
        x = centre[0] + max(-0.62, min(0.62, rnd.gauss(0, spread[0])))
        y = centre[1] + (0.15 if i % 2 else -0.15) + max(-0.3, min(0.3, rnd.gauss(0, spread[1])))
        if first_x is not None and i == 0:
            x, y = centre[0] + first_x, centre[1]
        o.location = (x, y, top + 0.1 + height(t))
        o.rotation_euler = (math.pi / 2 + rnd.uniform(-0.25, 0.25), rnd.uniform(0, math.tau), math.pi / 2 + rnd.uniform(-0.8, 0.8))
        _active(o, 0.12 * o["L"] / 0.45)
        objs.append(o)
    if ball:
        o, r = ball
        for c in list(o.children_recursive):       # the lace stands out from the collision sphere
            bpy.data.objects.remove(c)
        _active(o, 0.45, shape="SPHERE", friction=0.7, bounce=ball_bounce, lin=0.05 if ball_at else DRAG, ang=ball_ang,
                release=int(round(ball_at * FPS)) + 1 if ball_at else 1)
        objs.append(o)
    return _bake(objs, F)
