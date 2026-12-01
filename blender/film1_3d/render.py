"""Render film 1's picture scenes in 3D (Blender 4.5, EEVEE on the GPU).
  blender -b -P blender/film1_3d/render.py -- [--scenes 0-55|0,3,9] [--out media/projects/film-1-football/3d]
        [--engine eevee|cycles] [--w 1920 --h 1080] [--samples 64] [--stills] [--force]
Resumable: a scene whose clip already exists is skipped (unless --force). One clip per segment:
scene{i:02d}.mp4, or scene{i:02d}_{j}.mp4 for multi-segment scenes. plan.py writes the manifest Remotion reads."""
import math, os, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, ".."))
import bpy
import fod3d as k
import cast3d as c3
import acting as A
import sets as SETS
import life as LIFE
import lifekit
import ballplay as BP
import moves as MV
import sets_a, sets_b, sets_c, sets_d, propsx as PX
import body as BODY
_PLAN = (sys.argv[sys.argv.index("--plan") + 1] if "--plan" in sys.argv else "test")
if _PLAN == "full":
    import plan_full as plan
    from shots_full import SHOTS
else:
    import plan
    from shots import SHOTS

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(n, d=None):
    return argv[argv.index("--" + n) + 1] if "--" + n in argv else d
def flag(n):
    return ("--" + n) in argv

ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.abspath(arg("out", os.path.join(ROOT, "media", "projects", "film-1-football-full" if _PLAN == "full" else "film-1-football", "3d")))
W, H = int(arg("w", 1920)), int(arg("h", 1080))
ENGINE = arg("engine", "eevee")
SAMPLES = int(arg("samples", 64))


def parse_scenes(s):
    if not s:
        return sorted(SHOTS)
    out = []
    for part in s.split(","):
        if "-" in part:
            a, b = part.split("-"); out += [i for i in range(int(a), int(b) + 1) if i in SHOTS]
        else:
            out.append(int(part))
    return out


# ------------------------------------------------------------------ props
def _hand(ch, which):
    i = 1 if which == "hand1" else 0
    return ch.elbows[i]


FACE_CAM = []


