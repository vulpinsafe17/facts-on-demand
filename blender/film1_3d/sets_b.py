"""Sets for round B of film 1: Roman forum, the country between two villages, a cottage garden, the Globe stage, a modern English town."""
import math
import random
import fod3d as k
import cast3d as c3
import sets as ST
import sets_a as SA
import life as LF
import lifekit as L
from fod3d import box, ball, cyl, cone, mat

PI = math.pi


def s_roman(F):
    ST.light("warm")
    rnd = random.Random(41)
    ST.ground("#cdb892", noise=0.1)
    box("pave", (26, 44, 0.04), (0, 12, 0.02), k.mat_pattern("romanslab", "#d8cbb0", "#a8987a", "tiles", scale=1.2, bump=0.15))
    st, red = mat("travertine", "#e8dcc4", 0.7, noise=0.12, nscale=1.5, bump=0.15), mat("romanred", "#a8342a", 0.8)
    for i in range(7):                                                    # arcade at the back: arches of an aqueduct
        x = -18 + i * 6
        box(f"pier{i}", (1.3, 1.6, 6), (x, 24, 3), st)
        for q in range(11):                                                # a real half-circle of wedge stones
            a = PI * (q + 0.5) / 11
            box(f"vou{i}{q}", (0.75, 1.7, 0.5), (x + 3 + math.cos(a) * 2.3, 24, 5.2 + math.sin(a) * 2.3), st, rot=(0, PI / 2 - a, 0))
    box("aqtop", (46, 1.8, 1.6), (0, 24, 8.2), st)
    for s in (-1, 1):
        for j in range(6):
            y = 1 + j * 4
            cyl(f"rc{s}{j}", 0.36, 4.4, (s * 8.5, y, 2.2), st, verts=20)
            box(f"rcb{s}{j}", (1.0, 1.0, 0.3), (s * 8.5, y, 0.15), st)
            box(f"rct{s}{j}", (1.0, 1.0, 0.3), (s * 8.5, y, 4.5), st)
            if j < 5:
                box(f"rban{s}{j}", (0.06, 1.1, 1.8), (s * 8.3, y + 2, 3.4), red)
        box(f"rbeam{s}", (1.1, 24, 0.5), (s * 8.5, 11, 4.9), st)
        box(f"rwall{s}", (0.4, 26, 5), (s * 11, 11, 2.5), mat("romanwall", "#d89a6a", 0.9, noise=0.12, nscale=1))
    ST.hills(rnd, colors=("#9aa860", "#8a9a54", "#a8b46a"))
    ST.trees(rnd, 40, 34, 110, kind="pine")
    ST.clouds(rnd, frames=F)
    return dict(focus=(0, 2, 1))


def d_roman(F, rnd, A, ph):
    for s in (-1, 1):
        for j in range(5):
            L.extra((s * (6.8 + 0.5 * (j % 2)), 2.4 + j * 3.4, 0), -s * 1.2, "greek", j + 3 * (s > 0), F, ("cheer", "clap", "chat")[j % 3])
    L.row("greek", -5, 5, 18.5, 8, F, rnd, ("cheer", "clap", "chat", "cheer"), v0=2)
    stone = mat("marble", "#f2eee6", 0.35, noise=0.05, nscale=3)
    for x in (-5.4, 5.4):                                                  # fountain and a statue on each side
        cyl(f"fnt{x}", 0.9, 0.5, (x, 14, 0.25), stone, verts=28)
        cyl(f"fnw{x}", 0.8, 0.06, (x, 14, 0.5), mat("water", "#7ab0c8", 0.1), verts=28)
        ball(f"fnb{x}", 0.22, (x, 14, 1.1), stone)
        cyl(f"fnp{x}", 0.1, 0.8, (x, 14, 0.8), stone, verts=12)
        L.floaters(f"drops{x}", F, rnd, 18, (x - 0.35, 13.65, 0.6), (x + 0.35, 14.35, 1.5), 0.03, mat("drop", "#c8e4f0", 0.2), -1.2, 30)
    L.animal("dog", (3.4, 9.0, 0), -0.8, F, rnd)
    L.birds(F, rnd, 6, (-14, 26, 11), 2.4)
    L.walker("greek", (-6, 12.5), (6, 12.2), 0.0, max(4, F / 30), F, 881, A)


