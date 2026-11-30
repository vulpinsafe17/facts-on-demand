"""Ball paths that obey gravity and really meet feet, hands, hips and heads.

A shot lists a rough path [(second, (x, y, z)), ...]. Points on an act become CONTACTS taken from the real pose; the flight
between two contacts is one parabola (points in between only say how high); a ball that lands bounces and rolls to rest."""
import math
from mathutils import Vector
import body as B

FPS, R = 30, 0.13


def fr(t):
    return int(round(t * FPS)) + 1


def hold(ch, i, f):
    """The ball in a hand: just beyond the mitten, outside the body."""
    h = B.hand_world(ch, i, f, 0.10)
    c = B.base(ch, f) @ Vector((0, 0, 0.25))
    d = Vector((h.x - c.x, h.y - c.y, 0))
    if d.length < 0.38:
        d = d.normalized() * 0.38 if d.length > 1e-4 else Vector((0.38, 0, 0))
        h = Vector((c.x + d.x, c.y + d.y, h.z))
    return h


def add_catches(seg, dur):
    """A path point at chest height beside somebody who does not kick or throw it there = he catches it and keeps it."""
    loc = {c["id"]: Vector(c["loc"]) for c in seg.get("cast", [])}
    walk = {a[0]: a[4] for a in seg.get("acts", []) if a[1] == "walk"}
    new = []
    for pr in seg.get("props", []):
        if not pr[0].endswith("_path"):
            continue
        pts, n = pr[2], 0
        while n < len(pts):
            t, p = pts[n][0], Vector(pts[n][1])
            near = sorted((min((p.xy - loc[c].xy).length, (p.xy - Vector(walk[c][:2])).length if c in walk else 9), c) for c in loc)
            c = near[0][1] if near and near[0][0] < 0.85 else None
            hits = [a for a in seg["acts"] if a[0] == c and a[1] in ("kick", "hip", "header") and abs(a[2] - t) < 0.2]
            thr = [a[2] for a in seg["acts"] if a[0] == c and a[1] == "throw" and a[2] >= t - 0.05]
            nxt = [q for q in pts[n + 1:] if (Vector(q[1]).xy - p.xy).length > 0.6]
            hits = hits or [a for a in seg["acts"] if a[0] == c and a[1] in ("kick", "hip", "header") and a[2] > t]      # still juggling
            if c and 0.45 < p.z < 2.0 and not hits and t < dur - 0.3 and (t > 0.05 or thr):
                end = min(thr) - 0.35 if thr and (not nxt or min(thr) < nxt[0][0]) else (dur + 1 if not nxt else pts[[q[0] for q in pts].index(nxt[0][0]) - 1][0])
                if end > t + 0.25:
                    new.append((c, "catch", t, end))
                while n + 1 < len(pts) and pts[n + 1][0] <= end + 0.4 and (Vector(pts[n + 1][1]).xy - p.xy).length <= 0.6:
                    n += 1
            n += 1
    seg["acts"] = list(seg.get("acts", [])) + new
    return new


