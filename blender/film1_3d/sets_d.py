"""Round D of film 1 (out into the world, the ending): English ground 1920, harbour, Paris salon, liner deck, a street in Montevideo + props."""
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


# ------------------------------------------------------------------ English ground, 1888-1921
def s_ground_1920(F):
    ST.light("grey")
    rnd = random.Random(81)
    ST.ground("#6a8f48", noise=0.14)
    for i in range(8):
        box(f"mow{i}", (34, 2.4, 0.02), (0, -5 + i * 2.4, 0.01), mat(f"mow20{i % 2}", ("#5f8a40", "#6a964a")[i % 2], 0.95, noise=0.12, nscale=3))
    w = mat("line", "#f4f4f4", 0.7)
    box("tl", (34, 0.12, 0.012), (0, 12.6, 0.025), w)
    brick, wood = k.mat_pattern("brick20", "#8a3a2a", "#c8b098", "tiles", scale=14, bump=0.2), mat("standwood", "#5a4030", 0.8, noise=0.15, nscale=5)
    box("wall", (36, 0.3, 1.1), (0, 13.8, 0.55), brick)
    for i in range(6):                                        # wooden terrace
        box(f"ter{i}", (34, 1.2, 0.6), (0, 15 + i * 1.2, 0.3 + i * 0.55), wood)
    box("sback", (36, 0.4, 7), (0, 22.4, 3.5), brick)
    box("sroof", (37, 9, 0.3), (0, 18.4, 7.0), mat("slate20", "#4a4c56", 0.7), rot=(0.1, 0, 0))
    box("gable", (9, 0.3, 2.2), (0, 14.2, 7.2), mat("gablew", "#e8dcc0", 0.7))
    k.prism_roof("gabler", 9.4, 1.2, 1.6, (0, 14.2, 8.3), mat("slate20", "#4a4c56", 0.7))
    SA.text("GOODISON PARK", 0.85, (0, 14.0, 7.2), mat("standblue2", "#1d3a7a", 0.5))
    for x in (-15, -9, -4.6, 4.6, 9, 15):
        cyl(f"scol{x}", 0.12, 6.4, (x, 14.4, 3.2), mat("ironw", "#2a4a3a", 0.5), verts=10)
    for i in range(9):
        x = -44 + i * 11
        ST.simple_house(f"th{i}", x, 40 + rnd.uniform(-1, 1), 8, 6, 5 + rnd.uniform(0, 1), 800 + i)
        cyl(f"chim{i}", 0.9, 16, (x + 3, 70, 8), mat("brick2", "#7a3a2a", noise=0.15, nscale=2), verts=10)
    ST.hills(rnd, colors=("#8a9478", "#7c8a6a", "#98a084"))
    ST.trees(rnd, 30, 34, 100, kind="bare", exclude=lambda x, y: y < 30)
    ST.clouds(rnd, col=(0.9, 0.9, 0.92), emit=0.1, frames=F)
    return dict(focus=(0, 3, 1))


def d_ground_1920(F, rnd, A, ph):
    for i in range(6):
        L.row("victorian" if i % 2 else "winter", -16, 16, 14.9 + i * 1.2, 24, F, rnd, ("cheer", "clap", "cheer", "watch"), v0=i, z=0.6 + i * 0.55)
    L.row("winter", -14, 14, 13.3, 14, F, rnd, ("clap", "cheer", "chat"), v0=3)
    for x in (-12, 12):
        L.flagpole((x, 14.2, 7), 3, mat("gf20" + str(x), ("#1d3a7a", "#f4f4f4")[x > 0], 0.8), F, rnd, 1.8, 1.1)
    for i in range(5):
        L.smoke((-41 + i * 22, 70, 16.5), F, rnd, 1.4, 12, 5, "#8a8a90", 1.0, 190)
    L.grass(rnd, 800, (-14, 14, -5, 12))
    L.birds(F, rnd, 6, (-18, 34, 14), 3.0)


