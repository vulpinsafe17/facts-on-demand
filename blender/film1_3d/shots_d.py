"""Round D (out into the world, the ending): every sentence of scenes 72-87 is shown. The owl only says goodbye (88)."""
import math
from shots import C, push, orbit, keys, S
from shots_a import N
from shots_b import run
from shots_c import P, line, R, L, SCH, TAV, CRI

PI = math.pi
ROW = ["JP", "FR", "NG", "SE", "IT", "UY", "DE", "EN", "IE", "BE", "PL", "CH"]      # no bpy here: the plan is also read outside Blender
ROW2 = ["ES", "DK", "AR", "NL", "UA", "CN", "PL", "FR", "JP", "NG", "IT", "SE", "IE", "DE"]
GND, MON, SAL, HAR = "ground-1920", "montevideo-1930", "paris-salon", "harbour"


def W(id, loc, rz=0.0, seed=0, kit="#c8282a", era="1920", exprs=None):
    d = C(id, "woman", loc, rz, npc=seed, exprs=exprs)
    d["kit"], d["npc_era"] = kit, era
    return d


def pl(id, loc, rz, seed, col, exprs=None, **kw):
    """A player of about 1930: jersey, dark shorts, no cap."""
    return N(id, loc, rz, seed, "modern", exprs=exprs, tunic=col, sleeve=col, boot="#2a1a10", **kw)


