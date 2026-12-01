"""Round C (England and the rules, 1800s-1891): every sentence of scenes 44-71 is shown."""
import math
from shots import C, push, orbit, keys, S
from shots_a import N
from shots_b import run

PI = math.pi
R, L = PI / 2, -PI / 2          # facing right / left
SCH, FRO, CRI, TAV, OFF, STR = "school-field-1840s", "frosty-field", "cricket-ground-1872", "tavern-interior", "solicitor-office", "victorian-street-night"


def P(id, loc, rz, seed, shirt, cap=None, exprs=None, **kw):
    """A player of the 1800s: jersey in the team colour, white trousers, cap."""
    return N(id, loc, rz, seed, "cricket", exprs=exprs, tunic=shirt, sleeve=shirt, hatcolor=cap or shirt, **kw)


def line(prefix, n, x, y, dx, dy, rz, seed, shirt, cap=None, exprs=None):
    return [P(f"{prefix}{j}", (x + dx * j, y + dy * j, 0), rz, seed + j, shirt, cap, exprs) for j in range(n)]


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

    RED, BLUE = "#b8282a", "#2a4a9a"
    # 44  "... the great English schools. But there was a huge problem. Every school played by its own rules."
    put(44, old(44, dur=4.5),
        S(set=SCH, dur=2.1, cast=[P("a", (-1.0, 0.6, 0), R - 0.7, 900, RED, exprs=[(1, "happy"), (14, "angry")]), P("b", (1.0, 0.6, 0), L + 0.7, 901, BLUE, exprs=[(1, "happy"), (14, "angry")]),
                                  P("a2", (-2.2, 1.6, 0), R - 0.8, 902, RED, exprs=[(1, "angry")]), P("b2", (2.2, 1.6, 0), L + 0.8, 903, BLUE, exprs=[(1, "angry")])],
          acts=[("a", "walk", 0.0, 0.8, (-0.6, 0.5)), ("b", "walk", 0.0, 0.8, (0.6, 0.5)), ("a", "angry", 1.0, 2.2), ("b", "point", 0.95, 0.9, -1)],
          props=[("leatherball_still", "ball", (0, -0.3, 0.13))], still=True, cam=push((0, -3.8, 1.5), (0, -3.0, 1.45), (0, 0.7, 0.95), (0, 0.7, 0.95), lens=34)),
        S(set=SCH, cast=[P("a", (-1.2, 0.3, 0), 0.35, 900, RED, exprs=[(1, "smug")]), P("b", (1.2, 0.3, 0), -0.35, 901, BLUE, exprs=[(1, "smug")]), P("c", (0, 1.0, 0), 0, 904, "#3a7a3a", exprs=[(1, "happy")]),
                         P("a2", (-2.5, 1.6, 0), 0.3, 902, RED), P("b2", (2.5, 1.6, 0), -0.3, 903, BLUE)],
          acts=[("a", "holdup", 0.05, 1), ("b", "holdup", 0.3, -1), ("c", "holdup", 0.55, 1), ("a", "nod", 1.0), ("b", "talk", 0.8, 2.6, False)],
          props=[("rulebook", "r1", "a", "hand1", RED, "RULES"), ("rulebook", "r2", "b", "hand0", BLUE, "RULES"), ("rulebook", "r3", "c", "hand1", "#3a7a3a", "RULES")], still=True,
          cam=push((0, -3.9, 1.5), (0, -3.3, 1.45), (0, 0.5, 0.95), (0, 0.5, 0.95), lens=34)))
    # 47  "the first half of the match was basically an argument about the rules"
    put(47, S(set=SCH, dur=3.0, cast=line("a", 4, -4.6, 0.2, 0.15, 0.75, R, 910, RED, exprs=[(1, "happy")]) + line("b", 4, 4.6, 0.3, -0.15, 0.75, L, 920, BLUE, exprs=[(1, "happy")]),
              acts=[("a%d" % j, "walk", 0.1, 2.0, (-1.0 - 0.15 * j, 0.2 + 0.75 * j)) for j in range(4)] + [("b%d" % j, "walk", 0.1, 2.0, (1.0 + 0.15 * j, 0.3 + 0.75 * j)) for j in range(4)],
              props=[("leatherball_still", "ball", (0, 0.2, 0.13))], still=True, cam=push((0, -6.0, 2.2), (0, -4.8, 1.8), (0, 1.0, 0.8), (0, 1.0, 0.8), lens=32)),
        dict(old(47), props=list(by[47]["props"]) + [("rulebook", "r1", "m", "hand0", RED, "RULES"), ("rulebook", "r2", "t", "hand1", BLUE, "RULES")],
             acts=[("m", "holdup", 0.05, -1), ("t", "holdup", 0.2, 1), ("m", "talk", 0.3, 1.8, False), ("t", "talk", 1.9, 4.0, False), ("m", "point", 0.5, 0.9, 1), ("t", "point", 2.0, 0.9, -1)], still=True,
             cam=push((0.3, -3.4, 1.4), (0.0, -2.8, 1.35), (0, 0, 0.95), (0, 0, 0.95), lens=34)))
    # 48  Rugby School
    by[48]["props"] = list(by[48]["props"]) + [("sign", "rs", "RUGBY SCHOOL", (1.2, 7.5, 0), 0, 0.5, 2.3)]
    by[48]["cast"] = list(by[48]["cast"]) + [P("o2", (2.0, 3.4, 0), -0.4, 452, "#f2efe6", exprs=[(1, "surprised")]), P("o3", (-3.2, 2.6, 0), 0.6, 453, "#f2efe6", exprs=[(1, "angry")])]
    by[48]["acts"] = list(by[48]["acts"]) + [("o2", "point", 1.8, 2.2, 1), ("o3", "angry", 2.0, 4.8)]
    # 49  "Historians aren't convinced. But the split between kicking and carrying was real."
    put(49, old(49, dur=2.6),
        S(set=SCH, cast=line("a", 3, -0.6, 0.4, -0.5, 0.9, L, 930, RED, exprs=[(1, "happy")]) + line("b", 3, 0.6, 0.4, 0.5, 0.9, R, 940, BLUE, exprs=[(1, "happy")]),
          acts=[run(f"a{j}", 0.3, 3.4, (-3.8 - 0.5 * j, 0.4 + 0.9 * j)) for j in range(3)] + [run(f"b{j}", 0.3, 3.4, (3.8 + 0.5 * j, 0.4 + 0.9 * j)) for j in range(3)],
          props=[("leatherball_path", "ball", [(0, (-1.5, 0.2, 0.13)), (0.3, (-1.5, 0.2, 0.13)), (3.4, (-4.8, 0.2, 0.13))]), ("ovalball_carry", "oval", "b0", "hand1"),
                 ("sign", "s1", "KICK", (-2.6, 3.8, 0), 0.5, 0.42, 1.8), ("sign", "s2", "CARRY", (2.6, 3.8, 0), 0.9, 0.42, 1.8)], still=True, facing=True,
          cam=push((0, -5.0, 2.0), (0, -6.4, 2.6), (0, 1.0, 0.8), (0, 1.2, 0.8), lens=30)))
    # 50  Cambridge 1848: "... one set of rules for everyone. It helped. A little."
    st = [(-1.9, 1.5, 1.0, "h"), (1.9, 1.5, -1.0, "t"), (-1.35, 2.5, 0.4, "p"), (1.35, 2.5, -0.4, "n")]
    put(50, S(set="cambridge-room", dur=5.8, cast=[C("m", "main", (-0.45, 2.3, 0), 0.1, era="victorian"), C("t", "two", (0.5, 2.35, 0), -0.1, era="victorian")] +
              [N(f"s{j}", (x, y, 0), rz, 950 + j, "victorian", exprs=[(1, "happy" if j % 2 else "neutral")], hat=None) for j, (x, y, rz, q) in enumerate(st)],
              acts=[("m", "write", 0.4, 5.2), ("t", "talk", 0.8, 2.6), ("s0", "point", 1.2, 1.4, 1), ("s1", "talk", 2.4, 4.4), ("s2", "nod", 1.8), ("s3", "point", 3.6, 1.4, -1)],
              props=[("hud", "yr", "1848", 0.3, 2.4, 0.5, (0, 1.2))], still=True, cam=push((0.2, -2.6, 2.1), (0.1, -1.8, 1.95), (0, 1.9, 1.0), (0, 1.9, 1.0), lens=33)),
        S(set=SCH, dur=1.5, cast=[P("a", (-1.35, 0.7, 0), R - 0.8, 900, RED, exprs=[(1, "happy")]), P("b", (1.35, 0.7, 0), L + 0.8, 901, BLUE, exprs=[(1, "happy")])], acts=[("a", "nod", 0.1), ("b", "nod", 0.4)],
          props=[("noticeboard", "nb", (0, 1.3, 0), "RULES", 0)], still=True, cam=push((0, -2.9, 1.4), (0, -2.5, 1.4), (0, 1.0, 1.0), (0, 1.0, 1.0), lens=35)),
        S(set=SCH, cast=[P("a", (-1.35, 0.7, 0), 0.4, 900, RED, exprs=[(1, "surprised")]), P("b", (1.0, 0.1, 0), R, 901, BLUE, exprs=[(1, "happy")])], acts=[run("b", 0.05, 1.9, (4.2, -0.2)), ("a", "shrug", 0.4, 1.0)],
          props=[("noticeboard", "nb", (0, 1.3, 0), "RULES", 0), ("leatherball_carry", "ball", "b", "hand1")], still=True, cam=push((0.2, -3.4, 1.4), (0.5, -3.4, 1.4), (0.2, 1.0, 0.95), (0.6, 1.0, 0.95), lens=33)))
    # 51  "in 1857, a group of cricket players in Sheffield wanted something to keep them fit through the winter"
    put(51, S(set=FRO, dur=3.8, cast=[C("m", "main", (-1.0, 0.4, 0), 0.3, era="cricket", exprs=[(1, "grumpy")]), C("t", "two", (0.9, 0.6, 0), -0.3, era="cricket", exprs=[(1, "grumpy")]),
                                      N("c1", (-2.2, 1.5, 0), 0.4, 960, "cricket", exprs=[(1, "grumpy")]), N("c2", (2.1, 1.6, 0), -0.4, 961, "cricket", exprs=[(1, "sad")])],
              acts=[("m", "shrug", 1.2, 1.0), ("t", "glance", 0.6, 0.5), ("c1", "nod", 1.4), ("t", "talk", 2.0, 3.6, False)],
              props=[("wickets", "wk", 0, 1.4), ("bat", "b1", "m", "hand1"), ("bat", "b2", "t", "hand1"), ("bat", "b3", "c1", "hand0"), ("sign", "sf", "SHEFFIELD 1857", (0, 4.4, 0), 0, 0.42, 2.15)], still=True,
              cam=push((0, -5.0, 1.8), (0, -4.0, 1.6), (0, 0.8, 0.95), (0, 0.8, 0.95), lens=33)),
        S(set=FRO, cast=[C("m", "main", (-1.8, 0.4, 0), R, era="cricket", exprs=[(1, "happy")]), C("t", "two", (1.7, 0.8, 0), L, era="cricket", exprs=[(1, "happy")])],
          acts=[run("m", 0.1, 1.2, (-0.4, 0.4)), ("m", "kick", 1.7), ("t", "kick", 2.9, 0), ("t", "turn", 0.1, L + 0.5), ("m", "cheer", 3.3, 4.4)],
          props=[("leatherball_path", "ball", [(0, (0.0, 0.1, 0.13)), (1.7, (0.0, 0.1, 0.13)), (2.9, (1.4, 0.5, 0.13)), (4.2, (-1.2, -1.2, 0.13))]), ("wickets", "wk", 2.6, 2.6)], still=True,
          cam=push((0, -4.6, 1.6), (0, -4.0, 1.5), (0, 0.6, 0.85), (0, 0.6, 0.85), lens=33)))
    # 52  "So they founded Sheffield Football Club, recognised by FIFA as the oldest football club in the world."
    put(52, S(set="cambridge-room", dur=2.7, cast=[C("m", "main", (0, 2.3, 0), 0.0, era="cricket", exprs=[(1, "happy")]), C("t", "two", (0.95, 2.3, 0), -0.2, era="cricket", exprs=[(1, "happy")]), N("c1", (-1.0, 2.4, 0), 0.2, 960, "cricket", exprs=[(1, "happy")])],
              acts=[("m", "write", 0.2, 2.2), ("t", "point", 0.5, 1.2, -1, -0.2), ("c1", "nod", 0.8)],
              props=[("minutebook", "mb", 0.1, 1.35, 0.82)], still=True, cam=push((0.2, -1.4, 1.9), (0.1, -0.8, 1.75), (0, 1.9, 1.0), (0, 1.9, 1.0), lens=35)),
        S(set=FRO, cast=[P(f"p{j}", (-3.0 + 1.0 * j + (0.5 if j > 2 else -0.0), 1.1 + 0.25 * (j % 2), 0), 0.0, 970 + j, "#8a1a2a", "#1d1d22", exprs=[(1, "happy")]) for j in range(0)] +
          [P(f"p{j}", ((-2.9, -1.75, 1.75, 2.9)[j], 0.9 + 0.2 * (j % 2), 0), (0.3, 0.2, -0.2, -0.3)[j], 970 + j, "#8a1a2a", "#1d1d22", exprs=[(1, "happy")]) for j in range(4)],
          acts=[(f"p{j}", "cheer", 0.5 + 0.15 * j, 3.4) for j in range(4)], props=[("plaque", "pl", ["SHEFFIELD F.C.", "EST. 1857", "OLDEST CLUB", "IN THE WORLD"], (0, 1.2, 0), 2.1, 0.25), ("leatherball_still", "ball", (0.9, 0.2, 0.13))], still=True,
          cam=push((0, -5.4, 1.7), (0, -4.6, 1.6), (0, 1.0, 1.25), (0, 1.0, 1.25), lens=33)))
    # 53  "They needed someone to play against. So in 1860, they played Hallam, and that fixture is still played today."
    MAR, HAL = "#8a1a2a", "#2a5ac8"
    put(53, S(set=FRO, dur=2.9, cast=[C("m", "main", (-0.7, 0.3, 0), 0.2, era="cricket", exprs=[(1, "neutral")]), C("t", "two", (0.8, 0.5, 0), -0.2, era="cricket", exprs=[(1, "surprised")])],
              acts=[("m", "glance", 0.1, 0.6), ("m", "glance", 1.5, -0.6), ("t", "glance", 0.4, -0.6), ("t", "shrug", 1.5, 1.0)], props=[("leatherball_still", "ball", (0.1, -0.4, 0.13))], still=True,
              cam=push((0, -3.4, 1.5), (0, -5.4, 2.6), (0, 0.6, 0.9), (0, 1.2, 0.8), lens=32)),
        S(set=FRO, dur=3.0, cast=line("a", 3, -1.2, 0.4, -0.9, 1.0, R, 970, MAR, "#1d1d22", [(1, "angry")]) + line("b", 3, 1.3, 0.2, 0.8, 1.1, L, 980, HAL, None, [(1, "angry")]),
          acts=[("a0", "kick", 0.7), ("b0", "kick", 1.6, 0), ("a1", "kick", 2.5), ("a2", "walk", 0.2, 1.8, (-0.6, 3.0), True), ("b2", "walk", 0.4, 2.0, (0.6, 2.8), True), ("b1", "walk", 0.3, 1.6, (1.0, 1.9), True)],
          props=[("goal", "g", (0, 7.0, 0), "tape"), ("leatherball_path", "ball", [(0, (-0.8, 0.2, 0.13)), (0.7, (-0.8, 0.2, 0.13)), (1.6, (0.9, 0.0, 0.13)), (2.5, (-1.7, 1.2, 0.13)), (3.0, (-0.6, 1.2, 0.5))]), ("hud", "yr", "1860", 0.1, 2.4, 0.5, (0, 1.2)),
                 ("sign", "s1", "SHEFFIELD", (-2.8, 4.6, 0), 0, 0.34, 2.1), ("sign", "s2", "HALLAM", (2.8, 4.6, 0), 0, 0.34, 2.1)], still=True, facing=True,
          cam=push((-0.8, -5.0, 1.9), (0.4, -4.6, 1.8), (0, 0.8, 0.85), (0, 0.8, 0.85), lens=32)),
        S(set="ground-today", cast=[N(f"a{j}", (-1.2 - 0.9 * j, 0.6 + 1.2 * j, 0), R, 990 + j, "modern", tunic=MAR, sleeve="skin", exprs=[(1, "happy")]) for j in range(3)] + [N(f"b{j}", (1.4 + 0.8 * j, 0.4 + 1.2 * j, 0), L, 995 + j, "modern", tunic=HAL, sleeve="skin", exprs=[(1, "happy")]) for j in range(3)],
          acts=[run("a0", 0.05, 0.9, (-0.4, 0.6)), ("a0", "kick", 1.3), run("b1", 0.1, 1.6, (0.8, 2.0)), run("a1", 0.1, 1.8, (-0.6, 2.6)), run("b2", 0.2, 1.8, (1.6, 3.4)), ("b0", "kick", 2.2, 0)],
          props=[("leatherball_path", "ball", [(0, (0.0, 0.3, 0.13)), (1.3, (0.0, 0.3, 0.13)), (2.2, (1.1, 0.2, 0.13)), (2.9, (-1.4, -0.9, 0.13))])], still=True, facing=True,
          cam=push((0.6, -5.2, 2.1), (0.0, -4.6, 1.9), (0, 1.2, 0.95), (0, 1.2, 0.95), lens=30)))
    # 56  Morley: rules, "just like cricket had"
    put(54, S(set=FRO, cast=[C("m", "main", (-0.8, 0.4, 0), 0.2, era="cricket", exprs=[(1, "grumpy"), (100, "smug")]), C("t", "two", (0.9, 0.6, 0), -0.2, era="cricket", exprs=[(1, "grumpy")]), N("c1", (-2.2, 1.5, 0), 0.3, 960, "cricket", exprs=[(1, "grumpy")]), N("c2", (2.2, 1.6, 0), -0.3, 961, "cricket", exprs=[(1, "sad")])],
              acts=[("t", "shrug", 0.5, 1.0), ("c1", "bow", 1.0, 1.6), ("c2", "shrug", 2.4, 1.0), ("m", "nod", 1.6), ("m", "shrug", 3.4, 1.6), ("m", "talk", 3.2, 5.4, False)], props=[("wickets", "wk", 0, 1.4), ("bat", "b1", "m", "hand1"), ("bat", "b2", "t", "hand1")], still=True,
              cam=push((0, -5.2, 1.7), (-0.5, -2.6, 1.35), (0, 0.7, 0.95), (-0.6, 0.5, 1.0), lens=34)))
    put(56, dict(old(56), dur=4.3, acts=[("m", "write", 0.3, 3.6)], still=True),
        S(set=OFF, cast=[C("m", "main", (0, 0.2, 0), 0, era="victorian", exprs=[(1, "happy")])], acts=[("m", "holdup", 0.05, -1), ("m", "talk", 0.2, 2.4, False), ("m", "nod", 1.2)],
          props=[("rulebook", "lb", "m", "hand0", "#3a5a3a", "CRICKET"), ("bat", "bt", "m", "hand1")], still=True, cam=push((0.2, -3.0, 1.5), (0.1, -2.5, 1.4), (0, 0.2, 0.95), (0, 0.2, 0.95), lens=34)))
    # 57  "He wrote to a newspaper, and clubs from around London answered."
    put(57, S(set=OFF, dur=2.3, cast=[C("m", "main", (0, 0.2, 0), 0, era="victorian", exprs=[(1, "happy")])], acts=[("m", "holdup", 0.05, 1), ("m", "nod", 0.8)],
              props=[("newspaper", "np", "m", "hand1", "FOOTBALL RULES?")], still=True, cam=push((0.4, -2.8, 1.4), (0.3, -2.3, 1.35), (0.15, 0.2, 1.0), (0.2, 0.2, 1.0), lens=36)),
        S(set=OFF, cast=[C("m", "main", (-0.5, 2.15, 0), 0.1, era="victorian", exprs=[(1, "surprised"), (45, "happy")]), N("pm", (1.95, 2.0, 0), -0.9, 1000, "victorian", tunic="#8a2a24", hat="cap", hatcolor="#8a2a24")],
          acts=[("pm", "point", 0.1, 1.4, -1, 0.0), ("m", "cheer", 1.2, 2.2, False)], props=[("letters", "lt", 0.0, 1.35, 0.82, 0.1, 16)], still=True,
          cam=push((0.4, -2.0, 2.1), (0.4, -1.5, 2.0), (0.4, 1.8, 1.0), (0.4, 1.8, 1.0), lens=33)))
    # 58  "On the 26th of October, they met at the Freemasons' Tavern in London."
    put(58, S(set=STR, cast=[C("m", "main", (1.6, 3.6, 0), R, era="victorian", exprs=[(1, "happy")]), C("t", "two", (0.2, 2.6, 0), R, era="victorian")] + [N(f"g{j}", (-0.2 - 1.2 * j, 4.2 + 0.7 * (j % 2), 0), R, 1010 + j, "victorian") for j in range(2)],
              acts=[("m", "walk", 0.1, 2.3, (5.0, 6.0)), ("m", "walk", 2.3, 3.8, (7.7, 6.35)), ("t", "walk", 0.2, 3.3, (5.0, 6.0)), ("t", "walk", 3.3, 4.8, (7.4, 5.75)), ("g0", "walk", 0.3, 4.6, (4.6, 6.0)), ("g1", "walk", 0.4, 5.0, (3.2, 5.6))],
              props=[("tavernsign", "ts")], still=True, facing=True, cam=push((-2.6, 0.6, 1.8), (-1.2, 2.0, 1.8), (5.6, 5.8, 1.9), (5.8, 6.0, 1.9), lens=30)))
    # 59  "That night, they founded the Football Association."
    d59 = old(59)
    d59["props"] = list(d59.get("props", [])) + [("minutebook", "mb", -0.5, 1.3, 0.82), ("plaque", "pl", ["THE FOOTBALL", "ASSOCIATION", "1863"], (2.75, 2.1, 0), 1.75, 0.4)]
    d59["cam"] = push((0.8, -3.2, 1.9), (0.8, -2.6, 1.8), (0.8, 2.4, 1.1), (0.8, 2.4, 1.1), lens=31)
    d59["still"] = True
    put(59, d59)
    # 60  "Over six meetings ... The biggest fight was about something called hacking. Kicking your opponent in the leg, on purpose."
    men = [C("m", "main", (-0.9, 2.6, 0), 0.2, era="victorian"), C("t", "two", (0.9, 2.6, 0), -0.2, era="victorian", exprs=[(1, "grumpy")]), N("g1", (0, 2.8, 0), 0, 180, "victorian"), N("g2", (-2.2, 1.7, 0), R - 0.5, 181, "victorian"), N("g3", (2.2, 1.7, 0), L + 0.5, 1020, "victorian")]
    put(60, S(set=TAV, dur=3.6, cast=men, acts=[("m", "talk", 0.1, 1.4), ("g1", "point", 0.4, 1.0, 1), ("t", "shrug", 1.4, 0.8), ("g2", "talk", 1.4, 2.6), ("g3", "point", 2.0, 1.0, -1), ("m", "nod", 2.4)],
              props=[("years", "mt", ["Meeting 1", "Meeting 2", "Meeting 3", "Meeting 4", "Meeting 5", "Meeting 6"], 0.15, 0.55, 0.45), ("letters", "pp", 0.2, 1.45, 0.82, 0.2, 18)], still=True,
              cam=orbit((0, 2.0, 1.0), 4.4, 1.7, -0.35, 0.35, lens=32)),
        S(set=TAV, dur=3.0, cast=[N("g2", (-1.0, 0.4, 0), R - 0.5, 181, "victorian", exprs=[(1, "angry")]), N("g4", (-2.0, 1.1, 0), R - 0.5, 1021, "victorian", exprs=[(1, "angry")]), C("t", "two", (1.0, 0.4, 0), L + 0.5, era="victorian", exprs=[(1, "angry")]), N("g3", (2.0, 1.1, 0), L + 0.5, 1020, "victorian", exprs=[(1, "angry")])],
          acts=[("g2", "point", 0.1, 0.9, 1), ("t", "point", 1.1, 0.9, -1), ("g4", "angry", 0.4, 2.6), ("g3", "angry", 0.6, 2.8), ("g2", "talk", 0.1, 1.3, False), ("t", "talk", 1.3, 2.8, False)], props=[("hud", "hk", "HACKING", 1.2, 2.9, 0.5, (0, 1.2))], still=True,
          cam=push((0, -4.0, 1.7), (0, -3.5, 1.65), (0, 0.6, 1.15), (0, 0.6, 1.15), lens=33)),
        S(set=TAV, cast=[C("t", "two", (0.34, 0.2, 0), -1.1, era="victorian", exprs=[(1, "smug")]), N("g2", (-0.36, -0.14, 0), R - 0.55, 181, "victorian", exprs=[(1, "neutral"), (36, "surprised")])],
          acts=[("t", "kick", 1.15, 0, 1.45), ("g2", "jump", 1.3, 0.3), ("g2", "hidefoot", 2.0, 3.6, 1)], still=True, facing=True, cam=push((0.1, -3.6, 0.9), (0.05, -3.1, 1.0), (0, 0.1, 0.85), (0, 0.1, 0.9), lens=34)))
    # 61  Blackheath
    by[61]["props"] = list(by[61].get("props", [])) + [("sign", "bh", "BLACKHEATH", (2.0, 0.95, 0), 0.25, 0.24, 2.0)]
    by[61]["cam"] = push((0.7, -3.9, 1.6), (0.65, -3.4, 1.5), (0.65, 0.4, 1.2), (0.65, 0.4, 1.2), lens=33)
    # 62  "They lost. On the 8th of December 1863, thirteen laws were approved. No hacking. No running with the ball."
    vot = [C("m", "main", (-2.3, 0.3, 0), 0.2, era="victorian", exprs=[(1, "happy")])] + [N(f"g{j}", (-1.1 + 1.2 * j, 0.3, 0), 0, (180, 1020, 181)[j], "victorian", exprs=[(1, "happy")]) for j in range(3)]
    put(62, S(set=TAV, dur=2.2, cast=vot + [C("t", "two", (2.75, 0.2, 0), -0.4, era="victorian", exprs=[(1, "sad")])], acts=[("m", "holdup", 0.05, 1)] + [(f"g{j}", "holdup", 0.12 + 0.1 * j, 1) for j in range(3)] + [("t", "bow", 0.6, 1.2)], props=[("rulebook", "v%s" % q, q, "hand1", "#2a6a3a", "BAN IT") for q in ("m", "g0", "g1", "g2")], still=True,
              cam=push((0.2, -5.4, 1.8), (0.2, -5.0, 1.7), (0.2, 0.3, 1.05), (0.2, 0.3, 1.05), lens=32)),
        S(set=TAV, dur=4.4, cast=[C("m", "main", (0, 0.4, 0), 0, era="victorian", exprs=[(1, "happy")]), N("g0", (-1.35, 0.6, 0), 0.4, 180, "victorian", exprs=[(1, "happy")]), N("g1", (1.35, 0.6, 0), -0.4, 1020, "victorian", exprs=[(1, "happy")])],
          acts=[("m", "holdup", 0.1, 1), ("m", "talk", 0.2, 4.4, False), ("g0", "cheer", 2.8, 4.6, False), ("g1", "cheer", 3.0, 4.6, False), ("g0", "nod", 1.0)],
          props=[("scroll_open_hand", "laws", "m", "hand1"), ("hud", "dt", "8 December 1863", 0.3, 2.5, 0.42, (0, 1.2)), ("hud", "th", "13 LAWS", 2.7, 4.6, 0.6, (0, 1.2))], still=True,
          cam=push((0.2, -4.0, 1.7), (0.1, -3.4, 1.6), (0, 0.4, 1.2), (0, 0.4, 1.2), lens=33)),
        S(set=FRO, dur=1.5, cast=[P("a", (-1.3, 0.2, 0), R - 0.4, 970, MAR, "#1d1d22", exprs=[(1, "angry")]), P("b", (1.2, 0.2, 0), L + 0.5, 980, HAL, exprs=[(1, "happy")]), N("r", (0, 0.9, 0), 0, 1030, "victorian", exprs=[(1, "angry")])],
          acts=[("r", "holdup", -0.2, 1), ("a", "kick", 0.6), ("r", "talk", 0.1, 1.1, False)], props=[("sign", "nh", "NO HACKING", (0, 1.5, 0), 0, 0.36, 2.5)], still=True, cam=push((0, -4.2, 1.6), (0, -3.9, 1.6), (0, 0.6, 1.4), (0, 0.6, 1.4), lens=32)),
        S(set=FRO, cast=[P("a", (-2.6, 0.2, 0), R, 970, MAR, "#1d1d22", exprs=[(1, "happy"), (34, "surprised")]), N("r", (0.6, 0.6, 0), -0.5, 1030, "victorian", exprs=[(1, "angry")])],
          acts=[run("a", 0.0, 0.95, (-0.8, 0.1)), ("a", "turn", 1.0, 0.5), ("r", "point", 0.4, 1.6, -1), ("r", "talk", 0.2, 2.2, False)], props=[("leatherball_carry", "ball", "a", "hand1"), ("sign", "nr", "NO RUNNING\nWITH THE BALL", (2.3, 1.2, 0), 0, 0.27, 1.8)], still=True,
          cam=push((0.8, -4.6, 1.6), (0.8, -4.2, 1.6), (0.8, 0.5, 1.2), (0.8, 0.5, 1.2), lens=32)))
    # 63  "Blackheath walked out to keep playing their way."
    put(63, S(set=STR, cast=[C("t", "two", (6.4, 6.0, 0), L, era="victorian", exprs=[(1, "angry")])] + [N(f"g{j}", (7.1 + 0.5 * j, 6.0, 0), L, 1040 + j, "victorian", exprs=[(1, "angry")]) for j in range(2)],
              acts=[("t", "walk", 0.0, 0.9, (4.9, 6.0)), ("t", "walk", 0.9, 3.3, (1.4, 2.8)), ("g0", "walk", 0.3, 1.6, (4.9, 6.0)), ("g0", "walk", 1.6, 3.4, (2.2, 5.4)), ("g1", "walk", 1.0, 2.5, (4.9, 6.0)), ("g1", "walk", 2.5, 3.4, (3.9, 7.0))], props=[("tavernsign", "ts"), ("ovalball_carry", "ov", "t", "hand1")], still=True, facing=True,
              cam=push((-1.6, 0.4, 1.7), (-1.4, 0.0, 1.6), (4.6, 5.2, 1.5), (3.4, 4.2, 1.3), lens=30)))
    # 64  "And that's the moment football and rugby officially went their separate ways."
    put(64, S(set=SCH, cast=[C("m", "main", (-0.7, 0.2, 0), 0.4, era="victorian", exprs=[(1, "happy")]), C("t", "two", (0.7, 0.2, 0), -0.4, era="victorian", exprs=[(1, "grumpy")])] + line("a", 2, -1.2, 1.5, -0.7, 0.8, L, 930, "#f2efe6", RED) + line("b", 2, 1.2, 1.5, 0.7, 0.8, R, 940, "#26262e", BLUE),
              acts=[("m", "glance", 0.2, 0.4), ("m", "turn", 1.5, L), ("t", "turn", 1.5, R), ("m", "walk", 2.0, 5.0, (-4.2, 0.4)), ("t", "walk", 2.0, 5.0, (4.2, 0.4))] + [("a%d" % j, "walk", 2.2, 5.1, (-4.4 - 0.7 * j, 1.5 + 0.8 * j)) for j in range(2)] + [("b%d" % j, "walk", 2.2, 5.1, (4.4 + 0.7 * j, 1.5 + 0.8 * j)) for j in range(2)],
              props=[("sign", "s1", "FOOTBALL", (-2.5, 3.6, 0), 0.4, 0.46, 2.3), ("sign", "s2", "RUGBY", (2.5, 3.6, 0), 0.7, 0.46, 2.3), ("leatherball_carry", "ball", "m", "hand1"), ("ovalball_carry", "ov", "t", "hand1")], still=True, facing=True,
              cam=push((0, -5.2, 2.0), (0, -6.8, 2.6), (0, 0.8, 1.1), (0, 1.2, 1.0), lens=31)))
    # 65  the first match, nil nil
    put(65, S(set=FRO, dur=4.8, cast=[C("m", "main", (-1.3, 0.2, 0), R, era="cricket", exprs=[(1, "happy")]), C("t", "two", (1.4, 0.4, 0), L, era="winter", exprs=[(1, "angry")])] + line("a", 2, -1.6, 2.0, -1.0, 1.0, R, 930, "#f2efe6", RED) + line("b", 2, 1.7, 2.0, 1.0, 1.0, L, 940, "#4a4a8a"),
              acts=[("m", "kick", 0.8), ("t", "kick", 2.0, 0), ("m", "kick", 3.2), run("a0", 0.3, 2.2, (-0.6, 3.2)), run("b0", 0.4, 2.4, (0.7, 3.0)), run("a1", 2.4, 4.4, (-1.0, 2.0)), run("b1", 2.2, 4.2, (1.2, 4.2))],
              props=[("goal", "g", (0, 7.6, 0), "tape"), ("leatherball_path", "ball", [(0, (-0.9, 0.0, 0.13)), (0.8, (-0.9, 0.0, 0.13)), (2.0, (1.0, 0.2, 0.13)), (3.2, (-0.9, 0.0, 0.13)), (4.4, (3.2, 2.0, 0.13))])], still=True, facing=True,
              cam=push((0.6, -5.0, 1.9), (-0.4, -4.4, 1.7), (0, 1.2, 0.9), (0, 1.0, 0.9), lens=31)),
        S(set=FRO, cast=[C("m", "main", (-2.1, 0.6, 0), 0.4, era="cricket", exprs=[(1, "grumpy")]), C("t", "two", (2.1, 0.6, 0), -0.4, era="winter", exprs=[(1, "grumpy")])],
          acts=[("m", "shrug", 0.5, 0.9), ("t", "shrug", 0.9, 0.9)], props=[("scoreboard", "sb", (0, 1.2, 0), "HOME", "AWAY", 0, 0, None), ("leatherball_still", "ball", (0, 0.2, 0.13))], still=True,
          cam=push((0, -4.4, 1.6), (0, -3.8, 1.55), (0, 0.8, 1.15), (0, 0.8, 1.15), lens=34)))
    # 66  "From there, football grew up fast. In 1872, the first FA Cup final ... The Wanderers beat the Royal Engineers, one nil."
    WAN, ENG = "#c86a1a", "#1d3a8a"
    put(66, S(set=FRO, dur=1.3, cast=line("a", 2, -0.8, 0.4, -1.1, 0.9, R, 930, "#f2efe6", RED) + line("b", 2, 0.9, 0.4, 1.1, 0.9, L, 940, "#4a4a8a"), acts=[("a0", "kick", 0.6)],
              props=[("leatherball_path", "ball", [(0, (-0.4, 0.2, 0.13)), (0.6, (-0.4, 0.2, 0.13)), (1.3, (0.35, 0.2, 0.13))])], still=True, facing=True, cam=push((0, -4.0, 1.5), (0, -4.6, 1.8), (0, 0.8, 0.8), (0, 0.8, 0.8), lens=32)),
        S(set=CRI, dur=1.5, cast=[], cam=push((-8, -8, 4.5), (4, -8, 7.5), (0, 10, 1), (0, 10, 1), lens=28)),
        S(set=CRI, dur=2.6, cast=line("a", 4, -0.9, 3.4, -0.75, 0.25, 0.25, 1050, WAN, "#4a2a6a", [(1, "happy")]) + line("b", 4, 0.9, 3.4, 0.75, 0.25, -0.25, 1060, ENG, RED, [(1, "happy")]) + [N("ref", (0, 3.2, 0), 0, 1070, "victorian", exprs=[(1, "happy")])],
          acts=[("ref", "holdup", 0.2, 1), ("a0", "cheer", 0.8, 2.6, False), ("b0", "cheer", 1.0, 2.6, False), ("a2", "nod", 0.6), ("b2", "nod", 0.9)], props=[("trophy", "cup", "ref", "hand1"), ("hud", "yr", "1872  FA CUP FINAL", 0.2, 2.5, 0.4, (0, 1.2))], still=True,
          cam=push((0, -3.6, 1.9), (0, -2.9, 1.8), (0, 3.4, 1.1), (0, 3.4, 1.1), lens=31)),
        S(set=CRI, dur=2.6, cast=[C("m", "main", (-0.6, 2.0, 0), PI, era="cricket", exprs=[(1, "happy")]), P("k", (1.4, 8.4, 0), 0.0, 1061, ENG, RED, exprs=[(1, "surprised")]), P("b", (3.2, 5.4, 0), 0.1, 1062, ENG, RED, exprs=[(1, "angry")])],
          acts=[("m", "kick", 0.8), ("k", "jump", 1.2, 0.4), ("m", "cheer", 1.6, 2.6)], props=[("goal", "g", (0, 9.4, 0), "tape"), ("leatherball_path", "ball", [(0, (-0.5, 1.6, 0.13)), (0.8, (-0.5, 1.6, 0.13)), (1.7, (-1.4, 10.6, 1.1)), (2.5, (-1.6, 14, 0.13))])], still=True, facing=True,
          cam=push((1.8, -1.6, 1.7), (1.4, -1.0, 1.7), (-0.3, 5, 1.0), (-0.3, 6, 1.0), lens=32)),
        S(set=CRI, cast=[C("m", "main", (-2.6, 2.6, 0), 0.4, era="cricket", exprs=[(1, "happy")]), P("a1", (-1.85, 3.6, 0), 0.3, 1050, WAN, "#4a2a6a", [(1, "happy")]), P("b0", (2.5, 2.8, 0), -0.4, 1061, ENG, RED, [(1, "sad")]), P("b1", (1.9, 3.7, 0), -0.3, 1062, ENG, RED, [(1, "sad")])],
          acts=[("m", "holdup", 0.05, 1), ("m", "cheer", 0.6, 2.8, False), ("a1", "cheer", 0.3, 2.9), ("b0", "bow", 0.6, 1.2), ("b1", "shrug", 0.5, 1.0)], props=[("trophy", "cup", "m", "hand1"), ("scoreboard", "sb", (0, 3.6, 0), "WANDERERS", "ENGINEERS", 1, 0, 0.2)], still=True,
          cam=push((0, -3.4, 1.8), (0, -2.8, 1.75), (0, 3.0, 1.2), (0, 3.0, 1.2), lens=31)))
    # 67  Scotland v England 1872: "Four thousand fans watched. The final score?"
    SCO, EN2 = "#1d2a6a", "#f6f4ee"
    put(67, S(set=CRI, dur=7.0, cast=[C("m", "main", (-1.2, 6, 0), R, era="cricket", exprs=[(1, "happy")]), P("s", (1.2, 6.2, 0), L, 1080, SCO, RED, exprs=[(1, "angry")])] + line("a", 3, -1.8, 7.4, -0.9, 1.0, R, 1090, EN2, BLUE) + line("b", 3, 1.8, 7.4, 0.9, 1.0, L, 1080 + 5, SCO, RED),
              acts=[("m", "kick", 1.6), ("s", "kick", 2.8, 0), ("m", "kick", 4.0), ("s", "jump", 4.6, 0.3), run("a0", 0.3, 2.2, (-0.5, 8.4)), run("b0", 0.6, 2.4, (0.6, 8.0)), run("a1", 2.4, 4.4, (-1.2, 9.4)), run("b1", 2.6, 4.6, (1.4, 9.6))],
              props=[("leatherball_path", "ball", [(0, (-0.8, 5.8, 0.13)), (1.6, (-0.8, 5.8, 0.13)), (2.8, (0.8, 6.0, 0.13)), (4.0, (-0.8, 5.8, 0.13)), (5.2, (4.0, 8.0, 0.13))]), ("saltire", "sal", (-4.6, 12.2, 2.4), 1.8, 1.2), ("hud", "t", "SCOTLAND - ENGLAND", 2.6, 5.2, 0.4, (0, 1.2)),
                     ("goal", "g", (0, 14.5, 0), "tape")], still=True, facing=True,
              cam=keys([(0, (-16, -14, 10), (0, 7, 1)), (2.4, (-1.6, 0.6, 2.2), (0, 6.6, 0.9)), (7.0, (1.4, 0.8, 1.9), (0, 6.8, 0.9))], lens=32)),
        S(set=CRI, dur=2.1, cast=[N(f"f{j}", (-3.6 + 0.8 * j, 4.4 + 0.5 * (j % 3), 0), 0.0, 1100 + j, "victorian", exprs=[(1, "happy")]) for j in range(10)], acts=[(f"f{j}", "cheer", 0.05 + 0.07 * j, 2.4) for j in range(10)],
          props=[("hud", "n", "4,000 fans", 0.2, 2.0, 0.5, (0, 1.2))], still=True, cam=push((-1.6, -1.8, 1.8), (1.6, -1.8, 1.8), (-0.8, 5, 1.0), (0.8, 5, 1.0), lens=30)),
        S(set=CRI, cast=[N("sc", (2.2, 3.0, 0), -0.3, 1110, "victorian", exprs=[(1, "smug")]), C("m", "main", (-2.2, 3.0, 0), 0.4, era="cricket", exprs=[(1, "surprised")])], acts=[("sc", "point", 0.2, 1.4, -1, 0.5), ("m", "glance", 0.2, -0.5)],
          props=[("scoreboard", "sb", (0, 3.6, 0), "SCOTLAND", "ENGLAND", "", "", None)], still=True, cam=push((0, -2.7, 1.7), (0, -2.3, 1.7), (0, 3.2, 1.3), (0, 3.2, 1.3), lens=32)))
    # 68  "Nil nil. Some traditions start early."
    put(68, S(set=CRI, dur=1.8, cast=[N("sc", (2.2, 3.0, 0), -0.3, 1110, "victorian", exprs=[(1, "smug")]), C("m", "main", (-2.2, 3.0, 0), 0.4, era="cricket", exprs=[(1, "surprised"), (26, "grumpy")])], acts=[("sc", "holdup", 0.0, -1), ("m", "shrug", 0.8, 0.7)],
              props=[("scoreboard", "sb", (0, 3.6, 0), "SCOTLAND", "ENGLAND", 0, 0, 0.15)], still=True, cam=push((0, -2.3, 1.7), (0, -2.0, 1.7), (0, 3.2, 1.3), (0, 3.2, 1.3), lens=32)),
        S(set=CRI, cast=[N(f"f{j}", (-2.4 + 1.2 * j, 4.0 + 0.4 * (j % 2), 0), 0.0, 1120 + j, "victorian", exprs=[(1, ("grumpy", "neutral", "sad", "grumpy", "neutral")[j])]) for j in range(5)] + [P("a", (-0.7, 2.2, 0), R - 0.5, 1090, EN2, BLUE), P("b", (0.7, 2.2, 0), L + 0.5, 1080, SCO, RED)],
          acts=[("a", "point", 0.2, 1.2, 1, 0), ("b", "point", 0.25, 1.2, -1, 0), ("f0", "bow", 0.3, 1.6), ("f2", "shrug", 0.5, 1.2), ("f3", "bow", 1.0, 1.4), ("f1", "glance", 0.6, 0.5), ("f4", "shrug", 1.2, 0.8)], still=True,
          cam=push((0, -3.0, 1.8), (0, -2.4, 1.7), (0, 3.0, 1.05), (0, 3.0, 1.05), lens=32)))
    # 69  "Bit by bit, the game you know appeared. A crossbar instead of a piece of tape."
    d69 = old(69)
    put(69, S(set=SCH, dur=3.9, cast=[C("m", "main", (-1.6, 2.6, 0), 0.5, era="victorian"), P("k", (0.6, 5.4, 0), 0.0, 1130, "#3a7a3a", exprs=[(1, "surprised")])], acts=[("m", "glance", 0.3, -0.5), ("m", "point", 1.0, 2.0, 1, 0.6), ("k", "jump", 2.2, 0.3), ("k", "shrug", 3.0, 0.8)],
              props=[("goal", "g", (0, 6, 0), "tape"), ("sign", "s", "TAPE", (2.6, 4.6, 0), 2.6, 0.36, 1.5)], still=True, cam=push((0.2, -3.6, 1.8), (0.1, -2.8, 1.8), (0.2, 5, 1.3), (0.2, 5, 1.3), lens=31)),
        S(set=SCH, cast=[C("m", "main", (-1.6, 2.6, 0), 0.5, era="victorian", exprs=[(1, "happy")]), P("k", (0.6, 5.4, 0), 0.0, 1130, "#3a7a3a", exprs=[(1, "happy")])], acts=[("k", "cheer", 0.2, 2.0), ("m", "nod", 0.4)],
          props=[("goal", "g", (0, 6, 0), "bar"), ("sign", "s", "CROSSBAR", (2.6, 4.6, 0), 0, 0.36, 1.5)], still=True, cam=push((0.1, -2.8, 1.8), (0.1, -2.4, 1.8), (0.2, 5, 1.3), (0.2, 5, 1.3), lens=31)))
    # 70  "In 1891, nets, invented by an engineer from Liverpool to end arguments about whether the ball went in."
    put(70, S(set=SCH, dur=3.6, cast=[N("e", (-1.3, 2.4, 0), 0.4, 1140, "victorian", exprs=[(1, "happy")], hat="bowler", tunic="#5a4a3a", beard="#5a3a22", facial=None), C("m", "main", (1.3, 2.6, 0), -0.4, era="victorian", exprs=[(1, "surprised")])],
              acts=[("e", "holdup", 0.1, 1), ("e", "talk", 0.4, 3.2, False), ("m", "nod", 1.4)], props=[("goal", "g", (0, 6.5, 0), "net"), ("drawing", "dr", "e", "hand1"), ("hud", "yr", "1891", 0.2, 2.2, 0.5, (0, 1.25))], still=True,
              cam=push((0, -1.9, 1.7), (0, -1.3, 1.65), (0, 3.4, 1.1), (0, 3.4, 1.1), lens=32)),
        S(set=SCH, dur=2.2, cast=[P("a", (-0.8, 2.6, 0), R - 0.5, 1150, RED, exprs=[(1, "angry")]), P("b", (0.8, 2.6, 0), L + 0.5, 1151, BLUE, exprs=[(1, "angry")])], acts=[("a", "talk", 0.05, 1.1, False), ("b", "talk", 1.0, 2.1, False), ("a", "point", 0.1, 0.8, 1, 0.1), ("b", "point", 1.0, 0.8, -1, 0.1)],
          props=[("goal", "g", (0, 6.5, 0), "bar"), ("leatherball_still", "ball", (0.2, 9.0, 0.13)), ("hud", "q", "IN!", 0.1, 1.0, 0.5, (-1.1, 1.15)), ("hud", "q2", "OUT!", 1.0, 2.1, 0.5, (1.1, 1.15))], still=True,
          cam=push((0, -1.4, 1.6), (0, -1.0, 1.55), (0, 3.2, 1.05), (0, 3.2, 1.05), lens=33)),
        S(set=SCH, cast=[C("m", "main", (-0.8, 2.6, 0), PI - 0.2, era="victorian", exprs=[(1, "happy")])], acts=[("m", "kick", 0.55), ("m", "cheer", 1.0, 1.9)],
          props=[("goal", "g", (0, 6.5, 0), "net"), ("leatherball_path", "ball", [(0, (-0.7, 2.2, 0.13)), (0.55, (-0.7, 2.2, 0.13)), (1.05, (0.5, 7.7, 1.0)), (1.5, (0.5, 7.75, 0.13))])], still=True, facing=True,
          cam=push((1.5, -0.6, 1.5), (1.2, 0.0, 1.5), (0, 5, 1.0), (0, 5.4, 1.0), lens=32)))
    # 71  William McCrum and the kick of death
    put(71, S(set=SCH, dur=3.9, cast=[N("k", (-0.2, 2.3, 0), 0.1, 1160, "cricket", tunic="#2a7a4a", sleeve="#2a7a4a", hatcolor="#2a7a4a", facial="handlebar", beard=None, exprs=[(1, "happy")]), P("a", (1.6, 2.9, 0), -0.5, 1150, RED, exprs=[(1, "surprised")])],
              acts=[("k", "holdup", 0.2, 1), ("k", "talk", 0.4, 3.6, False), ("a", "shrug", 1.6, 1.0)], props=[("goal", "g", (0, 6.5, 0), "net"), ("noticeboard", "nb", (-1.9, 3.0, 0), "PENALTY", 0.9), ("rulebook", "pk", "k", "hand1", "#2a7a4a", "IDEA!")], still=True,
              cam=push((-0.2, -1.9, 1.6), (-0.2, -1.4, 1.55), (-0.2, 2.8, 1.05), (-0.2, 2.8, 1.05), lens=33)),
        S(set=SCH, dur=3.3, cast=[C("m", "main", (0.6, -1.4, 0), PI, era="victorian", exprs=[(1, "smug")]), N("k", (0, 5.9, 0), 0.0, 1160, "cricket", tunic="#2a7a4a", sleeve="#2a7a4a", hatcolor="#2a7a4a", facial="handlebar", beard=None, exprs=[(1, "surprised")])],
          acts=[("m", "walk", 0.2, 1.1, (0.2, -0.1)), ("m", "kick", 1.6), ("k", "jump", 1.95, 0.4)], props=[("goal", "g", (0, 6.5, 0), "net"), ("penaltyspot", "ps", 0.2, -0.55 + 0.1), ("leatherball_path", "ball", [(0, (0.1, 0.3, 0.13)), (1.6, (0.1, 0.3, 0.13)), (2.15, (-1.9, 7.5, 1.4)), (2.6, (-1.9, 7.6, 0.13))])], still=True, facing=True,
          cam=push((-2.0, -4.2, 1.7), (-1.7, -3.4, 1.6), (0, 3, 1.0), (-0.1, 3.6, 1.0), lens=32)),
        S(set=SCH, cast=[N("k", (0, 4.6, 0), 0.0, 1160, "cricket", tunic="#2a7a4a", sleeve="#2a7a4a", hatcolor="#2a7a4a", facial="handlebar", beard=None, exprs=[(1, "surprised"), (30, "sad")])], acts=[("k", "glance", 0.2, 0.4), ("k", "ears", 0.9, 2.2)],
          props=[("goal", "g", (0, 6.5, 0), "net"), ("penaltyspot", "ps", 0, 1.6), ("leatherball_still", "ball", (0, 1.6, 0.13)), ("hud", "kd", "THE KICK OF DEATH", 0.2, 2.2, 0.36, (0, 1.25))], still=True, cam=push((0.3, -1.6, 0.9), (0.2, -1.2, 0.95), (0, 4.4, 0.95), (0, 4.4, 0.95), lens=34)))


