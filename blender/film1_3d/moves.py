"""People go somewhere (owner 2026-11-30: more active movement, figures that really walk and run).

lively(seg, dur, cam_at) adds walk/run/turn acts to a shot before the cast is built: they come into the scene, pace while they
talk, run after the ball they kicked, celebrate on the move and turn towards whoever throws to them. Outdoors only (free floor),
never through another figure or a prop, never into an act that needs the feet."""
import math

OUT = ("field", "street", "garden", "court", "ground", "montevideo", "stadium")
FEET = {"kick": (0.6, 0.75), "throw": (0.7, 0.35), "jump": (0.5, 1.0), "header": (0.5, 1.0), "hip": (0.7, 0.8), "swing": (0.9, 1.0), "bow": (0.2, 1.9),
        "turn": (0.0, 0.75), "holdup": (0.0, 0.4)}
CROWD = ("mob", "ur", "vc", "vp", "tn", "hc", "sc", "mer")


def _wrap(a):
    return (a + math.pi) % math.tau - math.pi


def _yaw(a, b):
    return math.atan2(b[0] - a[0], -(b[1] - a[1]))


def _busy(acts, cid):
    """When the feet are needed."""
    out = []
    for a in acts:
        if a[0] != cid:
            continue
        if a[1] in FEET:
            out.append((a[2] - FEET[a[1]][0], a[2] + FEET[a[1]][1]))
        elif a[1] == "cheer" and not (len(a) > 4 and a[4] is False):
            out.append((a[2] - 0.1, (a[3] if len(a) > 3 else a[2] + 2) + 0.4))
        elif a[1] in ("walk", "catch", "write", "ears", "angry", "bow", "sew", "hidefoot"):
            out.append((a[2] - 0.2, (a[3] if len(a) > 3 else a[2] + 1) + 0.4))
    return sorted(out)


def _free(busy, t0, t1):
    return all(b <= t0 or a >= t1 for a, b in busy)


def _hit(p, q, o, r):
    dx, dy = q[0] - p[0], q[1] - p[1]
    u = max(0, min(1, ((o[0] - p[0]) * dx + (o[1] - p[1]) * dy) / max(1e-9, dx * dx + dy * dy)))
    return math.hypot(p[0] + dx * u - o[0], p[1] + dy * u - o[1]) < r


def aim_throws(seg):
    """Whoever throws or catches faces the other one."""
    loc = {c["id"]: c["loc"] for c in seg.get("cast", [])}
    walkers = {a[0] for a in seg["acts"] if a[1] == "walk"}
    new = []
    for p in seg.get("props", []):
        if not p[0].endswith("_path"):
            continue
        now = {}
        cas = [a for a in seg["acts"] if a[1] == "catch"]
        thr = [a for a in seg["acts"] if a[1] == "throw" and (len(a) < 4 or a[3])]
        for a in sorted(cas + thr, key=lambda a: a[2]):
            cid, t = a[0], a[2]
            if cid not in loc or cid in walkers or t < 0.35:
                continue
            if a[1] == "throw":
                to = next((c[0] for c in sorted(cas, key=lambda a: a[2]) if c[2] > t and c[0] != cid), None)
                goal = loc[to] if to else next((q[1] for q in p[2] if q[0] > t + 0.2), None)
            else:
                fr_ = [c[0] for c in sorted(thr, key=lambda a: a[2]) if c[2] < t and c[0] != cid]
                goal = loc[fr_[-1]] if fr_ else next((q[1] for q in reversed(p[2]) if q[0] < t - 0.2), None)
            if goal is None:
                continue
            rz = _yaw(loc[cid], goal)
            c = next(c for c in seg["cast"] if c["id"] == cid)
            if abs(_wrap(rz - now.get(cid, c["rz"]))) > 0.35:
                new.append((cid, "turn", max(0.0, t - 0.75), rz))
                now[cid] = rz
            if a[1] == "catch" and not any(b[0] == cid and b[2] > t for b in thr) and abs(_wrap(rz - c["rz"])) > 1.0:
                new.append((cid, "turn", t + 0.7, c["rz"]))          # shows what he caught
                now[cid] = c["rz"]
    seg["acts"] = list(seg["acts"]) + new
    return new


