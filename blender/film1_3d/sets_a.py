"""Sets for the new scenes of film 1 (round A): a giant world map to walk on, a museum hall, the uncle's living room."""
import math
import random
import bpy
from mathutils.geometry import tessellate_polygon
from mathutils import Vector
import fod3d as k
import cast3d as c3
import sets as ST
import life as LF
import lifekit as L
from fod3d import box, ball, cyl, cone, mat

PI = math.pi


def mp(lon, lat):
    """Longitude/latitude -> place on the map."""
    return ((lon - 60) * 0.16, (lat - 38) * 0.2)


CHINA, GREECE, ENGLAND = mp(117, 36.5), mp(22.5, 39.5), mp(-1.5, 52.5)
EURASIA = [(-9, 37), (-9, 43), (-1, 44), (-2, 48), (2, 51), (8, 54), (9, 57), (11, 56), (10, 54), (20, 55), (22, 59), (30, 60), (22, 61), (22, 65), (24, 66), (18, 63), (17, 60),
           (16, 56), (13, 55), (11, 59), (6, 58), (5, 62), (14, 68), (25, 71), (40, 67), (44, 66), (60, 69), (70, 72), (80, 73), (105, 77), (130, 72), (160, 70), (178, 68), (178, 63),
           (163, 60), (160, 54), (156, 57), (150, 59), (137, 54), (140, 48), (131, 43), (128, 39), (129, 35), (126, 35), (125, 39), (121, 39), (118, 38), (122, 37), (119, 35), (122, 31),
           (120, 26), (113, 22), (108, 21), (107, 17), (109, 12), (105, 9), (100, 13), (103, 2), (101, 2), (98, 9), (97, 16), (94, 16), (90, 22), (86, 20), (80, 15), (80, 10), (77, 8),
           (73, 17), (70, 21), (66, 25), (57, 25), (51, 29), (48, 30), (52, 25), (56, 26), (59, 22), (52, 16), (44, 13), (39, 21), (35, 28), (34, 31), (36, 36), (30, 36), (27, 37),
           (26, 40), (23, 40), (24, 38), (22, 37), (20, 40), (19, 42), (13, 45), (18, 40), (16, 38), (12, 42), (9, 44), (3, 42), (0, 39), (-5, 36)]
AFRICA = [(-6, 36), (10, 37), (20, 31), (33, 31), (43, 12), (51, 12), (46, 2), (40, -3), (9, -3), (10, 4), (-8, 5), (-17, 14), (-13, 27)]
BRITAIN = [(-5, 50), (1, 51), (1, 53), (-2, 56), (-3, 58.5), (-6, 57), (-3, 54), (-5, 52)]
IRELAND = [(-10, 52), (-6, 52), (-6, 55), (-9, 54)]
JAPAN = [(130, 31), (136, 34), (140, 35), (142, 40), (141, 45), (145, 43), (140, 38), (136, 37), (131, 34)]


def land(name, pts, m, h=0.12):
    v = [Vector((*mp(*p), 0)) for p in pts]
    n = len(v)
    V = [(p.x, p.y, 0.0) for p in v] + [(p.x, p.y, -h) for p in v]
    Fc = [(t, 0) for t in tessellate_polygon([v])] + [((i, (i + 1) % n, n + (i + 1) % n, n + i), 1) for i in range(n)]
    o = L.mesh(name, V, Fc, [m, mat("coast", "#c8a868", 0.9)])
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    return o


def gate(x, y, s=1.0):
    red, tile = mat("lacquer", "#a82a22", 0.4), k.mat_pattern("ctile", "#3a3a40", "#1d1d22", "tiles", scale=10, bump=0.3)
    box(f"mgw{x:.1f}", (2.2 * s, 0.7 * s, 0.8 * s), (x, y, 0.4 * s), mat("rammed", "#b8966a", noise=0.18, nscale=0.6))
    for i in (-0.7, 0, 0.7):
        cyl(f"mgc{x:.1f}{i}", 0.08 * s, 0.7 * s, (x + i * s, y, 1.15 * s), red, verts=10)
    ST.chinese_roof(f"mgr{x:.1f}", 2.2 * s, 0.9 * s, 0.6 * s, (x, y, 1.5 * s), tile, eave=0.4 * s)


