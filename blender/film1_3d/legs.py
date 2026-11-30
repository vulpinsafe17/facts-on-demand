"""Feet and legs for cast3d characters (PRODUCTION-RULES: feet stay on the ground, planted feet never slide).

The acts never key legs directly. They write INTENT into a Motion (where the root goes, where each foot is planted,
how far the hips dip); solve() then bakes hips, legs, knees and ankles for every frame with two-bone IK.
A foot without its own instruction stays exactly where it was last planted."""
import math
from mathutils import Euler, Matrix

FPS = 30
THIGH, SHIN, ANKLE = 0.22, 0.16, 0.12     # hip->knee, knee->ankle, ankle above the sole (cast3d)
HIP_REST = 0.5
REACH = THIGH + SHIN - 0.0005
TOE_Y, HEEL_Y = -0.18, 0.09               # sole ends, from the ankle (the face looks along -y)


def ss(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def wrap(a):
    return (a + math.pi) % math.tau - math.pi


class Foot:
    """Sole position (flat foot) + yaw; pitch > 0 = heel up on the toe, pitch < 0 = toe up on the heel."""
    __slots__ = ("x", "y", "z", "yaw", "pitch")

    def __init__(self, x, y, z=0.0, yaw=0.0, pitch=0.0):
        self.x, self.y, self.z, self.yaw, self.pitch = x, y, z, yaw, pitch

    def blend(self, o, u, lift=0.0, pitch=0.0):
        return Foot(lerp(self.x, o.x, u), lerp(self.y, o.y, u), lerp(self.z, o.z, u) + lift,
                    self.yaw + wrap(o.yaw - self.yaw) * u, pitch)

    def ankle(self):
        """World position of the ankle: the pivot end of the sole stays at the planted spot."""
        p = self.pitch
        piv = TOE_Y if p > 0 else HEEL_Y
        c, s = math.cos(p), math.sin(p)
        y = piv + (-piv * c - ANKLE * s)
        z = -piv * s + ANKLE * c
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        return (self.x - sy * y, self.y + cy * y, self.z + z)


class Motion:
    def __init__(self, ch):
        x, y, z = ch.root.location
        self.pos = {1: (x, y)}
        self.rz = {1: ch.root.rotation_euler.z}
        self.z0 = z
        self.air = {}                      # frame -> root height above the ground
        self.hips = []                     # list of {frame: dz}, added together
        self.shifts = []                   # sideways weight shifts, added together
        self.hip_x = abs(ch.legs[1].location.x)
        self.feet = [{1: self.neutral(0, 1)}, {1: self.neutral(1, 1)}]

    @staticmethod
    def _at(d, f):
        ks = [k for k in d if k <= f]
        return d[max(ks)] if ks else d[min(d)]

    def pos_at(self, f):
        return self._at(self.pos, f)

    def rz_at(self, f):
        return self._at(self.rz, f)

    def foot_at(self, i, f):
        return self._at(self.feet[i], f)

    def neutral(self, i, f):
        x, y = self.pos_at(f)
        return self.lane(i, x, y, self.rz_at(f))

    def lane(self, i, x, y, rz):
        s = (-1 if i == 0 else 1) * self.hip_x
        return Foot(x + math.cos(rz) * s, y + math.sin(rz) * s, self.z0, rz)

    def planted(self, i, f):
        """Where the foot stands (or will land): never a pose from the middle of a step, hop or kick."""
        b = self.foot_at(i, f)
        return b if abs(b.z - self.z0) < 0.005 and abs(b.pitch) < 0.05 else self.neutral(i, f)

    # ---------------------------------------------------------------- intents
    def dip(self, pts):
        """Hips follow [(frame, dz), ...] with soft in/out."""
        d = {}
        for (f0, a), (f1, b) in zip(pts, pts[1:]):
            for f in range(f0, f1 + 1):
                d[f] = lerp(a, b, ss((f - f0) / max(1, f1 - f0)))
        self.hips.append(d)

    def shift(self, pts):
        """Weight over one leg: hips move sideways, the feet stay."""
        n = len(self.hips)
        self.dip(pts)
        self.shifts.append(self.hips.pop(n))

    def step(self, i, f0, f1, to, height=0.07):
        a = self.foot_at(i, f0)
        for f in range(f0, f1 + 1):
            u = (f - f0) / max(1, f1 - f0)
            self.feet[i][f] = a.blend(to, ss(u), lift=height * math.sin(math.pi * u))
        self.feet[i][f1] = to

    def swing(self, i, pts):
        """Free foot path in front of the body: [(frame, forward, height, pitch), ...], smooth through every point."""
        busy = getattr(self, "busy", 0)             # never start a kick before the last step has landed
        if pts[0][0] < busy:
            pts = [(busy, 0, 0, 0)] + [p for p in pts if p[0] > busy + 1]
        n = len(pts)

        def slope(k, c):
            if k in (0, n - 1):
                return 0.0
            return (pts[k + 1][c] - pts[k - 1][c]) / (pts[k + 1][0] - pts[k - 1][0])
        base = self.planted(i, pts[0][0])
        for k in range(n - 1):
            a, b = pts[k], pts[k + 1]
            h = b[0] - a[0]
            for f in range(a[0], b[0] + 1):
                u = (f - a[0]) / h
                v = [(2 * u ** 3 - 3 * u * u + 1) * a[c] + (u ** 3 - 2 * u * u + u) * h * slope(k, c)
                     + (3 * u * u - 2 * u ** 3) * b[c] + (u ** 3 - u * u) * h * slope(k + 1, c) for c in (1, 2, 3)]
                rz = self.rz_at(f)
                self.feet[i][f] = Foot(base.x + math.sin(rz) * v[0], base.y - math.cos(rz) * v[0], base.z + max(0.0, v[1]) + self.air.get(f, 0.0), base.yaw, v[2])
        self.feet[i][pts[-1][0]] = base

    def turn(self, f0, f1, rz):
        """Turn on the spot with real steps; the standing foot stays planted. Returns the last frame."""
        a = self.rz_at(f0)
        d = wrap(rz - a)
        if abs(d) < 0.03:
            return f0
        n = 2 * max(1, math.ceil(abs(d) / 1.1))
        f1 = max(f1, f0 + 4 * n)
        for f in range(f0, f1 + 1):
            self.rz[f] = a + d * ss((f - f0) / (f1 - f0))
        x, y = self.pos_at(f0)
        first = 1 if d > 0 else 0
        for j in range(n):
            i = first if j % 2 == 0 else 1 - first
            part = a + d * min(1.0, (j // 2 + 1) / (n / 2))
            self.step(i, f0 + round((f1 - f0) * j / n), f0 + round((f1 - f0) * (j + 1) / n), self.lane(i, x, y, part), 0.05)
        return f1

    def walk(self, f0, f1, to, run=False):
        """Gait driven by the steps: body speed and planted feet always agree. Returns [(frame, forward foot), ...]."""
        x0, y0 = self.pos_at(f0)
        D = math.hypot(to[0] - x0, to[1] - y0)
        if D < 0.02 or f1 <= f0 + 2:
            return []
        rz = math.atan2(to[0] - x0, -(to[1] - y0))
        d = wrap(rz - self.rz_at(f0))
        if abs(d) > 1.3:                          # big turn: turn first, then go
            f0 = max(f0, min(self.turn(f0, f0 + 8, rz), f1 - 6))
            d = 0.0
        a = rz - d
        N = max(1, round(D / (0.52 if run else 0.36)))
        T = f1 - f0
        G = N + 1.0
        sw = 1.36 if run else 0.84                # swing length in steps (more than 1 = both feet in the air)
        ux, uy = (to[0] - x0) / D, (to[1] - y0) / D

        def body(g):                              # 0..N steps, soft start and stop
            if g < 1:
                return 0.5 * g * g
            if g > N:
                return N - 0.5 * (G - g) ** 2
            return g - 0.5
        start = [self.planted(0, f0), self.planted(1, f0)]
        self.busy = max(getattr(self, "busy", 0), f1)
        plan = [[], []]                           # per foot: (lift-off, landing, landing pose), in steps
        for j in range(1, N + 2):
            i = j % 2
            dist = min(j, N) * D / N
            plan[i].append((max(0.0, j - 0.5 - sw / 2), min(G, j - 0.5 + sw / 2), self.lane(i, x0 + ux * dist, y0 + uy * dist, rz)))
        h = 0.11 if run else 0.075
        for f in range(f0, f1 + 1):
            g = G * (f - f0) / T
            s = body(g) * D / N
            px, py = x0 + ux * s, y0 + uy * s
            self.pos[f] = (px, py)
            self.rz[f] = a + d * ss(g / min(1.0, G / 2))
            for i in (0, 1):
                cur, out = start[i], None
                for g0, g1, land in plan[i]:
                    if g >= g1:
                        cur = land
                        continue
                    back = (px - cur.x) * ux + (py - cur.y) * uy
                    roll = 0.55 * max(0.0, min(1.0, (back - 0.07) / 0.14))   # end of the stance: up on the toe
                    if g <= g0:
                        out = Foot(cur.x, cur.y, cur.z, cur.yaw, roll)
                    else:
                        u = (g - g0) / (g1 - g0)
                        if u < 0.45:
                            pit = (0.55 if g0 > 0.2 else 0.15 * math.sin(math.pi * u / 0.45)) * (1 - u / 0.45)
                        else:
                            pit = -0.22 * math.sin(math.pi * (u - 0.45) / 0.55)
                        out = cur.blend(land, ss(u), lift=h * math.sin(math.pi * u), pitch=pit)
                    break
                self.feet[i][f] = out or cur
        if run:
            for f in range(f0, f1 + 1):
                g = G * (f - f0) / T
                if 1 <= g <= N:
                    self.air[f] = 0.035 * (0.5 - 0.5 * math.cos(math.tau * (g - 0.5)))
        self.air[f1 + 1] = 0.0
        q = max(2, min(round(T / G), T // 3))
        down = 0.035 if run else 0.022
        self.dip([(f0, 0), (f0 + q, -down), (f1 - q, -down), (f1, 0)])
        for i in (0, 1):
            self.feet[i][f1] = self.lane(i, to[0], to[1], rz)
        return [(f0 + round(T * min(G, j - 0.5 + sw / 2) / G), j % 2) for j in range(1, N + 1)]

    def hop(self, f, height, crouch=0.09, pre=8):
        """Take off at frame f: crouch before, gravity in the air, the knees catch the landing. Returns the landing frame."""
        n = max(4, round(2 * math.sqrt(2 * height / 9.81) * FPS))
        f2 = f + n
        base = [self.planted(i, f - 1) for i in (0, 1)]
        for q in range(f, f2 + 1):
            u = (q - f) / n
            z = height * 4 * u * (1 - u)
            self.air[q] = z
            for i in (0, 1):
                b = base[i]
                self.feet[i][q] = Foot(b.x, b.y, self.z0 + z + 0.045 * math.sin(math.pi * u), b.yaw,
                                       0.5 * max(0.0, 1 - abs(u - 0.2) / 0.2))
        self.air[f2 + 1] = 0.0
        for i in (0, 1):
            b = base[i]
            self.feet[i][f2] = Foot(b.x, b.y, self.z0, b.yaw)
        mid = f - max(2, pre // 3)
        self.dip([(f - pre, 0), (mid, -crouch), (f, 0), (f2, -0.02), (f2 + 3, -crouch * 0.8), (f2 + 11, 0)])
        return f2


def motion(ch):
    if not hasattr(ch, "motion"):
        ch.motion = Motion(ch)
    return ch.motion


class _Baker:
    """Keys a channel only when it changes (keeps crowds cheap)."""

    def __init__(self, o, path):
        self.o, self.path, self.last, self.skipped = o, path, None, None

    def put(self, f, v):
        if self.last is not None and max(abs(a - b) for a, b in zip(v, self.last)) < 1e-5:
            self.skipped = f
            return
        if self.skipped:
            self._key(self.skipped, self.last)
            self.skipped = None
        self._key(f, v)
        self.last = v

    def _key(self, f, v):
        setattr(self.o, self.path, v)
        self.o.keyframe_insert(data_path=self.path, frame=f)

    def linear(self):
        for fc in self.o.animation_data.action.fcurves:
            if fc.data_path == self.path:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def _filled(d, F, default=0.0):
    out, v = [], default
    for f in range(F + 2):
        v = d.get(f, v)
        out.append(v)
    return out


def solve(ch, F):
    """Bake the whole lower body for frames 1..F. Returns the longest out-of-reach distance of a planted foot."""
    m = motion(ch)
    pos, rz, air = _filled(m.pos, F, m.pos[1]), _filled(m.rz, F, m.rz[1]), _filled(m.air, F)
    feet = [_filled(m.feet[i], F, m.feet[i][1]) for i in (0, 1)]
    want = [HIP_REST + min(0.0, sum(d.get(f, 0.0) for d in m.hips)) for f in range(F + 2)]
    sway = [sum(d.get(f, 0.0) for d in m.shifts) for f in range(F + 2)]
    # hips never higher than the standing legs can reach (smoothed, so the body rises and sinks softly)
    cap = []
    for f in range(F + 2):
        c = want[f]
        for i in (0, 1):
            ft = feet[i][f]
            if ft.z > m.z0 + 0.012:
                continue
            ax, ay, az = ft.ankle()
            side = (-1 if i == 0 else 1) * m.hip_x + sway[f]
            hx, hy = pos[f][0] + math.cos(rz[f]) * side, pos[f][1] + math.sin(rz[f]) * side
            dd = REACH ** 2 - (ax - hx) ** 2 - (ay - hy) ** 2
            c = min(c, az - m.z0 - air[f] + math.sqrt(max(0.02, dd)))
        cap.append(c)

    def win(v, f):
        return v[max(0, f - 2):f + 3]
    low = [min(win(cap, f)) for f in range(F + 2)]
    hz = [min(cap[f], sum(win(low, f)) / len(win(low, f))) for f in range(F + 2)]
    bakers = {}
    ch.root_path = [(pos[f][0], pos[f][1], m.z0 + air[f]) for f in range(F + 2)]
    ch.rz_path, ch.hip_path, ch.sway_path, ch.foot_path = rz, hz, sway, feet
    ch.leg_path = [[(0.0,) * 5] * (F + 2) for _ in (0, 1)]

    def put(o, path, f, v):
        if (o.name, path) not in bakers:
            bakers[(o.name, path)] = _Baker(o, path)
        bakers[(o.name, path)].put(f, v)
    prev = {}
    stretch = 0.0
    for f in range(1, F + 1):
        put(ch.root, "location", f, (pos[f][0], pos[f][1], m.z0 + air[f]))
        put(ch.root, "rotation_euler", f, (0, 0, rz[f]))
        put(ch.hips, "location", f, (sway[f], 0, hz[f]))
        for i in (0, 1):
            lg, kn, an = ch.legs[i], ch.knees[i], ch.ankles[i]
            ft = feet[i][f]
            ax, ay, az = ft.ankle()
            wx, wy = ax - pos[f][0], ay - pos[f][1]             # ankle target in hip space
            c, s = math.cos(-rz[f]), math.sin(-rz[f])
            dx = wx * c - wy * s - sway[f] - lg.location.x
            dy = wx * s + wy * c
            dz = az - m.z0 - air[f] - hz[f]
            yaw = wrap(ft.yaw - rz[f])
            cy, sy = math.cos(-yaw), math.sin(-yaw)
            tx, ty = dx * cy - dy * sy, dx * sy + dy * cy
            d = math.sqrt(tx * tx + ty * ty + dz * dz)
            if ft.z <= m.z0 + 0.012:
                stretch = max(stretch, d - REACH)
            gam = math.atan2(-tx, -dz)
            d = max(0.12, min(REACH, d))
            al = math.atan2(ty, math.sqrt(tx * tx + dz * dz))
            th = al - math.acos(max(-1, min(1, (THIGH ** 2 + d * d - SHIN ** 2) / (2 * THIGH * d))))
            kb = math.pi - math.acos(max(-1, min(1, (THIGH ** 2 + SHIN ** 2 - d * d) / (2 * THIGH * SHIN))))
            ch.leg_path[i][f] = (th, gam, yaw, kb, ft.pitch)
            put(lg, "rotation_euler", f, (th, gam, yaw))
            put(kn, "rotation_euler", f, (kb, 0, 0))            # > 0: the knee bends the human way
            up = Matrix.Rotation(gam, 3, "Y") @ Matrix.Rotation(th + kb, 3, "X")
            e = (up.inverted() @ Matrix.Rotation(ft.pitch, 3, "X")).to_euler("XYZ", prev.get(i, Euler((0, 0, 0))))
            prev[i] = e
            put(an, "rotation_euler", f, tuple(e))
    for b in bakers.values():
        b.linear()
    if stretch > 0.01:
        print(f"  WARN check: {ch.n}'s planted foot is {stretch * 100:.1f} cm out of reach (it will slide)")
    return stretch
