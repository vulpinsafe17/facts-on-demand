"""Acting vocabulary for cast3d characters. Times are seconds from the shot start.
Every action = anticipation -> action -> settle (PRODUCTION-RULES motion principles)."""
import math
import bpy
from fod3d import key as _rawkey
import legs as L
import body as B

FPS = 30
_rec, _who = None, None
ADD = {"idle": {"head"}, "talk": {"head"}, "walk": {"torso", "head"}, "shift": {"torso", "head"}, "nod": {"head"}, "glance": {"head", "torso"}}


def key(o, path, fr, v):
    """Acts write into the layers of body.py; everything else is keyed as before."""
    c = _who.owner.get(o.name) if _who is not None and path == "rotation_euler" else None
    if c:
        _rec.setdefault(c, {})[fr] = tuple(v)
    else:
        _rawkey(o, path, fr, v)


def act(fn):
    def run(ch, *a, **kw):
        global _rec, _who
        keep = _rec, _who
        B.state(ch)
        _rec, _who = {}, ch
        try:
            fn(ch, *a, **kw)
            add = ADD.get(fn.__name__, set())
            for q in (True, False):
                part = {c: d for c, d in _rec.items() if (c in add) == q}
                if part:
                    B.commit(ch, part, fn.__name__, q)
        finally:
            _rec, _who = keep
    run.__name__ = fn.__name__
    return run


def solve(ch, F):
    """Bake the whole figure: feet and legs, then the upper body, then the hem."""
    L.solve(ch, F)
    B.bake(ch, F)
    B.cloth(ch, F)


def f(t):
    return int(round(t * FPS)) + 1


def _rest_arm(ch, side_i):
    side = -1 if side_i == 0 else 1
    return (0, -side * getattr(ch, "arm_rest", 0.22), 0)


def idle(ch, F, seed=0, blink=True):
    """Breathing, a slow weight shift, blinks every few seconds. Never a frozen figure."""
    for fr in range(1, F + 1, 20):
        ph = (fr + seed * 13) / 20.0
        key(ch.torso, "scale", fr, (1, 1, 1 + 0.012 * math.sin(ph)))
        key(ch.head, "rotation_euler", fr, (0.03 * math.sin(ph * 0.7), 0, 0.05 * math.sin(ph * 0.45 + seed)))
    if blink:
        t = 0.8 + (seed % 5) * 0.37
        while t * FPS < F - 6:
            _blink(ch, f(t))
            t += 2.6 + (seed % 3) * 0.6


def _eyes(ch):
    return [o for o in bpy.data.objects if o.name.startswith(ch.n + "-") and ("-eye" in o.name or "-glint" in o.name) and o.type == "MESH"]


def _blink(ch, fr):
    ch.face.blink(fr)


WORDS = []          # narrator word timings for the current shot (set by the renderer)
SHOT_START = 0.0


def B_hands(ch):
    return B.state(ch) and ch.busy_hands


def talk(ch, t0, t1, gesture=True):
    """Lip-sync to the narration + head bobs + gestures with a hand that is not holding anything."""
    ch.face.talk(t0, t1, WORDS, SHOT_START)
    t, i = t0, 0
    while t < t1:
        key(ch.head, "rotation_euler", f(t), (0.045 * (1 if i % 2 else -1), 0.03 * math.sin(i * 1.7), 0.05 * math.sin(i)))
        t += 0.45
        i += 1
    key(ch.head, "rotation_euler", f(t1 + 0.2), (0, 0, 0))
    free = [h for h in (1, 0) if h not in B_hands(ch)]
    if gesture and free:
        t, n = t0, 0
        while t + 1.2 < t1 or n == 0:            # keeps gesturing as long as the talking lasts
            h = free[n % len(free)]
            sd = -1 if h == 0 else 1
            a, e = ch.arms[h], ch.elbows[h]
            key(a, "rotation_euler", f(t), _rest_arm(ch, h)); key(e, "rotation_euler", f(t), (0, 0, 0))
            key(a, "rotation_euler", f(t + 0.35), (-0.7, -sd * 0.7, 0)); key(e, "rotation_euler", f(t + 0.35), (-0.9, 0, 0))
            key(a, "rotation_euler", f(t + 0.8), (-0.5, -sd * 0.5, 0)); key(e, "rotation_euler", f(t + 0.8), (-0.6, 0, 0))
            key(a, "rotation_euler", f(t + 1.3), _rest_arm(ch, h)); key(e, "rotation_euler", f(t + 1.3), (0, 0, 0))
            t += 1.9
            n += 1