def village(x, y, seed, n=7):
    r = random.Random(seed)
    for i in range(n):
        a = i * 2 * PI / n
        ST.simple_house(f"vl{seed}{i}", x + math.cos(a) * r.uniform(2.4, 4.4), y + math.sin(a) * r.uniform(1.8, 3.4), r.uniform(1.6, 2.2), r.uniform(1.6, 2.2), r.uniform(1.4, 2.0), seed + i)
    box(f"vlch{seed}", (1.6, 2.6, 2.8), (x, y + 0.4, 1.4), mat("stone2", "#c8b79a", noise=0.15, nscale=0.6))
    cone(f"vlsp{seed}", 1.0, 3.2, (x, y - 0.6, 4.3), mat("slate", "#6c6a72"), verts=8)


def goalposts(x, y, col):
    w = mat("goalpost" + col, col, 0.7)
    for s in (-1, 1):
        cyl(f"gp{x}{s}", 0.12, 2.6, (x, y + s * 1.2, 1.3), w, verts=10)
    cyl(f"gpb{x}", 0.1, 2.5, (x, y, 2.6), w, rot=(PI / 2, 0, 0), verts=10)
    box(f"gpf{x}", (0.06, 0.9, 0.6), (x, y, 3.1), w)


def s_country(F):
    ST.light("day")
    rnd = random.Random(43)
    ST.ground("#86b04e", noise=0.2)
    for x, y, w, d, c in ((-9, 9, 8, 6, "#c8b050"), (4, 10, 7, 6, "#a8c060"), (10, -2, 6, 5, "#b89a4a"), (-10, -3, 7, 5, "#98b858"), (-1, 17, 9, 5, "#d0bc60")):
        box(f"fld{x}{y}", (w, d, 0.03), (x, y, 0.01), mat("fld" + c, c, 0.95, noise=0.2, nscale=1.5))
    water = mat("river", "#5a9ac0", 0.12, noise=0.1, nscale=1)
    pts = [(0.6 + 1.4 * math.sin(i * 0.5), -16 + i * 2.4) for i in range(18)]
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(pts, pts[1:])):
        a = math.atan2(y1 - y0, x1 - x0)
        box(f"riv{i}", (math.hypot(x1 - x0, y1 - y0) + 0.5, 1.9, 0.04), ((x0 + x1) / 2, (y0 + y1) / 2, 0.02), water, rot=(0, 0, a))
        box(f"rvb{i}", (math.hypot(x1 - x0, y1 - y0) + 0.6, 2.5, 0.03), ((x0 + x1) / 2, (y0 + y1) / 2, 0.008), mat("bank", "#b89a68", 0.95), rot=(0, 0, a))
    village(-17, 5, 500)
    village(17, 5, 530)
    goalposts(-12.4, 3, "#c8282a")
    goalposts(12.4, 3, "#2a5ac8")
    ST.hills(rnd)
    ST.trees(rnd, 70, 14, 90, exclude=lambda x, y: abs(x) < 22 and -14 < y < 20)
    ST.clouds(rnd, frames=F)
    return dict(focus=(0, 3, 0.5))


def d_country(F, rnd, A, ph):
    for x in (-17, 17):
        L.group("medieval", (x * 0.82, 0.6), 5, F, rnd, "cheer", 1.1, v0=int(x) % 7)
        L.smoke((x + 1.4, 6.5, 2.8), F, rnd, 0.3, 4, 6)
    for x, y in ((-8, 8), (-9.2, 9.4), (-7.2, 10), (5, 11), (6.4, 9.8), (9.6, -2.2)):
        L.animal("sheep", (x, y, 0), rnd.uniform(-2, 2), F, rnd)
    L.animal("ox", (-10.4, -2.4, 0), 0.8, F, rnd)
    L.bushes(rnd, [(x, y) for x, y in ((-5.6, 6), (7.4, 6.6), (-6.2, -5), (8.4, -5.6), (3.4, 14), (-4.6, 13.2))])
    L.grass(rnd, 900, (-14, 14, -8, 16))
    L.flowers(rnd, 160, (-14, 14, -8, 16))
    L.birds(F, rnd, 7, (-18, 24, 9), 2.8)