# ------------------------------------------------------------------ a harbour with a steamship
def ship(name, x, y, F, dx=0.0, s=1.0):
    e = k.empty(name, (x, y, 0))
    e.scale = (s,) * 3
    hull, white, red = mat("hull", "#20242c", 0.5), mat("deckw", "#f4f0e4", 0.6), mat("funnel", "#b8342a", 0.5)
    V, n = [], 12
    for i in range(n + 1):                                    # a real ship's outline
        u = i / n
        w = 1.7 * min(1.0, (u * 3.2) ** 0.6, ((1 - u) * 5) ** 0.5 + 0.15)
        V.append((-9 + 18 * u, w))
    P = [(a, b, 2.2 + 0.5 * (abs(a) / 9) ** 2) for a, b in V] + [(a, -b, 2.2 + 0.5 * (abs(a) / 9) ** 2) for a, b in reversed(V)]
    Q = [(a * 0.94, b * 0.75, -0.6) for a, b, z in P]
    m = len(P)
    o = L.mesh(name + "hull", P + Q, [(tuple(range(m)), 1)] + [((i, m + i, m + (i + 1) % m, (i + 1) % m), 0) for i in range(m)], [hull, mat("deck", "#b8895a", 0.8)])
    o.parent = e
    box(name + "stripe", (15, 3.42, 0.14), (0.4, 0, 1.75), red, e)
    box(name + "c1", (9, 2.2, 1.1), (-0.5, 0, 2.8), white, e)
    box(name + "c2", (6, 1.8, 0.9), (-0.5, 0, 3.7), white, e)
    for i in range(12):
        cyl(f"{name}p{i}", 0.14, 0.04, (-6 + i * 1.1, -1.74, 1.2), mat("brass", "#c8963a", 0.3), e, rot=(PI / 2, 0, 0), verts=14)
    for i in range(7):
        box(f"{name}w{i}", (0.6, 0.04, 0.5), (-4.2 + i * 1.2, -1.12, 2.9), mat("shipwin", "#4a6a8a", 0.2), e)
    for i, fx in enumerate((-2.2, 0, 2.2)):
        cyl(f"{name}f{i}", 0.42, 2.2, (fx - 0.5, 0, 5.0), red, e, verts=20)
        cyl(f"{name}fb{i}", 0.44, 0.4, (fx - 0.5, 0, 5.9), mat("funnelb", "#17161a", 0.6), e, verts=20)
    for mx in (-6.4, 6.2):
        cyl(f"{name}m{mx}", 0.08, 6.5, (mx, 0, 5.2), mat("mastw", "#7a5030", 0.7), e, verts=8)
    if dx:
        k.key(e, "location", 1, (x, y, 0), "LINEAR")
        k.key(e, "location", F, (x + dx, y, 0), "LINEAR")
    return e


def s_harbour(F):
    ST.light("day")
    rnd = random.Random(83)
    box("sea", (300, 200, 0.2), (0, 90, -1.5), mat("seah", "#3f7a9a", 0.18, noise=0.15, nscale=0.6))
    box("quay", (70, 14, 1.6), (0, -2, -0.8), k.mat_pattern("quayst", "#b8b0a0", "#8a8478", "tiles", scale=2.2, bump=0.15))
    box("quaye", (70, 0.5, 0.25), (0, 4.8, 0.1), mat("quaye", "#8a8478", 0.9))
    iron = mat("iron", "#1e2024", 0.4)
    for i in range(9):
        cyl(f"bol{i}", 0.18, 0.5, (-14 + i * 3.5, 4.2, 0.25), iron, verts=14)
    ship("ship1", 1.5, 9.5, F, 0.5)
    ship("ship2", -30, 46, F, 5, 1.0)
    cr = mat("crate", "#a87a48", 0.85, noise=0.15, nscale=4)
    for x, y, z, s in ((-5.2, 2.6, 0, 1.0), (-4.2, 3.0, 0, 0.8), (-5.0, 2.8, 1.0, 0.7), (5.4, 2.4, 0, 1.0), (6.6, 2.8, 0, 0.9)):
        box(f"cr{x}{z}", (s, s, s), (x, y, z + s / 2), cr, rot=(0, 0, x * 0.1), bevel=0.02)
    for s in (-1, 1):                                          # crane
        box(f"crn{s}", (0.5, 0.5, 7), (s * 11, 3.6, 3.5), iron)
        box(f"crb{s}", (0.3, 8, 0.3), (s * 11, 6.0, 7.0), iron, rot=(0.25, 0, 0))
    for i in range(9):
        box(f"wh{i}", (6, 5, 5), (-40 + i * 6.2, 95, 1.5), mat(f"whm{i % 3}", ("#8a4a34", "#b89868", "#6a5a50")[i % 3], 0.9))
    ST.hills(rnd, dist=(170, 230))
    ST.clouds(rnd, frames=F)
    return dict(focus=(0, 3, 1))