def point(ch, t, hold=1.4, side=1, up=0.0):
    i = 0 if side < 0 else 1
    a, e = ch.arms[i], ch.elbows[i]
    key(a, "rotation_euler", f(t), _rest_arm(ch, i))
    key(a, "rotation_euler", f(t + 0.12), (0.3, side * 0.1, 0))          # anticipation: pull back
    key(a, "rotation_euler", f(t + 0.35), (-1.55 - up, -side * 0.15, 0))  # thrust, slight overshoot
    key(a, "rotation_euler", f(t + 0.5), (-1.4 - up, -side * 0.12, 0))
    key(e, "rotation_euler", f(t + 0.35), (0, 0, 0))
    key(ch.torso, "rotation_euler", f(t + 0.35), (0.08, 0, 0))
    key(a, "rotation_euler", f(t + hold), (-1.4 - up, -side * 0.12, 0))
    key(a, "rotation_euler", f(t + hold + 0.4), _rest_arm(ch, i))
    key(ch.torso, "rotation_euler", f(t + hold + 0.4), (0, 0, 0))


def cheer(ch, t0, t1, jump=True):
    """Arms up and OUT (clear of the head), pumping; small real hops."""
    for i, side in enumerate((-1, 1)):
        a = ch.arms[i]
        key(a, "rotation_euler", f(t0), _rest_arm(ch, i))
        t, n = t0 + 0.28, 0
        while t < t1:
            key(a, "rotation_euler", f(t), (-0.15, -side * (2.2 if (n + i) % 2 else 1.95), 0))
            t += 0.3
            n += 1
        key(a, "rotation_euler", f(t1 + 0.4), _rest_arm(ch, i))
    t, n = t0, 0
    while t < t1:
        key(ch.torso, "rotation_euler", f(t), (-0.05, 0.06 * (1 if n % 2 else -1), 0))
        t += 0.4
        n += 1
    key(ch.torso, "rotation_euler", f(t1 + 0.4), (0, 0, 0))
    if jump:
        fr = f(t0 + 0.25)
        while fr + 10 <= f(t1):                  # small real hops: crouch, air, landing
            fr = L.motion(ch).hop(fr, 0.13, crouch=0.06, pre=5) + 7


def shrug(ch, t, hold=1.0):
    for i, side in enumerate((-1, 1)):
        a, e = ch.arms[i], ch.elbows[i]
        key(a, "rotation_euler", f(t), _rest_arm(ch, i))
        key(e, "rotation_euler", f(t), (0, 0, 0))
        key(a, "rotation_euler", f(t + 0.3), (-0.3, -side * 0.9, 0))
        key(e, "rotation_euler", f(t + 0.3), (-1.4, 0, 0))
        key(a, "rotation_euler", f(t + 0.3 + hold), (-0.3, -side * 0.9, 0))
        key(a, "rotation_euler", f(t + 0.7 + hold), _rest_arm(ch, i))
        key(e, "rotation_euler", f(t + 0.7 + hold), (0, 0, 0))
    key(ch.head, "rotation_euler", f(t + 0.3), (0, 0.25, 0))
    key(ch.head, "rotation_euler", f(t + 0.7 + hold), (0, 0, 0))
    L.motion(ch).dip([(f(t), 0), (f(t + 0.15), -0.02), (f(t + 0.35), -0.004), (f(t + 0.3 + hold), -0.004), (f(t + 0.7 + hold), 0)])