def s_garden(F):
    ST.light("day")
    rnd = random.Random(47)
    ST.ground("#86b04e", noise=0.18)
    beam, pane = mat("beam", "#5a3a22", 0.8), mat("winpane", "#9ac4d8", 0.2)
    box("cot", (7.4, 3.2, 3.0), (0, 9.4, 1.5), mat("cottage", "#f1dca8", 0.9, noise=0.1, nscale=1.5, bump=0.1))
    k.prism_roof("cotr", 8.2, 4.0, 2.0, (0, 9.4, 3.0), mat("thatch", "#c8a860", 0.95, noise=0.25, nscale=6))
    for x in (-3.6, -1.2, 1.2, 3.6):
        box(f"cb{x}", (0.16, 0.1, 3.0), (x, 7.78, 1.5), beam)
    for z in (0.1, 2.9):
        box(f"ch{z}", (7.4, 0.1, 0.16), (0, 7.78, z), beam)
    box("cdoor", (1.0, 0.1, 1.9), (0, 7.76, 0.95), mat("cdoor", "#3a6a4a", 0.6))
    for x in (-2.4, 2.4):
        box(f"cw{x}", (1.1, 0.1, 0.9), (x, 7.77, 1.7), pane)
        box(f"cwb{x}", (0.06, 0.12, 0.9), (x, 7.75, 1.7), beam)
        box(f"cwh{x}", (1.1, 0.12, 0.06), (x, 7.75, 1.7), beam)
        box(f"cwl{x}", (1.3, 0.3, 0.14), (x, 7.6, 1.2), mat("winbox", "#8a5a32", 0.8))
        for j in range(7):
            ball(f"cwf{x}{j}", 0.1, (x - 0.5 + j * 0.17, 7.55, 1.34), mat("gf#e84a5a", "#e84a5a", 0.8), seg=10)
    for s in (-1, 1):
        ST.simple_house(f"nb{s}", s * 9.0, 9.5, 4.4, 3.6, 2.8, 620 + s)
    box("path", (1.2, 8, 0.03), (0, 2.6, 0.015), mat("gpath", "#c8b088", 0.95, noise=0.2, nscale=3))
    soil = mat("soil", "#5a4028", 0.95, noise=0.2, nscale=4)
    for s in (-1, 1):
        box(f"bed{s}", (2.6, 3.4, 0.12), (s * 2.6, 3.4, 0.06), soil)
        for i in range(18):
            x, y = s * 2.6 + rnd.uniform(-1.1, 1.1), 3.4 + rnd.uniform(-1.5, 1.5)
            c = rnd.choice(("#e84a5a", "#f4d03a", "#f4f0e4", "#b85ac8"))
            cyl(f"gst{s}{i}", 0.02, 0.4, (x, y, 0.3), mat("stem", "#3f7a36"), verts=6)
            ball(f"gfl{s}{i}", 0.1, (x, y, 0.52), mat("gf" + c, c, 0.8), scale=(1, 1, 0.6), seg=12)
    wood = mat("fence", "#e8e0cc", 0.8)
    for i in range(27):                                                   # picket fence; the middle has been run over
        x = -6.5 + i * 0.5
        broken = 1.0 < abs(x) < 2.6 and x > 0
        o = box(f"pk{i}", (0.16, 0.05, 0.8), (x, -0.1 if not broken else -0.1 + rnd.uniform(0.1, 0.5), 0.4 if not broken else 0.12), wood,
                rot=(0, 0, 0) if not broken else (rnd.uniform(1.2, 1.7), rnd.uniform(-0.5, 0.5), rnd.uniform(-0.6, 0.6)))
    for x0, x1 in ((-6.6, -0.8), (2.8, 6.6)):
        for z in (0.25, 0.62):
            box(f"rl{x0}{z}", (x1 - x0, 0.04, 0.07), ((x0 + x1) / 2, -0.06, z), wood)
    ST.hills(rnd)
    ST.trees(rnd, 40, 18, 90)
    ST.clouds(rnd, frames=F)
    return dict(focus=(0, 1, 1))