def d_harbour(F, rnd, A, ph):
    for fx in (-1.2, 1.0, 3.2):
        L.smoke((fx, 9.5, 6.2), F, rnd, 0.7, 6, 6, "#5a5a60", 1.2, 130)
    L.birds(F, rnd, 9, (-14, 14, 6), 2.4, "#f4f4f4", 0.6, 5)
    for i in range(6):
        L.extra((-4 + i * 1.7, 9.5 - 1.2, 2.25), 0.0, "winter", i, F, ("cheer", "chat", "clap")[i % 3])
    L.extra((-7.4, 2.0, 0), 0.6, "winter", 2, F, "chat")
    L.extra((8.0, 1.8, 0), -0.6, "victorian", 4, F, "watch")
    L.prop("Barrel", (4.0, 3.2, 0), 0, 0.72, 0)
    L.prop("Barrel", (-6.6, 3.4, 0), 0, 0.72, 0)
    L.animal("dog", (7.0, 1.2, 0), -0.7, F, rnd)


# ------------------------------------------------------------------ the deck of an ocean liner
def s_deck(F):
    ST.light("day", mist=(150, 900))
    rnd = random.Random(85)
    box("sea", (400, 300, 0.2), (0, 120, -6), mat("seah", "#3f7a9a", 0.18, noise=0.15, nscale=0.6))
    box("deck", (30, 18, 0.4), (0, 1, -0.2), k.mat_pattern("deckplank", "#c89a64", "#8a6038", "planks", scale=6, bump=0.15))
    white, red = mat("deckw", "#f4f0e4", 0.6), mat("funnel", "#b8342a", 0.5)
    for i in range(16):
        cyl(f"rp{i}", 0.05, 1.0, (-15 + i * 2, 9.6, 0.5), white, verts=8)
    for z in (0.35, 0.7, 1.0):
        box(f"rr{z}", (31, 0.06, 0.06), (0, 9.6, z), white)
    for s in (-1, 1):
        box(f"cab{s}", (6, 7, 3.2), (s * 10.5, 5.2, 1.6), white)
        for j in range(3):
            cyl(f"cabw{s}{j}", 0.35, 0.1, (s * 7.46, 3.2 + j * 1.8, 1.8), mat("shipwin", "#4a6a8a", 0.2), rot=(0, PI / 2, 0), verts=20)
        cyl(f"fun{s}", 1.2, 5, (s * 10.5, 6, 5.6), red, verts=28)
        cyl(f"funb{s}", 1.24, 0.9, (s * 10.5, 6, 7.8), mat("funnelb", "#17161a", 0.6), verts=28)
        e = k.empty(f"boat{s}", (s * 5.2, 8.4, 1.5))
        ball(f"boatb{s}", 0.8, (0, 0, 0), white, e, scale=(1.9, 0.7, 0.55))
        for q in (-1, 1):
            cyl(f"dav{s}{q}", 0.06, 2.4, (s * 5.2 + q, 8.8, 1.2), white, verts=8)
    k.torus("buoy", 0.4, 0.11, (-7.3, 1.2, 1.5), mat("buoy", "#e8542a", 0.5), rot=(0, PI / 2, 0))
    for i in range(3):
        ball(f"swell{i}", 60, (-120 + i * 120, 260, -58), mat("swell", "#356a8a", 0.3), scale=(1.6, 0.4, 1))
    ST.clouds(rnd, frames=F)
    return dict(focus=(0, 3, 1))