def walk(ch, t0, t1, to, run=False):
    """Walk or run to `to`: planted feet never slide, knees bend forward, arms swing against the legs (legs.py)."""
    ar = getattr(ch, "arm_rest", 0.22)
    amp = 0.75 if run else 0.5
    for i in range(2):
        key(ch.arms[i], "rotation_euler", f(t0), _rest_arm(ch, i))
        key(ch.elbows[i], "rotation_euler", f(t0), (0, 0, 0))
    L.motion(ch).last_gait = L.motion(ch).walk(f(t0), f(t1), to, run)
    for fr, i in L.motion(ch).last_gait:
        for j, side in enumerate((-1, 1)):
            key(ch.arms[j], "rotation_euler", fr, ((1 if j == i else -1) * amp, -side * ar, 0))
            key(ch.elbows[j], "rotation_euler", fr, (-0.9 if run else -0.25, 0, 0))
    lean = 0.17 if run else 0.05
    gait = L.motion(ch).last_gait
    if gait:
        key(ch.torso, "rotation_euler", f(t0), (0, 0, 0))
        for fr, i in gait:
            key(ch.torso, "rotation_euler", fr, (lean, 0, 0.12 * (1 if i else -1)))
            key(ch.head, "rotation_euler", fr, (-lean * 0.7, 0, -0.1 * (1 if i else -1)))
        key(ch.torso, "rotation_euler", f(t1 + 0.2), (0, 0, 0))
        key(ch.head, "rotation_euler", f(t1 + 0.2), (0, 0, 0))
    for i in range(2):
        key(ch.arms[i], "rotation_euler", f(t1 + 0.25), _rest_arm(ch, i))
        key(ch.elbows[i], "rotation_euler", f(t1 + 0.25), (0, 0, 0))


def turn(ch, t, rz, dur=0.35):
    """Turn on the spot with real steps."""
    L.motion(ch).turn(f(t), f(t + dur), rz)


def kick(ch, t, leg=1, reach=1.0):
    m = L.motion(ch)                  # (frame, forward, height, pitch) of the kicking foot
    m.swing(leg, [(f(t - 0.4), 0, 0, 0), (f(t - 0.15), -0.22, 0.12, 0.8), (f(t) - 2, -0.02, 0.04, 0.3), (f(t), 0.24 * reach, 0.09, -0.35),
                  (f(t + 0.13), 0.29 * reach, 0.15, -0.6), (f(t + 0.35), 0.1, 0.08, -0.1), (f(t + 0.6), 0, 0, 0)])
    m.dip([(f(t - 0.35), 0), (f(t - 0.12), -0.03), (f(t), -0.01), (f(t + 0.6), 0)])
    sd = -1 if leg == 0 else 1             # weight over the standing leg, body turns into the strike, arms balance
    m.shift([(f(t - 0.45), 0), (f(t - 0.2), -sd * 0.05), (f(t + 0.25), -sd * 0.05), (f(t + 0.65), 0)])
    for tt, x, y, z in ((-0.4, 0, 0, 0), (-0.15, 0.12, -sd * 0.08, -sd * 0.28), (0, -0.16, -sd * 0.1, sd * 0.22), (0.15, -0.18, -sd * 0.08, sd * 0.3), (0.6, 0, 0, 0)):
        key(ch.torso, "rotation_euler", f(t + tt), (x, y, z))
        key(ch.head, "rotation_euler", f(t + tt), (-x * 0.5 + (0.12 if tt in (-0.15, 0) else 0), 0, -z * 0.8))
    for h in (0, 1):
        q = -1 if h == 0 else 1
        fwd = -1 if h == leg else 1
        key(ch.arms[h], "rotation_euler", f(t - 0.4), _rest_arm(ch, h))
        key(ch.arms[h], "rotation_euler", f(t - 0.15), (-0.5 * fwd, -q * 0.9, 0))
        key(ch.arms[h], "rotation_euler", f(t + 0.05), (0.6 * fwd, -q * 1.0, 0))
        key(ch.arms[h], "rotation_euler", f(t + 0.6), _rest_arm(ch, h))