def temple(x, y, s=1.0):
    marble = mat("marble", "#f2eee6", 0.35, noise=0.05, nscale=3)
    for i in range(2):
        box(f"mts{x:.1f}{i}", ((2.2 - i * 0.25) * s, (1.3 - i * 0.2) * s, 0.12 * s), (x, y, (0.06 + i * 0.12) * s), marble)
    for i in range(6):
        cyl(f"mtc{x:.1f}{i}", 0.09 * s, 0.9 * s, (x + (-0.8 + i * 0.32) * s, y - 0.4 * s, 0.69 * s), marble, verts=12)
    box(f"mtb{x:.1f}", (1.7 * s, 0.7 * s, 0.9 * s), (x, y + 0.1 * s, 0.69 * s), mat("cella", "#d8cdb8", 0.8))
    k.prism_roof(f"mtr{x:.1f}", 2.0 * s, 1.15 * s, 0.4 * s, (x, y, 1.15 * s), mat("redroof", "#c8583a", 0.8))


def tower(x, y, s=1.0):
    st = mat("bstone", "#c8ae7a", 0.8, noise=0.1, nscale=3)
    box(f"mbt{x:.1f}", (0.4 * s, 0.4 * s, 1.7 * s), (x, y, 0.85 * s), st)
    box(f"mbh{x:.1f}", (0.5 * s, 0.5 * s, 0.45 * s), (x, y, 1.85 * s), st)
    cyl(f"mbf{x:.1f}", 0.18 * s, 0.03, (x, y - 0.26 * s, 1.85 * s), mat("clockface", "#f7f2e2", 0.5), rot=(PI / 2, 0, 0), verts=24)
    cone(f"mbr{x:.1f}", 0.36 * s, 0.6 * s, (x, y, 2.37 * s), mat("slate", "#3a4450", 0.6), verts=4)


def s_world_map(F):
    ST.light("day")
    rnd = random.Random(31)
    box("sea", (90, 70, 0.2), (0, 2, -0.21), mat("mapsea", "#6fa8c4", 0.5, noise=0.1, nscale=0.4))
    paper = mat("mapland", "#a8c070", 0.9, noise=0.16, nscale=0.5, bump=0.1)
    for n, p in (("eurasia", EURASIA), ("africa", AFRICA), ("britain", BRITAIN), ("ireland", IRELAND), ("japan", JAPAN)):
        land(n, p, mat("mapsand", "#e0c890", 0.9, noise=0.12, nscale=0.6) if n == "africa" else paper)
    line = mat("mapgrid", "#8fc0d6", 0.6)
    for i in range(-5, 6):
        box(f"grx{i}", (0.03, 60, 0.01), (i * 4, 0, -0.105), line)
        box(f"gry{i}", (80, 0.03, 0.01), (0, i * 4, -0.105), line)
    gate(CHINA[0], CHINA[1] + 1.9, 1.25)
    temple(GREECE[0], GREECE[1] + 1.4, 1.1)
    tower(ENGLAND[0] - 0.1, ENGLAND[1] + 0.35, 0.8)
    for i in range(16):                                       # mountains of the middle
        x, y = mp(rnd.uniform(72, 100), rnd.uniform(29, 36))
        h = rnd.uniform(0.35, 0.7)
        cone(f"mnt{i}", h * 0.75, h, (x, y + 0.9, h / 2), mat("mount", "#9a8a70", 0.9, noise=0.2, nscale=2), verts=7)
        cone(f"mns{i}", h * 0.28, h * 0.36, (x, y + 0.9, h * 0.83), mat("snowcap", "#f4f6f8", 0.7), verts=7)
    lf, bk = mat("mtree", "#5f8a3c", 0.9), mat("bark", "#5a3a22")
    for i in range(34):
        x, y = mp(rnd.uniform(20, 135), rnd.uniform(52, 67))
        ST.tree(f"mtree{i}", x, y, rnd.uniform(0.1, 0.18), lf, bk, "pine" if i % 2 else "round")
    for i in range(3):
        x, y = mp(29 + i * 2.2, 27 - i)
        cone(f"pyr{i}", 0.55 - i * 0.1, 0.6 - i * 0.1, (x, y, 0.3 - i * 0.05), mat("sandstone", "#d8b878", 0.9), verts=4)
    ST.clouds(rnd, 6, z=(16, 22), frames=F)
    return dict(focus=(0, 0, 1))