def d_deck(F, rnd, A, ph):
    for s in (-1, 1):
        L.smoke((s * 10.5, 6, 8.4), F, rnd, 1.0, 7, 6, "#5a5a60", 1.4, 130)
    L.birds(F, rnd, 8, (-12, 14, 5), 2.6, "#f4f4f4", 0.6, 4)
    for i, x in enumerate((-4.6, -1.4, 1.6, 4.2)):
        L.extra((x, 8.9, 0), 0.1, ("victorian", "1930")[i % 2] if i % 2 == 0 else "victorian", i, F, ("watch", "chat", "clap")[i % 3])
    L.flagpole((0, 9.4, 1.0), 3.4, mat("linerflag", "#2a4a9a", 0.8), F, rnd, 1.6, 1.0)


# ------------------------------------------------------------------ Paris 1904
def s_salon(F):
    ST.light("interior")
    ST.room(13, 6.5, 5, wall="#d8c8a8", floor=k.mat_pattern("parquet", "#a8744a", "#6a4428", "planks", scale=4, bump=0.1), back_windows=0)
    gold, white = mat("gold", "#e0b23a", 0.25), mat("salonw", "#f4ecd8", 0.7)
    box("wn", (5.0, 0.1, 3.4), (0, 6.3, 2.5), mat("parsky", "#a8c8e8", 0.6, emit=0.9))
    box("wcity", (5.0, 0.04, 0.7), (0, 6.24, 1.1), mat("parcity", "#c8b898", 0.9, emit=0.3))
    iron = mat("eiffel", "#6a5238", 0.7)
    for s in (-1, 1):                                          # the Eiffel Tower in the window
        for a, b, z0, z1 in ((0.75, 0.4, 0.95, 1.7), (0.4, 0.18, 1.75, 2.5), (0.18, 0.03, 2.55, 3.9)):
            c3.tube(f"eif{s}{z0}", [(0.9 + s * a, 6.2, z0), (0.9 + s * (a * 0.35 + b * 0.65), 6.2, (z0 + z1) / 2), (0.9 + s * b, 6.2, z1)], 0.075, iron)
    for z, w in ((1.72, 1.0), (2.52, 0.5), (1.3, 1.25)):
        box(f"eifb{z}", (w, 0.06, 0.07), (0.9, 6.2, z), iron)
    for x in (-2.5, -0.83, 0.83, 2.5):
        box(f"wf{x}", (0.1, 0.16, 3.5), (x, 6.18, 2.5), white)
    for z in (0.8, 2.5, 4.2):
        box(f"wh{z}", (5.1, 0.16, 0.1), (0, 6.18, z), white)
    for s in (-1, 1):
        box(f"cur{s}", (0.9, 0.25, 4.0), (s * 3.1, 6.1, 2.3), mat("curtr", "#8a1a2a", 0.9, noise=0.1, nscale=8))
        for x in (4.0, 5.4):
            box(f"pnl{s}{x}", (1.0, 0.06, 2.6), (s * x, 6.32, 2.4), white)
            box(f"pnlg{s}{x}", (1.06, 0.04, 2.66), (s * x, 6.34, 2.4), gold)
    box("corn", (13, 0.3, 0.3), (0, 6.2, 4.75), gold)
    L.rug(0, 1.4, 7, 3.4, "#2a3a6a", "#c8a24a")
    ST.area((0, -3, 3.8), (math.radians(62), 0, 0), 620, 7, (1, 0.92, 0.78))
    return dict(focus=(0, 2, 1))


def d_salon(F, rnd, A, ph):
    L.chandelier(0, 3.0, 4.2, F, rnd, 5)
    for s in (-1, 1):
        L.extra((s * 4.9, 4.9, 0), -s * 0.4, "gent", 2 + s, F, "chat")
        L.prop("Vase_2", (s * 3.9, 5.6, 0), 0, 0.9, 0.3)
    L.motes(F, rnd, (-3, 0, 0.5), (3, 5, 3.6), 40)