def apply(SCENE_LIST, SHOTS):
    by = {i: sh for i, first, sh in SCENE_LIST}

    def put(i, *segs):
        sh = by[i]
        sh.clear()
        sh.update(kind="bg", set=segs[0]["set"], label="", segments=list(segs))
        SHOTS[i] = sh

    def old(i, **kw):
        d = {q: v for q, v in by[i].items() if q not in ("kind", "label")}
        d.update(kw)
        return d

    # 72  "Clubs started paying their players, and in 1888, twelve clubs formed the Football League."
    cols = ["#b8282a", "#2a5ac8", "#f2efe6", "#3a7a3a", "#e8b83a", "#6a2a6a", "#1d1d22", "#c86a1a", "#6ab4e8", "#8a1a2a", "#2a3a6a", "#a8c83a"]
    put(72, S(set=GND, dur=2.7, cast=[N("o", (0.75, 0.6, 0), -0.7, 1200, "victorian", exprs=[(1, "happy")]), P("m", (-0.75, 0.5, 0), 0.7, 1201, "#b8282a", exprs=[(1, "surprised"), (45, "happy")])],
              acts=[("o", "palm", 0.0, 2.6, -1, 4), ("m", "palm", 0.05, 4.0, 1), ("m", "nod", 2.0)], props=[("coins", "co", "o", "hand0", "m", "hand1", 0.7, 4)], still=True,
              cam=push((0, -3.9, 1.6), (0, -3.4, 1.55), (0, 0.5, 1.05), (0, 0.5, 1.05), lens=34)),
        S(set=GND, cast=[P(f"c{j}", ((-3.3 + 1.3 * (j % 6)) + (0.35 if j > 5 else -0.0), 1.0 + 1.3 * (j // 6), 0), -0.05 * (j % 6 - 2.5), 1210 + j, cols[j], exprs=[(1, "happy")]) for j in range(12)],
          acts=[(f"c{j}", "cheer", 1.2 + 0.1 * j, 4.2, False) for j in range(12)] + [(f"c{j}", "nod", 0.2 + 0.07 * j) for j in range(12)], props=[("hud", "fl", "1888  FOOTBALL LEAGUE", 0.2, 2.4, 0.4, (0, 1.2)), ("hud", "tw", "12 clubs", 2.5, 4.2, 0.5, (0, 1.2))], still=True,
          cam=push((0, -5.6, 2.3), (0, -4.9, 2.2), (0, 1.4, 1.1), (0, 1.4, 1.1), lens=29)))
    # 73  women; Boxing Day 1920, Goodison Park, 53,000
    BW = "#17161a"
    wkit = lambda p, n, x, dx, y, dy, rz, seed, kit: [W(f"{p}{j}", (x + dx * j, y + dy * j, 0), rz, seed + j, kit, exprs=[(1, "happy")]) for j in range(n)]
    put(73, S(set=GND, dur=3.9, cast=wkit("a", 3, -1.2, -0.9, 0.3, 1.1, R, 500, "#c8282a") + wkit("b", 3, 1.3, 0.9, 0.5, 1.1, L, 510, "#2a5ac8"),
              acts=[("a0", "kick", 0.8), ("b0", "kick", 1.9, 0), ("a0", "kick", 3.0), run("a1", 0.3, 2.0, (-0.8, 2.2)), run("b1", 0.4, 2.2, (1.0, 2.6)), run("b2", 1.0, 3.2, (1.6, 1.4)), run("a2", 1.2, 3.4, (-1.6, 3.2))],
              props=[("leatherball_path", "ball", [(0, (-0.8, 0.1, 0.13)), (0.8, (-0.8, 0.1, 0.13)), (1.9, (0.9, 0.3, 0.13)), (3.0, (-0.8, 0.1, 0.13)), (3.9, (0.6, -0.4, 0.13))])], still=True, facing=True,
              cam=push((-0.6, -5.0, 1.9), (0.4, -4.4, 1.7), (0, 1.0, 0.9), (0, 1.0, 0.9), lens=31)),
        S(set=GND, dur=3.8, cast=[], props=[("hud", "bd", "Boxing Day 1920", 0.2, 1.9, 0.45, (0, 1.2)), ("hud", "n", "53,000 people", 2.0, 3.7, 0.5, (0, 1.2))], cam=keys([(0, (-10, 2, 4.5), (-5, 17, 3)), (3.8, (9, 2, 5.0), (5, 17, 3))], lens=28)),
        S(set=GND, cast=[W("a0", (-0.6, 2.0, 0), PI, 500, BW, exprs=[(1, "happy")]), W("a1", (-2.2, 4.0, 0), PI - 0.4, 501, BW, exprs=[(1, "happy")]), W("k", (0.6, 8.2, 0), 0.0, 515, "#2a7a4a", exprs=[(1, "surprised")])],
          acts=[("a0", "kick", 0.9), ("k", "jump", 1.35, 0.4), ("a0", "cheer", 1.8, 3.8), ("a1", "cheer", 1.9, 3.8)],
          props=[("goal", "g", (0, 9.2, 0), "net"), ("leatherball_path", "ball", [(0, (-0.5, 1.6, 0.13)), (0.9, (-0.5, 1.6, 0.13)), (1.55, (-1.6, 10.2, 1.2)), (2.0, (-1.6, 10.3, 0.13))]), ("hud", "dk", "DICK, KERR LADIES", 0.2, 3.4, 0.42, (0, 1.2))], still=True, facing=True,
          cam=push((1.6, -1.8, 1.7), (1.2, -1.2, 1.7), (-0.3, 5, 1.1), (-0.3, 5.6, 1.1), lens=31)))
    # 74  the FA's ban, 1921: kept off the grounds for fifty years
    put(74, old(74, dur=4.0, still=True, cam=push((0.7, -2.6, 1.9), (0.6, -2.1, 1.8), (0.6, 1.6, 1.1), (0.6, 1.6, 1.1), lens=34)),
        S(set=GND, dur=3.0, cast=[W(f"w{j}", (-0.9 + 0.9 * j, -1.6 - 0.3 * (j % 2), 0), PI * 0.9 + 0.25 * j, 500 + j, BW, exprs=[(1, "sad" if j % 2 else "surprised")]) for j in range(3)] + [N("gd", (2.4, 1.0, 0), -0.8, 520, "victorian", exprs=[(1, "grumpy")])],
          acts=[("w1", "shrug", 1.2, 1.2), ("w0", "bow", 1.6, 1.2), ("gd", "point", 0.3, 2.2, -1)], props=[("ironsgate", "gt", 2.0, "NO WOMEN", None)], still=True, facing=True,
          cam=push((-0.9, -7.2, 2.2), (-0.6, -6.4, 2.1), (0.2, 1.2, 1.3), (0.2, 1.2, 1.3), lens=32)),
        S(set=GND, cast=[W(f"w{j}", (-0.9 + 0.9 * j, -0.9 - 0.2 * (j % 2), 0), (0.3, 0, -0.3)[j], 500 + j, BW, exprs=[(1, ("sad", "grumpy", "sad")[j])]) for j in range(3)],
          acts=[("w0", "shrug", 0.5, 1.0), ("w1", "bow", 1.2, 1.0), ("w2", "shrug", 1.8, 1.0)], props=[("ironsgate", "gt", 2.0, "NO WOMEN", None), ("years", "yr", ["1921", "1930", "1940", "1950", "1960", "1970"], 0.2, 0.52, 0.5)], still=True,
          cam=push((0, -5.8, 1.8), (0, -5.2, 1.75), (0, 0.4, 1.35), (0, 0.4, 1.35), lens=32)))
    # 75  "The ban was only lifted in 1971."
    put(75, S(set="ground-today", cast=[W(f"w{j}", (-1.0 + 0.5 * j, 5.2 + 0.9 * (j % 2) + 0.5 * j, 0), 0.0, 530 + j, "#ef7a1d", "modern", exprs=[(1, "happy")]) for j in range(5)],
              acts=[run("w2", 1.0, 2.9, (0.0, -0.8)), run("w1", 1.1, 3.0, (-0.55, 0.0)), run("w3", 1.2, 3.1, (0.6, 0.2)), run("w0", 1.5, 3.4, (-0.5, 1.0)), run("w4", 1.6, 3.6, (0.5, 1.3)), ("w2", "cheer", 3.0, 4.0, False)],
              props=[("ironsgate", "gt", 2.0, "NO WOMEN", 0.5), ("hud", "yr", "1971", 0.5, 3.0, 0.55, (-1.75, 1.2))], still=True, cam=push((0, -5.2, 1.8), (0, -4.6, 1.7), (0, 1.2, 1.2), (0, 1.0, 1.15), lens=32)))
    # 76  "Meanwhile, the British game was spreading across the planet, carried by sailors, engineers, teachers and students."
    sailor = dict(tunic="#f4f4f4", sleeve="#f4f4f4", trim="#1d3a8a", hat="cap", hatcolor="#1d3a8a", hose="#1d3a8a")
    put(76, S(set="world-map", dur=3.6, cast=[], props=[("bigball", "ball", (-9.6, 2.6), (4.5, 0.6), 0.1, 3.5, 0.45), ("dots", "dt", (-9.6, 2.4), (4.5, 0.4), 18, 0.2, 3.2, "#f8f8f8"), ("sign", "s1", "BRITAIN", (-8.4, 4.4, 0), 0, 0.5)],
              cam=keys([(0, (-8.0, -8.0, 7.5), (-8.0, 2.2, 0.2)), (3.6, (2.5, -9.5, 8.5), (3.2, 0.8, 0.3))], lens=30)),
        S(set=HAR, dur=1.2, cast=[N("s0", (-1.0, 0.8, 0), R - 0.6, 1230, "school", exprs=[(1, "happy")], **sailor), N("s1", (1.0, 0.9, 0), L + 0.6, 1231, "school", exprs=[(1, "happy")], **sailor), N("s2", (0, 2.2, 0), 0, 1232, "school", exprs=[(1, "happy")], **sailor)],
          acts=[("s0", "kick", 0.45), ("s2", "cheer", 0.1, 1.2, False)], props=[("leatherball_path", "ball", [(0, (-0.6, 0.5, 0.13)), (0.45, (-0.6, 0.5, 0.13)), (1.2, (0.6, 0.6, 0.13))]), ("hud", "h", "SAILORS", 0.0, 1.1, 0.45, (0, 1.2))], still=True, cam=push((0, -4.2, 1.8), (0, -3.8, 1.75), (0, 1.6, 1.3), (0, 1.6, 1.3), lens=31)),
        S(set="country", dur=0.85, cast=[N("e0", (-0.9, 0.4, 0), 0.4, 1233, "winter", exprs=[(1, "happy")], hat="bowler"), N("e1", (0.9, 0.4, 0), -0.4, 1234, "winter", exprs=[(1, "happy")], hat="bowler")],
          acts=[("e0", "cheer", 0.0, 0.9, False), ("e1", "nod", 0.1)], props=[("locomotive", "lo", 0.2, 3.0), ("leatherball_still", "ball", (0, 0.1, 0.13)), ("hud", "h", "ENGINEERS", 0.0, 0.8, 0.45, (0, 1.2))], still=True, cam=push((0, -4.2, 1.7), (0, -4.0, 1.7), (0, 1.4, 1.2), (0, 1.4, 1.2), lens=31)),
        S(set="scholar-study", dur=0.85, cast=[N("t", (1.2, 0.2, 0), -0.5, 1235, "victorian", exprs=[(1, "happy")], hat=None), N("k0", (-1.3, -0.2, 0), 0.6, 1236, "school", exprs=[(1, "happy")])],
          acts=[("t", "point", 0.0, 0.8, -1, 0.0), ("k0", "nod", 0.1)], props=[("blackboard", "bb", (0, 0.6, 0)), ("hud", "h", "TEACHERS", 0.0, 0.8, 0.45, (0, 1.2))], still=True, cam=push((0, -3.8, 1.6), (0, -3.6, 1.6), (0, 0.3, 1.2), (0, 0.3, 1.2), lens=32)),
        S(set="modern-town", cast=[N("u0", (-0.8, 0.6, 0), R - 0.6, 1237, "school", exprs=[(1, "happy")], tunic="#8a1a2a", hatcolor="#8a1a2a"), N("u1", (0.9, 0.7, 0), L + 0.6, 1238, "school", exprs=[(1, "happy")], tunic="#2a5a3a", hatcolor="#2a5a3a"), N("u2", (0.1, 2.0, 0), 0.0, 1239, "school", exprs=[(1, "happy")])],
          acts=[("u0", "kick", 0.5), ("u2", "cheer", 0.2, 1.6, False)], props=[("leatherball_path", "ball", [(0, (-0.4, 0.3, 0.13)), (0.5, (-0.4, 0.3, 0.13)), (1.3, (0.5, 0.4, 0.13))]), ("hud", "h", "STUDENTS", 0.0, 1.5, 0.45, (0, 1.2))], still=True, cam=push((0, -4.0, 1.7), (0, -3.6, 1.65), (0, 1.0, 1.1), (0, 1.0, 1.1), lens=32)))
    # 77-79  Paris 1904, seven nations; England a year later
    NAT = ["FR", "BE", "DK", "NL", "ES", "SE", "CH"]
    dele = lambda ex="happy": [N(f"d{j}", (-3.45 + 1.15 * j, 2.2 + 0.25 * (j % 2), 0), 0.07 * (3 - j), 540 + j, "victorian", exprs=[(1, ex)], hat=None if j % 3 else "tophat") for j in range(7)]
    put(77, S(set=SAL, cast=dele(), acts=[(f"d{j}", "nod", 0.2 + 0.2 * j) for j in range(7)] + [(f"d{j}", "cheer", 2.6 + 0.08 * j, 4.6, False) for j in range(7)] + [("d3", "holdup", 0.3, 1)],
              props=[("scroll_open_hand", "ch", "d3", "hand1"), ("hud", "yr", "Paris 1904", 0.2, 2.2, 0.5, (0, 1.15)), ("hud", "ff", "FIFA", 2.4, 4.5, 0.7, (0, 1.15))], still=True, cam=push((0, -5.2, 2.0), (0, -4.7, 1.9), (0, 2.4, 1.4), (0, 2.4, 1.4), lens=29)))
    put(78, S(set=SAL, cast=dele(), acts=[(f"d{j}", "walk", 0.25 + 0.72 * j, 0.6 + 0.72 * j, (-3.45 + 1.15 * j, 1.75)) for j in range(7)] + [(f"d{j}", "holdup", 0.3 + 0.72 * j, 1) for j in range(7)],
              props=[("natflag", f"f{j}", f"d{j}", "hand1", NAT[j], 0.35 + 0.72 * j) for j in range(7)] + [("years", "nm", ["FRANCE", "BELGIUM", "DENMARK", "NETHERLANDS", "SPAIN", "SWEDEN", "SWITZERLAND"], 0.3, 0.72, 0.45)], still=True, facing=True,
              cam=push((0, -5.2, 2.0), (0, -4.9, 2.0), (0, 2.2, 1.5), (0, 2.2, 1.5), lens=29)))
    put(79, S(set=SAL, cast=[N(f"d{j}", (-3.2 + 0.95 * j, 2.2 + 0.25 * (j % 2), 0), 0.35, 540 + j, "victorian", exprs=[(1, "happy"), (60, "surprised")], hat=None if j % 3 else "tophat") for j in range(5)] + [C("m", "main", (5.6, 0.9, 0), L, era="victorian", exprs=[(1, "neutral"), (75, "smug")])],
              acts=[("m", "walk", 0.6, 2.8, (1.7, 0.9)), ("m", "turn", 2.85, -0.25), ("m", "holdup", 2.9, 1), ("m", "shrug", 3.9, 0.8)] + [(f"d{j}", "glance", 0.8 + 0.1 * j, 0.5) for j in range(5)] + [("d4", "shrug", 3.3, 1.0), ("d2", "nod", 3.4)],
              props=[("natflag", "en", "m", "hand1", "EN", 2.95), ("hud", "yr", "One year later", 0.3, 2.6, 0.45, (0, 1.15)), ("hud", "y2", "ENGLAND  1905", 2.9, 5.0, 0.45, (0, 1.15))], still=True, cam=push((0, -4.4, 1.8), (0.2, -3.8, 1.75), (0.2, 1.8, 1.2), (0.3, 1.8, 1.2), lens=31)))
    # 80  "And in 1930, Uruguay hosted the very first World Cup. Thirteen teams travelled there, some of them for weeks by ship."
    SKY, WHT = "#6ab4e8", "#f4f4f4"
    put(80, S(set=MON, dur=5.3, cast=[pl(f"u{j}", (-2.0 + 1.0 * j, 0.4 + 0.3 * (j % 2), 0), 0.1 * (2 - j), 1250 + j, SKY, [(1, "happy")]) for j in range(5)], acts=[(f"u{j}", "cheer", 2.0 + 0.1 * j, 5.2) for j in range(5)] + [("u2", "holdup", 1.6, 1)],
              props=[("natflag", "uf", "u0", "hand1", "UY", 0), ("natflag", "ug", "u4", "hand1", "UY", 0), ("hud", "yr", "URUGUAY 1930", 1.8, 5.0, 0.5, (0, 1.2))], still=True,
              cam=keys([(0, (-18, -26, 13), (0, 6, 4)), (2.0, (-3, -6.4, 2.2), (0, 0.4, 1.2)), (5.3, (1.5, -4.8, 1.6), (0, 0.5, 1.15))], lens=30)),
        S(set="liner-deck", cast=[pl("p0", (-1.2, 1.2, 0), R - 0.5, 1260, "#1d3a8a", [(1, "happy")]), pl("p1", (1.2, 1.3, 0), L + 0.5, 1261, "#1d3a8a", [(1, "happy")]), pl("p2", (0.2, 3.2, 0), 0.0, 1262, "#1d3a8a", [(1, "happy")]), pl("p3", (-2.8, 2.6, 0), 0.5, 1263, "#1d3a8a", [(1, "sad")])],
          acts=[("p0", "kick", 0.9), ("p1", "kick", 2.0, 0), ("p0", "kick", 3.1), ("p3", "bow", 0.6, 1.8), ("p2", "cheer", 1.0, 4.0, False)],
          props=[("leatherball_path", "ball", [(0, (-0.8, 0.9, 0.13)), (0.9, (-0.8, 0.9, 0.13)), (2.0, (0.8, 1.0, 0.13)), (3.1, (-0.8, 0.9, 0.13)), (4.2, (1.2, 0.2, 0.13))]), ("hud", "w", "13 teams", 0.2, 1.8, 0.5, (0, 1.2)), ("hud", "w2", "weeks at sea", 1.9, 4.4, 0.45, (0, 1.2))], still=True,
          cam=push((0.6, -4.6, 2.1), (-0.4, -4.0, 1.9), (0, 2.0, 1.15), (0, 2.0, 1.15), lens=30)))
    # 81  Lucien Laurent
    put(81, S(set=MON, cast=[pl("l", (-0.4, -0.6, 0), PI - 0.15, 1270, "#1d3a8a", [(1, "happy")], hair="#2a1a10", brows="#2a1a10", hairstyle="messy"), pl("k", (0.8, 5.2, 0), 0.0, 1271, "#2a7a4a", [(1, "surprised")]), pl("f", (2.2, 1.4, 0), PI - 0.2, 1272, "#1d3a8a", [(1, "happy")])],
              acts=[("l", "kick", 1.2), ("k", "jump", 1.6, 0.4), ("l", "turn", 2.2, 0.3), ("l", "cheer", 2.7, 4.5), ("f", "cheer", 2.0, 4.5)],
              props=[("goal", "g", (0, 6, 0), "net"), ("leatherball_path", "ball", [(0, (-0.3, -1.0, 0.13)), (1.2, (-0.3, -1.0, 0.13)), (1.85, (-1.5, 7.0, 1.2)), (2.3, (-1.5, 7.1, 0.13))]), ("hud", "n", "LUCIEN LAURENT", 2.2, 4.4, 0.42, (0, 1.2))], still=True, facing=True,
              cam=push((1.6, -4.4, 1.7), (1.0, -4.0, 1.6), (0, 2.6, 1.1), (-0.1, 2.2, 1.1), lens=31)))
    # 82  "In the final, Uruguay were losing to Argentina at half time."
    put(82, S(set=MON, cast=[pl("u0", (-2.5, 0.2, 0), 0.4, 1250, SKY, [(1, "sad")]), pl("u1", (-1.75, 1.0, 0), 0.3, 1251, SKY, [(1, "grumpy")]), pl("a0", (2.5, 0.2, 0), -0.4, 1280, WHT, [(1, "happy")]), pl("a1", (1.8, 1.0, 0), -0.3, 1281, WHT, [(1, "happy")])],
              acts=[("u0", "bow", 0.4, 1.8), ("u1", "shrug", 1.0, 1.2), ("a0", "cheer", 0.4, 3.6), ("a1", "cheer", 0.7, 3.6)], props=[("scoreboard", "sb", (0, 1.2, 0), "URUGUAY", "ARGENTINA", 1, 2, 0.3)], still=True,
              cam=push((0, -5.9, 1.9), (0, -5.3, 1.8), (0, 0.8, 1.2), (0, 0.8, 1.2), lens=32)))
    # 83  "They came back to win four two. The next day was declared a national holiday."
    put(83, S(set=MON, dur=2.6, cast=[pl("u0", (-2.5, 0.2, 0), 0.4, 1250, SKY, [(1, "happy")]), pl("u1", (-1.75, 1.0, 0), 0.3, 1251, SKY, [(1, "happy")]), pl("a0", (2.5, 0.2, 0), -0.4, 1280, WHT, [(1, "sad")]), pl("a1", (1.8, 1.0, 0), -0.3, 1281, WHT, [(1, "sad")])],
              acts=[("u0", "cheer", 0.2, 2.6), ("u1", "cheer", 0.35, 2.6), ("a0", "bow", 0.3, 1.4), ("a1", "shrug", 0.6, 1.0)], props=[("scoreboard", "sb", (0, 1.2, 0), "URUGUAY", "ARGENTINA", 4, 2, 0.15)], still=True,
              cam=push((0, -5.4, 1.9), (0, -5.1, 1.8), (0, 0.8, 1.2), (0, 0.8, 1.2), lens=32)),
        S(set="montevideo-street", cast=[C("m", "main", (-0.7, 1.6, 0), 0.15, era="cricket", exprs=[(1, "happy")]), C("t", "two", (0.7, 1.8, 0), -0.15, era="cricket", exprs=[(1, "happy")])] + [N(f"c{j}", (-2.4 + 1.2 * j, 4.2 + 0.4 * (j % 2), 0), 0, 1290 + j, "modern", exprs=[(1, "happy")], tunic=(SKY, "#f4f4f4", "#e8c83a")[j % 3]) for j in range(5)],
          acts=[("m", "walk", 0.0, 1.2, (-0.7, 0.4)), ("t", "walk", 0.1, 1.3, (0.7, 0.6)), ("m", "cheer", 1.4, 3.6), ("t", "cheer", 1.5, 3.6)] + [(f"c{j}", "cheer", 0.1 + 0.1 * j, 3.8) for j in range(5)],
          props=[("natflag", "u1", "c0", "hand1", "UY", 0), ("natflag", "u2", "c4", "hand1", "UY", 0), ("hud", "h", "31 July: HOLIDAY", 0.3, 3.4, 0.42, (0, 1.2))], still=True, cam=push((0, -4.6, 1.9), (0, -3.8, 1.8), (0, 1.8, 1.15), (0, 1.8, 1.15), lens=31)))
    # 84  "So, who invented football? Nobody, and everybody."
    put(84, S(set="museum", dur=2.4, cast=[C("m", "main", (-1.15, 0.2, 0), 0.25, era="victorian", exprs=[(1, "smug")]), C("t", "two", (1.15, 0.2, 0), -0.25, era="victorian", exprs=[(1, "surprised")]), C("k", "king", (0, 0.5, 0), 0, king="edward", exprs=[(1, "neutral")])],
              acts=[("m", "shrug", 0.9, 1.0), ("t", "glance", 0.2, 0.5), ("t", "shrug", 1.2, 0.9), ("k", "glance", 0.6, -0.4)], props=[("ballrow", "br", -1.7, 1.7, -0.9, 0.3)], still=True, cam=push((0, -5.2, 1.7), (0, -4.7, 1.65), (0, 0.2, 0.95), (0, 0.2, 0.95), lens=33)),
        S(set="modern-stadium", cast=[N("e0", (-2.7, 0.6, 0), 0.25, 1300, "han", exprs=[(1, "happy")]), N("e1", (-1.65, 0.9, 0), 0.2, 1301, "greek", exprs=[(1, "happy")]), N("e2", (-0.6, 0.6, 0), 0.1, 1302, "heian", exprs=[(1, "happy")]), N("e3", (0.5, 0.9, 0), -0.1, 1303, "medieval", exprs=[(1, "happy")]), N("e4", (1.6, 0.6, 0), -0.2, 1304, "school", exprs=[(1, "happy")]), N("e5", (2.7, 0.9, 0), -0.25, 1305, "victorian", exprs=[(1, "happy")])],
          acts=[("e%d" % j, "cheer", 0.3 + 0.15 * j, 2.6, False) for j in range(6)], props=[("modernball", "mb", (0, -0.2, 0.2), 0.2)], still=True, cam=push((0, -5.0, 1.6), (0, -4.4, 1.55), (0, 0.6, 1.05), (0, 0.6, 1.05), lens=31)))
    # 85  the whole story once more
    put(85, S(set="han-training-field", dur=2.75, cast=[C("m", "main", (-1.0, 0.4, 0), R - 0.5, era="han", exprs=[(1, "happy")]), N("h1", (1.1, 0.5, 0), L + 0.5, 1310, "han", exprs=[(1, "happy")]), N("h2", (0.1, 2.0, 0), 0.0, 1311, "han", exprs=[(1, "happy")])],
              acts=[("m", "kick", 0.7), ("h1", "kick", 1.8, 0), ("h2", "cheer", 0.4, 2.6, False)], props=[("cujuball_path", "ball", [(0, (-0.6, 0.1, 0.13)), (0.7, (-0.6, 0.1, 0.13)), (1.8, (0.7, 0.2, 0.13)), (2.7, (-0.9, -0.6, 0.13))]), ("feathers", "fe")], still=True,
              cam=push((0, -4.4, 1.6), (0, -3.8, 1.5), (0, 0.6, 0.95), (0, 0.6, 0.95), lens=32)),
        S(set="greek-field", dur=2.5, cast=[N(f"a{j}", (-1.3 - 0.7 * (j % 2), -0.2 + j * 1.1, 0), R - 0.35, 700 + j, "greek", exprs=[(1, "angry")], tunic="#f4efe4") for j in range(3)] + [C("t", "two", (1.3, -0.2, 0), L + 0.4, era="greek", exprs=[(1, "angry")])] + [N(f"b{j}", (2.0 - 0.6 * (j % 2), 0.9 + j * 1.1, 0), L + 0.35, 710 + j, "greek", exprs=[(1, "angry")], tunic="#c86a4a") for j in range(2)],
          acts=[(q, "talk", 0.05, 2.4) for q in ("a0", "t", "a2", "b1")] + [("a1", "point", 0.2, 1.6, 1), ("b0", "point", 0.6, 1.4, -1)], props=[("whiteline", "ln", 0, -3.2, 0, 5.2), ("leatherball_still", "ball", (0, 0.4, 0.13))], still=True, cam=push((0, -5.2, 2.0), (0, -4.6, 1.8), (0, 0.8, 0.9), (0, 0.8, 0.9), lens=32)),
        S(set="heian-garden", dur=3.0, cast=[C("m", "main", (-1.5, 2.4, 0), R - 0.4, era="heian", exprs=[(1, "happy")]), N("k1", (1.5, 2.4, 0), L + 0.4, 1320, "heian", exprs=[(1, "happy")]), N("k2", (-0.8, 4.3, 0), 0.5, 1321, "heian", exprs=[(1, "happy")]), N("k3", (0.9, 4.3, 0), -0.5, 1322, "heian", exprs=[(1, "happy")])],
          acts=[("m", "kick", 0.6), ("k1", "kick", 1.6, 0), ("m", "kick", 2.6)], props=[("deerball_path", "ball", [(0, (0, 3.0, 1.8)), (0.6, (-1.1, 2.2, 0.25)), (1.1, (0, 2.3, 2.6)), (1.6, (1.1, 2.2, 0.25)), (2.1, (0, 2.3, 2.6)), (2.6, (-1.1, 2.2, 0.25)), (3.0, (0, 2.3, 2.2))])], still=True, facing=True,
          cam=push((0, -2.8, 2.0), (0, -2.2, 1.9), (0, 3.0, 1.15), (0, 3.0, 1.15), lens=32)),
        S(set="med-london-street", dur=3.5, cast=[C("t", "two", (-1.6, 1.4, 0), 0.5, exprs=[(1, "surprised")])] + [N(f"v{j}", (-1.2 + 0.7 * j, 6.4 + 0.5 * (j % 2), 0), 0.0, 790 + j, "medieval", exprs=[(1, "happy")]) for j in range(5)],
          acts=[run(f"v{j}", 0.0, 2.6, (-0.8 + 0.6 * j, 2.4 + 0.6 * (j % 2))) for j in range(5)] + [("t", "ears", 0.8, 3.2)], props=[("cart", "cart", (2.3, 1.3, 0), 1.0), ("chickens", "chick", (1.6, 0.2, 0), 0.9), ("leatherball_path", "ball", [(0, (0.2, 5.0, 1.8)), (0.9, (0.8, 2.6, 1.0)), (2.0, (0.4, -0.6, 0.13))])], still=True,
          cam=push((0.3, -5.2, 2.0), (0.3, -4.6, 1.9), (0.3, 1.6, 0.85), (0.3, 1.6, 0.85), lens=32)),
        S(set=SCH, dur=2.4, cast=[C("m", "main", (-0.65, 0.2, 0), R - 0.5, era="school", exprs=[(1, "angry")]), C("t", "two", (0.65, 0.2, 0), L + 0.5, era="school", exprs=[(1, "angry")])],
          acts=[("t", "kick", 0.7, 0), ("m", "jump", 0.95, 0.25), ("m", "point", 1.4, 0.8, 1), ("m", "talk", 1.2, 2.4), ("t", "talk", 0.1, 0.6)], still=True, cam=push((0, -3.4, 1.4), (0, -2.9, 1.35), (0, 0.2, 0.9), (0, 0.2, 0.9), lens=33)),
        S(set=TAV, cast=[C("m", "main", (-0.45, 2.55, 0), 0.1, era="victorian", exprs=[(1, "happy")]), C("t", "two", (0.6, 2.6, 0), -0.1, era="victorian"), N("g1", (-2.1, 1.8, 0), R - 0.6, 180, "victorian", exprs=[(1, "happy")]), N("g2", (2.1, 1.8, 0), L + 0.6, 1020, "victorian", exprs=[(1, "happy")])],
          acts=[("m", "write", 0.2, 2.8), ("g1", "nod", 0.8), ("t", "point", 0.6, 1.4, -1, -0.2), ("m", "cheer", 3.1, 4.2, False), ("g1", "cheer", 3.0, 4.2, False), ("g2", "cheer", 3.1, 4.2, False), ("t", "cheer", 3.2, 4.2, False)], props=[("minutebook", "mb", -0.3, 1.45, 0.82)], still=True,
          cam=push((0.1, -3.2, 2.0), (0, -2.5, 1.9), (0, 2.1, 1.05), (0, 2.1, 1.05), lens=31)))
    # 86  "Today, FIFA has 211 member associations. More countries than the United Nations."
    put(86, S(set="modern-stadium", dur=4.2, cast=[], props=[("flagrow", "fr", ROW, -12, 12, 6, 5.0, 0.1, 2.6), ("flagrow", "fs", ROW2, -13, 13, 10, 7.0, 0.5, 3.0), ("years", "cn", ["1", "25", "60", "100", "140", "180", "211"], 0.2, 0.42, 0.8)],
              cam=keys([(0, (-5, -10, 2.2), (-2, 7, 2.6)), (4.2, (4, -14, 5.0), (0, 7, 3.2))], lens=30)),
        S(set="modern-stadium", cast=[C("m", "main", (-2.3, 0.6, 0), 0.4, era="modern", exprs=[(1, "surprised")]), C("t", "two", (2.3, 0.6, 0), -0.4, era="modern", exprs=[(1, "happy")])], acts=[("m", "shrug", 1.2, 1.0), ("t", "cheer", 0.9, 2.6)],
          props=[("scoreboard", "sb", (0, 1.2, 0), "UNITED NATIONS", "FIFA", 193, 211, 0.15), ("flagrow", "fr", ROW, -12, 12, 7, 5.0, -3, -2)], still=True, cam=push((0, -4.6, 1.8), (0, -4.0, 1.75), (0, 0.8, 1.2), (0, 0.8, 1.2), lens=32)))
    # 87  "The game that a king tried to ban now belongs to the whole world."
    ww = [N(f"p{j}", (-3.0 + 1.0 * j + (0.5 if j > 2 else 0), 2.2 + 0.4 * (j % 2), 0), -0.08 * (j - 3), 1330 + j, "modern", exprs=[(1, "happy")], tunic=("#c8282a", "#2a5ac8", "#3a9a4a", "#f0c82a", "#f4f4f4", "#8a2a8a")[j % 6]) for j in range(6)]
    put(87, S(set="modern-stadium", cast=[C("k", "king", (0, 0.2, 0), 0, king="edward", exprs=[(1, "grumpy"), (50, "happy")]), C("m", "main", (-1.4, 0.6, 0), 0.25, era="modern", exprs=[(1, "happy")]), C("t", "two", (1.4, 0.6, 0), -0.25, era="modern", exprs=[(1, "happy")])] + ww,
              acts=[("k", "cheer", 2.0, 4.0, False), ("m", "cheer", 0.5, 4.0), ("t", "cheer", 0.7, 4.0)] + [(f"p{j}", "cheer", 0.2 + 0.12 * j, 4.0) for j in range(6)],
              props=[("modernball", "mb", (0, -0.9, 0.22), 0.22)] + [("natflag", f"n{j}", f"p{j}", "hand1", ROW[j], 0) for j in (0, 5)], still=True,
              cam=keys([(0, (0, -4.4, 1.5), (0, 0.8, 1.1)), (2.0, (0, -5.4, 1.9), (0, 1.0, 1.2)), (4.3, (0, -15, 9), (0, 2, 1.0))], lens=31)))