def bow(ch, t, hold=0.8):
    for tt, x in ((0, 0), (0.4, 0.42), (0.4 + hold, 0.42), (0.9 + hold, 0)):
        key(ch.torso, "rotation_euler", f(t + tt), (x, 0, 0))
        key(ch.head, "rotation_euler", f(t + tt), (x * 0.35, 0, 0))


def jump(ch, t, h=0.5):
    """Crouch with the arms back, arms up at take-off, gravity, soft landing."""
    f2 = L.motion(ch).hop(f(t), h, crouch=0.1, pre=9)
    for i, side in enumerate((-1, 1)):
        a = ch.arms[i]
        key(a, "rotation_euler", f(t) - 9, _rest_arm(ch, i))
        key(a, "rotation_euler", f(t) - 3, (0.6, -side * 0.5, 0))
        key(a, "rotation_euler", f(t) + 4, (-0.4, -side * 1.8, 0))
        key(a, "rotation_euler", f2, (-0.2, -side * 1.2, 0))
        key(a, "rotation_euler", f2 + 12, _rest_arm(ch, i))
    for fr, x in ((f(t) - 9, 0), (f(t) - 3, 0.22), (f(t) + 3, -0.06), (f2 + 3, 0.18), (f2 + 13, 0)):
        key(ch.torso, "rotation_euler", fr, (x, 0, 0))


def write(ch, t0, t1):
    a, e = ch.arms[1], ch.elbows[1]
    key(a, "rotation_euler", f(t0), (-1.0, -0.1, 0))
    key(e, "rotation_euler", f(t0), (-0.9, 0, 0))
    t = t0
    i = 0
    while t < t1:
        key(a, "rotation_euler", f(t), (-1.0 + (0.08 if i % 2 else 0), -0.1 - (0.06 if i % 3 else 0), 0))
        t += 0.2
        i += 1
    for tt, x in ((t0 - 0.3, 0), (t0, 1), (t1, 1), (t1 + 0.5, 0)):        # looks down at the paper, the face stays visible under the hat
        key(ch.torso, "rotation_euler", f(tt), (0.12 * x, 0, 0))
        key(ch.head, "rotation_euler", f(tt), (0.08 * x, 0, 0))
        if tt > t1:
            key(a, "rotation_euler", f(tt), _rest_arm(ch, 1))
            key(e, "rotation_euler", f(tt), (0, 0, 0))


def angry(ch, t0, t1):
    """Stomping, fists on hips."""
    for i, side in enumerate((-1, 1)):
        key(ch.arms[i], "rotation_euler", f(t0), (0.3, -side * 0.6, 0))
        key(ch.elbows[i], "rotation_euler", f(t0), (-1.8, 0, 0))
        key(ch.arms[i], "rotation_euler", f(t1), (0.3, -side * 0.6, 0))
        key(ch.arms[i], "rotation_euler", f(t1 + 0.4), _rest_arm(ch, i))
        key(ch.elbows[i], "rotation_euler", f(t1 + 0.4), (0, 0, 0))
    t = t0
    n = 0
    while t < t1:
        m = L.motion(ch)
        m.step(n % 2, f(t), f(t + 0.22), m.foot_at(n % 2, f(t)), height=0.1)      # stomp
        t += 0.4
        n += 1


def cover_ears(ch, t0, t1):
    for i, side in enumerate((-1, 1)):
        key(ch.arms[i], "rotation_euler", f(t0), _rest_arm(ch, i))
        key(ch.arms[i], "rotation_euler", f(t0 + 0.3), (0, -side * 2.2, 0))
        key(ch.elbows[i], "rotation_euler", f(t0 + 0.3), (0, side * 1.3, 0))
        key(ch.arms[i], "rotation_euler", f(t1), (0, -side * 2.2, 0))
    t = t0 + 0.3
    while t < t1:
        key(ch.head, "rotation_euler", f(t), (0, 0.15, 0))
        key(ch.head, "rotation_euler", f(t + 0.2), (0, -0.15, 0))
        t += 0.4