# ------------------------------------------------------------------ a street in Montevideo, 31 July 1930
def s_monte(F):
    ST.light("warm")
    rnd = random.Random(87)
    ST.ground("#c8b48a", noise=0.1)
    box("road", (7, 90, 0.04), (0, 30, 0.02), k.mat_pattern("cob30", "#a89a84", "#7a6e5c", "cobble", scale=2.4, bump=0.3))
    cols = ("#f0c8a0", "#e8a08a", "#f4e0a8", "#a8d0c8", "#e0b8c8")
    for s in (-1, 1):
        box(f"pav{s}", (2.2, 90, 0.14), (s * 4.5, 30, 0.07), mat("pav30", "#d0c4ac", 0.9))
        y, i = -5, 0
        while y < 60:
            w, h = rnd.uniform(4.6, 6), rnd.uniform(4.4, 6.2)
            c = cols[(i + (s > 0) * 2) % 5]
            box(f"mh{s}{i}", (4, w - 0.02, h), (s * 7.7, y, h / 2), mat("mh" + c, c, 0.9, noise=0.08, nscale=3))
            box(f"mhc{s}{i}", (4.3, w, 0.35), (s * 7.6, y, h), mat("salonw", "#f4ecd8", 0.7))
            for dy in (-0.28, 0.28):
                box(f"mw{s}{i}{dy}", (0.1, 0.9, 1.5), (s * 5.68, y + dy * w, 3.4), mat("shut", "#2a6a5a", 0.7))
                box(f"mb{s}{i}{dy}", (0.7, 1.3, 0.1), (s * 5.4, y + dy * w, 2.55), mat("iron", "#1e2024", 0.4))
            box(f"md{s}{i}", (0.1, 1.6, 2.0), (s * 5.67, y, 1.0), mat("shutter", "#8a8f90", 0.6))      # the shop is shut
            for q in range(6):
                box(f"mds{s}{i}{q}", (0.12, 1.6, 0.03), (s * 5.66, y, 0.3 + q * 0.3), mat("shutterd", "#5a6064", 0.6))
            y += w
            i += 1
    for i, y in enumerate((2.5, 8, 14, 21)):
        for j in range(18):
            x = -5.4 + j * 0.635
            c = ("#6ab4e8", "#f8f8f8")[j % 2]
            cone(f"bn{i}{j}", 0.19, 0.38, (x, y, 4.1 - 0.5 * math.sin(j / 17 * PI)), mat("bun" + c, c, 0.8), verts=3, rot=(PI, 0, 0))
    ST.hills(rnd, colors=("#a8b46a", "#98a860", "#b8c078"))
    ST.clouds(rnd, frames=F)
    return dict(focus=(0, 4, 1))


def d_monte(F, rnd, A, ph):
    for s in (-1, 1):
        L.file_x("1930", s * 4.4, 2, 24, 12, F, rnd, ("cheer", "clap", "cheer"), v0=2 + s, z=0.14)
        for y in (4, 11, 18):
            L.flagpole((s * 5.3, y, 2.6), 2.2, mat("uruf" + str(s), ("#6ab4e8", "#f8f8f8")[s > 0], 0.8), F, rnd, 1.1, 0.7)
    L.row("1930", -2.8, 2.8, 12, 7, F, rnd, ("cheer", "clap", "cheer"), v0=1)
    L.floaters("confm", F, rnd, 90, (-5, -2, 0.1), (5, 9, 6), 0.05, mat("conf2u", "#6ab4e8", 0.8), -1, 200)
    L.floaters("confn", F, rnd, 60, (-5, -2, 0.1), (5, 9, 6), 0.05, mat("confw", "#ffffff", 0.8), -1, 220)
    L.birds(F, rnd, 6, (-12, 30, 10), 2.6)


ST.SETS.update({"ground-1920": s_ground_1920, "harbour": s_harbour, "liner-deck": s_deck, "paris-salon": s_salon, "montevideo-street": s_monte})
LF.DRESS.update({"ground-1920": d_ground_1920, "harbour": d_harbour, "liner-deck": d_deck, "paris-salon": d_salon, "montevideo-street": d_monte})


