"""Round B (the ancient world, the Middle Ages, Shakespeare): every sentence of scenes 21-43 is shown."""
import math
from shots import C, push, orbit, keys, S
from shots_a import N

PI = math.pi


def run(cid, t0, t1, to):
    return (cid, "walk", t0, t1, to, True)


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

    # 21  episkyros: "Two teams, a line between them, and a lot of shouting."
    L_, R_ = [], []
    for j in range(4):
        L_.append(N(f"a{j}", (-1.3 - 0.75 * (j % 2), -0.6 + j * 1.15, 0), PI / 2 - 0.35, 700 + j, "greek", exprs=[(1, "angry" if j % 2 else "surprised")], tunic="#f4efe4"))
        R_.append(N(f"b{j}", (1.3 + 0.75 * (j % 2), -0.6 + j * 1.15, 0), -PI / 2 + 0.35, 710 + j, "greek", exprs=[(1, "surprised" if j % 2 else "angry")], tunic="#c86a4a"))
    put(21, old(21, dur=4.9),
        S(set="greek-field", cast=L_ + R_, acts=[(c, "talk", 0.1, 3.6) for c in ("a0", "b1", "a3", "b2")] + [("a1", "point", 0.3, 1.0, 1), ("b0", "point", 1.2, 1.0, -1), ("a2", "angry", 0.4, 2.6), ("b3", "angry", 0.9, 3.0), ("b1", "point", 2.4, 1.0, -1)],
          props=[("whiteline", "ln", 0, -3.2, 0, 5.2), ("leatherball_still", "ball", (0, 0.4, 0.13))], still=True,
          cam=push((0, -6.2, 2.4), (0, -5.0, 2.1), (0, 1.0, 0.8), (0, 1.0, 0.9), lens=32)))
    # 22  "But they mostly carried and threw the ball. So that's less football, more rugby."
    put(22, old(22, dur=2.6),
        S(set="greek-field", cast=[N(f"a{j}", (-2.6, -0.1 + j * 0.85, 0), PI / 2, 720 + j, "greek", exprs=[(1, "angry")], tunic="#f4efe4") for j in range(3)] + [N(f"b{j}", (2.6, -0.1 + j * 0.85, 0), -PI / 2, 730 + j, "greek", exprs=[(1, "angry")], tunic="#c86a4a") for j in range(3)],
          acts=[run(f"a{j}", 0.1, 1.3, (-0.82, -0.1 + j * 0.85)) for j in range(3)] + [run(f"b{j}", 0.1, 1.3, (0.82, -0.1 + j * 0.85)) for j in range(3)] + [(f"{q}{j}", "bow", 1.35, 1.6) for q in "ab" for j in range(3)],
          props=[("leatherball_still", "ball", (0, 0.3, 0.13))], still=True, cam=push((0.6, -4.8, 1.8), (0.2, -3.9, 1.5), (0, 0.6, 0.8), (0, 0.6, 0.8), lens=33)))
    # 23  Rome: harpastum
    put(23, dict(old(23), set="roman-forum", cast=[N("r1", (-1.4, 0, 0), PI / 2, 410, "greek", tunic="#a8342a", sleeve="skin"), N("r2", (1.4, 0.3, 0), -PI / 2, 411, "greek", tunic="#a8342a", sleeve="skin"),
                                                   N("r3", (0.2, 1.6, 0), 0.5, 412, "greek", tunic="#f0e6d0", sleeve="skin")]))
    # 24  kemari: "A circle of players, a deerskin ball, and one goal: keep it in the air, together."
    n, cx, cy, Rr = 8, 0.0, 3.2, 2.15
    ring = []
    for j in range(n):
        a = j * 2 * PI / n
        loc = (cx + math.sin(a) * Rr, cy + math.cos(a) * Rr, 0)
        ring.append(C("m", "main", loc, -a, era="heian") if j == 7 else C("t", "two", loc, -a, era="heian") if j == 1 else N(f"k{j}", loc, -a, 740 + j, "heian"))
    ids = [c["id"] for c in ring]
    ring.pop(4)                                   # the gap the camera looks in through
    order, path, acts24 = [7, 2, 6, 1, 5, 0, 3, 7], [(0, (cx, cy, 0.6))], []
    for q, j in enumerate(order):
        a, t = j * 2 * PI / n, 0.7 + q * 1.0
        path += [(t, (cx + math.sin(a) * (Rr - 0.4), cy + math.cos(a) * (Rr - 0.4), 0.25)), (t + 0.5, (cx, cy, 2.6))]
        acts24.append((ids[j], "kick", t, q % 2))
    put(24, S(set="heian-garden", dur=1.9, cast=[C("m", "main", (-0.8, 2.2, 0), 0.6, era="heian")], acts=[("m", "holdup", 0.2, 1)], props=[("deerball_hand", "ball", "m", "hand1")], still=True,
              cam=push((0.2, -1.2, 1.4), (0, -0.6, 1.35), (-0.4, 2.2, 1.0), (-0.4, 2.2, 1.0), lens=36)),
        S(set="heian-garden", cast=ring, acts=acts24, props=[("deerball_path", "ball", path)], still=True, facing=True, cam=orbit((0, 3.3, 0.7), 6.4, 4.4, -0.14, 0.14, lens=32)))
    # 25  "No winners. No losers. Very polite. Very un-football."
    put(25, old(25, dur=3.5),
        S(set="heian-garden", cast=[C("t", "two", (0, 2.0, 0), 0.0, era="modern", exprs=[(1, "surprised")]), N("k0", (-1.6, 2.3, 0), 0.9, 750, "heian", exprs=[(1, "happy")]), N("k1", (1.6, 2.3, 0), -0.9, 751, "heian", exprs=[(1, "happy")])],
          acts=[("k0", "bow", 0.2, 1.4), ("k1", "bow", 0.3, 1.4), ("t", "glance", 0.2, 0.5), ("t", "shrug", 1.0, 1.0)], still=True, cam=push((0, -2.2, 1.5), (0, -1.6, 1.45), (0, 2.1, 1.0), (0, 2.1, 1.0), lens=34)))
    # 26  "It is still performed today at shrines in Japan, in full court costume."
    d26 = old(26)
    d26["cast"] = d26["cast"] + [N("v1", (-3.4, 1.2, 0), 1.9, 760, "modern", tunic="#2a5ac8"), N("v2", (3.9, 4.2, 0), -1.5, 761, "modern", tunic="#e8c83a"), N("v3", (-3.7, 3.0, 0), 1.5, 762, "modern", tunic="#c83a2a")]
    d26["acts"] = d26["acts"] + [("v1", "holdup", 0.3, 1), ("v2", "holdup", 0.6, -1), ("v3", "cheer", 1.0, 5.2, False)]
    d26["props"] = [("deerball_path",) + p[1:] if p[0] == "cujuball_path" else p for p in d26["props"]] + [("torii", "tor", 0, 7.2, 1.0), ("phone", "ph1", "v1", "hand1"), ("phone", "ph2", "v2", "hand0")]
    d26["still"] = d26["facing"] = True
    for j in range(5):                            # the ring looks inwards, at each other
        a = j * 2 * PI / 5
        d26["cast"][j] = dict(d26["cast"][j], loc=(math.sin(a) * 1.75, 3 + math.cos(a) * 1.75, 0), rz=-a)
    d26["acts"] = [(f"k{j}", "kick", 0.7 + 1.0 * q, q % 2) for q, j in enumerate((2, 0, 3, 1, 4))] + [a for a in d26["acts"] if a[0][0] == "v"]
    p26 = [(0, (0, 3, 0.6))]
    for q, j in enumerate((2, 0, 3, 1, 4)):
        a = j * 2 * PI / 5
        p26 += [(0.7 + 1.0 * q, (math.sin(a) * 1.35, 3 + math.cos(a) * 1.35, 0.25)), (1.2 + 1.0 * q, (0, 3, 2.5))]
    d26["props"] = [("deerball_path", "ball", p26)] + [p for p in d26["props"] if not p[0].endswith("_path")]
    d26["cast"][5:] = [N("v1", (-3.6, 1.6, 0), 1.9, 760, "modern", tunic="#2a5ac8"), N("v2", (3.9, 4.2, 0), -1.5, 761, "modern", tunic="#e8c83a"), N("v3", (-3.7, 3.4, 0), 1.5, 762, "modern", tunic="#c83a2a")]
    d26["cam"] = keys([(0, (-0.4, -4.6, 4.8), (0, 3, 0.7)), (5.6, (0.4, -3.8, 4.2), (0, 3, 0.7))], lens=30)
    put(26, d26)
    # 27  "... more than three thousand years ago, with a heavy rubber ball. But they struck it with their hips"
    d27 = old(27)
    d27["props"] = [("rubberball_path",) + p[1:] if p[0] == "leatherball_path" else p for p in d27["props"]]
    put(27, S(set="ballcourt", dur=3.4, cast=[N("p", (0, 1.2, 0), 0.1, 430, "maya", exprs=[(1, "angry")]), N("q", (-1.7, 2.4, 0), 0.7, 431, "maya", exprs=[(1, "happy")]), N("r", (1.7, 2.4, 0), -0.7, 432, "maya", exprs=[(1, "surprised")])],
              acts=[("p", "walk", 0.1, 3.2, (0.1, 0.1)), ("q", "point", 0.6, 1.4, 1), ("r", "shrug", 1.2, 1.2)], props=[("rubberball_carry", "ball", "p", "hand1"), ("hud", "yr", "1400 BC", 0.3, 2.6, 0.42, (0, 1.2))], still=True,
              cam=push((0.4, -3.6, 1.5), (0.2, -3.2, 1.4), (0, 1.2, 0.9), (0, 1.0, 0.9), lens=34)), d27)
    # 28  "Impressive. Painful. Still not football."
    put(28, S(set="ballcourt", dur=1.35, cast=[N("p", (-0.9, 1.4, 0), PI / 2 - 0.7, 433, "maya", exprs=[(1, "angry")])], acts=[("p", "hip", 0.45, 1)], still=True,
              props=[("stonering", "ring", 1.5, 1.0, 1.9), ("rubberball_path", "ball", [(0, (-0.4, 0.2, 1.5)), (0.45, (-0.6, 1.1, 0.6)), (1.0, (1.5, 1.0, 1.95)), (1.35, (2.6, 0.9, 1.2))])],
              cam=push((0.3, -4.2, 1.6), (0.4, -3.8, 1.6), (0.3, 1.2, 1.15), (0.3, 1.2, 1.15), lens=32)),
        S(set="ballcourt", dur=1.25, cast=[N("p", (0, 1.0, 0), 0.2, 433, "maya", exprs=[(1, "angry")])], acts=[("p", "on_hip", 0.0, 1.2, 1), ("p", "shift", 0.0, -1)], still=True, cam=push((0.6, -2.4, 1.2), (0.5, -2.1, 1.2), (0, 1.0, 0.85), (0, 1.0, 0.85), lens=36)),
        S(set="ballcourt", cast=[N("p", (0, 1.0, 0), 0.0, 433, "maya", exprs=[(1, "neutral")])], acts=[("p", "glance", 0.1, 0.45), ("p", "shrug", 0.7, 1.2)], props=[("rubberball_still", "ball", (0.65, 0.5, 0.13))], still=True,
          cam=push((0.3, -2.9, 1.2), (0.1, -2.5, 1.2), (0.1, 1.0, 0.75), (0.1, 1.0, 0.8), lens=35)))
    # 30  "Any number of players. One ball. And almost no rules. The goals could be miles apart..."
    many = [(-2.6, 3.2), (2.6, 3.6), (-2.6, 1.4), (2.6, 1.8), (-2.5, 5.4), (2.5, 5.8), (-2.6, 7.4), (2.6, 7.8)]
    goal = [(-0.9, 2.4), (0.9, 2.6), (-1.4, 1.0), (1.4, 1.2), (-0.4, 3.8), (0.5, 4.0), (-1.2, 5.2), (1.2, 5.4)]
    put(30, S(set="med-london-street", dur=2.3, cast=[N(f"v{j}", (*many[j], 0), PI / 2 if many[j][0] < 0 else -PI / 2, 770 + j, "medieval", exprs=[(1, "happy")]) for j in range(8)],
              acts=[run(f"v{j}", 0.1 + 0.12 * (j % 4), 1.6 + 0.1 * (j % 3), goal[j]) for j in range(8)] + [(f"v{j}", "turn", 1.95, 0.0) for j in range(8)], props=[("leatherball_still", "ball", (0, 0.6, 0.13))], still=True,
              cam=push((0, -5.4, 2.4), (0, -4.6, 2.1), (0, 2.6, 0.8), (0, 2.6, 0.8), lens=32)),
        old(30, dur=3.1),
        S(set="country", cast=[N(f"v{j}", (-7.5 - 1.3 * (j % 3) - 0.4 * (j // 3), 0.6 + 1.3 * (j // 3), 0), PI / 2, 780 + j, "medieval") for j in range(9)],
          acts=[run(f"v{j}", 0.05, 4.4, (3.6 - 1.3 * (j % 3) - 0.4 * (j // 3), 0.6 + 1.3 * (j // 3))) for j in range(9)],
          props=[("leatherball_path", "ball", [(0, (-6.6, 2.4, 0.13)), (2.2, (-0.8, 2.4, 0.13)), (4.4, (5.2, 2.4, 0.13))]), ("sign", "g1", "GOAL", (-12.4, 0.6, 0), 0, 0.5), ("sign", "g2", "GOAL", (12.4, 0.6, 0), 0, 0.5)], still=True,
          cam=keys([(0, (-7.5, -8.0, 4.6), (-7.5, 2.4, 0.4)), (2.0, (-2, -12, 7.6), (-1, 3.0, 0.3)), (4.6, (0.8, -16.0, 10.0), (0.5, 3.6, 0.2))], lens=28)))
    # 31  "Streets, fields, rivers, the market. Your front garden."
    def mobrun(sset, dur, y, seed, cam, extra=(), era="medieval", n_=5):
        return S(set=sset, dur=dur, cast=[N(f"v{j}", (-2.2 - 0.85 * j, y + 0.75 * (j % 2), 0), PI / 2, seed + j, era) for j in range(n_)], acts=[run(f"v{j}", 0.0, dur + 0.2, (1.4 - 0.85 * j, y + 0.75 * (j % 2))) for j in range(n_)],
                 props=[("leatherball_path", "ball", [(0, (-2.6, y + 0.4, 0.13)), (dur + 0.2, (2.2, y + 0.4, 0.13))])] + list(extra), still=True, cam=cam)
    def toward(sset, dur, seed, cam, extra=()):
        return S(set=sset, dur=dur, cast=[N(f"v{j}", (-1.6 + 0.8 * j, 5.2 + 0.7 * (j % 2), 0), 0.0, seed + j, "medieval") for j in range(5)], acts=[run(f"v{j}", 0.0, dur + 0.2, (-1.6 + 0.8 * j, 1.6 + 0.7 * (j % 2))) for j in range(5)],
                 props=[("leatherball_path", "ball", [(0, (0, 4.4, 0.13)), (dur + 0.2, (0, 0.4, 0.13))])] + list(extra), still=True, cam=cam)
    d31 = old(31, dur=1.25, still=True)
    d31["props"] = [("cart", "cart", (1.4, 2.0, 0), 0.15), ("chickens", "chick", (1.8, 0.8, 0), 0.05), ("leatherball_path", "ball", [(0, (0.4, 4.2, 1.6)), (0.3, (1.2, 2.4, 1.2)), (1.1, (2.4, 0.6, 0.13))])]
    d31["acts"] = [a for a in d31["acts"] if a[0] != "t"]
    put(31, toward("med-london-street", 1.0, 790, push((0, -3.6, 1.4), (0, -3.6, 1.3), (0, 3, 0.8), (0, 2.6, 0.8), lens=30)),
        mobrun("med-muddy-field", 0.85, 1.0, 800, push((-1.2, -4.2, 1.6), (0.2, -4.2, 1.5), (-1.4, 2, 0.8), (-0.2, 2, 0.8), lens=30)),
        mobrun("country", 0.85, 1.2, 810, push((-0.6, -4.4, 1.6), (0.4, -4.2, 1.5), (-0.4, 2, 0.6), (0.4, 2, 0.6), lens=30), [("splash", "sp", 0.2, 1.4, 0.1, 0.95)]),
        d31,
        S(set="cottage-garden", cast=[N("o", (-1.6, 2.0, 0), 0.5, 820, "medieval", exprs=[(1, "angry")], tunic="#7a3a4a")] + [N(f"v{j}", (3.4 + 0.8 * j, -1.0 + 0.35 * (j % 2), 0), -PI / 2, 821 + j, "medieval", exprs=[(1, "happy")]) for j in range(3)],
          acts=[("o", "angry", 0.1, 1.4), ("o", "talk", 0.1, 1.5)] + [run(f"v{j}", 0.0, 1.7, (0.2 + 0.8 * j, -1.0 + 0.35 * (j % 2))) for j in range(3)],
          props=[("leatherball_path", "ball", [(0, (1.8, 1.4, 0.13)), (1.6, (-0.2, 0.8, 0.13))])], still=True, cam=push((0.4, -5.2, 1.8), (0.2, -4.8, 1.7), (0.2, 2.2, 0.9), (0.2, 2.2, 0.9), lens=30)))
    # 32  mob football, chaos: two crowds run into each other
    A_ = [N(f"a{j}", (-5.0 - 0.9 * (j % 2), 0.2 + 0.8 * j, 0), PI / 2, 830 + j, "medieval", exprs=[(1, "angry")]) for j in range(5)]
    B_ = [N(f"b{j}", (5.0 + 0.9 * (j % 2), 0.5 + 0.8 * j, 0), -PI / 2, 840 + j, "medieval", exprs=[(1, "angry")]) for j in range(5)]
    put(32, S(set="med-muddy-field", cast=A_ + B_ + [C("m", "main", (-4.2, -0.6, 0), PI / 2, exprs=[(1, "happy")]), C("t", "two", (4.2, -0.3, 0), -PI / 2, exprs=[(1, "surprised")])],
              acts=[run(f"a{j}", 0.1, 1.9, (-0.7 - 1.0 * (j % 2), 0.2 + 0.8 * j)) for j in range(5)] + [run(f"b{j}", 0.1, 1.9, (0.7 + 1.0 * (j % 2), 0.5 + 0.8 * j)) for j in range(5)] +
                   [run("m", 0.1, 1.9, (-0.8, -0.8)), run("t", 0.1, 1.9, (0.8, -0.6))] + [(f"{q}{j}", "jump", 2.3 + 0.17 * j, 0.25) for q in "ab" for j in range(5)] +
                   [(f"{q}{j}", "angry", 3.4, 4.8) for q in "ab" for j in (0, 2, 4)] + [("m", "jump", 2.2, 0.35), ("t", "jump", 2.45, 0.3), ("m", "cheer", 3.4, 4.8, False), ("t", "shrug", 3.5, 1.2)],
              props=[("leatherball_path", "ball", [(0, (0, -1.6, 0.13)), (2.0, (0, -1.6, 0.13)), (2.6, (0.3, 0.4, 2.6)), (3.4, (0.2, -2.2, 0.13))])], still=True,
              cam=push((1.8, -7.6, 4.4), (1.0, -5.8, 3.4), (0, 1.0, 0.6), (0, 0.9, 0.6), lens=32)))
    # 33  Ashbourne today
    put(33, S(set="modern-town", cast=[N(f"v{j}", (-1.9 + 0.95 * (j % 5), 7.2 + 1.0 * (j // 5), 0), 0.0, 850 + j, "modern", tunic=("#2a5ac8", "#c83a2a")[j % 2], exprs=[(1, "happy")]) for j in range(10)],
              acts=[run(f"v{j}", 0.1, 5.8, (-1.9 + 0.95 * (j % 5), -0.2 + 1.0 * (j // 5))) for j in range(10)],
              props=[("leatherball_path", "ball", [(0, (0, 6.0, 0.13)), (5.8, (0, -1.6, 0.13))]), ("sign", "s1", "ASHBOURNE", (-2.6, 1.2, 0.0), 0, 0.3), ("sign", "s2", "GOAL  3 miles", (2.7, 2.4, 0.0), 2.6, 0.28)], still=True,
              cam=keys([(0, (0.6, -6.5, 3.2), (0, 6, 0.9)), (6.0, (-0.2, -5.4, 2.0), (0, 2.4, 0.8))], lens=30)))
    # 34  "Then came April 1314. The merchants of London had had enough ..."
    d34 = old(34)
    d34["props"] = d34["props"] + [("cart", "cart", (1.9, 1.4, 0), 1.6), ("chickens", "chick", (-1.6, 0.6, 0), 1.0)]
    d34["cam"] = push((0, -5.2, 1.8), (0, -4.4, 1.6), (0, 1.5, 0.95), (0, 1.5, 0.95), lens=33)
    d34["acts"] = [("m", "walk", 0.1, 2.0, (-0.5, -0.3)), ("m", "turn", 2.05, 0.1), ("m", "ears", 2.8, 5.4)] + [a for a in d34["acts"] if a[0] != "m"]
    d34["still"] = True
    put(34, S(set="med-london-street", dur=3.0, cast=[C("m", "main", (-2.0, 2.2, 0), PI / 2, exprs=[(1, "neutral")]), C("t", "two", (2.0, 3.0, 0), -PI / 2, exprs=[(1, "neutral")])],
              acts=[("m", "walk", 0.1, 2.6, (0.8, 1.6)), ("t", "walk", 0.1, 2.6, (-0.6, 2.8))], props=[("rain", "rn"), ("petals", "pt"), ("hud", "apr", "April 1314", 0.3, 2.8, 0.5, (0, 1.1))], still=True,
              cam=push((0, -5.2, 2.0), (0, -4.4, 1.8), (0, 2, 1.0), (0, 2, 1.0), lens=32)), d34)
    # 35  "So, in the name of King Edward the Second, football was banned in the city."
    put(35, S(set="med-london-street", cast=[N("y", (0, 1.0, 0), 0.0, 860, "medieval", tunic="#8a1a2a", sleeve="#8a1a2a", trim="#d9a83a", beard="#9a9a9a", hair="#9a9a9a", facial=None, hat="coif", hatcolor="#1d1a1a", exprs=[(1, "angry")]),
                                             N("g", (2.0, 0.4, 0), -0.5, 861, "medieval", tunic="#8a2a24", exprs=[(1, "angry")]), C("m", "main", (-1.9, 0.5, 0), 0.6, exprs=[(1, "surprised")]), C("t", "two", (-2.8, 1.4, 0), 0.7, exprs=[(1, "grumpy")])],
              acts=[("y", "holdup", 0.2, 1), ("y", "talk", 0.4, 5.0, False), ("g", "walk", 1.6, 4.2, (3.0, 3.6)), ("m", "shrug", 1.4, 1.4), ("t", "angry", 2.0, 4.6)],
              props=[("scroll_open_hand", "procl", "y", "hand1"), ("leatherball_carry", "ball", "g", "hand1")], still=True, cam=push((0.4, -4.8, 1.8), (0.2, -4.0, 1.6), (0, 0.9, 0.95), (0, 0.9, 0.95), lens=33)))
    # 36 and 44: kicked the way he faces (the ball went back through him)
    for c in SHOTS[36]["cast"]:
        if c["id"] == "m":
            c["rz"] = -2.76
    SHOTS[36]["facing"] = True
    SHOTS[36]["props"] = [p if not p[0].endswith("_path") else (p[0], p[1], [(0, (1.47, 4.33, 0.13)), (1.2, (1.47, 4.33, 0.13)), (2.0, (0.4, 7, 2.4)), (2.88, (-0.5, 9, 0.13))]) for p in SHOTS[36]["props"]]
    SHOTS[44]["props"] = [p if p[1] != "ball" else (p[0], p[1], [(0, (-1.9, -0.35, 0.13)), (1.0, (-1.9, -0.35, 0.13)), (1.9, (-1.3, -2.4, 1.1)), (2.6, (-1.0, -3.6, 0.13))]) for p in SHOTS[44]["props"]]
    # 37  "His son, Edward the Third, banned it too. He wanted his men practising archery for war, not chasing a ball."
    d37 = old(37)
    put(37, S(set="med-archery-field", dur=3.0, cast=[C("k", "king", (0.2, 0.6, 0), 0.0, king="edward3", exprs=[(1, "angry")]), C("m", "main", (-1.8, 0.4, 0), 0.7, exprs=[(1, "surprised")]), C("t", "two", (2.0, 0.6, 0), -0.7, exprs=[(1, "grumpy")])],
              acts=[("k", "holdup", 0.2, 1), ("k", "talk", 0.3, 2.6, False), ("m", "shrug", 0.8, 1.2)], props=[("scroll_open_hand", "procl", "k", "hand1")], still=True, cam=push((0.2, -4.4, 1.7), (0.1, -3.8, 1.6), (0.1, 0.6, 0.95), (0.1, 0.6, 0.95), lens=34)),
        dict(d37, cam=keys([(0, (2.0, -5.0, 1.6), (0, 4, 1.2)), (2.8, (0.8, -4.6, 1.5), (-0.4, 0.4, 0.95)), (5.2, (0.6, -4.2, 1.3), (-0.4, 0.2, 0.8))], lens=33),
             cast=[C("m", "main", (-1.0, -0.4, 0), 0.3, exprs=[(1, "grumpy")]) if c["id"] == "m" else c for c in d37["cast"]], acts=[a for a in d37["acts"] if a[0] != "m"] + [("m", "glance", 1.0, 0.45), ("m", "shrug", 2.6, 1.4)], still=True))
    # 38  "Scotland agreed. In 1424 ..."
    SHOTS[38]["props"] = list(SHOTS[38]["props"]) + [("saltire", "sa1", (-1.75, 6.9, 2.75), 1.2, 0.8), ("saltire", "sa2", (1.85, 6.9, 2.75), 1.2, 0.8)]
    # 39  "Later Scottish kings banned golf as well"
    for c in SHOTS[39]["cast"]:
        if c["who"] == "king":
            c["king"] = "james2"
    SHOTS[39]["props"] = list(SHOTS[39]["props"]) + [("seaside", "sea")]
    # 40  "Then there's Henry the Eighth. In 1526, he ordered a pair of football boots for four shillings."
    put(40, old(40, dur=2.1, props=[], acts=[("king", "talk", 0.3, 1.6, False), ("king", "point", 0.4, 1.0, 1)]),
        S(set="med-throne-hall", cast=[C("k", "king", (0.75, 2.6, 0), -0.75, king="henry", exprs=[(1, "happy")]), N("s", (-0.75, 2.5, 0), 0.75, 870, "medieval", tunic="#6a5a3a", beard="#5a3a22", facial=None, exprs=[(1, "happy")])],
          acts=[("s", "holdup", 0.1, 1), ("s", "palm", 0.2, 5.0, -1), ("s", "nod", 3.0), ("k", "palm", 0.3, 3.2, 1, 4), ("k", "talk", 0.4, 3.6, False)], props=[("cutboots", "cb", "s", "hand1"), ("coins", "co", "k", "hand1", "s", "hand0", 1.0, 4)], still=True,
          cam=push((0, -1.4, 1.7), (0, -0.9, 1.6), (0, 2.5, 0.95), (0, 2.5, 0.95), lens=35)))
    # 41  "In 1540, he banned football anyway. Rules for thee, boots for me."
    put(41, S(set="med-throne-hall", dur=2.8, cast=[C("k", "king", (0.8, 2.6, 0), -0.2, king="henry", exprs=[(1, "angry")]), C("t", "two", (-1.2, 1.9, 0), 0.4, exprs=[(1, "surprised"), (40, "grumpy")]), N("g", (-2.4, 2.6, 0), 0.7, 871, "medieval", tunic="#8a2a24", exprs=[(1, "angry")])],
              acts=[("k", "holdup", 0.1, 1), ("k", "talk", 0.2, 2.4, False), ("t", "shrug", 0.6, 1.2), ("g", "walk", 0.8, 2.6, (-4.0, 4.0))], props=[("scroll_open_hand", "ban", "k", "hand1"), ("leatherball_carry", "ball", "g", "hand1")], still=True,
              cam=push((0.0, -2.4, 1.7), (0.0, -2.0, 1.6), (0.0, 2.4, 0.95), (0.0, 2.4, 0.95), lens=34)), old(41))
    # 42  Shakespeare and King Lear
    put(42, S(set="globe-stage", dur=2.6, cast=[N("w", (0, 5.2, 0.9), 0.0, 880, "medieval", hairstyle="sides", hair="#3a2618", brows="#3a2618", facial=None, goatee="#3a2618", beard=None, hat=None, tunic="#2a2430", trim="#f4f0e4", exprs=[(1, "happy")])],
              acts=[("w", "write", 0.2, 2.4)], props=[("desksmall", "dk", 0, 4.5, 0.9)], still=True, cam=push((0.6, 0.4, 2.8), (0.2, 1.0, 2.6), (0, 5.0, 1.75), (0, 5.0, 1.8), lens=35)),
        S(set="globe-stage", cast=[N("k", (-0.8, 3.0, 0.9), PI / 2 - 0.4, 881, "medieval", beard="#5a3a22", facial=None, tunic="#6a3a2a", hat=None, hairstyle="messy", hair="#5a3a22", exprs=[(1, "angry")]), N("o", (1.6, 3.0, 0.9), -PI / 2 + 0.2, 882, "medieval", hat=None, hairstyle="tousled", hair="#c8a060", beard=None, facial=None, tunic="#3a6a8a", exprs=[(1, "smug"), (75, "surprised")])],
          acts=[("o", "walk", 0.1, 1.5, (0.35, 3.0)), ("k", "kick", 1.9, 1), ("o", "jump", 2.0, 0.3), ("o", "shrug", 3.2, 1.2), ("k", "point", 2.9, 1.8, 1, 0.0), ("k", "talk", 2.8, 4.8)],
          props=[("leatherball_still", "ball", (0.7, 2.4, 1.03)), ("hud", "q", "“you base football player”", 2.6, 4.9, 0.34, (0, 1.2))], still=True,
          cam=push((0, -1.7, 2.3), (0, -1.0, 2.2), (0, 3.0, 1.85), (0, 3.0, 1.85), lens=33)))