def hold_up(ch, t, side=1):
    """Holds something up beside the shoulder, for the viewer to see (never in front of the face)."""
    i = 0 if side < 0 else 1
    B.state(ch)
    ch.busy_hands.add(i)
    key(ch.arms[i], "rotation_euler", f(t), _rest_arm(ch, i))
    key(ch.elbows[i], "rotation_euler", f(t), (0, 0, 0))
    key(ch.arms[i], "rotation_euler", f(t + 0.35), (-0.55, -side * 1.25, 0))
    key(ch.elbows[i], "rotation_euler", f(t + 0.35), (-0.8, 0, 0))
    key(ch.arms[i], "rotation_euler", f(t + 0.6), (-0.5, -side * 1.15, 0))
    key(ch.elbows[i], "rotation_euler", f(t + 0.6), (-0.8, 0, 0))


def throw(ch, t, ball=True):
    """Both hands ready, wind-up with the body, release at t, follow-through."""
    if ball:
        x, y, z = B.chest(ch)
        B.grip(ch, [(f(t - 0.6), (x, y, z)), (f(t - 0.36), (x, y, z)), (f(t - 0.14), (x + (0.0 if ch.spec["build"] == "round" else 0.05), y + 0.03, z - 0.03)), (f(t), (x, y - (0.02 if ch.spec["build"] == "round" else 0.055), z + 0.08))])
    for h, pts in ((1, ((-0.6, None), (-0.4, (-1.15, -0.45, 0)), (-0.14, (0.55, -0.95, 0)), (0.03, (-1.75, -0.6, 0)), (0.25, (-0.9, -0.2, 0)), (0.7, None))),
                   (0, ((-0.6, None), (-0.4, (-1.1, 0.5, 0)), (-0.14, (-1.2, 0.6, 0)), (0.05, (0.35, 0.6, 0)), (0.7, None)))):
        for tt, e in pts:
            key(ch.arms[h], "rotation_euler", f(t + tt), e or _rest_arm(ch, h))
    for tt, x in ((-0.6, 0), (-0.14, -1.0), (0.03, -0.1), (0.7, 0)):
        key(ch.elbows[1], "rotation_euler", f(t + tt), (x, 0, 0))
    for tt, x, z in ((-0.6, 0, 0), (-0.14, -0.1, -0.35), (0.06, 0.18, 0.3), (0.7, 0, 0)):
        key(ch.torso, "rotation_euler", f(t + tt), (x, 0, z))
    L.motion(ch).dip([(f(t - 0.5), 0), (f(t - 0.14), -0.04), (f(t + 0.1), -0.015), (f(t + 0.6), 0)])


def catch(ch, t, t1):
    """Both hands close on the ball in front of the chest, give with it and keep it there until t1."""
    x, y, z = B.chest(ch)
    B.grip(ch, [(f(t), (x, y - (0.02 if ch.spec["build"] == "round" else 0.05), z + 0.06)), (f(t + 0.25), (x, y, z - 0.03)), (max(f(t + 0.45), f(t1)), (x, y, z))])
    for h, q in ((0, -1), (1, 1)):
        for tt, a, e in ((t - 0.4, None, 0), (t - 0.1, (-1.35, -q * 0.3, 0), -0.1), (t + 0.12, (-1.0, -q * 0.22, 0), -0.35), (max(t + 0.2, t1), (-1.0, -q * 0.22, 0), -0.35), (max(t + 0.2, t1) + 0.3, None, 0)):
            key(ch.arms[h], "rotation_euler", f(tt), a or _rest_arm(ch, h))
            key(ch.elbows[h], "rotation_euler", f(tt), (e, 0, 0))
    for tt, x in ((t - 0.3, 0), (t - 0.05, -0.04), (t + 0.15, 0.1), (t + 0.5, 0)):
        key(ch.torso, "rotation_euler", f(tt), (x, 0, 0))