# ------------------------------------------------------------------ props
FLAGS = {  # ("v"|"h", colours) bands, ("x", field, cross) nordic, ("+", field, cross) centred, ("sq", field, cross)
    "FR": ("v", "#1d3a8a", "#f8f8f8", "#c8282a"), "BE": ("v", "#17161a", "#f0c82a", "#c8282a"), "DK": ("x", "#c8282a", "#f8f8f8"), "NL": ("h", "#b8282a", "#f8f8f8", "#1d3a8a"),
    "ES": ("h", "#b8282a", "#f0c82a", "#f0c82a", "#b8282a"), "SE": ("x", "#1d5a9a", "#f0c82a"), "CH": ("sq", "#c8282a", "#f8f8f8"), "EN": ("+", "#f8f8f8", "#c8282a"),
    "UY": ("h", "#f8f8f8", "#4a94d8", "#f8f8f8", "#4a94d8", "#f8f8f8", "#4a94d8", "#f8f8f8"), "AR": ("h", "#6ab4e8", "#f8f8f8", "#6ab4e8"), "JP": ("o", "#f8f8f8", "#c8282a"),
    "IT": ("v", "#2a7a3a", "#f8f8f8", "#c8282a"), "DE": ("h", "#17161a", "#c8282a", "#f0c82a"), "NG": ("v", "#2a7a3a", "#f8f8f8", "#2a7a3a"), "PL": ("h", "#f8f8f8", "#c8282a"),
    "CN": ("o", "#c8282a", "#f0c82a"), "UA": ("h", "#2a6ac8", "#f0c82a"), "IE": ("v", "#2a8a4a", "#f8f8f8", "#e88a2a")}


def cloth(name, code, w, h, e, x=0.0, z=0.0, y=0.0):
    f = FLAGS[code]

    def m(c):
        return mat("flag" + c, c, 0.8)
    if f[0] in "vh":
        n = len(f) - 1
        for i, c in enumerate(f[1:]):
            if f[0] == "v":
                box(f"{name}b{i}", (w / n, 0.02, h), (x - w / 2 + (i + 0.5) * w / n, y, z), m(c), e)
            else:
                box(f"{name}b{i}", (w, 0.02, h / n), (x, y, z + h / 2 - (i + 0.5) * h / n), m(c), e)
        return
    box(name + "f", (w, 0.02, h), (x, y, z), m(f[1]), e)
    if f[0] == "o":
        cyl(name + "o", h * 0.28, 0.03, (x, y, z), m(f[2]), e, rot=(PI / 2, 0, 0), verts=28)
    elif f[0] == "sq":
        for a, b in ((0.6, 0.2), (0.2, 0.6)):
            box(f"{name}c{a}", (h * a, 0.03, h * b), (x, y, z), m(f[2]), e)
    else:
        cx = x - w * 0.14 if f[0] == "x" else x
        box(name + "c1", (w, 0.03, h * 0.2), (x, y, z), m(f[2]), e)
        box(name + "c2", (h * 0.2, 0.034, h), (cx, y, z), m(f[2]), e)


def natflag(name, a, cast, F):
    """(cast id, hand, code, t): a flag on a stick, held up; it appears at t."""
    e = k.empty(name, (0, -0.06, -0.26))
    e.parent = cast[a[0]].elbows[1 if a[1] == "hand1" else 0]
    q = k.empty(name + "q", (0, 0, 0), e)
    cyl(name + "s", 0.018, 1.6, (0, 0, 0.6), mat("stick", "#e0c088", 0.6), q, verts=8)
    cloth(name, a[2], 0.66, 0.42, q, 0.34, 1.18)
    if a[3]:
        PX.pop(q, a[3])
    PX.TO_CAM.append(e)