def d_world_map(F, rnd, A, ph):
    L.birds(F, rnd, 7, (-12, 10, 6), 1.6, span=0.35)
    wood, sail = mat("shipwood", "#6a4428", 0.7), mat("sail", "#f4ece0", 0.9)
    for j, (lon, lat, d) in enumerate(((-18, 44, 1.2), (70, 12, 1.6), (128, 22, -1.2), (58, 14, 1.0), (-20, 22, 1.4))):      # little ships on the sea
        x, y = mp(lon, lat)
        sh = k.empty(f"ship{j}", (x, y, -0.08))
        ball(f"shb{j}", 0.3, (0, 0, 0.06), wood, sh, scale=(1.3, 0.5, 0.5))
        cyl(f"shm{j}", 0.02, 0.8, (0, 0, 0.5), wood, sh, verts=6)
        ball(f"shs{j}", 0.28, (0.03, -0.02, 0.55), sail, sh, scale=(0.75, 0.25, 1))
        for q in range(5):
            f = 1 + q * max(1, F // 4)
            L.keyl(sh, "location", f, (x + d * q / 4, y, -0.08 + 0.03 * (q % 2)), linear=True)
            L.keyl(sh, "rotation_euler", f, (0.06 * (1 if q % 2 else -1), 0.05 * (q % 3 - 1), 0), linear=True)
    for i, (lon, lat) in enumerate(((100, 48), (60, 50), (40, 30), (76, 24), (105, 30))):
        x, y = mp(lon, lat)
        L.animal("horse" if "horse" in L.ANIMALS else list(L.ANIMALS)[0], (x, y, 0), rnd.uniform(-2, 2), F, rnd, s=0.35)
    L.grass(rnd, 500, (-9, 10, -1, 6), h=0.1)
    L.smoke((CHINA[0] + 0.8, CHINA[1] + 2.0, 1.6), F, rnd, 0.12, 1.6, 5)
    L.smoke((ENGLAND[0] + 0.3, ENGLAND[1] + 0.3, 0.3), F, rnd, 0.1, 1.2, 5)


def s_museum(F):
    ST.light("interior")
    ST.room(15, 8, 5.2, wall="#d8cfc0", floor=k.mat_pattern("mustile", "#e4ded2", "#b8ae9c", "tiles", scale=3, bump=0.05), back_windows=0)
    marble = mat("marble", "#f2eee6", 0.35, noise=0.05, nscale=3)
    for x in (-6, -3, 3, 6):
        cyl(f"muc{x}", 0.28, 5, (x, 7.3, 2.5), marble, verts=24)
        box(f"mucb{x}", (0.75, 0.75, 0.25), (x, 7.3, 0.12), marble)
    glass = bpy.data.materials.get("vitrine") or bpy.data.materials.new("vitrine")
    glass.use_nodes = True
    b = glass.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Alpha"].default_value, b.inputs["Roughness"].default_value = (0.8, 0.92, 1, 1), 0.05, 0.05
    glass.surface_render_method = "BLENDED"
    for i, (x, y) in enumerate(((0, 1.6), (-4.4, 3.4), (4.4, 3.4))):
        box(f"vib{i}", (0.9, 0.9, 0.9), (x, y, 0.45), mat("plinth", "#3a3430", 0.6))
        box(f"vit{i}", (1.0, 1.0, 0.06), (x, y, 0.92), mat("plinthtop", "#b8893a", 0.35))
        g = box(f"vig{i}", (0.8, 0.8, 0.72), (x, y, 1.31), glass)
        g.visible_shadow = False
        box(f"vip{i}", (0.72, 0.03, 0.26), (x, y - 0.47, 0.62), mat("brass", "#c8963a", 0.3))
        sp = ST.point((x, y - 0.1, 2.6), 40, (1, 0.95, 0.85), 0.2)
        sp.name = f"vil{i}"
    ST.cuju_ball("museumball", (0, 1.6, 1.1), 0.17)
    ST.leather_ball("museumball2", (-4.4, 3.4, 1.1), 0.16)
    for s in (-1, 1):                                        # the old crown case
        pass
    k.torus("mcrown", 0.18, 0.04, (4.4, 3.4, 1.02), mat("gold", "#e0b23a", 0.25))
    for i in range(6):
        a = i * PI / 3
        cone(f"mcr{i}", 0.04, 0.16, (4.4 + math.cos(a) * 0.18, 3.4 + math.sin(a) * 0.18, 1.12), mat("gold", "#e0b23a", 0.25), verts=6)
    box("fifab", (2.4, 0.08, 0.9), (0, 7.8, 4.1), mat("fifablue", "#1d3a7a", 0.5))
    text("FIFA", 0.75, (0, 7.72, 4.1), mat("fifawhite", "#ffffff", 0.5, emit=0.4))
    text("CUJU\none of the earliest ball games\nplayed with the feet", 0.042, (0, 1.11, 0.62), mat("inkline", "#3a2414"))
    ST.area((0, -3, 4.4), (math.radians(55), 0, 0), 500, 6, (1, 0.95, 0.88))
    ST.area((0, 4, 5.0), (0, 0, 0), 260, 6, (1, 0.97, 0.92))
    return dict(focus=(0, 1.6, 1.2))


def d_museum(F, rnd, A, ph):
    for i, (x, kd) in enumerate(((-4.6, "ship"), (-1.5, "map"), (1.5, "land"), (4.6, "ship"))):
        L.painting(x, 7.8, 2.4, 1.6, 1.1, kd)
    L.rug(0, 1.6, 4.6, 3.2, "#7a1a22", "#c8963a")
    rope, brass = mat("rope", "#a8141a", 0.8), mat("brass", "#c8963a", 0.3)
    for s in (-1, 1):
        for y in (0.6, 2.6):
            cyl(f"post{s}{y}", 0.04, 0.8, (s * 0.95, y, 0.4), brass, verts=12)
        c3.tube(f"rope{s}", [(s * 0.95, 0.6, 0.75), (s * 0.95, 1.6, 0.58), (s * 0.95, 2.6, 0.75)], 0.025, rope)
    for i, (x, y, rz) in enumerate(((-5.6, 2.6, 1.0), (-3.4, 4.6, -0.6), (5.6, 2.7, -1.0), (3.3, 4.7, 0.6), (-1.7, 5.6, PI), (1.6, 5.7, PI), (-6.4, 5.2, 0.8), (6.3, 5.4, -0.8))):
        L.extra((x, y, 0), rz, "modern", i, F, ("watch", "chat", "chat", "watch")[i % 4])
    L.walker("modern", (-6.5, 4.4), (6.5, 4.4), 0.0, max(6.0, F / 30), F, 871, A)
    L.walker("modern", (6.2, 6.4), (-6.2, 6.4), 0.2, max(7.0, F / 30), F, 872, A)
    L.motes(F, rnd, (-6, 0, 0.5), (6, 7, 4.5))


def s_living_room(F):
    ST.light("interior")
    ST.room(7.4, 4.2, 3.4, wall="#c8b48a", back_windows=0)
    fr, gl = mat("winframe", "#f4efe4", 0.6), mat("winsky", "#a8d4f0", 0.4, emit=1.1)
    box("lwsky", (2.6, 0.06, 1.6), (1.3, 4.0, 1.9), gl)                       # window with the village outside
    ball("lwh1", 1.0, (0.8, 3.97, 1.2), mat("lwhill", "#7cae52", 0.8, emit=0.35), scale=(1.1, 0.03, 0.42))
    ball("lwh2", 0.9, (2.0, 3.965, 1.2), mat("lwhill2", "#92c060", 0.8, emit=0.35), scale=(0.65, 0.03, 0.5))
    for i, (x, h) in enumerate(((0.55, 0.22), (0.95, 0.28), (1.4, 0.24), (1.9, 0.3), (2.25, 0.2))):
        box(f"lwb{i}", (0.28, 0.02, h), (x, 3.93, 1.5 + h / 2), mat(f"lwhouse{i % 3}", ("#f1dca8", "#e8c8b0", "#f4ece0")[i % 3], 0.8, emit=0.3))
        cone(f"lwr{i}", 0.2, 0.16, (x, 3.93, 1.58 + h), mat("lwroof", "#b8482a", 0.8, emit=0.2), verts=4)
    cone("lwchurch", 0.09, 0.5, (1.66, 3.92, 2.1), mat("lwspire", "#6a5a5a", 0.7, emit=0.2), verts=4)
    for x in (0.0, 1.3, 2.6):
        box(f"lwf{x}", (0.07, 0.1, 1.7), (x, 3.9, 1.9), fr)
    for z in (1.08, 1.9, 2.72):
        box(f"lwf{z}", (2.7, 0.1, 0.07), (1.3, 3.9, z), fr)
    box("sill", (2.9, 0.3, 0.08), (1.3, 3.9, 1.04), fr)
    box("radiator", (2.7, 0.2, 0.9), (1.3, 3.92, 0.55), mat("radiator", "#e8e4da", 0.5))
    for i in range(13):
        box(f"rad{i}", (0.12, 0.06, 0.8), (0.1 + i * 0.2, 3.8, 0.56), mat("radiator", "#e8e4da", 0.5), bevel=0.02)
    green = mat("armchair", "#3a6a4a", 0.95, noise=0.1, nscale=20)
    box("acs", (0.95, 0.85, 0.42), (-1.2, 2.5, 0.25), green, bevel=0.1)
    box("acb", (0.95, 0.28, 1.0), (-1.2, 2.95, 0.65), green, bevel=0.12)
    for s in (-1, 1):
        box(f"aca{s}", (0.24, 0.85, 0.65), (-1.2 + s * 0.52, 2.5, 0.36), green, bevel=0.1)
    cyl("lps", 0.03, 1.5, (-2.5, 3.2, 0.75), mat("brass", "#c8963a", 0.3), verts=10)
    cone("lpl", 0.34, 0.4, (-2.5, 3.2, 1.62), mat("lampshade", "#ffe2a8", 0.7, emit=1.6), verts=20, r2=0.2)
    ST.point((-2.5, 3.0, 1.5), 60, (1, 0.8, 0.55), 0.2)
    ST.area((0, -3, 3.0), (math.radians(65), 0, 0), 420, 5, (1, 0.93, 0.82))
    ST.area((1.3, 3.6, 2.0), (math.radians(-90), 0, 0), 60, 2, (0.8, 0.92, 1))
    return dict(focus=(0, 2, 1))


def d_living(F, rnd, A, ph):
    L.curtains(1.3, 3.8, 1.9, 3.5, 2.1, "#a8482a", F, rnd)
    L.rug(-0.4, 1.8, 3.6, 2.4, "#5a3a6a", "#e0c890")
    L.painting(-1.2, 4.0, 2.35, 0.8, 0.6, "land")
    L.clock(-2.7, 3.9, F)
    for i, c in enumerate(("#ef7a1d", "#f4f4f4", "#ef7a1d", "#f4f4f4", "#ef7a1d")):       # his supporter scarf on the wall
        box(f"scarf{i}", (0.26, 0.03, 0.16), (-0.35 + i * 0.0 - 1.7 + i * 0.26, 4.0, 2.95), mat("sc" + c, c, 0.9))
    L.animal("cat" if "cat" in L.ANIMALS else "dog", (0.6, 2.6, 0), 0.6, F, rnd, s=0.8)
    L.motes(F, rnd, (-3, 0, 0.5), (3, 3.5, 3))


def text(s, size, loc, m, extrude=0.012, rot=(PI / 2, 0, 0), name=None):
    cu = bpy.data.curves.new(name or "txt" + s[:8], "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.align_y = s, size, extrude, "CENTER", "CENTER"
    cu.materials.append(m)
    o = bpy.data.objects.new(name or "txt" + s[:8], cu)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    return o


ST.SETS.update({"world-map": s_world_map, "museum": s_museum, "living-room": s_living_room})
LF.DRESS.update({"world-map": d_world_map, "museum": d_museum, "living-room": d_living})