def round_b_fixes(SHOTS):
    """The weak spots of round B that were listed to the owner."""
    d = SHOTS[25]["segments"][0]
    d["cam"] = push((0, -3.4, 1.7), (0, -2.4, 1.7), (0, 2.2, 0.75), (0, 2.3, 0.9), lens=33)
    s = SHOTS[26]["segments"][0]
    s["cast"] = [dict(c, loc={"v1": (-4.0, 2.4, 0), "v2": (4.0, 3.6, 0), "v3": (-4.0, 4.0, 0)}.get(c["id"], c["loc"])) for c in s["cast"]]
    s["props"] = [("bigphone",) + p[1:] if p[0] == "phone" else p for p in s["props"]]
    a = SHOTS[28]["segments"][0]
    a["dur"] = 1.6
    a["props"] = [("stonering", "ring", 1.4, 1.3, 1.9, 2.27), ("rubberball_path", "ball", [(0, (-0.4, 0.2, 1.5)), (0.45, (-0.6, 1.1, 0.6)), (1.05, (1.4, 1.3, 1.95)), (1.6, (2.3, 2.1, 1.2))])]
    c = SHOTS[30]["segments"][2]
    c["props"] = [p for p in c["props"]] + [("fieldlife", "fl")]
    c["cam"] = keys([(0, (-7.5, -8.0, 4.6), (-7.5, 2.4, 0.4)), (2.0, (-2, -14, 8.0), (-1, 3.0, 0.3)), (4.6, (0, -19.0, 11.0), (0, 4.0, 0.2))], lens=25)
    for g in SHOTS[31]["segments"]:
        if g["set"] == "country":
            g["props"] = g["props"] + [("fieldlife", "fl")]
    m = SHOTS[32]["segments"][0]
    away = [(-3.4, -0.6), (-2.8, 3.8), (3.2, 2.2), (2.6, -0.8), (-3.6, 2.0)]
    m["cast"] = [dict(q, loc=(q["loc"][0], q["loc"][1] * 1.2 + 0.1, 0)) if q["id"][0] in "ab" else q for q in m["cast"]]
    m["acts"] = [x if x[1] != "walk" or x[0][0] not in "ab" else (x[0], "walk", x[2], x[3], (x[4][0], x[4][1] * 1.2 + 0.1), True) for x in m["acts"] if not (x[1] == "angry")]
    m["acts"] += [run(f"a{j}", 3.6 + 0.1 * j, 5.2, (away[j][0] * -0.8, away[j][1] + 0.6)) for j in range(5)] + [run(f"b{j}", 3.4 + 0.1 * j, 5.2, (-away[j][0] * 0.9 + 0.4, 4.4 - 1.1 * j)) for j in range(5)]
    r = SHOTS[34]["segments"][0]
    r["props"] = [("streaks", "rn", 420) if p[0] == "rain" else p for p in r["props"]]
    g = SHOTS[42]["segments"]
    for q in g:
        q["props"] = q["props"] + [("galleryhang", "gh")]
    g[1]["cam"] = push((0.6, -6.6, 2.3), (0.3, -5.6, 2.2), (0, 3.0, 1.35), (0, 3.0, 1.4), lens=32)