def flagrow(name, a, cast, F):
    """(list of codes, x0, x1, y, h, t0, t1): flags hoisted one after the other."""
    codes, x0, x1, y, h, t0, t1 = a
    for i, c in enumerate(codes):
        x = x0 + (x1 - x0) * i / max(1, len(codes) - 1)
        cyl(f"{name}p{i}", 0.05, h, (x, y, h / 2), mat("flagpolew2", "#e8e8e4", 0.5), verts=10)
        ball(f"{name}k{i}", 0.09, (x, y, h), mat("gold", "#e0b23a", 0.25), seg=14)
        e = k.empty(f"{name}e{i}", (x, y, 0.6))
        w = min(1.5, (x1 - x0) / len(codes) * 0.82)
        cloth(f"{name}c{i}", c, w, w * 0.64, e, w / 2 + 0.05, 0)
        t = t0 + (t1 - t0) * i / len(codes)
        k.key(e, "location", 1, (x, y, 0.6))
        k.key(e, "location", PX.f(t), (x, y, 0.6))
        k.key(e, "location", PX.f(t + 1.0), (x, y, h - w * 0.36))
        for q in range(0, F, 12):
            k.key(e, "rotation_euler", 1 + q, (0, 0, 0.12 * math.sin(q * 0.35 + i)))


def ironsgate(name, a, cast, F):
    """(y, text, t or None): the gate of a football ground; opens at t."""
    y, s, t = a
    brick, iron = k.mat_pattern("brick20", "#8a3a2a", "#c8b098", "tiles", scale=14, bump=0.2), mat("iron", "#1e2024", 0.4)
    for q in (-1, 1):
        box(f"{name}w{q}", (7.4, 0.5, 2.7), (q * 5.3, y, 1.35), brick)
        box(f"{name}p{q}", (0.7, 0.7, 3.2), (q * 1.75, y, 1.6), brick)
        ball(f"{name}b{q}", 0.3, (q * 1.75, y, 3.4), mat("stonecap", "#d8d0c0", 0.8))
        h = k.empty(f"{name}h{q}", (q * 1.4, y, 0))
        for i in range(6):
            cyl(f"{name}g{q}{i}", 0.035, 2.4, (-q * (0.12 + i * 0.24), 0, 1.25), iron, h, verts=8)
            cone(f"{name}gs{q}{i}", 0.06, 0.16, (-q * (0.12 + i * 0.24), 0, 2.52), iron, h, verts=6)
        for z in (0.3, 1.3, 2.2):
            box(f"{name}r{q}{z}", (1.4, 0.06, 0.07), (-q * 0.7, 0, z), iron, h)
        if t is not None:
            k.key(h, "rotation_euler", 1, (0, 0, 0)); k.key(h, "rotation_euler", PX.f(t), (0, 0, 0))
            k.key(h, "rotation_euler", PX.f(t + 1.1), (0, 0, -q * 1.45))
    if s:
        o = k.empty(name + "sg", (0, y - 0.1, 1.75))
        box(name + "sb", (2.2, 0.05, 0.62), (0, 0, 0), mat("signboard", "#e8d4a0", 0.8, noise=0.1, nscale=6), o)
        tx = SA.text(s, 0.34, (0, -0.04, 0), mat("bansign", "#a8141a", 0.5), 0.006, name=name + "t")
        tx.parent = o
        if t is not None:
            k.key(o, "location", 1, (0, y - 0.1, 1.75)); k.key(o, "location", PX.f(t - 0.5), (0, y - 0.1, 1.75)); k.key(o, "location", PX.f(t - 0.1), (0, y - 0.3, 0.1))
            k.key(o, "rotation_euler", PX.f(t - 0.5), (0, 0, 0)); k.key(o, "rotation_euler", PX.f(t - 0.1), (-1.45, 0, 0))


def blackboard(name, a, cast, F):
    """(loc,): a teacher's blackboard with a pitch drawn in chalk."""
    x, y, z = a[0]
    wood, w = mat("sbwood", "#6a4428", 0.7, noise=0.12, nscale=6), mat("sbwhite", "#fbf8ec", 0.6)
    for q in (-1, 1):
        cyl(f"{name}l{q}", 0.05, 1.5, (x + q * 0.85, y + 0.06, 0.75), wood, verts=8)
    box(name + "b", (2.1, 0.06, 1.3), (x, y, z + 1.45), wood)
    box(name + "f", (1.95, 0.08, 1.15), (x, y - 0.005, z + 1.45), mat("boardg", "#24483a", 0.9))
    for dx, dz, sx, sz in ((0, 0.42, 1.5, 0.03), (0, -0.42, 1.5, 0.03), (-0.75, 0, 0.03, 0.86), (0.75, 0, 0.03, 0.86), (0, 0, 0.03, 0.86)):
        box(f"{name}{dx}{dz}", (sx, 0.03, sz), (x + dx, y - 0.045, z + 1.45 + dz), w)
    k.torus(name + "c", 0.2, 0.014, (x, y - 0.05, z + 1.45), w, rot=(PI / 2, 0, 0))


