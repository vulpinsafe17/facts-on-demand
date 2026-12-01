"""Round C of film 1 (England and the rules): today's little Sheffield ground + the props of scenes 44-71."""
import math
import random
import bpy
import fod3d as k
import cast3d as c3
import sets as ST
import sets_a as SA
import life as LF
import lifekit as L
import propsx as PX
from fod3d import box, ball, cyl, cone, mat

PI = math.pi


# ------------------------------------------------------------------ set: the same derby today
def s_ground_today(F):
    ST.light("day")
    rnd = random.Random(71)
    ST.ground("#6fa048", noise=0.1)
    for i in range(9):
        box(f"mow{i}", (30, 2.4, 0.02), (0, -6 + i * 2.4, 0.01), mat(f"mow{i % 2}", ("#5f9a3a", "#6faa46")[i % 2], 0.95, noise=0.08, nscale=3))
    w = mat("line", "#f8f8f8", 0.7)
    box("tl", (30, 0.12, 0.012), (0, 12.6, 0.025), w)
    box("hl", (0.12, 20, 0.012), (0, 3, 0.025), w)
    k.torus("cc", 4.2, 0.06, (0, 3, 0.0), w)
    rail = mat("railw", "#f4f4f4", 0.5)
    for i in range(17):
        cyl(f"rp{i}", 0.05, 1.0, (-16 + i * 2, 14, 0.5), rail, verts=8)
    box("rr", (32, 0.07, 0.07), (0, 14, 1.0), rail)
    blue = mat("standblue", "#2a5ac8", 0.5)
    box("std", (20, 4, 0.4), (0, 18, 0.2), mat("conc", "#a8a8a4", 0.9))
    for i in range(3):
        box(f"stp{i}", (20, 1.2, 0.45), (0, 17 + i * 1.2, 0.4 + i * 0.45), mat("conc", "#a8a8a4", 0.9))
        for j in range(22):
            box(f"seat{i}{j}", (0.6, 0.5, 0.5), (-9.4 + j * 0.9, 17.2 + i * 1.2, 0.85 + i * 0.45), blue, bevel=0.04)
    box("sroof", (21, 5.2, 0.25), (0, 18.4, 4.4), mat("standroof", "#d8dce0", 0.5), rot=(0.06, 0, 0))
    box("sback", (20, 0.2, 4), (0, 20.6, 2.2), blue)
    for x in (-9.5, -3.2, 3.2, 9.5):
        cyl(f"scol{x}", 0.09, 4.2, (x, 16.4, 2.1), rail, verts=10)
    SA.text("SANDYGATE", 1.0, (0, 15.7, 4.5), mat("bigw", "#2a3a6a", 0.5))
    box("sband", (12, 0.1, 1.2), (0, 15.78, 4.5), mat("standband", "#f8f8f8", 0.5))
    for s in (-1, 1):
        cyl(f"fl{s}", 0.12, 11, (s * 15, 15, 5.5), mat("steel", "#8a9098", 0.4), verts=10)
        for j in range(6):
            box(f"fll{s}{j}", (0.5, 0.2, 0.5), (s * 15 - 0.6 + 0.6 * (j % 3), 14.9, 10.6 + 0.6 * (j // 3)), mat("lamp", "#fff8e0", 0.3, emit=2))
    for i in range(9):
        x = -36 + i * 9
        ST.simple_house(f"th{i}", x, 34 + rnd.uniform(-1, 1), 7, 6, 5 + rnd.uniform(0, 1), 700 + i)
    ST.hills(rnd)
    ST.trees(rnd, 50, 26, 100)
    ST.clouds(rnd, frames=F)
    return dict(focus=(0, 3, 1))


def d_ground_today(F, rnd, A, ph):
    for i in range(3):
        L.row("modern", -8.6, 8.6, 17.05 + i * 1.2, 12, F, rnd, ("cheer", "clap", "watch", "chat"), v0=i, z=0.62 + i * 0.45)
    L.row("modern", -14, 14, 14.7, 12, F, rnd, ("clap", "cheer", "chat"), v0=4)
    for x in (-7, 7):
        L.flagpole((x, 20.6, 4.2), 3, mat("cflag" + str(x), ("#c8282a", "#2a5ac8")[x > 0], 0.8), F, rnd, 1.8, 1.1)
    L.grass(rnd, 700, (-13, 13, -5, 12))
    L.birds(F, rnd, 7, (-18, 30, 12), 3.0)


ST.SETS.update({"ground-today": s_ground_today})
LF.DRESS.update({"ground-today": d_ground_today})


# ------------------------------------------------------------------ props
def _hand(cast, a, loc=(0, -0.06, -0.27)):
    e = k.empty("hold", loc)
    e.parent = cast[a[0]].elbows[1 if a[1] == "hand1" else 0]
    return e


def rulebook(name, a, cast, F):
    """(cast id, hand, colour, text): a thin book of rules, cover to the viewer."""
    e = _hand(cast, a, (0, -0.06, -0.36))
    c = box(name + "c", (0.3, 0.05, 0.4), (0, 0, 0), mat("cover" + a[2], a[2], 0.6), e, bevel=0.01)
    box(name + "p", (0.27, 0.04, 0.37), (0.02, 0, 0), mat("pages", "#f4ecd8", 0.9), c)
    for q in (-0.03, 0.03):
        o = SA.text(a[3], 0.075, (0, q, 0.06), mat("covergold", "#f0d890", 0.4), 0.004, (PI / 2, 0, 0 if q < 0 else PI), name + "t")
        o.parent = c
    PX.TO_CAM.append(c)


def bat(name, a, cast, F):
    """(cast id, hand): a cricket bat hanging from the hand."""
    e = _hand(cast, a, (0, -0.03, -0.24))
    wil = mat("willow", "#e0c088", 0.6, noise=0.08, nscale=8)
    cyl(name + "h", 0.022, 0.16, (0, 0, -0.02), mat("bathandle", "#2a2a3a", 0.8), e, verts=10)
    box(name + "b", (0.115, 0.05, 0.34), (0, 0, -0.26), wil, e, bevel=0.015)


def bat_still(name, a, cast, F):
    """(loc, tilt): a bat leaning on something."""
    e = k.empty(name, a[0])
    e.rotation_euler = (a[1], 0, 0.1)
    cyl(name + "h", 0.025, 0.28, (0, 0, 0.75), mat("bathandle", "#2a2a3a", 0.8), e, verts=10)
    box(name + "b", (0.14, 0.06, 0.6), (0, 0, 0.32), mat("willow", "#e0c088", 0.6, noise=0.08, nscale=8), e, bevel=0.015)


def wickets(name, a, cast, F):
    """(x, y): three stumps and bails with caps of snow."""
    x, y = a
    w, sn = mat("willow", "#e0c088", 0.6, noise=0.08, nscale=8), mat("snowd", "#eef3f6", 0.95)
    for i in (-1, 0, 1):
        cyl(f"{name}{i}", 0.025, 0.75, (x + i * 0.12, y, 0.37), w, verts=10)
        ball(f"{name}s{i}", 0.05, (x + i * 0.12, y, 0.78), sn, scale=(1, 1, 0.7), seg=14)
    ball(name + "d", 0.35, (x, y, 0.0), sn, scale=(1.3, 0.8, 0.35), seg=20)


def plaque(name, a, cast, F):
    """(lines, loc, w, t): a brass-edged board on an easel, with big lines."""
    lines, (x, y, z), w, t = a
    e = k.empty(name, (x, y, z))
    h = 0.34 * len(lines) + 0.3
    wood, br = mat("plqwood", "#4a2a1a", 0.4, noise=0.1, nscale=6), mat("brass", "#c8963a", 0.3)
    for s in (-1, 1):
        cyl(f"{name}l{s}", 0.04, 1.0 + h, (s * w * 0.36, 0.06, (1.0 + h) / 2), wood, e, verts=10)
    box(name + "b", (w + 0.12, 0.06, h + 0.12), (0, 0.0, 0.75 + h / 2), br, e, bevel=0.02)
    box(name + "f", (w, 0.08, h), (0, -0.005, 0.75 + h / 2), wood, e, bevel=0.02)
    for i, s in enumerate(lines):
        o = SA.text(s, 0.25 if i == 0 else 0.19, (0, -0.05, 0.75 + h - 0.3 - i * 0.34), mat("gold", "#e0b23a", 0.25), 0.008, name=f"{name}t{i}")
        o.parent = e
    if t:
        PX.pop(e, t)


def minutebook(name, a, cast, F):
    """(x, y, z): an open book on the table, lines of ink and a pen."""
    x, y, z = a
    box(name + "c", (0.74, 0.5, 0.03), (x, y, z + 0.015), mat("coverred", "#7a1a22", 0.6), bevel=0.01)
    for s in (-1, 1):
        box(f"{name}p{s}", (0.34, 0.46, 0.03), (x + s * 0.175, y, z + 0.04), mat("pages", "#f4ecd8", 0.9), rot=(0, s * 0.05, 0))
        for j in range(5):
            box(f"{name}l{s}{j}", (0.24, 0.016, 0.004), (x + s * 0.175, y + 0.15 - j * 0.075, z + 0.06), mat("inkline", "#3a2414"), rot=(0, s * 0.05, 0))
    cyl(name + "ink", 0.05, 0.09, (x + 0.55, y + 0.1, z + 0.045), mat("ink", "#141018", 0.2), verts=12)


def newspaper(name, a, cast, F):
    """(cast id, hand, headline)"""
    e = _hand(cast, a, (0, -0.06, -0.4))
    c = box(name + "c", (0.56, 0.012, 0.7), (0, 0, 0), mat("newsp", "#ece4d0", 0.9, noise=0.06, nscale=14), e)
    o = SA.text("THE NEWS", 0.1, (0, -0.012, 0.27), mat("ink", "#141018", 0.4), 0.003, name=name + "t")
    o.parent = c
    o = SA.text(a[2], 0.056, (0, -0.012, 0.13), mat("ink", "#141018", 0.4), 0.003, name=name + "h")
    o.parent = c
    for q in (-1, 1):
        for j in range(7):
            b = box(f"{name}{q}{j}", (0.22, 0.006, 0.018), (q * 0.13, -0.008, 0.0 - j * 0.045), mat("newsline", "#5a544a", 0.9), c)
    PX.TO_CAM.append(c)


def letters(name, a, cast, F):
    """(x, y, z, t0, n): replies falling onto the desk, sealed with red wax."""
    x, y, z, t0, n = a
    rnd = random.Random(12)
    for i in range(n):
        o = box(f"{name}{i}", (0.34, 0.22, 0.016), (0, 0, 0), mat("env" + str(i % 3), ("#f4ecd8", "#e8dcc0", "#fbf6ea")[i % 3], 0.85), rot=(0, 0, rnd.uniform(-0.9, 0.9)))
        ball(f"{name}w{i}", 0.03, (0, 0, 0.01), mat("wax", "#a8141a", 0.3), o, scale=(1, 1, 0.4), seg=12)
        p = (x + rnd.uniform(-0.28, 0.28), y + rnd.uniform(-0.12, 0.12), z + 0.012 + (i // 3) * 0.02)
        PX.drop(o, t0 + i * 0.13, p, 0.9)


def scoreboard(name, a, cast, F):
    """(loc, left, right, score l, score r, t): a wooden board; the numbers are hung up at t."""
    (x, y, z), l_, r_, sl, sr, t = a
    e = k.empty(name, (x, y, z))
    wood, blk = mat("sbwood", "#6a4428", 0.7, noise=0.12, nscale=6), mat("sbblack", "#20242a", 0.8)
    for s in (-1, 1):
        cyl(f"{name}p{s}", 0.06, 2.5, (s * 1.35, 0.06, 1.25), wood, e, verts=10)
    box(name + "b", (3.3, 0.08, 1.6), (0, 0, 1.8), wood, e, bevel=0.02)
    box(name + "f", (3.1, 0.1, 1.4), (0, -0.01, 1.8), blk, e)
    wh = mat("sbwhite", "#fbf8ec", 0.6)
    for s, n in ((-1, l_), (1, r_)):
        o = SA.text(n, 0.2 if len(n) < 10 else 0.145, (s * 0.8, -0.07, 2.3), wh, 0.005, name=f"{name}n{s}")
        o.parent = e
    o = SA.text("-", 0.5, (0, -0.07, 1.65), wh, 0.005, name=name + "d")
    o.parent = e
    for s, n, dt in ((-1, sl, 0), (1, sr, 0.5)):
        c = k.empty(f"{name}c{s}", (s * 0.75, -0.07, 1.62), e)
        wd = 0.6 if len(str(n)) < 3 else 1.15
        box(f"{name}cb{s}", (wd, 0.03, 0.8), (0, 0, 0), mat("sbcard", "#f4ecd8", 0.8), c, bevel=0.01)
        q = SA.text(str(n), 0.72 if len(str(n)) < 3 else 0.6, (0, -0.02, 0), mat("ink", "#141018", 0.4), 0.006, name=f"{name}q{s}")
        q.parent = c
        if t is not None:
            PX.pop(c, t + dt)


def tavern_sign(name, a, cast, F):
    """The Freemasons' Tavern: lit name board over the door in the street."""
    box(name, (0.1, 4.8, 0.7), (5.86, 6, 3.05), mat("tavboard", "#3a1a12", 0.5), bevel=0.02)
    for s in (-1, 1):
        box(f"{name}e{s}", (0.12, 4.9, 0.06), (5.85, 6, 3.05 + s * 0.36), mat("gold", "#e0b23a", 0.25))
    SA.text("FREEMASONS' TAVERN", 0.42, (5.79, 6, 3.04), mat("tavgold", "#ffd870", 0.4, emit=1.6), 0.01, (PI / 2, 0, -PI / 2), name + "t")
    for s in (-1, 1):
        y = 6 + s * 1.15
        cyl(f"{name}l{s}", 0.05, 0.4, (5.7, y, 2.1), mat("iron", "#1e2024", 0.4), rot=(0, PI / 2, 0), verts=8)
        box(f"{name}g{s}", (0.24, 0.24, 0.34), (5.5, y, 2.15), mat("gaslight", "#ffe0a0", 0.2, emit=12))
    for o in bpy.data.objects:                               # the old hanging sign would cover the name
        if o.name in ("tvs", "tvm"):
            o.hide_render = True
    for o in list(bpy.data.objects):                         # a real doorway: the wall is built round it, people walk into a lit room
        if o.name.startswith("terr1") and abs(o.location.y - 6) < o.dimensions.y / 2 + 0.75:
            (x, y, z), (w, d, h) = o.location, o.dimensions
            m, o.hide_render = o.data.materials[0], True
            lo, hi = y - d / 2, y + d / 2
            for q, yy in enumerate((lo + 0.1, hi - 0.1)):
                if abs(yy - 6) > 1.0:
                    box(f"{name}side{o.name}{q}", (w, 0.2, h), (x, yy, z), m)
            for j, (a0, a1, b0, b1) in enumerate(((lo, min(hi, 5.3), 0, h), (max(lo, 6.7), hi, 0, h), (max(lo, 5.3), min(hi, 6.7), 2.4, h))):
                if a1 - a0 > 0.01:
                    box(f"{name}w{o.name}{j}", (0.4, a1 - a0, b1 - b0), (x - w / 2 + 0.2, (a0 + a1) / 2, (b0 + b1) / 2), m)
        elif o.name == "tavdoor" or (o.name.startswith(("tw1", "wb", "wc", "sil")) and abs(o.location.y - 6) < 1.3 and o.location.z < 2.9 and o.location.x > 5):
            o.hide_render = True
    glow, room = mat("tavroom", "#ffb050", 0.6, emit=1.6), mat("tavroomw", "#c8783a", 0.8, emit=0.5)
    box(name + "rb", (0.1, 4, 3), (9.0, 6, 1.5), glow)
    for q in (-1, 1):
        box(f"{name}rs{q}", (3, 0.1, 3), (7.5, 6 + q * 1.6, 1.5), room)
        box(f"{name}df{q}", (0.5, 0.12, 2.4), (6.1, 6 + q * 0.7, 1.2), mat("doorframe", "#3a2414", 0.6))
    box(name + "rf", (3.2, 3.2, 0.05), (7.5, 6, 0.0), mat("tavfloor", "#8a5a32", 0.8))
    box(name + "rc", (3, 3.2, 0.1), (7.5, 6, 2.9), room)
    ST.point((7.4, 6, 2.5), 120, (1, 0.75, 0.4), 0.3)
    ST.point((4.6, 6, 2.6), 160, (1, 0.8, 0.5), 0.4)


def noticeboard(name, a, cast, F):
    """(loc, text, t): a sheet with the rules pinned to a board."""
    (x, y, z), s, t = a
    e = k.empty(name, (x, y, z))
    wood = mat("sbwood", "#6a4428", 0.7, noise=0.12, nscale=6)
    for q in (-1, 1):
        cyl(f"{name}p{q}", 0.05, 1.9, (q * 0.6, 0.05, 0.95), wood, e, verts=10)
    box(name + "b", (1.4, 0.06, 1.2), (0, 0, 1.3), mat("cork", "#b8885a", 0.9, noise=0.15, nscale=9), e, bevel=0.02)
    pg = k.empty(name + "pg", (0, -0.05, 1.3), e)
    box(name + "pp", (0.9, 0.015, 1.02), (0, 0, 0), mat("paper", "#f1e4c4", 0.8), pg)
    o = SA.text(s, 0.2, (0, -0.014, 0.35), mat("ink", "#141018", 0.4), 0.004, name=name + "t")
    o.parent = pg
    for j in range(6):
        box(f"{name}l{j}", (0.66 - 0.12 * (j % 2), 0.02, 0.03), (0, -0.003, 0.14 - j * 0.1), mat("inkline", "#3a2414"), pg)
    ball(name + "pin", 0.04, (0, -0.03, 0.47), mat("wax", "#a8141a", 0.3), pg, seg=12)
    if t:
        PX.pop(pg, t)


def drawing(name, a, cast, F):
    """(cast id, hand): the engineer's drawing: a goal with a net, in white on blue."""
    e = _hand(cast, a, (0, -0.06, -0.38))
    c = box(name + "c", (0.66, 0.012, 0.5), (0, 0, 0), mat("blueprint", "#2a5a9a", 0.8), e)
    w = mat("sbwhite", "#fbf8ec", 0.6)
    for x in (-0.22, 0.22):
        box(f"{name}v{x}", (0.02, 0.016, 0.3), (x, -0.002, 0), w, c)
    box(name + "h", (0.46, 0.016, 0.02), (0, -0.002, 0.15), w, c)
    for j in range(6):
        box(f"{name}n{j}", (0.006, 0.016, 0.28), (-0.15 + j * 0.06, -0.002, 0), w, c)
        box(f"{name}m{j}", (0.42, 0.016, 0.006), (0, -0.002, -0.12 + j * 0.05), w, c)
    PX.TO_CAM.append(c)


def oval_ball(name, loc, r=0.13):
    o = ball(name, r, loc, mat("rugbyleather", "#8a4a22", 0.6, noise=0.1, nscale=8), seg=40, scale=(1.0, 1.0, 1.0))
    for v in o.data.vertices:
        v.co.x *= 1.38
        v.co.y *= 0.88
        v.co.z *= 0.88
    return o


def penaltyspot(name, a, cast, F):
    cyl(name, 0.16, 0.012, (a[0], a[1], 0.01), mat("chalk", "#fbfaf4", 0.9), verts=24)


def streaks(name, a, cast, F):
    """(n,): real rain: thin falling streaks in front of everything."""
    m, rnd = mat("rainstreak", "#dce8f4", 0.3, emit=0.35), random.Random(9)
    src = cyl(name, 0.0035, 0.36, (0, 0, -9), m, verts=5)
    for i in range(a[0]):
        o = src if i == 0 else L.copy(src, f"{name}{i}", (0, 0, 0))
        x, y = rnd.uniform(-5, 5), rnd.uniform(-2.0, 8)
        n = rnd.randint(12, 16)
        f = -rnd.randint(0, n)
        while f < F:
            o.location = (x, y, 6.0); o.keyframe_insert("location", frame=f)
            o.location = (x + 0.35, y, 0.1); o.keyframe_insert("location", frame=f + n - 1)
            f += n
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def fieldlife(name, a, cast, F):
    """The country between the villages: hedges, haystacks, trees, a windmill."""
    rnd = random.Random(21)
    hedge, hay = mat("hedge", "#4a6a2a", noise=0.15, nscale=2), mat("hay", "#d8b850", 0.95, noise=0.25, nscale=5)
    for x, y, w, r in ((-9, 5.6, 8, 0), (5, 6.6, 8, 0.1), (-5, 12.4, 10, -0.1), (8.5, 12.8, 9, 0), (-8.4, -1.0, 5, 0.1), (7.6, -0.6, 4, 0)):
        for j in range(int(w / 0.8)):
            ball(f"{name}h{x}{j}", 0.5, (x - w / 2 + j * 0.8, y + r * j, 0.3), hedge, scale=(1.1, 0.7, 0.75 + 0.2 * (j % 3)), seg=14)
    for x, y in ((-9, 8.6), (-7.4, 10), (5.6, 9.4), (7.2, 10.6), (-10.4, 10.6)):
        cone(f"{name}s{x}", 0.8, 1.5, (x, y, 0.75), hay, verts=14)
    lf, bk = (mat("mtree", "#5f8a3c", 0.9), mat("mtree2", "#6f9a44", 0.9)), mat("bark", "#5a3a22")
    for i in range(16):
        x, y = rnd.uniform(-14, 14), rnd.uniform(13.5, 24)
        ST.tree(f"{name}t{i}", x, y, rnd.uniform(0.5, 0.85), lf[i % 2], bk, "round")
    for i, (x, y) in enumerate(((-6.2, 6.6), (3.4, 7.4), (9.2, 4.6), (-11.2, 6.2))):
        ST.tree(f"{name}u{i}", x, y, 0.6, lf[i % 2], bk, "round")


def galleryhang(name, a, cast, F):
    """The Globe: painted cloths, shields and musicians on the wall behind the stage."""
    cols = ("#8a1a22", "#2a3a7a", "#8a6a1a", "#2a5a3a")
    for i, x in enumerate((-4.5, -1.75, 1.75, 4.5)):
        box(f"{name}c{i}", (1.1, 0.06, 1.5), (x, 6.86, 4.25), mat("hang" + cols[i], cols[i], 0.9, noise=0.1, nscale=8))
        box(f"{name}d{i}", (1.12, 0.07, 0.14), (x, 6.85, 3.55), mat("gold", "#e0b23a", 0.25))
        ball(f"{name}s{i}", 0.26, (x, 6.83, 4.4), mat("gold", "#e0b23a", 0.25), scale=(1, 0.25, 1.2))
    for x in (-1.75, 1.75):
        box(f"{name}w{x}", (1.2, 0.08, 1.5), (x, 6.88, 2.05), mat("oakpanel", "#5a3820", 0.7, noise=0.15, nscale=5))
        for q in (-0.3, 0.3):
            box(f"{name}v{x}{q}", (0.42, 0.1, 1.2), (x + q, 6.86, 2.05), mat("oakpanel2", "#7a5030", 0.7))
    for i in range(3):
        L.extra((-0.6 + i * 0.6, 6.75, 3.35), 0.0, "court", i, F, ("clap", "chat", "cheer")[i])
    box(name + "rail", (2.6, 0.1, 0.5), (0, 6.6, 3.55), mat("oak", "#6a4428", 0.8, noise=0.15, nscale=5))


PX.BALLS["ovalball"] = oval_ball
PX.PROPS.update({"rulebook": rulebook, "bat": bat, "batstill": bat_still, "wickets": wickets, "plaque": plaque, "minutebook": minutebook, "newspaper": newspaper, "letters": letters,
                 "scoreboard": scoreboard, "tavernsign": tavern_sign, "noticeboard": noticeboard, "drawing": drawing, "penaltyspot": penaltyspot, "streaks": streaks,
                 "fieldlife": fieldlife, "galleryhang": galleryhang})