def d_garden(F, rnd, A, ph):
    L.grass(rnd, 700, (-8, 8, -5, 8), exclude=lambda x, y: abs(x) < 0.7 and y > -0.6)
    L.butterflies(F, rnd, 6, (-4, 4, 1, 5))
    L.smoke((1.2, 8.6, 6.0), F, rnd, 0.3, 4, 6)
    for x, y in ((-5.2, 2.2), (-4.6, 2.8), (5.4, 2.0)):
        L.animal("chicken", (x, y, 0), rnd.uniform(-2, 2), F, rnd, s=1.4)
    L.animal("cat", (-1.4, 5.6, 0), 0.6, F, rnd)
    for x in (-4.4, 4.6):
        L.extra((x, 6.2, 0), -0.2 * (x > 0), "medieval", int(abs(x)) % 5, F, "watch")


def s_globe(F):
    ST.light("warm")
    rnd = random.Random(53)
    box("yard", (40, 40, 0.1), (0, 0, -0.05), mat("yard", "#b89a70", 0.95, noise=0.2, nscale=2))
    oak, plas = mat("oak", "#6a4428", 0.8, noise=0.15, nscale=5), mat("gplaster", "#e8d8b4", 0.9, noise=0.1, nscale=2)
    box("stage", (9, 6, 0.9), (0, 4, 0.45), k.mat_pattern("stageplank", "#a8784a", "#5a3a20", "planks", scale=5, bump=0.2))
    box("tiring", (11, 0.5, 5.4), (0, 7.2, 2.7), plas)
    for x in (-5.2, -2.6, 0, 2.6, 5.2):
        box(f"tb{x}", (0.22, 0.6, 5.4), (x, 7.1, 2.7), oak)
    for z in (0.95, 3.1, 5.3):
        box(f"tz{z}", (11, 0.62, 0.2), (0, 7.1, z), oak)
    for x in (-3.6, 3.6):                                                  # doors with curtains
        box(f"td{x}", (1.4, 0.1, 2.0), (x, 6.9, 1.95), mat("doorcurt", "#8a1a22", 0.9, noise=0.1, nscale=8))
    box("tc", (2.0, 0.1, 2.0), (0, 6.9, 1.95), mat("doorcurt2", "#3a2a5a", 0.9, noise=0.1, nscale=8))
    for s in (-1, 1):                                                      # painted pillars and the roof over the stage
        cyl(f"pil{s}", 0.3, 4.6, (s * 3.4, 3.0, 3.2), mat("pillar", "#b8582a", 0.5), verts=24)
        cyl(f"pilt{s}", 0.42, 0.3, (s * 3.4, 3.0, 5.4), mat("gold", "#e0b23a", 0.25), verts=24)
    box("heavens", (9.4, 5.2, 0.3), (0, 4.6, 5.7), mat("heavens", "#2a3a7a", 0.8))
    for i in range(26):
        a = -0.25 + i * (PI + 0.5) / 25
        if abs(math.cos(a)) < 0.62 and math.sin(a) > 0:
            continue
        x, y = math.cos(a) * 11, 3 + math.sin(a) * 9
        for z in (1.2, 3.4, 5.4):
            box(f"gal{i}{z}", (1.6, 0.4, 0.9), (x, y, z), oak, rot=(0, 0, a + PI / 2))
        cyl(f"galp{i}", 0.12, 6.6, (x * 0.96, y * 0.97, 3.3), oak, verts=8)
        box(f"galb{i}", (1.7, 0.3, 6.6), (x * 1.16, 3 + (y - 3) * 1.16, 3.3), plas, rot=(0, 0, a + PI / 2))
        box(f"galr{i}", (1.9, 2.6, 0.3), (x * 1.06, 3 + (y - 3) * 1.06, 6.9), mat("thatch", "#c8a860", 0.95, noise=0.25, nscale=6), rot=(0, 0, a + PI / 2))
    ST.clouds(rnd, frames=F)
    return dict(focus=(0, 3, 1.6))