def sew(ch, t0, t1):
    """Busy hands in front of the chest: sewing, building, filling a ball."""
    t, i = t0, 0
    for h, q in ((0, -1), (1, 1)):
        key(ch.arms[h], "rotation_euler", f(t0 - 0.3), _rest_arm(ch, h))
        key(ch.elbows[h], "rotation_euler", f(t0 - 0.3), (0, 0, 0))
    while t < t1:
        for h, q in ((0, -1), (1, 1)):
            up = 0.25 if (i + h) % 2 else 0.0
            key(ch.arms[h], "rotation_euler", f(t), (-0.95 - up, -q * 0.2, 0))
            key(ch.elbows[h], "rotation_euler", f(t), (-0.45 + up * 0.8, 0, 0))
        key(ch.torso, "rotation_euler", f(t), (0.12, 0, 0.05 * (1 if i % 2 else -1)))
        key(ch.head, "rotation_euler", f(t), (0.08, 0, 0.08 * (1 if i % 4 < 2 else -1)))
        t, i = t + 0.3, i + 1
    for h in (0, 1):
        key(ch.arms[h], "rotation_euler", f(t1 + 0.4), _rest_arm(ch, h))
        key(ch.elbows[h], "rotation_euler", f(t1 + 0.4), (0, 0, 0))


def palm(ch, t, t1, side=1, flicks=0):
    """Holds out an open hand, palm up: to receive something, or (flicks = number of tosses, 0.42 s apart) to toss it over."""
    i = 0 if side < 0 else 1
    B.state(ch)
    ch.busy_hands.add(i)
    for tt, a, e in ((t, None, 0), (t + 0.35, (-0.62, -side * 0.12, 0), -0.78), (t1, (-0.62, -side * 0.12, 0), -0.78), (t1 + 0.4, None, 0)):
        key(ch.arms[i], "rotation_euler", f(tt), a or _rest_arm(ch, i))
        key(ch.elbows[i], "rotation_euler", f(tt), (e, 0, 0))
    for j in range(flicks):
        tt = t + 0.7 + j * 0.42
        for d, e in ((-0.14, -0.78), (-0.05, -0.62), (0.03, -0.98), (0.16, -0.78)):
            key(ch.elbows[i], "rotation_euler", f(tt + d), (e, 0, 0))


def vote(ch, t, t1, side=1):
    """One hand straight up, beside the head."""
    i = 0 if side < 0 else 1
    for tt, a in ((t, None), (t + 0.3, (-0.15, -side * 2.25, 0)), (t + 0.42, (-0.15, -side * 2.1, 0)), (t1, (-0.15, -side * 2.1, 0)), (t1 + 0.4, None)):
        key(ch.arms[i], "rotation_euler", f(tt), a or _rest_arm(ch, i))


def hidefoot(ch, t, t1, leg=0):
    """Stands on one leg and hides the other foot behind it, with worried little looks down."""
    m, sd = L.motion(ch), (-1 if leg == 0 else 1)
    m.swing(leg, [(f(t), 0, 0, 0), (f(t + 0.35), -0.14, 0.14, 0.7), (f(t1), -0.14, 0.14, 0.7), (f(t1 + 0.35), 0, 0, 0)])
    m.shift([(f(t), 0), (f(t + 0.3), -sd * 0.07), (f(t1), -sd * 0.07), (f(t1 + 0.4), 0)])
    tt, i = t + 0.3, 0
    while tt < t1:
        for h, q in ((0, -1), (1, 1)):
            key(ch.arms[h], "rotation_euler", f(tt), (0.1, -q * (0.75 + 0.12 * (1 if (i + h) % 2 else -1)), 0))
        key(ch.torso, "rotation_euler", f(tt), (0.04, 0.05 * (1 if i % 2 else -1), 0))
        key(ch.head, "rotation_euler", f(tt), (0.22 if i % 3 == 0 else 0.0, 0, 0.12 * (1 if i % 2 else -1)))
        tt, i = tt + 0.45, i + 1
    for h in (0, 1):
        key(ch.arms[h], "rotation_euler", f(t1 + 0.4), _rest_arm(ch, h))