def locomotive(name, a, cast, F):
    """(x, y): a steam engine on its rails."""
    x, y = a
    g, blk, br = mat("locog", "#2a5a3a", 0.35), mat("locob", "#17161a", 0.5), mat("brass", "#c8963a", 0.3)
    for q in (-0.6, 0.6):
        box(f"{name}r{q}", (40, 0.1, 0.12), (0, y + q, 0.06), mat("railm", "#6a6e74", 0.3))
    for i in range(30):
        box(f"{name}s{i}", (0.3, 2.0, 0.06), (-15 + i, y, 0.03), mat("sleeper", "#5a4030", 0.9))
    cyl(name + "bo", 0.75, 4.0, (x - 0.6, y, 1.55), g, rot=(0, PI / 2, 0), verts=32)
    cyl(name + "fr", 0.78, 0.3, (x - 2.7, y, 1.55), blk, rot=(0, PI / 2, 0), verts=32)
    for i in range(3):
        cyl(f"{name}bd{i}", 0.77, 0.08, (x - 1.9 + i * 1.2, y, 1.55), br, rot=(0, PI / 2, 0), verts=32)
    cyl(name + "ch", 0.24, 1.0, (x - 2.2, y, 2.7), blk, verts=20)
    ball(name + "dm", 0.36, (x - 0.6, y, 2.3), br)
    box(name + "cab", (1.5, 1.6, 2.1), (x + 2.1, y, 1.75), g)
    box(name + "cr", (1.8, 1.9, 0.14), (x + 2.1, y, 2.85), blk)
    box(name + "cw", (0.7, 1.65, 0.7), (x + 2.1, y, 2.15), mat("shipwin", "#4a6a8a", 0.2))
    for i, (wx, r) in enumerate(((-1.8, 0.42), (-0.4, 0.62), (1.0, 0.62), (2.3, 0.42))):
        for q in (-1, 1):
            k.torus(f"{name}w{i}{q}", r, 0.07, (x + wx, y + q * 0.8, r + 0.07), mat("wheelr", "#a8282a", 0.5), rot=(PI / 2, 0, 0))
            for j in range(4):
                box(f"{name}sp{i}{q}{j}", (2 * r, 0.05, 0.06), (x + wx, y + q * 0.8, r), mat("wheelr", "#a8282a", 0.5), rot=(0, j * PI / 4, 0))
    L.smoke((x - 2.2, y, 3.2), F, random.Random(4), 0.6, 5, 7, "#d8d8dc", 1.0, 110)


def ballrow(name, a, cast, F):
    """(x0, x1, y, z): the balls of every age on plinths."""
    x0, x1, y, z = a
    for i, kd in enumerate(("cujuball", "deerball", "rubberball", "leatherball")):
        x = x0 + (x1 - x0) * i / 4
        cyl(f"{name}p{i}", 0.26, z, (x, y, z / 2), mat("marble", "#f2eee6", 0.35, noise=0.05, nscale=3), verts=24)
        PX.BALLS[kd](f"{name}b{i}", (x, y, z + 0.15), 0.15)
    cyl(name + "p4", 0.26, z, (x1, y, z / 2), mat("marble", "#f2eee6", 0.35, noise=0.05, nscale=3), verts=24)
    PX.modern_ball(name + "m", ((x1, y, z + 0.15), 0.15), cast, F)


def feathers(name, a, cast, F):
    L.floaters(name, F, random.Random(6), 46, (-2.4, -1.4, 0.05), (2.4, 3, 2.6), 0.05, mat("feather0", "#ffffff", 0.95), -0.6, 100)


PX.PROPS.update({"feathers": feathers, "natflag": natflag, "flagrow": flagrow, "ironsgate": ironsgate, "blackboard": blackboard, "locomotive": locomotive, "ballrow": ballrow})
