"""Leg checks + before/after motion test.
  blender -b -P blender/tests/legs_test.py -- [--render DIR] [--label TEXT] [--w 960 --h 540]
Measures every act on all three characters: planted feet must not slide, soles must not sink, knees bend the human way."""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(n, d=None):
    return argv[argv.index("--" + n) + 1] if "--" + n in argv else d


SRC = arg("src", os.path.join(ROOT, "blender"))          # another blender/ folder = measure older code
sys.path[:0] = [SRC, os.path.join(SRC, "film1_3d")]
import bpy
import fod3d as k
import cast3d as c3
import acting as A
from mathutils import Vector

ACTS = {
    "idle": (lambda c: None, 60),
    "walk": (lambda c: A.walk(c, .2, 3.2, (0.0, -3.0)), 120),
    "walk-slow": (lambda c: A.walk(c, .2, 4.2, (1.5, -1.5)), 140),
    "walk-back": (lambda c: A.walk(c, .4, 3.4, (0.0, 2.5)), 120),
    "run": (lambda c: A.walk(c, .2, 2.0, (0.0, -4.0), True), 90),
    "turn": (lambda c: A.turn(c, .4, 2.4), 60),
    "kick": (lambda c: A.kick(c, 1.0), 60),
    "jump": (lambda c: A.jump(c, 1.0), 75),
    "cheer": (lambda c: A.cheer(c, .3, 2.5), 100),
    "shrug": (lambda c: A.shrug(c, .3), 70),
    "angry": (lambda c: A.angry(c, .3, 2.0), 80),
}


def finish(ch, F):
    if hasattr(A, "solve"):
        A.solve(ch, F)
    elif hasattr(A, "L"):
        A.L.solve(ch, F)


def low(o, dg):
    e = o.evaluated_get(dg)
    me = e.to_mesh()
    z = min((e.matrix_world @ v.co).z for v in me.vertices)
    e.to_mesh_clear()
    return z


def measure(who, name, fn, F):
    k.reset(F, 320, 180, "eevee", 1)
    ch = c3.Character(who, (0, 0, 0), 0.0, name="x")
    A.idle(ch, F)
    fn(ch)
    finish(ch, F)
    soles = [bpy.data.objects[f"x-sole{s}"] for s in (-1, 1)]
    boots = [bpy.data.objects[f"x-{p}{s}"] for p in ("sole", "toe", "bootshaft") for s in (-1, 1)]
    sc = bpy.context.scene
    sink, back, rows = 0.0, 0.0, []
    for f in range(1, F + 1):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        sink = min(sink, min(low(o, dg) for o in boots))
        back = min(back, min(o.matrix_world.to_3x3().col[0].length * kn.rotation_euler.x for o, kn in zip(soles, ch.knees)))
        # lowest point of each sole: its toe and heel ends
        rows.append([[o.matrix_world @ Vector((0, y, -0.011)) for y in (-0.12, 0.12)] for o in soles])
    slide = [0.0, 0.0]          # summed movement of sole ends that touch the ground in two frames in a row
    for a, b in zip(rows, rows[1:]):
        for i in (0, 1):
            moved = [(q.xy - p.xy).length for p, q in zip(a[i], b[i]) if p.z < 0.02 and q.z < 0.02]
            if moved:
                slide[i] += min(moved)
    print(f"LEGS {who:5s} {name:10s} sink {max(0, -sink) * 100:5.1f} cm  slide {max(slide) * 100:6.1f} cm  knee backwards {max(0, -back):.2f} rad", flush=True)
    return sink > -0.01 and max(slide) < 0.06 and back > -0.02


def render(out, label):
    """One 13 s shot: walk in, stop, shrug, jump, cheer, run off (side + three-quarter view)."""
    F = 390
    sc = k.reset(F, int(arg("w", 960)), int(arg("h", 540)), "eevee", 24)
    sc.render.use_freestyle = False
    import sets as SETS
    SETS.light("day" if "day" in SETS.PRESETS else list(SETS.PRESETS)[0])
    SETS.ground()
    for i in range(-12, 13):                # ground marks: sliding is easy to see
        k.box(f"mark{i}", (0.02, 3.0, 0.004), (i * 0.5, 0, 0.0), k.mat("mark", "#5f7a3c", 0.9))
    for n, (who, dx) in enumerate((("main", -1.15), ("two", 0.0), ("king", 1.15))):
        ch = c3.Character(who, (-3.4 + dx, 0, 0), 0.6, name=who)
        A.idle(ch, F, seed=n)
        A.walk(ch, 0.3, 3.9, (dx, 0))
        A.turn(ch, 4.1, 0.25)
        A.shrug(ch, 4.9, 0.6)
        A.kick(ch, 7.0)
        A.jump(ch, 8.2, 0.35)
        A.cheer(ch, 9.1, 10.9)
        A.walk(ch, 11.4, 12.9, (dx + 3.0, 0), True)
        finish(ch, F)
    cd = bpy.data.cameras.new("cam")
    cd.lens = 34
    co = bpy.data.objects.new("cam", cd)
    sc.collection.objects.link(co)
    sc.camera = co
    tg = k.empty("tg", (0, 0, 0.75))
    tr = co.constraints.new("TRACK_TO")
    tr.target, tr.track_axis, tr.up_axis = tg, "TRACK_NEGATIVE_Z", "UP_Y"
    for fr, x in ((1, -3.4), (10, -3.4), (118, 0.0), (340, 0.0), (388, 2.9)):
        k.key(co, "location", fr, (x, -4.7, 0.85))
        k.key(tg, "location", fr, (x, 0, 0.75))
    os.makedirs(out, exist_ok=True)
    stills = arg("stills")
    if stills:
        sc.render.image_settings.file_format = "PNG"
        for fr in (int(v) for v in stills.split(",")):
            sc.frame_set(fr)
            sc.render.filepath = os.path.join(out, f"{label}-{fr:03d}.png")
            bpy.ops.render.render(write_still=True)
        return
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format, sc.render.ffmpeg.codec = "MPEG4", "H264"
    sc.render.ffmpeg.constant_rate_factor = "HIGH"
    sc.render.filepath = os.path.join(out, label + ".mp4")
    bpy.ops.render.render(animation=True)


if arg("render"):
    render(os.path.abspath(arg("render")), arg("label", "legs"))
else:
    ok = True
    for who in ("main", "two", "king"):
        for name, (fn, F) in ACTS.items():
            good = measure(who, name, fn, F)
            ok = ok and good
            if not good:
                print(f"LEGS FAIL {who} {name}", flush=True)
    print("LEGS ALL OK" if ok else "LEGS SOME FAILED", flush=True)