def carry(ch, F):
    """Carries a ball in both hands through the whole shot."""
    B.grip(ch, [(0, B.chest(ch)), (F + 2, B.chest(ch))])


def hip(ch, t, side=1):
    """Strikes the ball with the hip (Mesoamerican ball game)."""
    m = L.motion(ch)
    m.shift([(f(t - 0.5), 0), (f(t - 0.18), -side * 0.07), (f(t), side * 0.1), (f(t + 0.2), side * 0.07), (f(t + 0.6), 0)])
    m.dip([(f(t - 0.5), 0), (f(t - 0.18), -0.07), (f(t), -0.04), (f(t + 0.6), 0)])
    for tt, y, z in ((-0.5, 0, 0), (-0.18, side * 0.15, -side * 0.3), (0, -side * 0.3, side * 0.25), (0.6, 0, 0)):
        key(ch.torso, "rotation_euler", f(t + tt), (0.1 if y else 0, y, z))
    for h, q in ((0, -1), (1, 1)):
        key(ch.arms[h], "rotation_euler", f(t - 0.5), _rest_arm(ch, h))
        key(ch.arms[h], "rotation_euler", f(t - 0.1), (-0.5, -q * 1.5, 0))
        key(ch.arms[h], "rotation_euler", f(t + 0.15), (-0.4, -q * 1.6, 0))
        key(ch.arms[h], "rotation_euler", f(t + 0.6), _rest_arm(ch, h))


def swing(ch, t):
    """Golf swing across the body."""
    for h, q in ((0, -1), (1, 1)):
        for tt, e in ((-0.8, (-0.45, -q * 0.35, 0)), (-0.25, (-0.6, -1.3 if h else -0.2, 0)), (0, (-0.5, -q * 0.3, 0)), (0.25, (-0.8, 0.4 if h else 1.4, 0)), (0.9, None)):
            key(ch.arms[h], "rotation_euler", f(t + tt), e or _rest_arm(ch, h))
    for tt, z in ((-0.8, 0), (-0.25, -0.55), (0, 0.1), (0.25, 0.6), (0.9, 0)):
        key(ch.torso, "rotation_euler", f(t + tt), (0.14 if z else 0, 0, z))


def shift(ch, t, side=1):
    m = L.motion(ch)
    m.shift([(f(t), 0), (f(t + 0.5), side * 0.05), (f(t + 1.3), side * 0.05), (f(t + 1.8), 0)])
    for tt, y in ((0, 0), (0.5, -side * 0.07), (1.3, -side * 0.07), (1.8, 0)):
        key(ch.torso, "rotation_euler", f(t + tt), (0, y, 0))
        key(ch.head, "rotation_euler", f(t + tt), (0, -y * 0.7, -y * 1.6))


def nod(ch, t):
    for tt, x in ((0, 0), (0.18, 0.16), (0.36, -0.02), (0.54, 0.14), (0.8, 0)):
        key(ch.head, "rotation_euler", f(t + tt), (x, 0, 0))


def glance(ch, t, yaw=0.4):
    for tt, z in ((0, 0), (0.25, yaw), (0.9, yaw * 0.9), (1.25, 0)):
        key(ch.head, "rotation_euler", f(t + tt), (0, 0, z))
        key(ch.torso, "rotation_euler", f(t + tt), (0, 0, z * 0.25))


