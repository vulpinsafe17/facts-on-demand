"""Living backgrounds for every set of film 1 (owner, 2026-11-30: simple rooms and "empty" scenes must be livelier).
dress(set name, F) is called after the set is built. Blocks: lifekit.py. Period-correct per set."""
import math
import random
import bpy
import fod3d as k
from fod3d import mat, box, ball, cyl, cone
import kit3d as K
import lifekit as L
from lifekit import (extra, group, row, file_x, animal, birds, butterflies, smoke, fire, grass, flowers, stones, bushes, waving,
                     wave_boxes, flagpole, prop, motes, books, bookcase, rug, painting, clock, lattice, curtains, hang_lantern,
                     chandelier, kite, floaters, crowd, net)

PI = math.pi


def _hide(*names):
    for o in bpy.data.objects:
        if any(o.name == n or (n.endswith("*") and o.name.startswith(n[:-1])) for n in names):
            o.hide_render = True


def _stack(x, y, n=3, era="crate"):
    """Crates, barrels and sacks against a wall."""
    rnd = random.Random(int(x * 31 + y * 17))
    wood = mat("xcrate", "#8a6238", 0.85, noise=0.15, nscale=6)
    for i in range(n):
        if rnd.random() < 0.55:
            s = rnd.uniform(0.35, 0.5)
            L.reg(box(f"crate{x}{y}{i}", (s, s, s), (x + (i % 2) * 0.5, y + (i // 2) * 0.5, s / 2), wood, rot=(0, 0, rnd.uniform(-0.2, 0.2)), bevel=0.02), 0.35, 0)
        else:
            L.reg(cyl(f"brl{x}{y}{i}", 0.24, 0.6, (x + (i % 2) * 0.5, y + (i // 2) * 0.5, 0.3), mat("barrel", "#7a5230", noise=0.15, nscale=8), verts=16), 0.3, 0)
            for z in (0.12, 0.48):
                k.torus(f"brh{x}{y}{i}{z}", 0.242, 0.014, (x + (i % 2) * 0.5, y + (i // 2) * 0.5, z), mat("iron", "#2a2522", 0.5))


def _amphora(x, y, s=1.0, col="#b8603a"):
    import cast3d as c3
    o = c3.lathe(f"amph{x}{y}", [(0, 0), (0.07, 0), (0.08, 0.03), (0.2, 0.3), (0.22, 0.45), (0.15, 0.6), (0.06, 0.68), (0.06, 0.8), (0.1, 0.84), (0, 0.84)], mat("amph" + col, col, 0.8))
    o.location, o.scale = (x, y, 0), (s, s, s)
    L.reg(o, 0.28 * s, 0.4)


def _stall(x, y, rz, cols, goods, F, rnd):
    """A market stall with a striped awning that moves in the wind and goods on the counter."""
    r = k.empty(f"stall{x}{y}", (x, y, 0))
    r.rotation_euler = (0, 0, rz)
    wood = mat("stallwood", "#7a5230", 0.85, noise=0.15, nscale=6)
    box(f"stt{x}{y}", (1.6, 0.7, 0.06), (0, 0, 0.7), wood, r)
    box(f"stf{x}{y}", (1.56, 0.04, 0.6), (0, -0.3, 0.38), wood, r)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f"stp{x}{y}{sx}{sy}", 0.035, 1.75 if sy < 0 else 2.0, (sx * 0.78, sy * 0.4, (1.75 if sy < 0 else 2.0) / 2), wood, r, verts=8)
    for j in range(6):
        o = box(f"sta{x}{y}{j}", (0.3, 1.15, 0.03), (-0.75 + j * 0.3, 0, 1.9), mat("aw" + cols[j % 2], cols[j % 2], 0.9), r, rot=(0.24, 0, 0))
        w = waving(f"stw{x}{y}{j}", 0.3, 0.2, (-0.9 + j * 0.3, -0.56, 1.56), mat("aw" + cols[j % 2], cols[j % 2], 0.9), F, rnd, pin="top", amp=0.05)
        w.parent = r
    for j in range(16):
        g = goods[j % len(goods)]
        ball(f"stg{x}{y}{j}", 0.075, (-0.66 + (j % 8) * 0.19, -0.14 + (j // 8) * 0.22, 0.8), mat("gd" + g, g, 0.7), r, seg=10)
    L.reg(r, 0.95, 0.8)


def _hay(x, y, s=1.0):
    o = cyl(f"hay{x}{y}", 0.45 * s, 0.8 * s, (x, y, 0.45 * s), mat("straw", "#d8b860", noise=0.2, nscale=8, bump=0.3), rot=(0, PI / 2, x), verts=20)
    L.reg(o, 0.6 * s, 0)


def _cart(x, y, rz, load="#d8b860"):
    r = k.empty(f"cart{x}{y}", (x, y, 0))
    r.rotation_euler = (0, 0, rz)
    wood, dark = mat("cartwood", "#8a5a32", noise=0.15, nscale=6), mat("wheel", "#3a2a1a")
    box(f"cb{x}{y}", (0.9, 1.5, 0.1), (0, 0, 0.6), wood, r)
    for sx in (-1, 1):
        box(f"cs{x}{y}{sx}", (0.05, 1.5, 0.3), (sx * 0.45, 0, 0.78), wood, r)
        k.torus(f"cw{x}{y}{sx}", 0.42, 0.05, (sx * 0.55, 0.1, 0.45), dark, r, rot=(0, PI / 2, 0))
        for a in range(4):
            box(f"csp{x}{y}{sx}{a}", (0.03, 0.8, 0.05), (sx * 0.55, 0.1, 0.45), dark, r, rot=(a * PI / 4, 0, 0))
        cyl(f"csh{x}{y}{sx}", 0.03, 1.2, (sx * 0.32, -1.25, 0.6), wood, r, rot=(PI / 2, 0, 0), verts=8)
    ball(f"cl{x}{y}", 0.5, (0, 0, 0.75), mat("load" + load, load, 0.9, noise=0.2, nscale=6), r, scale=(0.8, 1.35, 0.7), seg=20)
    L.reg(r, 1.0, 0.6)


def _bench(x, y, rz=0.0):
    r = k.empty(f"bench{x}{y}", (x, y, 0))
    r.rotation_euler = (0, 0, rz)
    w = mat("benchwood", "#6a4426", 0.8, noise=0.15, nscale=6)
    box(f"bn{x}{y}", (1.3, 0.35, 0.06), (0, 0, 0.42), w, r)
    for s in (-1, 1):
        box(f"bl{x}{y}{s}", (0.08, 0.3, 0.4), (s * 0.5, 0, 0.2), w, r)
    L.reg(r, 0.7, 0.3)


def _drum(x, y, F, rnd, era="hanguard"):
    o = cyl(f"drum{x}{y}", 0.45, 0.6, (x, y - 0.55, 0.75), mat("drumred", "#a82a22", 0.5), rot=(0.35, 0, 0), verts=24)
    L.reg(o, 0.5, 0)
    extra((x, y, 0), 0, era, 1, F, "work")


# ------------------------------------------------------------------ rooms
def d_throne(F, rnd, A, ph):
    lattice("hw", F, 0.55, (2, 4))
    wave_boxes(["banner-", "banner3"], F, rnd, "top")
    chandelier(0, 2.2, 5.2, F, rnd, 8)
    for x in (-4.6, 4.6):
        chandelier(x, 3.4, 5.0, F, rnd, 8)
    for x in (-3.1, 3.1):
        extra((x, 5.9, 0), -0.25 if x > 0 else 0.25, "guard", 0, F, "guard", "spear")
        extra((x * 1.35, 7.6, 0), 0, "guard", 0, F, "guard", "spear")
    group("court", (-4.6, 4.2), 4, F, rnd, "chat", v0=0)
    group("court", (4.7, 4.4), 4, F, rnd, "chat", v0=5)
    animal("dog", (2.1, 4.9, 0), 0.4, F, rnd)
    for x in (-7.6, 7.6):                          # tapestries on the side walls
        for y in (2.0, 5.2):
            waving(f"tap{x}{y}", 1.7, 3.0, (x * 0.99, y, 2.6), mat("tap" + str(y), ("#3a5a7a", "#6a3a5a")[int(y) % 2], 0.95, noise=0.2, nscale=5), F, rnd, rot=(0, 0, PI / 2), pin="top", amp=0.05)
            box(f"tapg{x}{y}", (0.04, 1.8, 0.1), (x * 0.985, y + 0.85, 5.6), mat("gold", "#e0b23a", 0.25))
    for x in (-1.15, 1.15):                         # gold edge on the carpet, steps with candle stands
        box(f"cedge{x}", (0.09, 14, 0.024), (x, 2, 0.013), mat("gold", "#e0b23a", 0.25))
        for y in (4.8,):
            o = cyl(f"cst{x}", 0.03, 1.5, (x * 2.0, y, 0.75), mat("gold", "#e0b23a", 0.25), verts=8)
            ball(f"csf{x}", 0.045, (x * 2.0, y, 1.6), mat("flame", "#ffb040", 0.5, emit=12), scale=(1, 1, 1.8), seg=10)
            L.reg(o, 0.15, 0)
    shield = [mat("shr", "#8a1a1e", 0.5), mat("shb", "#2a3a6a", 0.5)]
    for i, x in enumerate((-6.6, -0.0, 6.6)):
        if x:
            cyl(f"shield{x}", 0.5, 0.08, (x, 8.75, 3.4), shield[i % 2], rot=(PI / 2, 0, 0), verts=24)
            ball(f"shboss{x}", 0.14, (x, 8.68, 3.4), mat("gold", "#e0b23a", 0.25), seg=12)
    motes(F, rnd, (-5, 0, 0.5), (5, 7, 6), 60)


def d_decree(F, rnd, A, ph):
    lattice("win", F, 0.7)
    curtains(0, 3.78, 2.2, 1.0, 1.9, "#6a2a22", F, rnd)
    bookcase(-2.7, 3.84, 1.7, 2.5, rnd, 5)
    bookcase(2.75, 3.84, 1.6, 2.2, rnd, 4)
    wood = mat("casewood", "#4a2e1a", 0.7, noise=0.15, nscale=6)
    # scribe at a writing desk in the back, working
    L.reg(box("sdesk", (0.9, 0.5, 0.06), (-2.0, 2.45, 0.74), wood, rot=(0.25, 0, 0)), 0.5, 0)
    for sx in (-1, 1):
        box(f"sdl{sx}", (0.06, 0.4, 0.72), (-2.0 + sx * 0.38, 2.45, 0.36), wood)
    extra((-2.0, 3.0, 0), 0.15, "medieval", 2, F, "work", "paper")
    extra((2.75, 3.0, 0), -0.3, "medieval", 4, F, "work", "paper")
    if not prop("Chest_Wood", (3.2, 2.1, 0), -0.5, 0.75, 0):
        box("chest", (0.8, 0.5, 0.5), (3.2, 2.1, 0.25), wood, bevel=0.03)
    prop("Barrel", (-3.45, 1.7, 0), 0.3, 0.7, 0)
    prop("Book_Stack_1", (-3.3, 2.5, 0), 0.4, 0.8, 0)
    painting(1.35, 3.84, 2.6, 0.8, 0.6, "map")
    painting(-1.25, 3.84, 2.7, 0.7, 0.6, "land")
    hang_lantern((-1.2, 1.9, 4), F, rnd, 20, l=1.1)
    rug(0, 1.0, 3.4, 2.4, "#7a2a22", "#c8a24a")
    for x in (-2.4, 0, 2.4):
        box(f"rbeam{x}", (0.24, 6, 0.24), (x, 1, 3.86), mat("beam", "#3a2414"))
    box("skirt", (8, 0.06, 0.3), (0, 3.82, 0.15), wood)
    box("dado", (8, 0.05, 0.08), (0, 3.82, 1.1), wood)
    motes(F, rnd, (-2.5, 0, 0.6), (2.5, 3, 3.2), 45)


def _library_wall(F, rnd):
    _hide("books*")
    for z in (0.5, 1.4, 2.3, 3.2):
        books(-4.05, 4.05, 4.52, [z - 0.385], rnd, 0.36, 0.6)


def d_study(F, rnd, A, ph):
    _library_wall(F, rnd)
    wood = mat("casewood", "#4a2e1a", 0.7, noise=0.15, nscale=6)
    for x in (-4.1, -2.05, 0, 2.05, 4.1):
        box(f"bdiv{x}", (0.08, 0.5, 3.6), (x, 4.55, 1.8), wood)
    for s in (-1, 1):                                 # library ladder
        cyl(f"lad{s}", 0.03, 3.3, (2.9 + s * 0.22, 4.0, 1.6), wood, rot=(0.14, 0, 0), verts=8)
    for i in range(9):
        cyl(f"ladr{i}", 0.02, 0.44, (2.9, 4.2 - i * 0.05, 0.3 + i * 0.33), wood, rot=(0, PI / 2, 0), verts=8)
    extra((-3.3, 3.5, 0), 0.4, "gent", 1, F, "work", "paper")
    extra((3.6, 3.2, 0), -0.4, "song", 1, F, "chat", "paper")
    clock(-4.15, 2.6, F)
    fire((-4.0, 1.2, 0.05), F, rnd, 0.5, 60)
    box("sfp", (0.5, 1.8, 1.7), (-4.4, 1.2, 0.85), mat("brick2", "#8a3a2a", noise=0.15, nscale=2))
    for x, y in ((3.4, 1.8), (-2.9, 2.1)):
        prop("Book_Stack_2", (x, y, 0), x, 0.9, 0.4)
    prop("Vase_4", (3.9, 2.6, 0), 0, 0.8, 0.35)
    prop("Chest_Wood", (3.7, 0.9, 0), -1.2, 0.75, 0.5)
    rug(0, 0.6, 5.4, 2.6, "#2a3a5a", "#b8893a")
    animal("cat", (2.6, 1.0, 0), -0.6, F, rnd)
    chandelier(0, 1.9, 3.35, F, rnd, 4.2)
    for x in (-3, 0, 3):
        box(f"rbeam{x}", (0.24, 7, 0.24), (x, 1.5, 4.08), mat("beam", "#3a2414"))
    motes(F, rnd, (-3, -1, 0.5), (3, 4, 3.4), 45)


def d_cambridge(F, rnd, A, ph):
    _hide("fire")
    lattice("win", F, 0.6)
    curtains(0, 4.28, 2.2, 1.0, 1.9, "#2a4a3a", F, rnd)
    bookcase(2.5, 4.34, 2.2, 2.7, rnd, 5)
    box("fhole", (1.3, 0.1, 1.0), (-2.6, 3.89, 0.5), mat("soot", "#140d0a"))
    fire((-2.6, 3.78, 0.05), F, rnd, 0.6, 90)
    box("mantel", (2.7, 0.8, 0.1), (-2.6, 4.15, 2.05), mat("casewood", "#4a2e1a", 0.7, noise=0.15, nscale=6))
    painting(-2.6, 4.2, 2.9, 1.2, 0.8, "ship")
    clock(-0.95, 4.2, F)
    extra((1.5, 3.5, 0), -0.2, "gent", 4, F, "work", "paper")
    extra((3.2, 3.2, 0), -0.4, "gent", 1, F, "chat")
    extra((-1.5, 3.3, 0), 0.3, "gent", 5, F, "chat", "mug")
    animal("cat", (-2.2, 2.6, 0), 0.5, F, rnd)
    rug(0, 1.2, 4.2, 2.6, "#6a1a22", "#c8a24a")
    prop("Book_Stack_1", (3.3, 1.6, 0), 0.5, 0.9, 0.4)
    prop("Chair_1", (-3.3, 1.6, 0), 1.0, 0.72, 0.5)
    for x in (-2.5, 0, 2.5):
        box(f"rbeam{x}", (0.24, 7, 0.24), (x, 1.5, 3.88), mat("beam", "#3a2414"))
    hang_lantern((1.0, 2.6, 4), F, rnd, 25, l=0.8)
    motes(F, rnd, (-2.5, 0, 0.5), (2.5, 4, 3.4), 40)


def d_office(F, rnd, A, ph):
    _hide("bookcase")
    lattice("win", F, 0.75)
    curtains(0, 3.78, 2.1, 1.0, 1.9, "#4a3a2a", F, rnd)
    bookcase(2.25, 3.84, 2.2, 2.9, rnd, 6)
    bookcase(-2.6, 3.84, 1.3, 2.4, rnd, 5)
    clock(-1.45, 3.7, F)
    painting(1.0 - 1.95, 3.84, 2.95, 0.5, 0.45, "land")
    wood = mat("casewood", "#4a2e1a", 0.7, noise=0.15, nscale=6)
    for sx in (-1, 1):                                # clerks at high desks on both sides
        x = sx * 2.55
        L.reg(box(f"hd{sx}", (0.8, 0.5, 0.06), (x, 2.2, 0.78), wood, rot=(0.25, 0, 0)), 0.45, 0)
        for q in (-1, 1):
            box(f"hdl{sx}{q}", (0.06, 0.4, 0.76), (x + q * 0.34, 2.2, 0.38), wood)
        extra((x, 2.75, 0), -sx * 0.2, "gent", 2 + sx, F, "work", "paper")
    cyl("coatst", 0.03, 1.9, (3.1, 1.2, 0.95), wood, verts=8)
    cyl("coath", 0.24, 0.3, (3.1, 1.2, 1.95), mat("xhattop", "#17161a", 0.6), verts=20)
    prop("Book_Stack_2", (-3.0, 1.3, 0), 0.5, 0.9, 0.4)
    prop("Vase_2", (3.1, 3.1, 0), 0, 0.7, 0.3)
    o = cyl("teacup", 0.05, 0.07, (0.35, 1.15, 0.875), mat("china", "#f4f0e8", 0.3), verts=16)
    rug(0, 1.2, 3.8, 2.4, "#2a4a3a", "#b8893a")
    hang_lantern((-1.6, 1.8, 3.8), F, rnd, 20, l=0.8)
    for x in (-2.4, 0, 2.4):
        box(f"rbeam{x}", (0.2, 6, 0.2), (x, 1, 3.7), mat("beam", "#3a2414"))
    box("dado", (7, 0.05, 0.08), (0, 3.82, 1.1), wood)
    motes(F, rnd, (-2.4, 0, 0.6), (2.4, 3, 3.2), 40)


def d_tavern(F, rnd, A, ph):
    _hide("tfire")
    box("fhole", (1.4, 0.1, 1.1), (3.0, 5.29, 0.55), mat("soot", "#140d0a"))
    fire((3.0, 5.15, 0.05), F, rnd, 0.65, 110)
    wood = mat("casewood", "#4a2e1a", 0.7, noise=0.15, nscale=6)
    box("mantel", (2.7, 0.8, 0.1), (3.0, 5.6, 2.05), wood)
    painting(3.0, 5.82, 2.75, 1.0, 0.6, "ship")
    for z in (1.3, 1.85, 2.4):                          # shelves with bottles and mugs between door and hearth
        box(f"tsh{z}", (2.9, 0.3, 0.05), (-0.6, 5.68, z), wood)
        for i in range(13):
            x = -1.95 + i * 0.22
            if (i + int(z * 10)) % 3:
                g = ("#2a5a3a", "#6a3a1a", "#8a7a5a", "#3a4a6a")[(i + int(z * 4)) % 4]
                cyl(f"bt{z}{i}", 0.055, 0.2, (x, 5.65, z + 0.13), mat("btl" + g, g, 0.25), verts=10)
                cyl(f"btn{z}{i}", 0.02, 0.1, (x, 5.65, z + 0.27), mat("btl" + g, g, 0.25), verts=8)
            else:
                cyl(f"pm{z}{i}", 0.06, 0.13, (x, 5.65, z + 0.09), mat("pewter", "#8a8a88", 0.35), verts=12)
    L.reg(box("bar", (2.6, 0.5, 0.95), (-0.6, 4.75, 0.475), wood, bevel=0.02), 0.3, 0)
    extra((-0.9, 5.2, 0), 0.1, "gent", 3, F, "drink", "mug")
    extra((0.4, 5.2, 0), -0.1, "gent", 7, F, "chat")
    for tx, ty in ((-3.2, 4.0), (3.4, 3.6)):           # two more tables with guests
        o = cyl(f"rt{tx}", 0.5, 0.05, (tx, ty, 0.72), wood, verts=24)
        cyl(f"rtl{tx}", 0.06, 0.7, (tx, ty, 0.36), wood, verts=10)
        L.reg(o, 0.5, -0.2)
        for i, (dx, dy) in enumerate(((-0.75, 0.25), (0.0, 0.6), (0.75, 0.25))):
            extra((tx + dx, ty + dy, 0), -dx * 0.8, "gent", int(tx * 3) % 7 + i, F, ("drink", "chat", "drink")[i], "mug")
        cyl(f"rtm{tx}", 0.06, 0.13, (tx + 0.15, ty - 0.15, 0.81), mat("pewter", "#8a8a88", 0.35), verts=12)
    for x, y in ((-2.2, 3.2), (1.6, 3.4)):
        hang_lantern((x, y, 3.3), F, rnd, 30, l=0.45)
    animal("dog", (2.1, 4.5, 0), -0.4, F, rnd)
    prop("Barrel", (-4.5, 5.3, 0), 0, 0.72, 0)
    prop("Stool", (4.2, 2.2, 0), 0, 0.72, 0.3)
    prop("Peg_Rack", (-4.0, 5.8, 2.3), PI, 0.7, 0)
    motes(F, rnd, (-3, 0, 0.6), (3, 5, 3.0), 45)


# ------------------------------------------------------------------ China
def d_han_city(F, rnd, A, ph):
    for x in range(-24, 25, 6):                          # watchmen, banners and torches on the wall
        if abs(x) > 8:
            flagpole((x, 57.5, 9), 4.5, mat("lacquer", "#a82a22", 0.4), F, rnd, 2.2, 1.4)
            extra((x + 1.2, 57.4, 9.0), 0, "hanguard", 0, F, "guard", "spear", s=1.6)
            ball(f"wt{x}", 0.35, (x - 1.2, 56.8, 8.0), mat("flame", "#ffb040", 0.5, emit=9), scale=(1, 1, 1.6), seg=12)
    for i in range(34):                                   # lit windows
        x = rnd.uniform(-52, 52)
        if abs(x) > 9:
            box(f"lw{i}", (0.7, 0.1, 0.9), (x, 66.5, rnd.uniform(10.2, 12.0)), mat("litw", "#ffb85a", 0.4, emit=4))
    for i, x in enumerate((-38, -14, 19, 34, 46)):
        smoke((x, 78, 14), F, rnd, 1.2, 12, 6, "#c89a8a", 0.8, 170)
    for i in range(7):                                     # traffic on the road and people in the fields
        extra((rnd.uniform(-2.2, 2.2), 6 + i * 4.6, 0), rnd.uniform(-0.5, 0.5), "han", i, F, "chat", s=1.15)
    for i in range(10):
        extra((rnd.choice((-1, 1)) * rnd.uniform(7, 15), 4 + i * 3.6, 0), rnd.uniform(-0.6, 0.6), "han", 2 + i * 3, F, "work", "broom", s=1.1)
    for x, y in ((-2.0, 16), (1.8, 27)):
        _cart(x, y, 0.1)
        animal("ox", (x, y - 2.6, 0), 0, F, rnd)
    L.walker("han", (1.2, 36), (1.0, 24), 0.0, max(2, F / 30), F, 711, A)
    L.walker("han", (-1.0, 9), (-1.0, 18), 0.0, max(2, F / 30), F, 712, A)
    for x in (-5, 5):
        for y in range(4, 48, 9):
            cyl(f"lp{x}{y}", 0.06, 2.6, (x * 0.75, y, 1.3), mat("polewood", "#5a3a22"), verts=8)
            hang_lantern((x * 0.75, y - 0.2, 2.6), F, rnd, 0, "#ff8a3a", 0.12)
    birds(F, rnd, 9, (-22, 38, 17), 3.2, "#2a1a22", 0.9, 6)
    kite((10, 36, 15), F, rnd)
    kite((-13, 40, 18), F, rnd, ("#e8c83a", "#2a6a4a"))
    grass(rnd, 900, (-22, 22, -22, 40), ("#8a8a48", "#a89a50"), 0.3, lambda x, y: abs(x) < 3.4)


def d_han_court(F, rnd, A, ph):
    for sx in (-1, 1):
        file_x("han", sx * 8.6, 1.0, 19, 12, F, rnd, ("clap", "cheer", "watch", "clap"), v0=3 + sx)
        for y in (3, 9, 15):
            flagpole((sx * 9.2, y, 0), 4.2, mat("lacquer", "#a82a22", 0.4), F, rnd, 1.1, 1.6)
        _drum(sx * 6.6, 18.6, F, rnd)
        # bronze incense burner with smoke
        o = cyl(f"brz{sx}", 0.4, 0.8, (sx * 5.6, 22.6, 0.4), mat("bronze", "#6a5a3a", 0.4), verts=16)
        smoke((sx * 5.6, 22.6, 1.0), F, rnd, 0.22, 3.2, 6, "#e0d8cc", 0.6, 130)
        for i in range(4):                              # guards on the stairs
            extra((sx * 4.4, 23.4 + i * 1.4, 0.0 if i < 2 else 2.4), -sx * 0.3, "hanguard", 0, F, "guard", "spear")
        row("han", sx * 7 - 2.6, sx * 7 + 2.6, 27.4, 4, F, rnd, ("chat", "clap"), v0=4, z=2.4)
    for x in range(-13, 14, 4):
        hang_lantern((x + 0.5, 28.3, 8.2), F, rnd, 0, "#ff6a2a", 0.35)
    for i in range(6):
        x = -14 + i * 5.6
        box(f"hdoor{i}", (2.2, 0.12, 3.6), (x, 29.92, 4.2), mat("lattd", "#6a2a1e", 0.6))
        for j in range(4):
            box(f"hdb{i}{j}", (0.08, 0.16, 3.5), (x - 0.8 + j * 0.53, 29.86, 4.2), mat("lattb", "#c89a5a", 0.6))
    wave_boxes(["banner"], F, rnd, "top")
    L.walker("han", (-7.2, 20.0), (7.0, 20.0), 0.0, max(3, F / 30), F, 721, A)
    birds(F, rnd, 7, (-16, 40, 13), 3.4, "#3a2a22", 0.6, 4)
    kite((14, 44, 18), F, rnd)
    stones(rnd, 30, (-9, 9, 1, 20), "#b8a078", lambda x, y: abs(x) < 4.5 and y < 12, 0.06)
    grass(rnd, 160, (-9.4, 9.4, 14, 21), ("#8a9a50", "#a8a860"), 0.14, lambda x, y: abs(x) < 8.2 and y < 20)
    for sx in (-1, 1):
        bushes(rnd, [(sx * 12.5, y) for y in (4, 11, 18)], s=0.8)
    floaters("petal", F, rnd, 26, (-7, -2, 0.1), (7, 12, 4.5), 0.03, mat("petal", "#f4b8c8", 0.8), -1, 240)


def d_han_field(F, rnd, A, ph):
    wave_boxes(["flagb"], F, rnd)
    for r_ in range(2):
        row("hanguard", -8.5, 8.5, 11.5 + r_ * 1.9, 8, F, rnd, "work", held="spear", v0=r_)
    group("hanguard", (-5.2, 6.0), 3, F, rnd, "chat")
    group("hanguard", (5.4, 6.2), 3, F, rnd, "clap")
    fire((-8.2, 8.5, 0.0), F, rnd, 0.7, 40)
    smoke((-8.2, 8.5, 0.7), F, rnd, 0.25, 4, 6, "#d0c8b8", 0.7)
    for x in (-10.5, -9.0):
        animal("horse", (x + 20, 9.5 + x * 0.1, 0), 0.6, F, rnd)
    smoke((14, 24, 3), F, rnd, 0.5, 6, 6, "#d0c8b8", 0.7)
    for i in range(5):
        x = -20 + i * 10
        waving(f"tflag{i}", 0.9, 0.5, (x, 24, 3.3), mat("lacquer", "#a82a22", 0.4), F, rnd)
    for i, x in enumerate((-3.6, 3.8)):
        if not prop("Dummy", (x, 8.6, 0), 0, 0.72, 0.5):
            _hay(x, 8.6, 0.8)
    for x in (-6.2, 6.4):
        _stack(x, 8.2, 3)
    L.walker("han", (-6, 9.8), (6.5, 9.8), 0.0, max(3, F / 30), F, 731, A)
    birds(F, rnd, 6, (14, 34, 11), 3.0, "#3a2a22", 0.6, 4, PI)
    stones(rnd, 60, (-12, 12, -3, 14), "#a88a60", lambda x, y: abs(x) < 3 and y < 4, 0.08)
    grass(rnd, 420, (-16, 16, -4, 24), ("#a89a50", "#8a8a48"), 0.18, lambda x, y: abs(x) < 3.5 and y < 5)


def d_song(F, rnd, A, ph):
    goods = (("#e8a03a", "#c8482a", "#8ab04a"), ("#f4ece0", "#d8b860", "#a8643a"), ("#6a8ad8", "#e8e2d4", "#2a6a5a"))
    for i, y in enumerate((5.2, 9.8, 14.6, 20)):
        for sx in (-1, 1):
            _stall(sx * 4.9, y + (1.6 if sx > 0 else 0), sx * -0.55, (("#c8282a", "#f4ece0"), ("#2a6a4a", "#e8c84a"))[(i + (sx > 0)) % 2], goods[(i + (sx > 0)) % 3], F, rnd)
            extra((sx * 5.3, y + 1.0 + (1.6 if sx > 0 else 0), 0), -sx * 0.5, "song", i * 2 + (sx > 0), F, "chat")
            extra((sx * 4.0, y - 0.9 + (1.6 if sx > 0 else 0) + 1.8, 0), -sx * 0.3, "song", 5 + i * 2 + (sx > 0), F, ("chat", "watch")[i % 2])
    group("song", (-1.6, 17.0), 3, F, rnd, "chat", v0=2)
    group("song", (1.9, 24.0), 4, F, rnd, "chat", v0=6)
    for sd, (a, b) in enumerate((((-2.6, 26), (-2.4, 12.5)), ((2.2, 12.5), (2.4, 24)), ((0.4, 30), (0.2, 14)))):
        L.walker("song", a, b, 0.0, max(3, F / 30), F, 741 + sd, A)
    for o in list(bpy.data.objects):                    # lanterns hang and sway
        if o.name.startswith("slan"):
            l = o.location.copy()
            _hide(o.name)
            if l.y < 40:
                hang_lantern((l.x, l.y, l.z + 0.55), F, rnd, 0, "#ff6a2a", 0.3)
        elif o.name.startswith("vsign") and o.location.y < 36:
            d, l, m = o.dimensions.copy(), o.location.copy(), o.data.materials[0]
            _hide(o.name)
            waving(o.name + "w", d.y, d.z, (l.x, l.y - d.y / 2, l.z - d.z / 2), m, F, rnd, rot=(0, 0, PI / 2), pin="top", amp=0.08)
            for j in range(3):
                box(f"{o.name}c{j}", (0.02, 0.2, 0.04), (l.x - (0.03 if l.x > 0 else -0.03), l.y, l.z + 0.45 - j * 0.4), mat("inkline", "#3a2414"))
    for x, y in ((-5.0, 5.6), (4.9, 16.4)):
        smoke((x, y, 1.1), F, rnd, 0.12, 1.6, 6, "#f0ece4", 0.3, 70)      # steam from a food stall
    for i in range(5):                                   # strings of paper flags across the street
        y = 8 + i * 8
        for j in range(16):
            x = -5 + j * 0.66
            waving(f"pf{i}{j}", 0.3, 0.34, (x, y, 4.1 - 0.5 * math.sin(PI * j / 15)), mat(f"pfc{j % 4}", ("#c8282a", "#e8c84a", "#2a6a4a", "#f4ece0")[j % 4], 0.8), F, rnd, pin="top", amp=0.06)
    animal("dog", (3.2, 6.2, 0), 0.5, F, rnd)
    animal("cat", (-3.5, 4.6, 0), 0.4, F, rnd)
    birds(F, rnd, 6, (-12, 34, 12), 2.8, "#3a2a22", 0.5, 4)
    kite((3.4, 46, 15), F, rnd)


# ------------------------------------------------------------------ Greece, Japan, Mesoamerica
def d_greek(F, rnd, A, ph):
    row("greek", -15, 15, 13.2, 14, F, rnd, ("cheer", "clap", "chat", "watch"), v0=1)
    row("greek", -12, 12, 15.0, 8, F, rnd, ("chat", "clap"), v0=5, z=0.4)
    group("greek", (-5.6, 7.2), 3, F, rnd, "chat", v0=3)
    group("greek", (6.2, 8.0), 4, F, rnd, "clap", v0=7)
    L.walker("greek", (-9, 10.5), (9, 10.8), 0.0, max(3, F / 30), F, 751, A)
    L.walker("greek", (8.4, 11.3), (-6, 11.5), 0.0, max(3, F / 30), F, 752, A)
    for i, (x, y) in enumerate(((-7.2, 10.2), (-6.7, 10.6), (7.8, 10.0), (8.3, 10.5), (-4.0, 11.6), (4.4, 11.4))):
        _amphora(x, y, 0.9 + 0.15 * (i % 2), ("#b8603a", "#8a4a2a")[i % 2])
    marble = mat("marble", "#f2eee6", 0.35, noise=0.05, nscale=3)
    for x in (-10, 10):                                   # statues on plinths
        o = box(f"pl{x}", (1.0, 1.0, 1.0), (x, 12, 0.5), marble, bevel=0.03)
        c3_ = __import__("cast3d")
        c3_.lathe(f"stat{x}", [(0, 1.0), (0.26, 1.0), (0.22, 1.5), (0.26, 1.9), (0.14, 2.1), (0, 2.12)], marble).location = (x, 12, 0)
        ball(f"stath{x}", 0.24, (x, 12, 2.32), marble, seg=20)
        L.reg(o, 0.7, 0.5)
    for x, y in ((13, 8.4), (14.4, 9.6), (-13, 8), (-14.5, 9.4), (-12.2, 10)):
        animal("goat", (x, y, 0), rnd.uniform(-0.9, 0.9), F, rnd)
    for x in (-13.5, 13.5, -6, 6):
        flagpole((x, 14.6, 0), 4.5, mat("ghk" + str(x), ("#3a6ab8", "#c8482a")[int(abs(x)) % 2], 0.8), F, rnd, 1.1, 0.6)
    stones(rnd, 60, (-14, 14, -4, 12), "#c8b898", lambda x, y: abs(x) < 4 and y < 4, 0.09)
    grass(rnd, 600, (-18, 18, -4, 22), ("#a8a050", "#c0b060"), 0.17, lambda x, y: abs(x) < 4.4 and y < 4.5 or (13.9 < y < 20))
    flowers(rnd, 120, (-16, 16, 4, 12), ("#c8482a", "#f4f0e4", "#8a6ac8"))
    bushes(rnd, [(-12, 6.4), (12.5, 6.2), (-16, 11), (16, 11)], ("#7a8a4a", "#6a7a40"), 0.7)
    butterflies(F, rnd, 5, (-5, 5, 1.5, 5))
    birds(F, rnd, 7, (-18, 42, 14), 3.0, "#f4f0e4", 0.7, 5)
    smoke((30, 60, 15.5), F, rnd, 0.6, 7, 6, "#e0dad0", 0.7)


def d_heian(F, rnd, A, ph):
    row("heian", -8, 8, 11.6, 9, F, rnd, ("watch", "clap", "chat"), v0=0, z=1.3)
    for sx in (-1, 1):
        file_x("heian", sx * 7.1, 1.5, 9, 5, F, rnd, ("clap", "watch", "chat"), v0=3 + sx)
    L.walker("heian", (-5.4, 9.0), (5.4, 9.0), 0.0, max(3, F / 30), F, 761, A)
    for i, x in enumerate(range(-9, 10, 3)):            # blinds and lanterns on the hall
        waving(f"blind{x}", 2.5, 1.3, (x - 1.25 + 1.5, 12.0, 3.5), mat("blind" + str(i % 2), ("#8aa05a", "#a8b068")[i % 2], 0.9, noise=0.15, nscale=30), F, rnd, pin="top", amp=0.04)
        hang_lantern((x, 11.8, 4.6), F, rnd, 0, "#ffd890", 0.3)
    box("pondrim", (7.4, 4.0, 0.06), (11.5, 5.5, 0.03), mat("rimst", "#8a8a80", 0.9, noise=0.2, nscale=3))
    box("pond", (6.8, 3.4, 0.07), (11.5, 5.5, 0.035), mat("pondw", "#3a7a8a", 0.08))
    for i in range(6):                                   # koi
        o = ball(f"koi{i}", 0.12, (0, 0, 0), mat(f"koi{i % 2}", ("#ef7a1d", "#f4f0e4")[i % 2], 0.4), scale=(0.5, 1.7, 0.25), seg=12)
        for f in range(1, F + 20, 15):
            a = f / 60 + i
            o.location, o.rotation_euler = (11.5 + math.cos(a) * (1 + i * 0.3), 5.5 + math.sin(a) * (0.6 + i * 0.1), 0.085), (0, 0, a)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_euler", frame=f)
    for s in range(7):                                   # red bridge
        u = (s - 3) / 3
        box(f"brg{s}", (0.72, 1.3, 0.1), (11.5 + u * 2.4, 5.5, 0.75 - 0.5 * u * u), mat("fence", "#a8603a", 0.6), rot=(0, 0.35 * u, 0))
        for q in (-1, 1):
            cyl(f"brp{s}{q}", 0.04, 0.7, (11.5 + u * 2.4, 5.5 + q * 0.6, 1.1 - 0.5 * u * u), mat("hcolor", "#c8482a", 0.5), verts=6)
    st = mat("stlan", "#a8a498", 0.9, noise=0.2, nscale=4)
    for x, y in ((-7.6, 0.8), (7.6, 0.4), (-7.8, 10), (7.8, 9.6)):
        o = cyl(f"sl{x}{y}", 0.12, 0.8, (x, y, 0.4), st, verts=8)
        box(f"slb{x}{y}", (0.4, 0.4, 0.34), (x, y, 0.97), st)
        box(f"slg{x}{y}", (0.41, 0.2, 0.2), (x, y, 0.97), mat("stgl", "#ffd890", 0.5, emit=2.5))
        cone(f"slr{x}{y}", 0.45, 0.28, (x, y, 1.28), st, verts=6)
        L.reg(o, 0.35, 0.4)
    floaters("sakura", F, rnd, 55, (-6, -3, 0.1), (7, 10, 4.5), 0.035, mat("petal", "#f4b8c8", 0.8), -1, 220)
    floaters("maplef", F, rnd, 18, (2, 4, 0.1), (8, 11, 4.2), 0.04, mat("maplelf", "#d84a2a", 0.8), -1, 250)
    grass(rnd, 700, (-16, 16, -6, 12), ("#5f8f3a", "#7aa850"), 0.15, lambda x, y: abs(x) < 6.3 and -3.3 < y < 9.3 or (7.7 < x < 15.4 and 3.2 < y < 7.8))
    flowers(rnd, 140, (-12, 12, -5, 11), ("#f4b8c8", "#f4f0e4", "#8a6ac8"), lambda x, y: abs(x) < 6.5 and -3.4 < y < 9.4 or (7.5 < x < 15.5 and 3 < y < 8))
    bushes(rnd, [(-9.5, 4), (-10, 8), (9, 10.2), (-8.8, -1.5), (9.2, 0.8)], ("#3a6a3a", "#5a8a4a"), 0.7)
    butterflies(F, rnd, 6, (-5, 5, 3, 8), ("#f4f0e4", "#e8a03a", "#c88ad8"))
    birds(F, rnd, 6, (-18, 32, 11), 2.6, "#f4f4f4", 0.9, 4)


def d_ballcourt(F, rnd, A, ph):
    for sx in (-1, 1):
        file_x("maya", sx * 6.5, -2, 17, 13, F, rnd, ("cheer", "clap", "cheer", "chat"), v0=1 + sx, z=5.0)
        for y in (-1, 6, 13):
            flagpole((sx * 5.95, y, 5.0), 3.4, mat(f"mf{y % 3}", ("#c8482a", "#e8c83a", "#2a8a6a")[y % 3], 0.8), F, rnd, 1.0, 1.4)
        for y in (2.0, 16.0):
            o = cyl(f"brz{sx}{y}", 0.35, 0.5, (sx * 5.9, y + 1.5, 5.25), mat("mesostone", "#c8b490", noise=0.18, nscale=0.8, bump=0.3), verts=12)
            smoke((sx * 5.9, y + 1.5, 5.6), F, rnd, 0.25, 3.5, 6, "#d8d0c0", 0.6)
            ball(f"brf{sx}{y}", 0.18, (sx * 5.9, y + 1.5, 5.55), mat("flame", "#ffb040", 0.5, emit=8), scale=(1, 1, 1.5), seg=12)
        for j in range(9):                             # carved blocks and painted band
            box(f"carv{sx}{j}", (0.08, 1.6, 0.9), (sx * 5.58, -4 + j * 2.6, 3.2), mat(f"carv{j % 3}", ("#b8482a", "#3a7a6a", "#c8a24a")[j % 3], 0.9, noise=0.2, nscale=4))
            ball(f"carvb{sx}{j}", 0.28, (sx * 5.52, -4 + j * 2.6, 3.2), mat("mesostone", "#c8b490", noise=0.18, nscale=0.8, bump=0.3), scale=(0.3, 1, 1), seg=16)
        bushes(rnd, [(sx * 3.6, 21.5), (sx * 9.4, 22)], ("#3f7a36", "#2f6a2e"), 0.9)
        _drum(sx * 2.2, 19.6, F, rnd, "maya")
    row("maya", -2.0, 2.0, 20.4, 4, F, rnd, ("clap", "cheer"), v0=2)
    for i in range(6):                                   # people on the pyramid steps
        extra((-3.5 + i * 1.4, 31.6, 3.0), 0, "maya", i, F, ("cheer", "clap", "chat")[i % 3], s=1.2)
    for i in range(9):
        box(f"pstair{i}", (4, 0.6, 0.35 + i), (0, 31.0 + i * 0.75, (0.35 + i) / 2), mat("mesoplaster", "#e2d2b0", noise=0.1, nscale=1))
    smoke((0, 38, 12.6), F, rnd, 0.6, 7, 6, "#d8d0c0", 0.7)
    for i in range(9):                                   # palms
        a = rnd.choice((-1, 1)) * rnd.uniform(12, 22)
        y = rnd.uniform(16, 40)
        cyl(f"palm{i}", 0.22, 7, (a, y, 3.5), mat("palmb", "#8a6a44", 0.9, noise=0.2, nscale=6), verts=8)
        for j in range(8):
            t = j * math.tau / 8
            ball(f"palml{i}{j}", 0.5, (a + math.cos(t) * 1.3, y + math.sin(t) * 1.3, 6.8), mat("palml", "#4a8a3a", 0.9), scale=(3.0, 0.5, 0.14), seg=10, rot=(0, 0.4, t))
    birds(F, rnd, 5, (-10, 22, 8), 3.4, "#c8282a", 0.6, 3)
    birds(F, rnd, 4, (12, 26, 9), 3.0, "#2a6ab8", 0.6, 3, PI)
    butterflies(F, rnd, 6, (-2.6, 2.6, 3, 9), ("#3a8ad8", "#e8a03a", "#f4f0e4"))
    grass(rnd, 300, (-3.2, 3.2, 15, 24), ("#5f8f3a", "#86b050"), 0.18)
    for sx in (-1, 1):
        grass(rnd, 130, (sx * 3.0 - 0.15, sx * 3.0 + 0.15, -10, 18), ("#5f8f3a", "#86b050"), 0.14)
    stones(rnd, 24, (-2.8, 2.8, 8, 18), "#c8b490", None, 0.07)


# ------------------------------------------------------------------ medieval England
def d_mud(F, rnd, A, ph):
    row("medieval", -13, 13, 18.5, 16, F, rnd, ("cheer", "clap", "cheer", "chat"), v0=1)
    for sx in (-1, 1):
        file_x("medieval", sx * 12.4, 5, 17, 7, F, rnd, ("cheer", "clap"), v0=4 + sx)
    for x, y in ((-18.5, 15), (-19.5, 18), (-21, 13), (19, 16), (20.5, 19), (21.5, 13.5), (18.6, 21)):
        animal("sheep", (x, y, 0), rnd.uniform(-1.2, 1.2), F, rnd)
    animal("ox", (-10.6, 21, 0), 0.8, F, rnd)
    _cart(-8.8, 20.6, 0.9)
    for x, y in ((9.2, 20.4), (10.2, 20.9), (9.8, 21.6), (-13.6, 9.6)):
        _hay(x, y)
    animal("dog", (7.2, 11.2, 0), 0.5, F, rnd)
    for x, y in ((-5.4, 9.4), (-5.0, 9.9), (-5.9, 9.8)):
        animal("chicken", (x - 5, y, 0), rnd.uniform(-2, 2), F, rnd, s=1.4)
    for x, y in ((-9.8, 47), (0.2, 48), (5.0, 47.6), (14, 46), (-16, 44)):
        smoke((x, y, 4.2), F, rnd, 0.5, 6, 6, "#d8d4cc", 0.8, 150)
    L.walker("medieval", (-11, 15.5), (11, 15.8), 0.0, max(3, F / 30), F, 771, A)
    L.walker("medieval", (9, 14), (-8, 13.6), 0.0, max(2.5, F / 30 * 0.9), F, 772, A, True)
    for i, x in enumerate((-9, -3, 3, 9)):
        flagpole((x, 19.4, 0), 4.4, mat(f"mudf{i % 3}", ("#c8282a", "#2a5ac8", "#e8c83a")[i % 3], 0.8), F, rnd, 1.2, 0.8)
    for i in range(14):                                    # puddles
        x, y = rnd.uniform(-12, 12), rnd.uniform(-8, 17)
        ball(f"pud{i}", 1, (x, y, 0.046), mat("puddle", "#6a7078", 0.08), scale=(rnd.uniform(0.3, 0.8), rnd.uniform(0.2, 0.5), 0.004), seg=20)
    # windmill
    wm = mat("millw", "#e2d8c0", 0.9, noise=0.1, nscale=2)
    cone("mill", 2.0, 6, (22, 42, 3), wm, verts=12, r2=1.3)
    cone("millr", 1.6, 1.8, (22, 42, 6.9), mat("slate", "#6c6a72"), verts=12)
    hub = k.empty("millhub", (22, 40.3, 5.8))
    for q in range(4):
        e = k.empty(f"me{q}", (0, 0, 0), hub)
        e.rotation_euler = (0, q * PI / 2, 0)
        box(f"mb{q}", (0.12, 0.08, 4.0), (0, 0, 2.0), mat("timber", "#5a3a22", noise=0.15, nscale=6), e)
        box(f"ms{q}", (0.8, 0.03, 3.0), (0.42, 0, 2.4), mat("sailc", "#f0e8d8", 0.9), e)
    hub.rotation_euler = (0, 0, 0)
    hub.keyframe_insert("rotation_euler", frame=1)
    hub.rotation_euler = (0, F / 30 * 0.9, 0)
    hub.keyframe_insert("rotation_euler", frame=F)
    for kp in (p for fc in hub.animation_data.action.fcurves for p in fc.keyframe_points):
        kp.interpolation = "LINEAR"
    birds(F, rnd, 8, (-20, 34, 11), 3.2, "#1c1a20", 0.6, 5)
    grass(rnd, 800, (-28, 28, -4, 34), ("#5f8f3a", "#86b050"), 0.2, lambda x, y: abs(x) < 14.8)
    grass(rnd, 180, (-14, 14, -4, 24), ("#6a7a3a", "#7a7040"), 0.14, lambda x, y: abs(x) < 6 and y < 8)
    flowers(rnd, 160, (-28, 28, 6, 30), ("#f4f0e4", "#e8c83a"), lambda x, y: abs(x) < 16)
    stones(rnd, 60, (-13, 13, -6, 18), "#6a5a44", lambda x, y: abs(x) < 4 and y < 5, 0.07)


def d_london(F, rnd, A, ph):
    for i, (x, y) in enumerate(((-3.3, 9.5), (3.3, 12.0), (-3.3, 16.5), (3.3, 20.0), (-3.3, 24))):
        _stall(x, y, (-0.9 if x > 0 else 0.9), (("#a83a2a", "#f0e4c8"), ("#3a5a7a", "#f0e4c8"), ("#5a7a3a", "#e8c84a"))[i % 3], (("#c8482a", "#e8a03a"), ("#7da13a", "#e8e2d4"), ("#a8643a", "#d8b860"))[i % 3], F, rnd)
        extra((x * 1.18, y + 0.9, 0), (-0.5 if x > 0 else 0.5), "medieval", i * 2, F, "chat")
        extra((x * 0.66, y + 1.6, 0), (-0.3 if x > 0 else 0.3), "medieval", 3 + i, F, ("chat", "watch")[i % 2])
    group("medieval", (-1.4, 21), 3, F, rnd, "chat", v0=4)
    group("medieval", (1.4, 28), 4, F, rnd, "chat", v0=8)
    for sd, (a, b) in enumerate((((-1.9, 33), (-1.7, 15)), ((1.6, 14), (1.8, 30)), ((-2.4, 22.4), (-2.3, 18.4)))):
        L.walker("medieval", a, b, 0.0, max(3, F / 30), F, 781 + sd, A)
    for sx in (-1, 1):
        for y in (4.4, 7.6):
            extra((sx * 3.95, y + (0.8 if sx > 0 else 0), 0), -sx * 0.5, "medieval", int(y) + sx, F, ("watch", "work")[int(y) % 2], "broom" if int(y) % 2 else None)
        _stack(sx * 3.75, 13.6 + sx, 3)
        _stack(sx * 3.7, 6.0 + sx * 0.6, 2)
    for i in range(6):                                     # hanging signs that swing, on iron brackets
        sx = -1 if i % 2 else 1
        y = 3.6 + i * 4.2
        box(f"sbr{i}", (0.9, 0.04, 0.04), (sx * 4.15, y, 3.0), mat("iron", "#2a2522", 0.5))
        c = ("#8a3a2a", "#2a4a6a", "#5a7a3a")[i % 3]
        sh = i % 3

        def b(p, c=c, sh=sh):
            box("sgn", (0.62, 0.05, 0.5), (0, 0, -0.35), mat("sg" + c, c, 0.8), p)
            box("sgn2", (0.5, 0.06, 0.38), (0, 0, -0.35), mat("sgc", "#f0e4c8", 0.8), p)
            if sh == 0:
                ball("sgi", 0.12, (0, -0.02, -0.35), mat("sgi0", "#c8923a", 0.7), p, scale=(1.5, 0.3, 0.7), seg=12)      # a loaf: the baker
            elif sh == 1:
                cyl("sgi", 0.07, 0.07, (0, 0, -0.35), mat("pewter", "#8a8a88", 0.35), p, verts=12)
            else:
                box("sgi", (0.22, 0.07, 0.1), (0, 0, -0.35), mat("sgi2", "#5a3a22", 0.8), p)
        L.swinging(b, (sx * 3.85, y, 2.98), F, rnd, 0.12, 50)
    for i, y in enumerate((11, 18, 25)):                    # washing lines across the street
        cyl(f"line{i}", 0.012, 9, (0, y, 4.6), mat("ropel", "#8a7a5a"), rot=(0, PI / 2, 0), verts=6)
        for j in range(9):
            x = -3.4 + j * 0.85
            waving(f"wash{i}{j}", 0.55, 0.65 + 0.2 * (j % 2), (x, y, 4.6 - 0.65 - 0.2 * (j % 2)), mat(f"wash{j % 4}", ("#f4f0e4", "#c8b48a", "#8a6a5a", "#a8b8c8")[j % 4], 0.9), F, rnd, pin="top", amp=0.12)
    for x, y in ((-6, 8), (6.4, 13), (-6.2, 21), (6, 27), (-7, 34)):
        smoke((x, y, 8.6), F, rnd, 0.4, 5, 6, "#d8d4cc", 0.8, 140)
    for x, y in ((-2.9, 12.6), (-2.5, 13.1), (-3.0, 13.4), (2.8, 17.4)):
        animal("chicken", (x, y, 0), rnd.uniform(-2, 2), F, rnd, s=1.4)
    animal("dog", (2.9, 9.4, 0), -0.4, F, rnd)
    birds(F, rnd, 7, (-9, 30, 10), 2.6, "#3a3a40", 0.45, 3)
    grass(rnd, 130, (-4.5, -4.0, -6, 40), ("#6a8a44", "#86a050"), 0.12)
    grass(rnd, 130, (4.0, 4.5, -6, 40), ("#6a8a44", "#86a050"), 0.12)


def d_archery(F, rnd, A, ph):
    row("medieval", -14, 14, 20.6, 15, F, rnd, ("watch", "clap", "cheer", "chat"), v0=2)
    for i, x in enumerate((-8.5, -6.2, 4.4, 6.6, 8.8)):      # more archers in line
        extra((x, 3.4, 0), -x * 0.05, "medieval", i, F, "work")
        cyl(f"abow{i}", 0.02, 1.3, (x + 0.35, 3.1, 0.9), mat("yew", "#8a5a2a", 0.5), verts=6)
    wood = mat("timber", "#5a3a22", noise=0.15, nscale=6)
    for i in range(21):
        cyl(f"afp{i}", 0.06, 1.1, (-20 + i * 2, 22, 0.55), wood, verts=6)
    for i, (x, c1) in enumerate(((-13, "#c8282a"), (-8.6, "#2a5ac8"), (9, "#e8c83a"), (13.6, "#3a7a4a"))):   # striped tents
        for j in range(12):
            a0, a1 = j * math.tau / 12, (j + 1) * math.tau / 12
            m = mat("tn" + c1, c1, 0.9) if j % 2 else mat("tnw", "#f4efe0", 0.9)
            R, h = 1.6, 1.8
            L.mesh(f"tent{i}{j}", [(x + R * math.cos(a0), 25 + R * math.sin(a0), 0), (x + R * math.cos(a1), 25 + R * math.sin(a1), 0), (x + R * math.cos(a1), 25 + R * math.sin(a1), h),
                                    (x + R * math.cos(a0), 25 + R * math.sin(a0), h), (x, 25, h + 1.5)], [((0, 1, 2, 3), 0), ((3, 2, 4), 0)], [m])
        waving(f"tentf{i}", 0.9, 0.5, (x, 25, 3.5), mat("tn" + c1, c1, 0.9), F, rnd)
        cyl(f"tentp{i}", 0.03, 1.0, (x, 25, 3.6), wood, verts=6)
    for x in (-25, -10, 5):
        flagpole((x, 80, 21), 4, mat("cflag", "#c8282a", 0.8), F, rnd, 4, 2.2)
    L.walker("medieval", (-11, 11), (11, 11.4), 0.0, max(3, F / 30), F, 791, A)
    L.walker("medieval", (12, 18.4), (-8, 18.2), 0.0, max(3, F / 30), F, 792, A)
    for x, y in ((-18, 14), (-19.5, 16), (-17, 17), (17.5, 14.4), (19, 16.2)):
        animal("sheep", (x, y, 0), rnd.uniform(-1, 1), F, rnd)
    animal("horse", (11.5, 9.2, 0), -0.5, F, rnd)
    animal("dog", (-5.6, 5.4, 0), 0.5, F, rnd)
    for x, y in ((-10.4, 8.2), (-11.2, 8.8), (9.4, 6.6)):
        _hay(x, y)
    prop("WeaponStand", (-7.4, 6.4, 0), 0.3, 0.72, 0.6)
    _stack(8.2, 8.4, 3)
    grass(rnd, 1000, (-18, 18, -5, 24), ("#5f8f3a", "#86b050"), 0.16)
    flowers(rnd, 220, (-16, 16, -3, 20))
    bushes(rnd, [(-15, 10), (15, 11), (-16, 20), (16.5, 20.6)], s=0.8)
    butterflies(F, rnd, 7, (-5, 5, 1.5, 7))
    birds(F, rnd, 8, (-18, 38, 13), 3.0, "#2a2a30", 0.6, 5)


# ------------------------------------------------------------------ schools, 1857, 1863, 1872
def d_school(F, rnd, A, ph):
    row("school", -15, 15, 23, 14, F, rnd, ("cheer", "watch", "chat", "clap"), v0=0)
    group("school", (-7.5, 10.5), 4, F, rnd, "chat", v0=1)
    group("victorian", (8.2, 12), 3, F, rnd, "chat", v0=2)
    group("school", (10.6, 18), 3, F, rnd, "clap", v0=4)
    for i, (a, b) in enumerate((((-11, 16), (9, 17)), ((10, 19.5), (-9, 18.6)), ((-4.4, 25.5), (8, 25.5)))):
        L.walker("school", a, b, 0.0, max(2.5, F / 30), F, 801 + i, A, i < 2)
    for sx in (-1, 1):                                        # path, hedges and benches in front of the school
        L.reg(box(f"shedge{sx}", (15, 0.8, 1.0), (sx * 10.5, 36.5, 0.5), mat("hedge", "#4a6a2a", noise=0.15, nscale=2)), 0.4, 0)
        _bench(sx * 6.2, 25.4)
        flagpole((sx * 12, 33, 0), 7, mat(f"schf{sx}", ("#2a3a6a", "#8a1a2e")[sx > 0], 0.8), F, rnd, 2.0, 1.2)
        for i in range(5):
            L.reg(cyl(f"lampp{sx}{i}", 0.05, 2.4, (sx * 2.6, 24 + i * 3, 1.2), mat("iron", "#1e2024", 0.4), verts=8), 0.12, 0)
            box(f"lampg{sx}{i}", (0.25, 0.25, 0.34), (sx * 2.6, 24 + i * 3, 2.55), mat("gaslamp", "#ffe9c0", 0.4, emit=1.0))
    box("spath", (4.2, 17, 0.03), (0, 31, 0.02), mat("gravelp", "#d8c8a8", 0.95, noise=0.15, nscale=20))
    flagpole((14, 44, 18), 4.5, mat("schf", "#8a1a2e", 0.8), F, rnd, 3, 1.8)
    for x in (-13, 1):
        smoke((x, 45, 13.8), F, rnd, 0.6, 6, 6, "#d8d4cc", 0.8, 150)
    for x in range(-18, 19, 4):                                # window frames
        for dx in (-0.4, 0, 0.4):
            box(f"swf{x}{dx}", (0.07, 0.1, 3), (x + dx, 39.76, 5), mat("swf", "#f4f0e4", 0.7))
        for dz in (-0.7, 0.4):
            box(f"swh{x}{dz}", (1.6, 0.1, 0.07), (x, 39.76, 5 + dz), mat("swf", "#f4f0e4", 0.7))
        box(f"sws{x}", (2.0, 0.3, 0.15), (x, 39.75, 3.45), mat("sill", "#d8d0c0", 0.8))
    box("sdoor", (2.4, 0.2, 3.2), (0, 39.85, 1.6), mat("sdoor", "#3a2414", 0.7))
    animal("dog", (6.2, 8.4, 0), -0.5, F, rnd)
    prop("Crate_Wooden", (-5.8, 7.4, 0), 0.4, 0.7, 0.4)
    grass(rnd, 1200, (-18, 18, -5, 30), ("#5f8f3a", "#86b050"), 0.15, lambda x, y: abs(x) < 2.4 and y > 22)
    flowers(rnd, 200, (-16, 16, 2, 28), ("#f4f0e4", "#e8c83a"), lambda x, y: abs(x) < 2.6 and y > 22)
    bushes(rnd, [(-14, 21), (14.5, 22), (-17, 14), (17.5, 13)], s=0.8)
    butterflies(F, rnd, 6, (-5, 5, 1.5, 6))
    birds(F, rnd, 8, (-18, 36, 12), 3.0, "#2a2a30", 0.6, 5)


def d_frost(F, rnd, A, ph):
    row("winter", -13, 13, 16.6, 16, F, rnd, ("clap", "cheer", "watch", "chat"), v0=1)
    group("winter", (-6.0, 8.6), 3, F, rnd, "chat", v0=3)
    group("winter", (6.4, 9.2), 4, F, rnd, "clap", v0=7)
    L.walker("winter", (-9, 12.5), (9, 12.8), 0.0, max(3, F / 30), F, 811, A)
    L.walker("winter", (10, 14.4), (-8, 14.2), 0.0, max(3, F / 30), F, 812, A)
    floaters("snow", F, rnd, 240, (-9, -1.2, 0.0), (9, 14, 6), 0.026, mat("snowf", "#ffffff", 0.9, emit=0.5), -1, 170, False, "ball")
    for i in range(70):                                        # snow drifts
        x, y = rnd.uniform(-22, 22), rnd.uniform(3, 32)
        if abs(x) < 3.5 and y < 7:
            continue
        ball(f"drift{i}", 1, (x, y, 0), mat("snowd", "#eef3f6", 0.95), scale=(rnd.uniform(0.5, 1.8), rnd.uniform(0.4, 1.0), rnd.uniform(0.08, 0.28)), seg=20)
    box("frailsnow", (60, 0.1, 0.05), (0, 18, 1.0), mat("snowd", "#eef3f6", 0.95))
    for i in range(12):
        smoke((-70 + i * 12, 110, 24), F, rnd, 1.6, 16, 6, "#8a8a90", 1.0, 200)
    red = mat("brick2", "#7a3a2a", noise=0.15, nscale=2)
    for i in range(8):                                          # Sheffield terraces with lit windows and snowy roofs
        x = -44 + i * 12
        box(f"terr{i}", (10, 6, 6), (x, 62, 3), red)
        k.prism_roof(f"terrr{i}", 10.4, 6.4, 2.4, (x, 62, 6), mat("snowd", "#eef3f6", 0.95))
        for j in range(4):
            box(f"terw{i}{j}", (1.0, 0.1, 1.3), (x - 3.6 + j * 2.4, 58.9, 3.4), mat("litw2", "#ffcf80", 0.4, emit=2.5))
        smoke((x + 3, 62, 8.6), F, rnd, 0.6, 7, 5, "#b0b0b4", 0.8, 150)
    fire((8.2, 10.6, 0.0), F, rnd, 0.6, 60)
    L.reg(cyl("brazier", 0.45, 0.4, (8.2, 10.6, 0.1), mat("iron", "#2a2522", 0.5), verts=14), 0.5, 0.3)
    smoke((8.2, 10.6, 0.6), F, rnd, 0.2, 3, 6, "#c8c8cc", 0.6)
    _bench(-8.4, 9.4)
    _cart(-10.8, 11.6, 0.5, "#eef3f6")
    animal("horse", (-10.0, 8.8, 0), 0.6, F, rnd)
    animal("dog", (4.6, 7.4, 0), -0.4, F, rnd)
    grass(rnd, 260, (-14, 14, -4, 18), ("#98a890", "#b0bca8"), 0.16, lambda x, y: abs(x) < 3 and y < 4)
    birds(F, rnd, 7, (-16, 30, 10), 2.8, "#2a2a30", 0.5, 4)


def d_victorian(F, rnd, A, ph):
    for i, (x, y, act, h) in enumerate(((-4.2, 5.4, "chat", None), (-3.6, 6.0, "chat", None), (4.0, 9.8, "chat", None), (3.5, 10.5, "chat", "paper"), (-4.1, 15.2, "watch", None),
                                        (4.1, 17.6, "chat", None), (-3.9, 22, "chat", None), (3.9, 24.6, "chat", None), (-4.0, 29, "watch", None))):
        extra((x, y, 0), -x * 0.1, "victorian", i, F, act, h)
    for i, (a, b) in enumerate((((-3.4, 30), (-3.4, 16)), ((2.8, 12), (3.0, 28)), ((0.8, 36), (0.8, 20)))):
        L.walker("victorian", a, b, 0.0, max(3, F / 30), F, 821 + i, A)
    _hide("horsebody", "horsehead", "hleg*")
    animal("horse", (-3, 9.5, 0), 0, F, rnd, "look", 1.15)
    box("cabsh", (0.05, 2.6, 0.06), (-3.4, 10.2, 0.95), mat("wheel", "#3a2a1a"))
    box("cabsh2", (0.05, 2.6, 0.06), (-2.6, 10.2, 0.95), mat("wheel", "#3a2a1a"))
    extra((-3, 11.4, 1.5), 0, "victorian", 1, F, "watch")
    for i in range(10):                                         # drifting fog over the cobbles
        o = ball(f"fog{i}", 1.0, (0, 0, 0), mat("fogm", "#4a4c5c", 1.0), scale=(3.2, 1.6, 0.16), seg=24)
        y = 14 + i * 3.2
        for f, u in ((1, 0), (F, 1)):
            o.location = (-4 + (i % 3) * 3 + u * 2.2, y, 0.02)
            o.keyframe_insert("location", frame=f)
    import sets as S_
    S_.area((0, -7, 4.5), (math.radians(62), 0, 0), 260, 7, (0.75, 0.82, 1.0))       # moonlight from the camera side: faces can be seen
    wins = [o for o in bpy.data.objects if o.name.startswith("tw") and o.data.materials and o.data.materials[0].name.startswith("litwin") and o.location.y < 40]
    for i, o in enumerate(wins):                                # glazing bars; people pass behind some windows
        l = o.location
        sx = -1 if l.x > 0 else 1
        box(f"wb{i}", (0.06, 0.05, 1.4), (l.x + sx * 0.06, l.y, l.z), mat("glazing", "#3a2a1c", 0.6))
        box(f"wc{i}", (0.06, 1.0, 0.05), (l.x + sx * 0.06, l.y, l.z), mat("glazing", "#3a2a1c", 0.6))
        if i % 4 == 0:
            s = ball(f"sil{i}", 0.22, (l.x + sx * 0.055, l.y, l.z - 0.25), mat("silh", "#5a3a1c", 1.0), scale=(0.08, 1, 1.9), seg=16)
            for j, f in enumerate(range(1, F + 60, 60)):
                s.location.y = l.y + (0.3 if j % 2 else -0.3)
                s.keyframe_insert("location", frame=f)
    for sx in (-1, 1):
        for y in (3, 10.5, 19, 28):
            smoke((sx * 8.5, y, 11.2), F, rnd, 0.5, 6, 5, "#3a3c4a", 0.8, 160)
            box(f"chm{sx}{y}", (0.9, 0.9, 2.0), (sx * 8.5, y, 10.4), mat("brickch", "#3a2420", 0.9))
        for i in range(4):
            y = 1.6 + i * 7.4
            box(f"step{sx}{i}", (0.7, 1.4, 0.2), (sx * 5.6, y + 1.2, 0.1), mat("stepst", "#6a6a70", 0.9))
            box(f"vdoor{sx}{i}", (0.1, 1.0, 2.1), (sx * 5.95, y + 1.2, 1.2), mat(f"vd{i % 3}", ("#1e3a2a", "#5a1a1e", "#1e2a4a")[i % 3], 0.5))
            _stack(sx * 5.2, y + 3.6, 2)

    def b(p):
        box("tvs", (0.08, 1.3, 0.8), (0, 0, -0.5), mat("signwood", "#6a4426"), p)
        ball("tvm", 0.22, (-0.05, 0, -0.5), mat("gold", "#e0b23a", 0.25), p, scale=(0.2, 1, 1), seg=14)
    _hide("tavsign")
    L.swinging(b, (5.2, 4.6, 4.0), F, rnd, 0.1, 54)
    animal("cat", (-4.5, 3.6, 0), 0.6, F, rnd)
    for i in range(40):                                         # stars
        a = rnd.uniform(-1.1, 1.1)
        ball(f"star{i}", rnd.uniform(0.15, 0.35), (math.sin(a) * 150, math.cos(a) * 150, rnd.uniform(40, 90)), mat("starm", "#fff4d8", 0.5, emit=4), seg=6)


def _spectators(rnd, F, cx, cy, rx, ry, rows, step, pal, name, y_min=-999, z0=0.0, rise=0.35):
    seats = []
    for r in range(rows):
        n = int(math.tau * (rx + r * 0.9) / step)
        for i in range(n):
            a = math.tau * i / n
            x, y = cx + math.cos(a) * (rx + r * 0.9), cy + math.sin(a) * (ry + r * 0.9)
            if y < y_min or rnd.random() < 0.12:
                continue
            seats.append((x + rnd.uniform(-0.2, 0.2), y + rnd.uniform(-0.15, 0.15), z0 + r * rise, a + PI / 2))
    crowd(name, seats, F, rnd, pal, scale=1.35)


VPAL = ("#26262e", "#3a3430", "#2a3438", "#4a3a34", "#5a4a3a", "#6a2a2a", "#e8e0d0")
MPAL = ("#c83a2a", "#2a5ac8", "#f0e0c0", "#3a8a4a", "#e8c83a", "#f4f4f4", "#2a2a2a", "#ef7a1d", "#7a3a8a")


def d_cricket(F, rnd, A, ph):
    _hide("crowdring*")
    _spectators(rnd, F, 0, 20, 40, 29, 4, 0.75, VPAL, "spec", y_min=-2)
    row("victorian", -14, 14, 17, 14, F, rnd, ("cheer", "clap", "watch", "chat"), v0=0)
    for x in (-13, -9, 10, 14):
        flagpole((x, 18.4, 0), 5, mat("cf" + str(x), ("#2a3a6a", "#f4f4f4", "#8a1a2e")[abs(x) % 3], 0.8), F, rnd, 1.4, 0.9)
    for i in range(7):                                           # bunting on the pavilion
        waving(f"bunt{i}", 1.2, 0.8, (-24.5 + i * 1.9, 43.7, 4.2), mat(f"bu{i % 3}", ("#c8282a", "#f4f4f4", "#2a5ac8")[i % 3], 0.8), F, rnd, pin="top", amp=0.12)
        extra((-24 + i * 2, 44.4, 2.7), 0.2, "victorian", i, F, ("clap", "cheer", "chat")[i % 3], s=1.1)
    flagpole((-18, 48, 8), 5, mat("scot", "#2a5ac8", 0.8), F, rnd, 2.6, 1.6)
    for i, (a, b) in enumerate((((-9, 12.5), (3, 13)), ((10, 11.8), (-4, 14)), ((5, 15), (12, 12)))):
        L.walker("cricket", a, b, 0.2, max(2.5, F / 30), F, 831 + i, A, True)
    extra((6.5, 13.5, 0), -0.3, "victorian", 3, F, "watch")
    _cart(15.5, 14, -0.6, "#6a2a2a")
    animal("horse", (15.0, 11.4, 0), -0.4, F, rnd)
    animal("dog", (-8.5, 10.6, 0), 0.5, F, rnd)
    for i in range(10):
        smoke((-60 + i * 13, 95, 14), F, rnd, 0.9, 9, 5, "#b8b8b8", 0.8, 160)
    grass(rnd, 1100, (-18, 18, -4, 18), ("#5f8a3a", "#7fa84c"), 0.14, lambda x, y: abs(x) < 1.8)
    birds(F, rnd, 8, (-18, 38, 13), 3.0, "#2a2a30", 0.6, 5)


def _stadium(F, rnd, A, modern):
    """Real spectators on the tiers, players, nets, corner flags."""
    tiers = 14 if modern else 10
    seats = []
    W, LN = 68, 105
    for side in range(4):
        for t in range(tiers):
            off = 8 + t * 1.6
            z = 1 + t * 1.15 + 0.2
            if side < 2:
                y = (W / 2 + off) * (1 if side == 0 else -1)
                n = int((LN + 2 * off) / 1.15)
                for i in range(n):
                    if rnd.random() < 0.9:
                        seats.append((-(LN + 2 * off) / 2 + (i + rnd.uniform(0.2, 0.8)) * 1.15, y, z, 0))
            else:
                x = (LN / 2 + off) * (1 if side == 2 else -1)
                n = int((W + 2 * off) / 1.15)
                for i in range(n):
                    if rnd.random() < 0.9:
                        seats.append((x, -(W + 2 * off) / 2 + (i + rnd.uniform(0.2, 0.8)) * 1.15, z, PI / 2))
    crowd("stad", seats, F, rnd, MPAL if modern else ("#5a5a60", "#e8e2d4", "#6ab4e8", "#3a4450", "#f4f4f4", "#8a7a5a", "#2a2a30"), 8, 1.35)
    sm = mat("seatm", "#8a8f98" if modern else "#a89a80", 0.9)
    for o in bpy.data.objects:
        if o.name.startswith("tier") and o.data.materials:
            o.data.materials[0] = sm
    for gx in (-1, 1):
        net(gx * LN / 2, 0, 7.32, 2.44, 2.0, "y", gx)
        for gy in (-1, 1):
            flagpole((gx * LN / 2, gy * W / 2, 0), 1.6, mat("cornerf", "#e8c83a", 0.8), F, rnd, 0.5, 0.35)
    # players: both teams, spread over the pitch, some running
    for i in range(16):
        x = (-1 if i % 2 else 1) * rnd.uniform(7, 40)
        y = rnd.uniform(5, 28)
        extra((x, y, 0), rnd.uniform(-0.6, 0.6), ("red", "blue")[i % 2], i, F, ("watch", "clap", "chat")[i % 3])
    for i in range(6):
        extra(((-1 if i % 2 else 1) * rnd.uniform(9, 36), -rnd.uniform(12, 28), 0), PI + rnd.uniform(-0.5, 0.5), ("red", "blue")[i % 2], i, F, "watch")
    for i, (a, b) in enumerate((((-12, 10), (8, 12)), ((13, 15), (-6, 13)), ((-3, 18), (12, 20)))):
        L.walker("modern" if modern else "cricket", a, b, 0.0, max(2.5, F / 30), F, 841 + i, A, True)
    for i in range(10):                                           # boards along the far line
        box(f"board{i}", (8, 0.15, 0.9), (-40 + i * 8.8, W / 2 + 3.2, 0.45), mat(f"bd{i % 4}", ("#c8282a", "#2a5ac8", "#f4f4f4", "#e8c83a")[i % 4], 0.6))
    for i in range(6):                                            # photographers behind the far line
        x = -14 + i * 5.6
        extra((x, W / 2 + 2.2, 0), 0, "modern" if modern else "1930", i, F, "watch")
        box(f"cam{i}", (0.3, 0.25, 0.25), (x, W / 2 + 1.8, 1.1), mat("camb", "#17161a", 0.4))
        for q in range(3):
            cyl(f"camt{i}{q}", 0.02, 1.1, (x + 0.15 * math.cos(q * 2.1), W / 2 + 1.8 + 0.15 * math.sin(q * 2.1), 0.52), mat("camb", "#17161a", 0.4), verts=6)
    for i in range(10):                                           # bigger waving flags in the stands
        x = -48 + i * 10.6
        waving(f"sf{i}", 3.6, 2.2, (x, W / 2 + 13, 8.5), mat(f"sfl{i % 4}", ("#c8282a", "#f4f4f4", "#6ab4e8", "#e8c83a")[i % 4], 0.8), F, rnd, amp=0.5)
        cyl(f"sfp{i}", 0.08, 4.6, (x, W / 2 + 13, 8.2), mat("polewood", "#5a3a22"), verts=6)
    birds(F, rnd, 6, (-30, 40, 24), 5, "#2a2a30", 1.2, 8)
    floaters("confetti", F, rnd, 70, (-9, -5, 0.05), (9, 12, 7), 0.04, mat("conf", "#e8c83a", 0.8), -1, 230)
    floaters("confetti2", F, rnd, 50, (-9, -5, 0.05), (9, 12, 7), 0.04, mat("conf2", "#6ab4e8" if not modern else "#ef7a1d", 0.8), -1, 250)


def d_modern(F, rnd, A, ph):
    _stadium(F, rnd, A, True)
    box("screen", (16, 0.6, 9), (0, 66, 24), mat("scrf", "#17161a", 0.4))
    box("screeni", (15, 0.65, 8), (0, 65.9, 24), mat("scri", "#3a9a4a", 0.4, emit=1.2))
    ball("screenb", 1.2, (2, 65.5, 24), mat("scrb", "#ffffff", 0.4, emit=2), seg=16)


def d_1930(F, rnd, A, ph):
    wave_boxes(["flag"], F, rnd)
    _stadium(F, rnd, A, False)
    for x in (-40, -15, 22, 46):
        smoke((x, 90, 22), F, rnd, 1.4, 14, 5, "#d8d4cc", 0.8, 180)


DRESS = {
    "med-throne-hall": d_throne, "decree-table": d_decree, "decree-table-2": d_decree, "modern-stadium": d_modern, "montevideo-1930": d_1930,
    "scholar-study": d_study, "han-city-dusk": d_han_city, "han-palace-court": d_han_court, "han-training-field": d_han_field,
    "song-street": d_song, "greek-field": d_greek, "heian-garden": d_heian, "med-muddy-field": d_mud, "med-london-street": d_london,
    "med-archery-field": d_archery, "school-field-1840s": d_school, "cambridge-room": d_cambridge, "frosty-field": d_frost,
    "victorian-street-night": d_victorian, "solicitor-office": d_office, "tavern-interior": d_tavern, "cricket-ground-1872": d_cricket,
    "ballcourt": d_ballcourt,
}


def dress(name, F, acting):
    """Add the living background to the set that was just built (same seed = the same place in every shot)."""
    L.reset()
    f = DRESS.get(name)
    if not f:
        print(f"  WARN life: set {name} has no living background")
        return
    bpy.context.view_layer.update()
    rnd = random.Random(L.hash_s(name))
    f(F, rnd, acting, 0)
    L.flicker_all(F, rnd)