def floor_plan():
    """Footprints of everything that stands on the floor in the finished set (furniture, stalls, trees, extras)."""
    import bpy
    from mathutils import Vector
    bpy.context.view_layer.update()
    out = []
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.hide_render or not o.data.vertices:
            continue
        b = [o.matrix_world @ Vector(c) for c in o.bound_box]
        x0, x1, y0, y1 = min(p.x for p in b), max(p.x for p in b), min(p.y for p in b), max(p.y for p in b)
        if max(p.z for p in b) < 0.1 or min(p.z for p in b) > 1.3 or (x1 - x0 > 5 and y1 - y0 > 5):
            continue
        out.append((x0, x1, y0, y1))
    return out


def lively(seg, dur, cam_at, boxes=()):
    cast, acts = seg.get("cast", []), list(seg.get("acts", []))
    if not cast or "ballcourt" in seg["set"] or seg.get("still"):
        return []
    inside = not any(q in seg["set"] for q in OUT)
    cam = dict(seg["cam"], dur=dur)
    cam0, cam1 = cam_at(cam, 0.0), cam_at(cam, 1.0)
    if cam["kind"] == "push":
        aim = dict(cam, p0=cam["t0"], p1=cam["t1"])
    elif cam["kind"] == "keys":
        aim = dict(cam, k=[(t, tt, tt) for t, p, tt in cam["k"]])
    else:
        aim = None

    def seen(q, t):
        """Is the whole figure inside the picture when it stands at q from t on?"""
        for tt in (t, (t + dur) / 2, min(dur, t + 1.0)):
            c = cam_at(cam, min(1.0, tt / dur))
            g = cam_at(aim, min(1.0, tt / dur)) if aim else cam["c"]
            half = math.atan(18 / cam.get("lens", 35))
            if abs(_wrap(_yaw(c, q) - _yaw(c, g))) > half - 0.5 / max(0.5, math.hypot(q[0] - c[0], q[1] - c[1])):
                return False
        return True
    mid = [sum(c["loc"][i] for c in cast) / len(cast) for i in (0, 1)]
    vx, vy = mid[0] - cam0[0], mid[1] - cam0[1]
    n = math.hypot(vx, vy) or 1
    vx, vy = vx / n, vy / n
    rx, ry = vy, -vx                                          # to the right in the picture
    marks = {c["id"]: tuple(c["loc"][:2]) for c in cast}
    ball = [q for p in seg.get("props", []) if p[0].endswith("_path") for q in p[2]]
    things = [tuple(p[2][:2]) for p in seg.get("props", []) if len(p) > 2 and isinstance(p[2], tuple) and len(p[2]) == 3 and not isinstance(p[2][0], tuple)]
    lim = 2.7 if "street" in seg["set"] else 9.0
    taken, new, log = [], [], []
    for a in acts:                                            # where somebody is already going
        if a[1] == "walk" and a[0] in marks:
            p = marks[a[0]]
            m = max(1, int(math.hypot(a[4][0] - p[0], a[4][1] - p[1]) / 0.6))
            taken += [(a[0], (p[0] + (a[4][0] - p[0]) * i / m, p[1] + (a[4][1] - p[1]) * i / m)) for i in range(m + 1)]

    def clear(cid, p, q):
        if any(_hit(p, q, c, 1.9) for c in (cam0, cam1)):
            return False
        for i in range(9):                                    # free floor all the way (a step away from where he stands is always allowed)
            x, y = p[0] + (q[0] - p[0]) * i / 8, p[1] + (q[1] - p[1]) * i / 8
            if math.hypot(x - marks[cid][0], y - marks[cid][1]) > 0.25 and any(a - 0.36 < x < b + 0.36 and c - 0.36 < y < d + 0.36 for a, b, c, d in boxes):
                return False
        if any(math.hypot(q[0] - o[0], q[1] - o[1]) < 1.15 and q != marks[cid] for k, o in marks.items() if k != cid):
            return False
        for o in (list(marks.items()) if q != marks[cid] else []):      # never hidden behind (or hiding) somebody else
            if o[0] != cid:
                u, w = _yaw(cam1, q), _yaw(cam1, o[1])
                if abs(_wrap(u - w)) * math.hypot(q[0] - cam1[0], q[1] - cam1[1]) < 0.95:
                    return False
        return not any(_hit(p, q, o, 0.85) for k, o in marks.items() if k != cid) and not any(_hit(p, q, o, 0.8) for o in things) \
            and not any(_hit(p, q, o, 0.8) for k, o in taken if k != cid)
    mains = [c for c in cast if not c["id"].startswith(CROWD)]
    for k, c in enumerate(mains):
        cid, at, home, z = c["id"], marks[c["id"]], c["rz"], c["loc"][2]
        if z > 0.02 or any(a[0] == cid and a[1] == "walk" for a in acts):
            continue
        busy = _busy(acts, cid)
        first = busy[0][0] if busy else dur
        ballman = any(a[0] == cid and a[1] in ("kick", "throw", "catch", "hip", "header") for a in acts)
        side = 1 if (at[0] - mid[0]) * rx + (at[1] - mid[1]) * ry >= 0 else -1
        # ------------------------------ comes in
        if dur > 3.2 and first > 1.4 and not inside:
            run = ballman or len(mains) > 2 or k % 2 == 1
            t1 = min(first - 0.72, 1.5)
            D = min(2.6 if run else 1.3, (2.3 if run else 1.0) * (t1 - 0.05))
            for s in (side, -side):
                p = (at[0] + rx * s * D, at[1] + ry * s * D)
                if D > 0.5 and abs(p[0]) <= lim and clear(cid, p, at):
                    c["loc"] = (p[0], p[1], z)
                    c["rz"] = _yaw(p, at)
                    new += [(cid, "walk", 0.05, t1, at, run), (cid, "turn", t1 + 0.02, home)]
                    taken.append((cid, p))
                    log.append(f"{cid} {'runs' if run else 'walks'} in")
                    busy = _busy(acts + new, cid)
                    break
        # ------------------------------ after his last kick or throw: goes with it
        last = max([a[2] for a in acts if a[0] == cid and a[1] in ("kick", "throw")], default=None)
        after = None
        if last is not None:
            nx = min([a for a, b in busy if a > last + 0.6], default=dur)
            t0, t1 = last + 0.78, min(nx - 0.75, last + 1.9)
            cheers = any(a[0] == cid and a[1] == "cheer" and a[2] >= last for a in acts)
            tgt = cam0 if cheers else next((q[1] for q in ball if q[0] > last + 0.3), None)
            d = math.hypot(tgt[0] - at[0], tgt[1] - at[1]) if tgt is not None else 0
            if t1 - t0 > 0.65 and d > 1.6:
                D = min(2.2 * (t1 - t0), 2.2, d - 1.0) if not cheers else min(2.0 * (t1 - t0), 1.2, d - 4.4)
                for tw in (0.0, 0.5, -0.5):
                    a_ = math.atan2(tgt[1] - at[1], tgt[0] - at[0]) + tw
                    q = (at[0] + math.cos(a_) * D, at[1] + math.sin(a_) * D)
                    if D > 0.5 and clear(cid, at, q) and seen(q, t1):
                        new.append((cid, "walk", t0, t1, q, True))
                        if cheers or t1 < dur - 0.9:
                            new.append((cid, "turn", t1 + 0.02, home))
                        taken.append((cid, q))
                        log.append(f"{cid} runs on")
                        after = q
                        break
        # ------------------------------ paces while talking or waiting
        near = any(math.hypot(q[1][0] - at[0], q[1][1] - at[1]) < 1.3 for q in ball)
        if ballman or near or after or dur < 4.2:
            continue
        t, out, pos, steps = max([b for a, b in busy if a < 1.0], default=0.5) + 0.3 + 0.25 * (k % 3), False, at, 0
        while t < dur - 1.6 and steps < 4:
            T = 1.0 + 0.2 * (k % 2)
            if not _free(busy, t - 0.1, t + T + 0.75):
                t += 0.2
                continue
            goal = at if out else None
            for s, fw in ((-side, 0.0), (side, 0.0), (side, 0.35), (-side, -0.35), (0, -0.6)):
                st = 0.55 if inside else 0.75
                q = (pos[0] + rx * s * st + vx * fw * st, pos[1] + ry * s * st + vy * fw * st)
                if goal is None and clear(cid, pos, q) and seen(q, t + T):
                    goal = q
            if goal is None:
                break
            new += [(cid, "walk", t, t + T, goal, False), (cid, "turn", t + T + 0.02, home)]
            taken.append((cid, goal))
            out, pos, steps = not out, goal, steps + 1
            busy = _busy(acts + new, cid)
            log.append(f"{cid} paces")
            t += T + 1.5
    seg["acts"] = sorted(acts + new, key=lambda a: a[2])
    if log:
        print("  check: moves", "; ".join(log))
    return new