def on_hip(ch, t, t1, side=1):
    h = 0 if side < 0 else 1
    if h in B_hands(ch):
        return
    for tt, a, e in ((t, None, 0), (t + 0.35, (0.35, -side * 0.75, 0), -1.5), (t1, (0.35, -side * 0.75, 0), -1.5), (t1 + 0.4, None, 0)):
        key(ch.arms[h], "rotation_euler", f(tt), a or _rest_arm(ch, h))
        key(ch.elbows[h], "rotation_euler", f(tt), (e, 0, 0))


SPAN = {"kick": (0.45, 0.7), "throw": (0.65, 0.7), "jump": (0.35, 1.1), "bow": (0, 1.8), "hip": (0.5, 0.7), "header": (0.4, 1), "swing": (0.8, 1.0), "shrug": (0, 1.8), "holdup": (0, 0.6),
        "turn": (0, 0.5), "look": (0, 0.6), "shift": (0, 1.8), "nod": (0, 0.8), "glance": (0, 1.25)}


def spans(acts, cid):
    out = []
    for a in acts:
        if a[0] != cid:
            continue
        t = a[2]
        if a[1] in SPAN:
            out.append((t - SPAN[a[1]][0], t + SPAN[a[1]][1]))
        elif a[1] == "point":
            out.append((t, t + (a[3] if len(a) > 3 else 1.4) + 0.4))
        else:
            out.append((t, (a[3] if len(a) > 3 else t + 1) + 0.3))
    return sorted(out)


def fill_gaps(acts, cast, dur):
    """Nobody freezes: small natural actions wherever a character would stand still for long."""
    import random
    n = 0
    for k_, (cid, ch) in enumerate(cast.items()):
        r = random.Random(sum(map(ord, cid)) + k_)
        t = 0.2 + r.random() * 0.4
        busy = spans(acts, cid)
        while t < dur - 0.9:
            hit = next((b for b in busy if b[0] - 0.1 < t + 1.2 and t < b[1]), None)
            if hit:
                t = max(t + 0.1, hit[1] + 0.15)
                continue
            q = r.choice(("shift", "nod", "glance", "shift", "glance", "hip"))
            if q == "shift":
                ACTS["shift"](ch, t, r.choice((-1, 1)))
            elif q == "nod":
                ACTS["nod"](ch, t)
            elif q == "glance":
                ACTS["glance"](ch, t, r.choice((-1, 1)) * r.uniform(0.25, 0.45))
            else:
                ACTS["on_hip"](ch, t, min(dur, t + 1.6), r.choice((-1, 1)))
            n += 1
            t += r.uniform(1.5, 2.1)
    return n


def look(ch, t, yaw=0.0, pitch=0.0):
    key(ch.head, "rotation_euler", f(t), tuple(ch.head.rotation_euler))
    key(ch.head, "rotation_euler", f(t + 0.3), (pitch, 0, yaw))


def path(obj, pts, spin=None):
    """Keyframe an object (ball) through [(t, (x,y,z)), ...]."""
    for t, p in pts:
        key(obj, "location", f(t), p)
    if spin:
        key(obj, "rotation_euler", f(pts[0][0]), (0, 0, 0))
        key(obj, "rotation_euler", f(pts[-1][0]), spin)


for _n in ("idle", "talk", "point", "cheer", "shrug", "walk", "turn", "kick", "bow", "jump", "write", "angry", "cover_ears", "hold_up", "throw", "catch", "look", "hip", "swing", "shift", "nod", "glance", "on_hip", "sew", "hidefoot", "palm", "vote"):
    globals()[_n] = act(globals()[_n])
ACTS = {"talk": talk, "point": point, "cheer": cheer, "shrug": shrug, "walk": walk, "turn": turn, "kick": kick, "bow": bow,
        "jump": jump, "write": write, "angry": angry, "ears": cover_ears, "holdup": hold_up, "throw": throw, "look": look, "catch": catch, "hip": hip, "header": jump, "swing": swing, "shift": shift, "nod": nod, "glance": glance, "on_hip": on_hip, "sew": sew, "hidefoot": hidefoot, "palm": palm, "vote": vote}