def d_globe(F, rnd, A, ph):
    L.row("medieval", -4.4, 4.4, -1.4, 9, F, rnd, ("cheer", "clap", "cheer", "chat"), v0=1, face=PI, z=-0.35)
    for s in (-1, 1):
        for z in (1.65, 3.85):
            for j in range(4):
                L.extra((s * (9.6 - 0.35 * j), 4.2 + j * 1.3, z - 0.6), -s * 1.3, "court" if z > 3 else "medieval", j + int(z), F, ("clap", "cheer", "chat")[j % 3])
    L.flagpole((4.6, 7.2, 5.4), 3.0, mat("globeflag", "#f4f0e4", 0.8), F, rnd, 1.4, 0.9)
    for x in (-4.1, 4.1):
        L.fire((x, 6.4, 1.3), F, rnd, 0.16, 18)
    L.birds(F, rnd, 5, (-10, 20, 11), 2.2)


def s_town(F):
    ST.light("grey")
    rnd = random.Random(59)
    ST.ground("#8a8a84", noise=0.06)
    box("road", (6, 90, 0.04), (0, 30, 0.02), mat("asphalt", "#4a4c50", 0.9, noise=0.12, nscale=8))
    for s in (-1, 1):
        box(f"pav{s}", (2.4, 90, 0.14), (s * 4.2, 30, 0.07), k.mat_pattern("pavement", "#a8a49a", "#8a867c", "tiles", scale=2, bump=0.05))
        y, i = -5, 0
        while y < 60:
            w, h = rnd.uniform(4.2, 5.6), rnd.uniform(4.6, 6.4)
            col = rnd.choice(("#8a3a2a", "#a8543a", "#7a342a", "#c8b898", "#b8a888"))
            box(f"tw{s}{i}", (4, w, h), (s * 7.5, y, h / 2), mat("brick" + col, col, 0.9, noise=0.12, nscale=8, bump=0.1))
            k.prism_roof(f"twr{s}{i}", w + 0.2, 4.4, 1.5, (s * 7.5, y, h), mat("slate", "#4a4c56"), rotz=PI / 2)
            for z in (1.4, 3.6):
                for dy in (-0.28, 0.28):
                    box(f"tww{s}{i}{z}{dy}", (0.08, 0.9, 1.2), (s * 5.48, y + dy * w, z + 0.2), mat("winw", "#f4f2ec", 0.6))
                    box(f"twg{s}{i}{z}{dy}", (0.1, 0.72, 1.0), (s * 5.46, y + dy * w, z + 0.2), mat("wing", "#5a7a94", 0.15))
            box(f"twd{s}{i}", (0.1, 0.8, 1.9), (s * 5.47, y, 0.95), mat(f"door{i % 4}", ("#2a5a3a", "#8a1a22", "#2a3a7a", "#e8c84a")[i % 4], 0.5))
            y += w + 0.05
            i += 1
    for i, y in enumerate((4, 12, 20)):                                    # bunting over the street
        for j in range(16):
            x = -5.2 + j * 0.69
            c = ("#c8282a", "#f4f4f4", "#2a5ac8")[j % 3]
            cone(f"bn{i}{j}", 0.16, 0.32, (x, y, 4.5 - 0.5 * math.sin(j / 15 * PI)), mat("bun" + c, c, 0.8), verts=3, rot=(PI, 0, 0))
    box("tchurch", (4, 6, 8), (0, 66, 4), mat("stone2", "#c8b79a", noise=0.15, nscale=0.6))
    cone("tspire", 2.4, 9, (0, 63, 12), mat("slate", "#4a4c56"), verts=8)
    ST.hills(rnd)
    ST.clouds(rnd, col=(0.92, 0.92, 0.92), emit=0.1, frames=F)
    return dict(focus=(0, 4, 1))


def d_town(F, rnd, A, ph):
    for s in (-1, 1):
        L.file_x("modern", s * 4.3, 2, 22, 11, F, rnd, ("cheer", "clap", "cheer", "chat"), v0=2 + s, z=0.14)
    for y in (6, 14):
        L.flagpole((-5.2, y, 2.6), 2.4, mat("stgeorge", "#f4f4f4", 0.8), F, rnd, 1.0, 0.7)
        L.flagpole((5.2, y + 3, 2.6), 2.4, mat("redflag", "#c8282a", 0.8), F, rnd, 1.0, 0.7)
    L.animal("dog", (3.3, 1.4, 0.14), -0.9, F, rnd)
    L.birds(F, rnd, 6, (-14, 40, 14), 2.6)


