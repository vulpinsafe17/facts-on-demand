"""The upper body of the cast3d characters, in layers (nothing cuts through anything, whole-body motion).

Every act becomes a TRACK per pivot; bake() mixes them frame by frame: rest -> acts in the order they start (fading in and
out) -> additive motion (breathing, talking) -> arms moved clear of head and body. cloth() lets the hem give way to the legs.
Plain arithmetic on the pivots, so hand_world()/head_world() work without evaluating the scene."""
import math
from mathutils import Euler, Matrix, Vector
import legs as L

FADE_IN, FADE_OUT = 6, 9
CH = ("head", "torso", "arm0", "arm1", "el0", "el1")
HEAD_C, HEAD_R = 0.33, 0.40          # skull centre above the neck pivot, radius with hair
UPPER, HAND = 0.21, 0.215            # shoulder-elbow, elbow-hand
BALL_R, MITT = 0.13, 0.068           # the mittens press 1.2 cm into the leather: a grip, never a gap


def ss(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def pivots(ch):
    return dict(head=ch.head, torso=ch.torso, arm0=ch.arms[0], arm1=ch.arms[1], el0=ch.elbows[0], el1=ch.elbows[1])


class Track:
    __slots__ = ("pts", "add", "act", "stay")

    def __init__(self, pts, add, act, stay):
        self.pts, self.add, self.act, self.stay = pts, add, act, stay

    def value(self, f):
        p = self.pts
        if f <= p[0][0]:
            return p[0][1]
        for (a, x), (b, y) in zip(p, p[1:]):
            if a <= f <= b:
                u = ss((f - a) / max(1, b - a))
                return tuple(i + (j - i) * u for i, j in zip(x, y))
        return p[-1][1]

    def weight(self, f):
        a, b = self.pts[0][0], self.pts[-1][0]
        if f < a:
            return 0.0
        w = ss((f - a + 1) / FADE_IN)
        return w if self.stay or f < b else w * (1 - ss((f - b + 1) / FADE_OUT))


def state(ch):
    if not hasattr(ch, "layers"):
        ch.layers = {c: [] for c in CH}
        ch.owner = {o.name: c for c, o in pivots(ch).items()}
        ch.busy_hands = set()
        ch.grips = []
    return ch.layers


def rest_of(ch, c):
    return (0, ch.arm_rest, 0) if c == "arm0" else (0, -ch.arm_rest, 0) if c == "arm1" else (0.0, 0.0, 0.0)


def commit(ch, rec, act, add):
    """rec: {channel: {frame: value}} written by one act."""
    for c, d in rec.items():
        pts = sorted(d.items())
        r = rest_of(ch, c)
        stay = not add and max(abs(a - b) for a, b in zip(pts[-1][1], r)) > 0.02
        state(ch)[c].append(Track(pts, add, act, stay))


def _R(e):
    return Euler(e, "XYZ").to_matrix()


def _arm_pts(ch, i, arm, el):
    sh = Vector(ch.arms[i].location)
    A = _R(arm)
    e = sh + A @ Vector((0, 0, -UPPER))
    B_ = A @ _R(el)
    return e, e + B_ @ Vector((0, 0, -HAND * 0.55)), e + B_ @ Vector((0, 0, -HAND))


def _clear(ch, i, arm, el, head, touch):
    """Smallest outward turn of the arm that keeps it out of the head and the body."""
    sd = -1 if i == 0 else 1
    hc = Vector((0, 0, 0.5)) + _R(head) @ Vector((0, 0, HEAD_C))
    ax, ay = (0.375, 0.36) if ch.spec["build"] == "round" else (0.25, 0.21)

    def ok(a):
        e, m, h = _arm_pts(ch, i, a, el)
        if not touch and any((p - hc).length < HEAD_R + r for p, r in ((e, 0.06), (m, 0.06), (h, 0.075))):
            return False
        for p, r in ((m, 0.05), (h, 0.07)):
            if -0.22 < p.z < 0.4:
                q = 1.0 if p.z < 0.2 else 1 - (p.z - 0.2) * 0.9
                if (p.x / (ax * q + r)) ** 2 + (p.y / (ay * q + r)) ** 2 < 0.95:
                    return False
        return True
    if ok(arm):
        return arm
    out = -sd * (1.95 if _arm_pts(ch, i, arm, el)[2].z > 0.38 else 0.75)
    for n in range(1, 21):
        u = n / 20
        a = (arm[0] * (1 - 0.6 * u), arm[1] + (out - arm[1]) * u, arm[2] * (1 - u))
        if ok(a):
            break
    return a


# ------------------------------------------------------------------ holding a ball
def chest(ch):
    return (0.0, -0.44, 0.22) if ch.spec["build"] == "round" else (0.0, -0.325, 0.21)


def grip(ch, pts):
    """Both hands hold a ball: [(frame, ball centre in torso space), ...]. The ball is where the hands are, the hands are ON it."""
    state(ch)
    ch.grips.append(sorted(pts))
    ch.busy_hands.update((0, 1))


def grips(ch):
    """Grips in time order; a catch that leads into a throw is one single grip."""
    state(ch)
    out = []
    for g in sorted(ch.grips):
        if out and g[0][0] - out[-1][-1][0] <= 22:
            end = out[-1][-1][0]
            out[-1] = out[-1] + [p for p in g if p[0] > end]
        else:
            out.append(list(g))
    return out


def ball_local(g, f):
    if f <= g[0][0]:
        return Vector(g[0][1])
    for (a, x), (b, y) in zip(g, g[1:]):
        if a <= f <= b:
            return Vector(x).lerp(Vector(y), ss((f - a) / max(1, b - a)))
    return Vector(g[-1][1])


def grip_at(ch, f):
    """World position of the held ball, or None."""
    for g in grips(ch):
        if g[0][0] <= f <= g[-1][0]:
            return base(ch, f) @ ball_local(g, f)
    return None


def _reach(sh, T, sd):
    """Two-bone IK -> (upper arm matrix, elbow bend, how far the hand falls short)."""
    d = T - sh
    n = d.length
    short = max(0.0, n - (UPPER + HAND - 0.002))
    n = max(abs(UPPER - HAND) + 0.03, min(UPPER + HAND - 0.002, n))
    u = d.normalized()
    pole = Vector((sd * 0.9, 0.25, -0.75))
    pole = (pole - u * pole.dot(u)).normalized()
    ca = (UPPER ** 2 + n ** 2 - HAND ** 2) / (2 * UPPER * n)
    e = u * (UPPER * ca) + pole * (UPPER * math.sqrt(max(0.0, 1 - ca * ca)))
    up, fo = e.normalized(), (u * n - e).normalized()
    z = -up
    y = -(fo - up * fo.dot(up))
    y = y.normalized() if y.length > 1e-5 else (up.cross(Vector((1, 0, 0)))).normalized()
    x = y.cross(z).normalized()
    return Matrix((x, z.cross(x), z)).transposed(), -math.acos(max(-1.0, min(1.0, up.dot(fo)))), short


def hold_balls(ch, P, F):
    ch.grip_short = 0.0
    for g in grips(ch):
        f0, f1 = g[0][0], g[-1][0]
        for f in range(max(0, f0 - 9), min(F + 1, f1 + 8) + 1):
            w = ss((f - f0 + 9) / 8) if f < f0 else 1 - ss((f - f1) / 8) if f > f1 else 1.0
            gap = 0.09 * ss((f0 - f) / 6) if f < f0 else 0.07 * ss((f - f1) / 4) if f > f1 else 0.0
            c = ball_local(g, f)
            for i, sd in ((0, -1), (1, 1)):
                n = Vector((sd * 0.95, 0.06, -0.3)).normalized()
                A, bend, short = _reach(Vector(ch.arms[i].location), c + n * (BALL_R + MITT - 0.012 + gap), sd)
                if f0 <= f <= f1:
                    ch.grip_short = max(ch.grip_short, short)
                for key, m in ((f"arm{i}", A), (f"el{i}", _R((bend, 0, 0)))):
                    q = _R(P[key][f]).to_quaternion().slerp(m.to_quaternion(), w)
                    P[key][f] = tuple(q.to_euler("XYZ", Euler(P[key][max(0, f - 1)])))
        for i in (0, 1):                              # back to the acts without a jump of a whole turn
            for f in range(max(1, f1 + 1), F + 2):
                P[f"arm{i}"][f] = tuple(Euler(P[f"arm{i}"][f]).to_quaternion().to_euler("XYZ", Euler(P[f"arm{i}"][f - 1])))


def bake(ch, F):
    lay = state(ch)
    P = {c: [None] * (F + 2) for c in CH}
    for c in CH:
        ab = sorted([t for t in lay[c] if not t.add], key=lambda t: t.pts[0][0])
        ad = [t for t in lay[c] if t.add]
        for f in range(F + 2):
            v = rest_of(ch, c)
            for t in ab:
                w = t.weight(f)
                if w > 0:
                    v = tuple(a + (b - a) * w for a, b in zip(v, t.value(f)))
            for t in ad:
                v = tuple(a + b * t.weight(f) for a, b in zip(v, t.value(f)))
            P[c][f] = v
    for i in (0, 1):
        el, arm = P[f"el{i}"], P[f"arm{i}"]
        touch = [any(t.act == "cover_ears" and t.weight(f) > 0.05 for t in lay[f"arm{i}"]) for f in range(F + 2)]
        d = [tuple(a - b for a, b in zip(_clear(ch, i, arm[f], el[f], P["head"][f], touch[f]), arm[f])) for f in range(F + 2)]
        n = lambda v: sum(abs(x) for x in v)
        new = []
        for f in range(F + 2):                        # the strongest correction nearby, eased in: nothing snaps
            best = max(((n(d[g]) * (1 - abs(g - f) / 7), g) for g in range(max(0, f - 6), min(F + 2, f + 7))), key=lambda q: q[0])
            k = 1 - abs(best[1] - f) / 7
            new.append(d[f] if n(d[f]) >= best[0] else tuple(x * k for x in d[best[1]]))
        for f in range(F + 2):
            arm[f] = tuple(a + b for a, b in zip(arm[f], new[f]))
    hold_balls(ch, P, F)
    ch.P = P
    for c, o in pivots(ch).items():
        b = L._Baker(o, "rotation_euler")
        for f in range(1, F + 1):
            b.put(f, P[c][f])
        b.linear()


# ------------------------------------------------------------------ where things are
def _f(ch, f):
    return max(1, min(len(ch.root_path) - 1, f))


def base(ch, f):
    f = _f(ch, f)
    return (Matrix.Translation(ch.root_path[f]) @ Matrix.Rotation(ch.rz_path[f], 4, "Z")
            @ Matrix.Translation((ch.sway_path[f], 0, ch.hip_path[f])) @ _R(ch.P["torso"][f]).to_4x4())


def hand_world(ch, i, f, beyond=0.0):
    f = _f(ch, f)
    A = _R(ch.P[f"arm{i}"][f])
    return base(ch, f) @ (Vector(ch.arms[i].location) + A @ Vector((0, 0, -UPPER)) + A @ _R(ch.P[f"el{i}"][f]) @ Vector((0, 0, -HAND - beyond)))


def head_world(ch, f):
    return base(ch, f) @ (Vector((0, 0, 0.5)) + _R(ch.P["head"][_f(ch, f)]) @ Vector((0, 0, HEAD_C)))


def hip_world(ch, sd, f):
    return base(ch, f) @ Vector((sd * 0.27, -0.02, 0.05))


def toe_world(ch, i, f):
    ft = ch.foot_path[i][_f(ch, f)]
    ax, ay, az = ft.ankle()
    c, s = math.cos(ft.pitch), math.sin(ft.pitch)
    y, z = -0.14 * c + 0.06 * s, -0.14 * s - 0.06 * c
    return Vector((ax - math.sin(ft.yaw) * y, ay + math.cos(ft.yaw) * y, az + z))


# ------------------------------------------------------------------ cloth
def cloth(ch, F):
    """Hem shape keys (front/back x left/right), opened just enough for the legs."""
    objs = [o for o in ch.torso.children if o.type == "MESH" and any(q in o.name for q in ("-tunic", "-hemtrim", "-fronttrim"))]
    tun = next((o for o in objs if o.name.endswith("-tunic")), None)
    if tun is None:
        return
    hem, top = min(v.co.z for v in tun.data.vertices), 0.03
    if hem > -0.08:                       # jackets end above the legs
        return
    rad = {}
    for v in tun.data.vertices:
        q = round(v.co.z, 3)
        rad[q] = max(rad.get(q, 0), abs(v.co.y))
    lv = sorted(rad.items())

    def Rz(z):
        for (a, x), (b, y) in zip(lv, lv[1:]):
            if a <= z <= b:
                return x + (y - x) * (z - a) / max(1e-6, b - a)
        return lv[0][1]

    def w(z):
        return max(0.0, min(1.0, (top - z) / (top - hem))) ** 1.2
    need = {q: [0.0] * (F + 2) for q in ("fL", "fR", "bL", "bR")}
    for i, sd in enumerate((-1, 1)):
        for f in range(1, F + 1):
            th, gam, yaw, kb, pit = ch.leg_path[i][f]
            Z = Matrix.Rotation(yaw, 3, "Z")
            A = Z @ Matrix.Rotation(gam, 3, "Y") @ Matrix.Rotation(th, 3, "X")
            kn = A @ Vector((0, 0, -L.THIGH))
            an = kn + A @ Matrix.Rotation(kb, 3, "X") @ Vector((0, 0, -L.SHIN))
            C = Z @ Matrix.Rotation(pit, 3, "X")
            tw = _R(ch.P["torso"][f]).inverted()
            for p, r in ((kn * 0.8, 0.075), (kn, 0.075), ((kn + an) / 2, 0.08), (an, 0.095), (an + C @ Vector((0, -0.12, -0.06)), 0.08),
                         (an + C @ Vector((0, -0.18, -0.08)), 0.075), (an + C @ Vector((0, 0.08, -0.08)), 0.05)):
                q = tw @ p
                if q.z < hem - 0.05 or q.z > top:
                    continue
                z = max(hem, q.z)
                for tag, s in (("f", -1), ("b", 1)):
                    g = (s * q.y + r + 0.015 - Rz(z)) / max(0.25, w(z))
                    if g > 0:
                        key = tag + ("L" if sd < 0 else "R")
                        need[key][f] = max(need[key][f], min(0.6, g))
    if max(max(v) for v in need.values()) < 0.004:
        return
    for q, v in need.items():
        mx = [max(v[max(0, f - 2):f + 3]) for f in range(F + 2)]
        sm = [max(v[f], sum(mx[max(0, f - 2):f + 3]) / len(mx[max(0, f - 2):f + 3])) for f in range(F + 2)]
        sgn, sd = (-1 if q[0] == "f" else 1), (-1 if q[1] == "L" else 1)
        for o in objs:
            M = o.matrix_basis
            Mi = M.inverted()
            if not o.data.shape_keys:
                o.shape_key_add(name="Basis")
            kb = o.shape_key_add(name="cloth_" + q)
            for j, vt in enumerate(o.data.vertices):
                p = M @ vt.co
                a = w(p.z) * max(0.0, min(1.0, 0.5 + sgn * p.y / 0.16)) * max(0.0, min(1.0, 0.62 + sd * p.x / 0.3))
                kb.data[j].co = Mi @ (p + Vector((sd * 0.12 * a, sgn * a, 0.28 * a)))       # 1.0 = a metre out, and lifted
            last = None
            for f in range(1, F + 1):
                if last is not None and f < F and abs(sm[f] - last) < 1e-3 and abs(sm[f + 1] - last) < 1e-3:
                    continue
                kb.value = sm[f]
                kb.keyframe_insert("value", frame=f)
                last = sm[f]