def market_cart(name, a, F):
    """(loc, t): tips forward round its own axle. The wheels stay on the street, the front edge lands on it, the cabbages fall out
    and roll to rest (owner 2026-12-01: the cart sank into the ground)."""
    import random
    (x, y, z), t = a[0], a[1]
    wood, dark = k.mat("cartwood", "#8a5a32", noise=0.15, nscale=6), k.mat("wheel", "#3a2a1a")
    e = k.empty(name, (x, y, z))
    c = k.empty(name + "tip", (0, 0, 0.45), e)
    k.box(name + "bed", (1.5, 1.0, 0.1), (0, 0, 0.14), wood, c)
    for sx in (-1, 1):
        k.box(name + f"side{sx}", (0.06, 1.0, 0.26), (sx * 0.72, 0, 0.3), wood, c)
        k.torus(name + f"w{sx}", 0.4, 0.05, (sx * 0.85, 0, 0.45), dark, e, rot=(0, math.pi / 2, 0))
        for q in range(3):
            k.box(name + f"sp{sx}{q}", (0.05, 0.78, 0.06), (sx * 0.85, 0, 0.45), dark, e, rot=(q * math.pi / 3, 0, 0))
        k.cyl(name + f"sh{sx}", 0.035, 1.1, (sx * 0.5, 0.95, 0.14), wood, c, rot=(math.pi / 2, 0, 0), verts=8)
    k.box(name + "back", (1.5, 0.06, 0.26), (0, 0.47, 0.3), wood, c)
    k.cyl(name + "ax", 0.05, 1.7, (0, 0, 0), dark, c, rot=(0, math.pi / 2, 0), verts=10)
    ang = 1.02                                        # the front edge has just reached the street
    f0 = A.f(t)
    for q, v in ((0, 0), (4, 0.12), (8, 0.45), (11, 0.85), (13, ang), (15, ang - 0.07), (18, ang)):
        k.key(c, "rotation_euler", f0 + q, (v, 0, 0))
    rnd = random.Random(3)
    R_ = 0.13
    for j in range(9):
        o = k.ball(name + f"cab{j}", R_, (0, 0, 0), k.mat("cabbage", "#7da13a", 0.6))
        px, py = -0.52 + 0.26 * (j % 5) + (0.13 if j > 4 else 0), -0.22 + 0.3 * (j // 5)
        st = f0 + 7 + (j * 5) % 7
        for q in range(f0 - 1, st + 1):               # rides on the bed while it tips
            v = 0 if q < f0 else min(0.5, 0.45 * max(0, q - f0) / 8)
            o.location = (x + px, y + py * math.cos(v) - 0.33 * math.sin(v), z + 0.45 + py * math.sin(v) + 0.33 * math.cos(v))
            o.keyframe_insert("location", frame=max(1, q))
        p0, gx, gy = tuple(o.location), x + px * 1.5 + rnd.uniform(-0.2, 0.2), y - 0.95 - rnd.uniform(0, 0.8)
        T = 0.36
        n = int(T * 30)
        vz = (z + R_ - p0[2] + 4.905 * T * T) / T
        for q in range(1, n + 1):
            u, sec = q / n, q / 30
            o.location = (p0[0] + (gx - p0[0]) * u, p0[1] + (gy - p0[1]) * u, max(z + R_, p0[2] + vz * sec - 4.905 * sec * sec))
            o.rotation_euler = (u * 2, 0, 0)
            o.keyframe_insert("location", frame=st + q); o.keyframe_insert("rotation_euler", frame=st + q)
        dx, dy = rnd.uniform(-0.25, 0.25), -rnd.uniform(0.15, 0.6)
        for q in range(1, 25):                        # rolls out on the street
            u = 1 - (1 - q / 24) ** 2
            o.location = (gx + dx * u, gy + dy * u, z + R_)
            o.rotation_euler = (2 - dy * u / R_, 0, 0)
            o.keyframe_insert("location", frame=st + n + q); o.keyframe_insert("rotation_euler", frame=st + n + q)


def build_props(seg, cast, F, info, full=None):
    def res(v):
        if isinstance(v, str) and v.startswith("top"):
            return info.get("top", 0.8) + float(v[3:] or 0)
        return v
    for p in seg.get("props", []):
        kind, name = p[0], p[1]
        a = p[2:]
        if kind in PX.PROPS:
            PX.PROPS[kind](name, a, cast, F)
        elif kind == "scroll":                      # attached to a hand
            ch = cast[a[0]]
            o = SETS.scroll(name, (0, 0, 0), length=0.45, r=0.045, rot=(0, 0, 0))
            o.parent = _hand(ch, a[1]); o.location = (0, -0.06, -0.3); o.rotation_euler = (0, math.pi / 2, 0)
        elif kind in ("scroll_open", "scroll_open_hand"):
            paper = k.mat("parchment", "#f1e2bc", 0.8, noise=0.12, nscale=10)
            o = k.box(name, (0.7, 0.01, 0.5), (0, 0, 0), paper)
            k.box(name + "txt", (0.5, 0.012, 0.03), (0, -0.002, 0.12), k.mat("inkline", "#3a2414"), o)
            k.box(name + "txt2", (0.4, 0.012, 0.03), (0, -0.002, 0.0), k.mat("inkline", "#3a2414"), o)
            k.cyl(name + "seal", 0.06, 0.02, (0, -0.012, -0.16), k.mat("wax", "#a8141a", 0.3), o, rot=(math.pi / 2, 0, 0))
            if kind == "scroll_open_hand":
                o.parent = _hand(cast[a[0]], a[1]); o.location = (0, -0.06, -0.3)
                FACE_CAM.append(o)                # the text is turned to the viewer
            else:
                o.location = a[0]; o.rotation_euler = (-1.2, 0, 0)
        elif kind.split("_")[0] in PX.BALLS:
            mk = PX.BALLS[kind.split("_")[0]]
            mode = kind.split("_")[1]
            if mode == "path":
                b = mk(name, a[0][0][1])
                pos, notes = BP.plan(seg, cast, a[0], F)
                if pos:
                    BP.key_ball(b, pos, F, cast=list(cast.values()))
                    p[2][:] = [(q / 30, tuple(pos[min(F, q + 1)])) for q in range(0, F, 6)]      # the real path, for clear_view
                print("  check: ball", "; ".join(notes) or "no contact")
            elif mode == "still":
                mk(name, a[0], *([a[1]] if len(a) > 1 else []))
            elif mode == "spin":
                b = mk(name, a[0], r=0.2)
                k.key(b, "rotation_euler", 1, (0, 0, 0)); k.key(b, "rotation_euler", F, (0.3, 0, 2.4))
                k.key(b, "location", 1, a[0]); k.key(b, "location", F // 2, (a[0][0], a[0][1], a[0][2] + 0.08)); k.key(b, "location", F, a[0])
            elif mode in ("hand", "carry"):
                b, ch = mk(name, (0, 0, 0)), cast[a[0]]
                if mode == "carry":                # gripped with both hands (owner: a ball never floats)
                    BP.key_ball(b, BP.carried(ch, F), F, cast=[ch])
                else:                              # lies in the open palm
                    BP.key_ball(b, [BODY.hand_world(ch, 0 if a[1] == "hand0" else 1, q) + BODY.Vector((0, 0, BODY.BALL_R + BODY.MITT - 0.012)) for q in range(F + 2)], F, r=9.0)
            elif mode == "drop":
                start, end, t = a[0], (a[1][0], a[1][1], res(a[1][2])), a[2]
                b = mk(name, start, r=0.16)
                k.key(b, "location", 1, start); k.key(b, "location", A.f(t), start)
                k.key(b, "location", A.f(t + 0.45), end)
                k.key(b, "location", A.f(t + 0.6), (end[0], end[1], end[2] + 0.12))
                k.key(b, "location", A.f(t + 0.75), end)
        elif kind == "pedestal":
            m = k.mat("marble", "#f2eee6", 0.35, noise=0.05, nscale=3)
            k.cyl(name, 0.35, 1.0, (a[0][0], a[0][1], 0.5), m, verts=24)
            k.cyl(name + "top", 0.45, 0.1, (a[0][0], a[0][1], 1.05), m, verts=24)
            SETS.area((0, -1, 5), (0.2, 0, 0), 220, 1.2, (1, 0.95, 0.8))
        elif kind == "table":
            SETS.table(name, a[0], a[1], a[2], a[3])
        elif kind == "cart":
            market_cart(name, a, F)
        elif kind == "chickens":
            for j in range(4):
                ch = k.empty(name + str(j), (a[0][0] + j * 0.4, a[0][1] - j * 0.2, 0))
                k.ball(name + f"b{j}", 0.16, (0, 0, 0.25), k.mat("hen", "#f4f0e4", 0.7), ch, scale=(0.8, 1.2, 0.9))
                k.ball(name + f"h{j}", 0.08, (0, -0.18, 0.42), k.mat("hen", "#f4f0e4", 0.7), ch)
                k.cone(name + f"c{j}", 0.04, 0.08, (0, -0.2, 0.52), k.mat("comb", "#c8282a"), ch, verts=6)
                k.cone(name + f"bk{j}", 0.025, 0.06, (0, -0.27, 0.41), k.mat("beak", "#e8a83a"), ch, verts=6, rot=(math.pi / 2, 0, 0))
                t0 = a[1] + j * 0.15
                k.key(ch, "location", A.f(t0), (a[0][0] + j * 0.4, a[0][1] - j * 0.2, 0))
                for s in range(8):
                    k.key(ch, "location", A.f(t0 + 0.2 + s * 0.2), (a[0][0] + j * 0.4 + 0.5 * (s + 1) * (1 if j % 2 else -1), a[0][1] - j * 0.2 - 0.4 * (s + 1),
                                                                   0.3 if s % 2 else 0))
        elif kind == "longbow":
            ch = cast[a[0]]
            o = c3.tube(name, [(0, -0.05, 0.55), (0, -0.18, 0), (0, -0.05, -0.55)], 0.018, k.mat("yew", "#8a5a2a", 0.5))
            o.parent = _hand(ch, a[1]); o.location = (0, -0.05, -0.25)
        elif kind == "arrows":
            for j, (t, p0, p1) in enumerate(a[0]):
                ar = c3.tube(name + str(j), [(0, 0, 0), (0, 0.6, 0)], 0.01, k.mat("arrow", "#7a5a3a"))
                k.key(ar, "location", 1, (p0[0], p0[1], -5)); k.key(ar, "location", A.f(t) - 1, (p0[0], p0[1], -5))
                k.key(ar, "location", A.f(t), p0); k.key(ar, "location", A.f(t + 0.5), (p1[0], p1[1] - 0.6, p1[2]))
        elif kind == "trophy":          # FA Cup: little silver cup with handles, held up by a hand
            silver = k.mat("silver", "#d8dce0", 0.15)
            o = c3.lathe(name, [(0, 0), (0.07, 0), (0.07, 0.02), (0.025, 0.05), (0.02, 0.12), (0.09, 0.2), (0.1, 0.32), (0.085, 0.33), (0, 0.31)], silver)
            for sx in (-1, 1):
                k.torus(name + f"h{sx}", 0.04, 0.008, (sx * 0.1, 0, 0.26), silver, o, rot=(math.pi / 2, 0, 0))
            o.parent = _hand(cast[a[0]], a[1]); o.location = (0, -0.06, -0.25); o.rotation_euler = (math.pi, 0, 0)
        elif kind == "boot":            # Henry VIII's football boot, held up
            lea = k.mat("tudorboot", "#5a3420", 0.5)
            o = k.empty(name, (0, 0, 0))
            c3.lathe(name + "s", [(0, 0), (0.06, 0), (0.065, 0.12), (0.06, 0.2), (0, 0.2)], lea, o)
            c3.sphere(name + "t", 0.06, (0, -0.07, 0.02), lea, o, scale=(1, 1.5, 0.6))
            o.parent = _hand(cast[a[0]], a[1]); o.location = (0, -0.08, -0.3)
        elif kind == "golfclub":
            o = c3.tube(name, [(0, 0, 0), (0, -0.02, -0.75), (0, -0.09, -0.8)], 0.012, k.mat("hickory", "#7a5a3a", 0.5))
            o.parent = _hand(cast[a[0]], a[1]); o.location = (0, -0.03, -0.2)
        elif kind == "golfball":        # a[0] struck at, a[1] from, a[2] lands
            o = k.ball(name, 0.035, a[1], k.mat("golfball", "#f4f0e4", 0.5), seg=16)
            f0 = A.f(a[0])
            for q in range(0, 61):
                u = q / 60
                o.location = tuple(x + (y - x) * u for x, y in zip(a[1], a[2]))
                o.location.z += 4 * 2.6 * u * (1 - u)
                o.keyframe_insert("location", frame=f0 + q)
            o.location = a[1]; o.keyframe_insert("location", frame=max(1, f0 - 1))
        elif kind == "goal":            # a[0] loc, a[1] 'tape'|'bar'|'net'
            white = k.mat("line", "#f4f4f4", 0.6)
            x, y, z = a[0]
            for sx in (-1, 1):
                k.cyl(name + f"p{sx}", 0.06, 2.44, (x + sx * 3.66, y, 1.22), white, verts=10)
            if a[1] == "tape":
                k.cyl(name + "tape", 0.015, 7.32, (x, y, 2.44), white, rot=(0, math.pi / 2, 0), verts=6)
            else:
                k.cyl(name + "bar", 0.06, 7.32, (x, y, 2.44), white, rot=(0, math.pi / 2, 0), verts=10)
            if a[1] == "net":
                lifekit.net(x, y, 7.32, 2.44, 1.5, "x", 1)           # real strings, not a white wall
        # "breath", "door_open": decorative, skipped


# ------------------------------------------------------------------ shot checks (owner rules 2026-11-28)
def cam_mid(cam):
    """Rough camera position in the middle of the shot (for the facing check)."""
    if cam["kind"] == "push":
        return tuple((a + b) / 2 for a, b in zip(cam["p0"], cam["p1"]))
    if cam["kind"] == "orbit":
        a = (cam["a0"] + cam["a1"]) / 2
        c = cam["c"]
        return (c[0] + math.sin(a) * cam["r"], c[1] - math.cos(a) * cam["r"], c[2] + cam["h"])
    ks = cam["k"]
    return tuple(sum(k_[1][i] for k_ in ks) / len(ks) for i in range(3))


MAX_TURN = math.radians(55)   # faces must be visible: at worst a 3/4 view


def face_camera(seg):
    """Turn every standing character (not walking) so its face is within MAX_TURN of the camera.
    Keeps the intended direction as much as allowed; logs every correction."""
    if seg.get("facing"):                    # the shot itself says where they look (e.g. a ring that faces inwards)
        return
    cm = cam_mid(seg["cam"])
    walkers = {a[0] for a in seg.get("acts", []) if a[1] == "walk"}
    for c in seg.get("cast", []):
        if c["id"] in walkers:
            continue
        x, y = c["loc"][0], c["loc"][1]
        want = math.atan2(cm[0] - x, -(cm[1] - y))          # rz that faces the camera exactly
        d = (c["rz"] - want + math.pi) % math.tau - math.pi
        if abs(d) > MAX_TURN:
            new = want + math.copysign(MAX_TURN, d)
            print(f"  check: {c['id']} turned towards the camera ({math.degrees(d):.0f} -> {math.degrees(MAX_TURN * (1 if d > 0 else -1)):.0f} deg)")
            c["rz"] = new


def cam_at(cam, u):
    """Camera position at u = 0..1 of the shot."""
    if cam["kind"] == "push":
        return tuple(a + (b - a) * u for a, b in zip(cam["p0"], cam["p1"]))
    if cam["kind"] == "orbit":
        a, c = cam["a0"] + (cam["a1"] - cam["a0"]) * u, cam["c"]
        return (c[0] + math.sin(a) * cam["r"], c[1] - math.cos(a) * cam["r"], c[2])
    ks = cam["k"]
    t = u * cam.get("dur", ks[-1][0])
    for (t0, p0, _), (t1, p1, _) in zip(ks, ks[1:]):
        if t0 <= t <= t1:
            v = (t - t0) / max(1e-6, t1 - t0)
            return tuple(a + (b - a) * v for a, b in zip(p0, p1))
    return ks[-1][1] if t > ks[-1][0] else ks[0][1]


def keep_faces(seg, cast, dur):
    """During the shot: whoever has turned more than 70 deg away from the camera (after a walk, or because the camera moved)
    steps round to a 3/4 view as soon as nothing else is going on."""
    cam = dict(seg["cam"], dur=dur)
    for cid, ch in (cast.items() if not seg.get("facing") else ()):
        m = A.L.motion(ch)
        busy = A.spans(seg.get("acts", []), cid)
        loco = [a[3] if a[1] == "walk" else a[2] + 0.5 for a in seg.get("acts", []) if a[0] == cid and a[1] in ("walk", "turn")]
        t = max(loco, default=0.2) + 0.1
        while t < dur - 0.8:
            hit = next((b for b in busy if b[0] - 0.5 < t < b[1]), None)
            if hit:
                t = hit[1] + 0.05
                continue
            x, y = m.pos_at(A.f(t))
            c = cam_at(cam, min(1, (t + 0.6) / dur))
            want = math.atan2(c[0] - x, -(c[1] - y))
            d = (m.rz_at(A.f(t)) - want + math.pi) % math.tau - math.pi
            if abs(d) > math.radians(70):
                new = want + math.copysign(math.radians(45), d)
                m.turn(A.f(t), A.f(t + 0.5), new)
                print(f"  check: {cid} steps round to the camera at {t:.1f}s")
                t += 1.0
            t += 0.4


def _toe_world(ch, leg, frame):
    sc = bpy.context.scene
    sc.frame_set(frame)
    side = -1 if leg == 0 else 1
    toe = bpy.data.objects.get(f"{ch.n}-toe{side}")
    return tuple(toe.matrix_world.translation) if toe else None


def ball_contacts(seg, cast):
    """Every kick touches the ball: the ball's key at the kick (and its rest point just before) is moved
    to the kicking foot's real position at the contact frame."""
    kicks = [(a[0], a[2], (a[3] if len(a) > 3 else 1)) for a in seg.get("acts", []) if a[1] == "kick" and a[0] in cast]
    for p in seg.get("props", []):
        if not p[0].endswith("_path"):
            continue
        pts = p[2]
        for cid, t, leg in kicks:
            hit = [i for i, (tt, _) in enumerate(pts) if abs(tt - t) <= 0.08]
            if not hit:
                continue
            toe = _toe_world(cast[cid], leg, A.f(t))
            if not toe:
                continue
            ch = cast[cid]
            rz = ch.root.rotation_euler.z
            fwd = (math.sin(rz), -math.cos(rz))
            r = 0.12
            spot = (toe[0] + fwd[0] * 0.1, toe[1] + fwd[1] * 0.1, max(r, toe[2]))
            i = hit[0]
            old = pts[i][1]
            pts[i] = (pts[i][0], spot)
            if i > 0 and pts[i - 1][1][2] <= r + 0.05 and abs(pts[i - 1][1][0] - old[0]) < 0.3 and abs(pts[i - 1][1][1] - old[1]) < 0.3:
                pts[i - 1] = (pts[i - 1][0], spot)          # the ball waits at the foot
            print(f"  check: ball meets {cid}'s foot at {t:.2f}s")
    bpy.context.scene.frame_set(1)


# ------------------------------------------------------------------ camera
def build_camera(cam, F):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam"); cd.lens = cam.get("lens", 35)
    cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.0
    co = bpy.data.objects.new("cam", cd); sc.collection.objects.link(co); sc.camera = co
    tg = k.empty("cam-target", (0, 0, 1))
    tr = co.constraints.new("TRACK_TO"); tr.target = tg; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
    cd.dof.focus_object = tg
    kind = cam["kind"]
    if kind == "push":
        k.key(co, "location", 1, cam["p0"]); k.key(co, "location", F, cam["p1"])
        k.key(tg, "location", 1, cam["t0"]); k.key(tg, "location", F, cam["t1"])
    elif kind == "orbit":
        c, r, h = cam["c"], cam["r"], cam["h"]
        for fr in range(1, F + 1, 6):
            u = (fr - 1) / max(1, F - 1)
            u = u * u * (3 - 2 * u)
            a = cam["a0"] + (cam["a1"] - cam["a0"]) * u
            k.key(co, "location", fr, (c[0] + math.sin(a) * r, c[1] - math.cos(a) * r, c[2] + h - 1.0 + 0.4))
        k.key(co, "location", F, (c[0] + math.sin(cam["a1"]) * r, c[1] - math.cos(cam["a1"]) * r, c[2] + h - 0.6))
        k.key(tg, "location", 1, c); k.key(tg, "location", F, c)
    else:
        last = None
        for t, p, tt in cam["k"]:
            fr = min(F, A.f(t))
            k.key(co, "location", fr, p); k.key(tg, "location", fr, tt)
            last = (fr, p, tt)
        if last and last[0] < F:   # never a frozen camera: keep drifting slowly towards the subject
            fr, p, tt = last
            u = min(0.25, 0.012 * (F - fr) / 30 * 4)
            k.key(co, "location", F, tuple(p[i] + (tt[i] - p[i]) * u for i in range(3)))
    return co


# ------------------------------------------------------------------ one segment
BEATS = os.path.join(ROOT, "films", "film-1-football-full" if _PLAN == "full" else "film-1-football", "beats.json")


def _words():
    import json
    out = []
    for v in json.load(open(BEATS, encoding="utf-8"))["vo"]:
        out += v.get("words", [])
    return out


WORDS = _words()


def build_segment(seg, F, shot_start=0.0):
    sc = k.reset(F, W, H, ENGINE, SAMPLES)
    sc.render.use_freestyle = False          # owner: pure 3D shading, no outlines
    import copy
    seg = copy.deepcopy(seg)
    face_camera(seg)
    BP.add_catches(seg, F / 30.0)
    MV.aim_throws(seg)
    info = SETS.SETS[seg["set"]](F) or {}
    LIFE.dress(seg["set"], F, A)             # living background (owner 2026-11-30: no empty scenes)
    MV.lively(seg, F / 30.0, cam_at, MV.floor_plan())
    seg["acts"] = sorted(seg.get("acts", []), key=lambda a: a[2])          # the feet need the acts in time order
    cast = {}
    for i, c in enumerate(seg.get("cast", [])):
        if c["who"] == "npc":
            ch = c3.Character("npc", c["loc"], c["rz"], name=c["id"], spec=c3.npc_spec(c["npc"], c.get("npc_era") or "medieval", **c.get("over", {})), exprs=c.get("exprs"))
        elif c["who"] == "woman":
            ch = c3.Character("npc", c["loc"], c["rz"], name=c["id"], spec=c3.woman_spec(c["npc"], c.get("kit") or "#c8282a", era=c.get("npc_era") or "modern"), exprs=c.get("exprs"))
        else:
            ch = c3.Character(c["who"], c["loc"], c["rz"], expr=c.get("expr"), name=c["id"], era=c.get("era") or ("medieval" if seg["set"].startswith("med-") else None), king=c.get("king"), exprs=c.get("exprs"))
        A.idle(ch, F, seed=i)
        cast[c["id"]] = ch
    dur = F / 30.0
    A.WORDS, A.SHOT_START = WORDS, shot_start
    for p in seg.get("props", []):
        if len(p) > 3 and isinstance(p[3], str) and p[3].startswith("hand") and p[2] in cast:
            BODY.state(cast[p[2]]); cast[p[2]].busy_hands.add(1 if p[3] == "hand1" else 0)
            if p[0].endswith("ball_carry"):
                A.carry(cast[p[2]], F)
    for act in seg.get("acts", []):
        cid, name, *args = act
        if cid not in cast:
            continue
        if name in ("cheer", "ears", "angry", "talk", "write", "catch") and len(args) >= 2:
            args[1] = min(args[1], dur - 0.3) if name != "catch" else args[1]
            if args[1] <= args[0]:
                continue
        try:
            A.ACTS[name](cast[cid], *args)
        except Exception as e:
            print("act failed", act, e)
    keep_faces(seg, cast, dur)
    A.fill_gaps(seg.get("acts", []), cast, dur)
    for ch in cast.values():
        A.solve(ch, F)                     # feet, knees and hips (planted feet never slide)
    build_props(seg, cast, F, info, seg)
    build_camera(seg["cam"], F)
    for o, loc in PX.HUD:
        o.parent, o.location = sc.camera, tuple(q * 35 / 35 for q in loc)
        o.scale = (1, 1, 1) if not o.animation_data else o.scale
    if PX.HUD:                              # the text hangs close to the lens: keep it sharp
        sc.camera.data.dof.aperture_fstop = 16
    for o in PX.TO_CAM:
        c = o.constraints.new("TRACK_TO")
        c.target, c.track_axis, c.up_axis = sc.camera, ("TRACK_Z" if o.type == "FONT" else "TRACK_NEGATIVE_Y"), ("UP_Y" if o.type == "FONT" else "UP_Z")
    PX.HUD.clear(); PX.TO_CAM.clear()
    for o in FACE_CAM:
        c = o.constraints.new("TRACK_TO")
        c.target, c.track_axis, c.up_axis = sc.camera, "TRACK_NEGATIVE_Y", "UP_Z"
    FACE_CAM.clear()
    fit_kicks(seg, cast)
    frame_check(seg, cast)
    lifekit.clear_view(seg, cast, F)
    return sc


def fit_kicks(seg, cast):
    """Every kick must be in the picture: widen the lens, then tilt down, until the kicking foot is inside the frame."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    cam, tg = sc.camera, bpy.data.objects["cam-target"]
    kicks = [(bpy.data.objects.get(f"{cast[a[0]].n}-toe{-1 if (a[3] if len(a) > 3 else 1) == 0 else 1}"), A.f(a[2]))
             for a in seg.get("acts", []) if a[1] == "kick" and a[0] in cast]

    def bad():
        for toe, f in kicks:
            sc.frame_set(f)
            v = world_to_camera_view(sc, cam, toe.matrix_world.translation)
            if not (0.04 < v.x < 0.96 and 0.05 < v.y < 0.97 and v.z > 0):
                return True
        return False
    start = cam.data.lens
    tilt = 0.0
    while kicks and bad() and (cam.data.lens > 20 or tilt < 0.8):
        if cam.data.lens > 20:
            cam.data.lens = max(20, cam.data.lens * 0.93)
        if tilt < 0.8:
            tilt += 0.05
            tg.delta_location.z = -tilt
    if cam.data.lens != start or tilt:
        print(f"  check: camera fitted to the kick (lens {start:.0f} -> {cam.data.lens:.0f}, tilt {tilt:.2f})")
    sc.frame_set(1)


def frame_check(seg, cast):
    """Warn when a kick happens outside the picture (the viewer must see foot meet ball)."""
    from bpy_extras.object_utils import world_to_camera_view
    sc = bpy.context.scene
    for a in seg.get("acts", []):
        if a[1] != "kick" or a[0] not in cast:
            continue
        leg = a[3] if len(a) > 3 else 1
        f = A.f(a[2])
        sc.frame_set(f)
        toe = bpy.data.objects.get(f"{cast[a[0]].n}-toe{-1 if leg == 0 else 1}")
        if not toe:
            continue
        v = world_to_camera_view(sc, sc.camera, toe.matrix_world.translation)
        if not (0.03 < v.x < 0.97 and 0.03 < v.y < 0.97 and v.z > 0):
            print(f"  WARN check: kick by {a[0]} at {a[2]:.2f}s is outside the picture")
        else:
            print(f"  check: kick by {a[0]} at {a[2]:.2f}s is in the picture")
    sc.frame_set(1)


def render_scene(i, force=False, stills=False):
    shot = SHOTS[i]
    segs = plan.segments(i)
    start = plan.scene_start(i)
    for j, (seg, F, fname) in enumerate(segs):
        out = os.path.join(OUT, fname)
        if stills:
            out = out.replace(".mp4", ".png")
        if os.path.exists(out) and not force:
            print("skip", fname); continue
        t0 = time.time()
        sc = build_segment(seg, F, start)
        if stills:
            sc.frame_set(max(1, int(F * 0.55)))
            sc.render.image_settings.file_format = "PNG"
            sc.render.filepath = out
            bpy.ops.render.render(write_still=True)
        else:
            tmp = out.replace(".mp4", ".part.mp4")
            sc.render.image_settings.file_format = "FFMPEG"
            sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"
            sc.render.ffmpeg.constant_rate_factor = "HIGH"
            sc.render.filepath = tmp
            bpy.ops.render.render(animation=True)
            os.replace(tmp, out)
        print(f"RENDERED {fname} {F} frames in {time.time() - t0:.0f}s", flush=True)
        start += F / 30.0


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    plan.write_manifest(os.path.join(OUT, "manifest.json"))
    for i in parse_scenes(arg("scenes")):
        try:
            render_scene(i, force=flag("force"), stills=flag("stills"))
        except Exception:
            print("SCENE FAILED", i); traceback.print_exc()
    print("ALL DONE")