ST.SETS.update({"roman-forum": s_roman, "country": s_country, "cottage-garden": s_garden, "globe-stage": s_globe, "modern-town": s_town})
LF.DRESS.update({"roman-forum": d_roman, "country": d_country, "cottage-garden": d_garden, "globe-stage": d_globe, "modern-town": d_town})


# ------------------------------------------------------------------ props
def whiteline(name, a, cast, F):
    """(x0, y0, x1, y1)"""
    x0, y0, x1, y1 = a
    box(name, (math.hypot(x1 - x0, y1 - y0), 0.14, 0.012), ((x0 + x1) / 2, (y0 + y1) / 2, 0.012), mat("chalk", "#fbfaf4", 0.9), rot=(0, 0, math.atan2(y1 - y0, x1 - x0)))


def torii(name, a, cast, F):
    x, y, s = a
    red, blk = mat("torii", "#c8342a", 0.5), mat("toriib", "#1d1a1a", 0.6)
    for q in (-1, 1):
        cyl(f"{name}{q}", 0.2 * s, 4.2 * s, (x + q * 1.9 * s, y, 2.1 * s), red, verts=16)
        cyl(f"{name}f{q}", 0.25 * s, 0.4 * s, (x + q * 1.9 * s, y, 0.2 * s), blk, verts=16)
    box(name + "a", (4.6 * s, 0.26 * s, 0.26 * s), (x, y, 3.4 * s), red)
    box(name + "b", (5.8 * s, 0.4 * s, 0.3 * s), (x, y, 4.15 * s), red)
    box(name + "c", (6.2 * s, 0.5 * s, 0.16 * s), (x, y, 4.38 * s), blk)
    box(name + "d", (0.4 * s, 0.16 * s, 0.6 * s), (x, y, 3.78 * s), red)


def bigphone(name, a, cast, F):
    phone(name, a, cast, F, 1.8)


def phone(name, a, cast, F, s=1.0):
    e = k.empty(name, (0, -0.06, -0.27))
    e.parent = cast[a[0]].elbows[1 if a[1] == "hand1" else 0]
    e.scale = (s,) * 3
    box(name + "p", (0.12, 0.02, 0.22), (0, 0, 0), mat("phone", "#1d1d22", 0.2), e, bevel=0.01)
    box(name + "s", (0.1, 0.022, 0.18), (0, 0.004, 0), mat("screen", "#8ac8f0", 0.2, emit=1.2), e)


def stonering(name, a, cast, F):
    """(x, y, z[, turn]): a stone ring on a pillar; turn = the way its opening looks (default: along x)."""
    x, y, z = a[:3]
    st = mat("mesostone", "#c8b490", noise=0.18, nscale=0.8, bump=0.3)
    k.torus(name, 0.42, 0.12, (x, y, z), st, rot=(0, PI / 2, 0) if len(a) < 4 else (PI / 2, 0, a[3]))
    box(name + "p", (0.4, 0.4, z - 0.45), (x, y, (z - 0.45) / 2), st)


def saltire(name, a, cast, F):
    """(loc, w, h): the Scottish flag hanging on a wall."""
    x, y, z = a[0]
    w, h = a[1], a[2]
    cyl(name + "pole", 0.04, z + h / 2 + 0.3, (x - w / 2 - 0.03, y + 0.05, (z + h / 2 + 0.3) / 2), mat("flagpolew", "#6a4428", 0.7), verts=10)
    box(name, (w, 0.04, h), (x, y, z), mat("scotblue", "#1d4a9a", 0.9))
    d, an = math.hypot(w, h), math.atan2(h, w)
    for s in (-1, 1):
        box(f"{name}{s}", (d * 0.97, 0.05, h * 0.16), (x, y - 0.005 - 0.002 * s, z), mat("scotwhite", "#f8f8f4", 0.9), rot=(0, s * an, 0))