def plan(seg, cast, pts, F, r=R):
    """-> (one position per frame, notes)"""
    last, used, anchors, notes = F / FPS, set(), [], []
    pts = [(t, Vector(p)) for t, p in pts]
    acts = [a for a in seg.get("acts", []) if a[0] in cast]

    def find(t, tol):
        q = [i for i, (tt, _) in enumerate(pts) if abs(tt - t) <= tol and i not in used]
        return q[0] if q else None
    for a in acts:
        ch, name, t = cast[a[0]], a[1], (a[2] if len(a) > 2 else 0)
        f = fr(t)
        if name == "kick":
            i = find(t, 0.12)
            if i is None:
                continue
            toe, rz = B.toe_world(ch, a[3] if len(a) > 3 else 1, f), ch.rz_path[min(f, F)]
            anchors.append((t, "kick", Vector((toe.x + math.sin(rz) * r * 0.85, toe.y - math.cos(rz) * r * 0.85, max(r, toe.z + 0.03)))))
            used.add(i)
        elif name == "throw":
            mine = [i for i, (tt, _) in enumerate(pts) if t - 0.62 <= tt <= t + 0.06 and i not in used]
            if not mine:
                continue
            for q in range(fr(min(pts[i][0] for i in mine)), f + 2):
                anchors.append(((q - 1) / FPS, "hand", hold(ch, 1, q)))
            used.update(mine)
        elif name == "catch":
            mine = [i for i, (tt, _) in enumerate(pts) if t - 0.02 <= tt <= a[3] + 0.02 and i not in used]
            for q in range(f, min(F + 1, fr(a[3])) + 1):
                rz = ch.rz_path[min(q, F)]
                mid = (B.hand_world(ch, 0, q) + B.hand_world(ch, 1, q)) / 2
                anchors.append(((q - 1) / FPS, "hand", mid + Vector((math.sin(rz), -math.cos(rz), 0)) * r * 0.75))
            used.update(mine)
        elif name in ("hip", "header"):
            i = find(t, 0.15)
            if i is None:
                continue
            if name == "hip":
                h, c = B.hip_world(ch, a[3] if len(a) > 3 else 1, f), Vector(ch.root_path[min(f, F)])
                anchors.append((t, name, h + Vector((h.x - c.x, h.y - c.y, 0)).normalized() * r * 0.95))
            else:
                anchors.append((t, name, B.head_world(ch, f) + Vector((0, 0, B.HEAD_R + r * 0.9))))
            used.add(i)
        else:
            continue
        notes.append(f"{name} {a[0]} {t:.2f}s")
    for i, (t, p) in enumerate(pts):              # a ball that comes to raised hands
        for a in acts:
            if i in used or a[1] != "holdup" or a[2] > t + 0.4 or (p.xy - Vector(cast[a[0]].root_path[min(F, fr(t))]).xy).length > 0.6:
                continue
            ch, both = cast[a[0]], sum(1 for b in acts if b[0] == a[0] and b[1] == "holdup") > 1
            t1 = pts[i + 1][0] if i + 1 < len(pts) else last
            for q in range(fr(t), fr(min(t1, last)) + 1):
                if both:
                    pos = (B.hand_world(ch, 0, q, 0.05) + B.hand_world(ch, 1, q, 0.05)) / 2
                    pos.z = max(pos.z, B.head_world(ch, q).z + B.HEAD_R + r + 0.03)
                else:
                    pos = hold(ch, 1 if (a[3] if len(a) > 3 else 1) > 0 else 0, q)
                anchors.append(((q - 1) / FPS, "hand", pos))
            used.add(i)
    times, mids = sorted({t for t, _, _ in anchors}), []
    for i, (t, p) in enumerate(pts):
        if i in used or (any(abs(c - t) < 0.2 for c in times) and 0 < i < len(pts) - 1):
            continue
        if p.z <= r + 0.12 or i in (0, len(pts) - 1):
            anchors.append((t, "ground" if p.z <= r + 0.12 else "free", Vector((p.x, p.y, max(r, p.z)))))
        else:
            mids.append((t, p))
    anchors.sort(key=lambda a: a[0])
    for n in range(len(anchors) - 1):             # it waits where the foot will meet it
        (t, kd, p), (_, k2, p2) = anchors[n], anchors[n + 1]
        if kd == "ground" and k2 == "kick" and (p - p2).length < 0.7 and p2.z < r + 0.25:
            anchors[n] = (t, kd, Vector((p2.x, p2.y, r)))
    pos = [None] * (F + 2)

    def put(f, p):
        if 0 <= f <= F + 1:
            pos[f] = p
    for n, (t, kd, p) in enumerate(anchors):
        put(fr(t), p.copy())
        if n + 1 == len(anchors):
            break
        t2, k2, p2 = anchors[n + 1]
        f0, f1 = fr(t), fr(t2)
        if f1 <= f0:
            continue
        T = (f1 - f0) / FPS
        apex = [m for m in mids if t < m[0] < t2]
        if not apex and ((kd == k2 == "hand") or max(p.z, p2.z) < r + 0.14):
            for f in range(f0, f1 + 1):
                u = (f - f0) / (f1 - f0)
                e = u if kd == "hand" else 1 - (1 - u) ** 1.7 if kd in ("kick", "hip") else B.ss(u)
                put(f, p.lerp(p2, e))
            continue
        g, want, same = 9.81, max([m[1].z for m in apex], default=None), False
        for ch in cast.values():                  # juggling: stays below the chin so that the face is visible
            b = Vector(ch.root_path[min(F, f0)])
            if kd == "kick" and k2 in ("kick", "ground") and max((p.xy - b.xy).length, (p2.xy - b.xy).length) < 0.75:
                same, want = True, min(want or 0.9, b.z + 0.86)
        if want is not None:
            e = 2 * ((math.sqrt(max(0.03, want - p.z)) + math.sqrt(max(0.03, want - p2.z))) / T) ** 2
            g = e if same else min(g, e)
        elif T > 1.0 and not (k2 == "ground" and p.z > r + 0.2):
            g = min(g, 12.8 / (T * T))
        vz = (p2.z - p.z + 0.5 * g * T * T) / T
        off = Vector((0, 0, 0))
        if apex and not same:                     # sideways way points bend the flight a little, like spin
            m = max(apex, key=lambda q: q[1].z)
            um = (m[0] - t) / T
            lin = p.lerp(p2, um)
            off = Vector((m[1].x - lin.x, m[1].y - lin.y, 0)) / max(0.15, 4 * um * (1 - um))
            off = off.normalized() * 1.2 if off.length > 1.2 else off
        for f in range(f0, f1 + 1):
            s = (f - f0) / FPS
            q = p.lerp(p2, s / T) + off * (4 * (s / T) * (1 - s / T))
            q.z = max(r, p.z + vz * s - 0.5 * g * s * s)
            put(f, q)
        if k2 == "ground" and n + 2 == len(anchors):      # lands: bounces, then rolls out
            v, up, f, cur = Vector(((p2.x - p.x) / T, (p2.y - p.y) / T, 0)), min(4.0, abs(vz - g * T) * 0.5), f1, p2.copy()
            while f <= F + 1:
                m_ = max(1, int(2 * up / 9.81 * FPS))
                if up < 0.5:
                    for q in range(F + 2 - f):
                        put(f + q, cur + v * (0.5 * (1 - math.exp(-2.2 * q / FPS))))
                    break
                for q in range(m_ + 1):
                    s = q / FPS
                    c = cur + v * s
                    put(f + q, Vector((c.x, c.y, max(r, r + up * s - 4.905 * s * s))))
                cur = cur + v * (m_ / FPS)
                f, up, v = f + m_, up * 0.5, v * 0.72
    first = next((i for i, p in enumerate(pos) if p), None)
    if first is None:
        return None, notes
    for i in range(F + 2):
        if pos[i] is None:
            pos[i] = (pos[first] if i < first else pos[i - 1]).copy()
    heads = [fr(a[2]) for a in acts if a[1] == "header"]
    moved = 0
    for f in range(1, F + 1):                     # never through a head
        if any(abs(f - q) < 8 for q in heads):
            continue
        for ch in cast.values():
            h = B.head_world(ch, f)
            d = pos[f] - h
            if d.length < B.HEAD_R + r + 0.02:
                pos[f] = h + (d if d.length > 1e-3 else Vector((0, -1, 0))).normalized() * (B.HEAD_R + r + 0.02)
                pos[f].z = max(r, pos[f].z)
                moved += 1
    if moved:
        notes.append(f"kept out of heads in {moved} frames")
    return pos, notes


def key_ball(o, pos, F, r=R):
    """Positions per frame; the ball rolls the way it moves."""
    prev, ax, ay = pos[1], 0.0, 0.0
    for f in range(1, F + 1):
        ax, ay = ax + (pos[f].y - prev.y) / r * 0.8, ay + (pos[f].x - prev.x) / r * 0.8
        o.location, o.rotation_euler = pos[f], (-ax, ay, 0)
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_euler", frame=f)
        prev = pos[f]
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"