def seaside(name, a, cast, F):
    """Scottish links: sea behind the dunes, a flag in the hole."""
    box(name + "sea", (160, 60, 0.05), (0, 62, 0.06), mat("sea2", "#4a84a8", 0.2, noise=0.1, nscale=0.5))
    rnd = random.Random(3)
    for i in range(12):
        ball(f"{name}d{i}", rnd.uniform(2, 4), (-22 + i * 4 + rnd.uniform(-1, 1), 27 + rnd.uniform(-2, 2), -0.6), mat("dune", "#d8c890", 0.95, noise=0.15, nscale=2), scale=(1.3, 0.7, 0.45))
    cyl(name + "pole", 0.02, 1.6, (-1.6, 7.0, 0.8), mat("line", "#f4f4f4", 0.6), verts=8)
    L.waving(name + "fl", 0.5, 0.32, (-1.6, 7.0, 1.3), mat("golfflag", "#c8282a", 0.8), F, rnd)


def splash(name, a, cast, F):
    """(x, y, t0, t1): water thrown up by running feet."""
    x, y, t0, t1 = a
    m, rnd = mat("splash", "#d8eef8", 0.15), random.Random(5)
    import propsx as PX
    for i in range(46):
        o = ball(f"{name}{i}", rnd.uniform(0.02, 0.06), (x, y, -1), m, seg=10)
        t = rnd.uniform(t0, t1)
        px, py = x + rnd.uniform(-1.3, 1.3), y + rnd.uniform(-0.5, 0.5)
        o.keyframe_insert("location", frame=max(1, PX.f(t) - 1))
        PX.arc(o, t, t + rnd.uniform(0.25, 0.45), (px, py, 0.05), (px + rnd.uniform(-0.5, 0.5), py + rnd.uniform(-0.4, 0.4), -0.1))


def rain(name, a, cast, F):
    """April showers."""
    L.floaters(name, F, random.Random(7), 260, (-6, -3, 0), (6, 9, 6), 0.02, mat("raindrop", "#c8d8e8", 0.2), -6.0, 24, spin=False)


def petals(name, a, cast, F):
    L.floaters(name, F, random.Random(8), 70, (-5, -2, 0), (5, 8, 5), 0.05, mat("petal", "#f8c8d8", 0.8), -0.6, 110)


def desk_small(name, a, cast, F):
    """(x, y, z): a writing desk with paper, inkwell and quill."""
    x, y, z = a
    top = ST.table(name, (x, y, z), 1.3, 0.7, 0.66)
    for i in range(3):
        box(f"{name}p{i}", (0.28, 0.36, 0.006), (x - 0.25 + i * 0.2, y, top + 0.004 + i * 0.006), mat("paper", "#f1e4c4", 0.8), rot=(0, 0, 0.2 - i * 0.2))
    cyl(name + "ink", 0.05, 0.08, (x + 0.45, y + 0.1, top + 0.04), mat("ink", "#141018", 0.2), verts=12)
    o = ball(name + "q", 0.16, (x + 0.47, y + 0.1, top + 0.2), mat("feather0", "#ffffff", 0.95), scale=(0.2, 0.06, 1), rot=(0, 0.3, 0), seg=12)


def cutboots(name, a, cast, F):
    """(cast id, hand): a pair of football boots carried by the laces."""
    lea = mat("tudorboot", "#5a3420", 0.5)
    e = k.empty(name, (0, -0.08, -0.3))
    e.parent = cast[a[0]].elbows[1 if a[1] == "hand1" else 0]
    for s in (-1, 1):
        q = k.empty(f"{name}{s}", (s * 0.08, 0, -0.16), e)
        c3.lathe(f"{name}s{s}", [(0, 0), (0.06, 0), (0.065, 0.12), (0.06, 0.2), (0, 0.2)], lea, q)
        c3.sphere(f"{name}t{s}", 0.06, (0, -0.07, 0.02), lea, q, scale=(1, 1.5, 0.6))


def rollsign(name, a, cast, F):
    pass


import propsx as PX
PX.PROPS.update({"whiteline": whiteline, "torii": torii, "phone": phone, "bigphone": bigphone, "stonering": stonering, "saltire": saltire, "seaside": seaside, "splash": splash, "rain": rain,
                 "petals": petals, "desksmall": desk_small, "cutboots": cutboots})
