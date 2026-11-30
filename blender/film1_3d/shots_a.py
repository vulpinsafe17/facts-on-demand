"""Round A (China and the museum): every sentence of scenes 4-20 is shown. Replaces owl clips and text cards with real shots.
Scene = list of segments; 'dur' seconds, the last one fills the rest."""
import math
from shots import C, push, orbit, keys, S

PI = math.pi
CHINA, GREECE, ENGLAND = (9.12, -0.3), (-6.0, 0.3), (-9.84, 2.9)


def N(id, loc, rz, seed, era, **kw):
    c = C(id, "npc", loc, rz, npc=seed, npc_era=era, exprs=kw.pop("exprs", None))
    c["over"] = kw
    return c


def juggle(x, y, ts):
    """Keepy-uppies: one path point per touch."""
    p = [(0, (x + 0.1, y - 0.35, 0.13))]
    for i, t in enumerate(ts):
        p.append((t, (x + (0.1 if i % 2 == 0 else -0.1), y - 0.35, 0.13 if i == 0 else 0.35)))
        p.append((t + 0.35, (x, y - 0.4, 1.4)))
    return p


def kicks(cid, ts):
    return [(cid, "kick", t, 1 if i % 2 == 0 else 0) for i, t in enumerate(ts)]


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

    # 4  "The Chinese say China. The English say England. Your uncle says his village."
    put(4, old(4, dur=4.0),
        S(set="living-room", cast=[N("u", (-0.35, 1.9, 0), 1.25, 37, "modern", tunic="#8a5a6a", beard="#9a9a9a", hair="#9a9a9a", brows="#9a9a9a", hairstyle="sides", facial=None, exprs=[(1, "happy")])],
          acts=[("u", "point", 0.15, 1.3, 1, 0.1)], still=True,
          cam=push((0.3, -2.0, 1.5), (0.6, -1.5, 1.5), (0.4, 2.4, 1.2), (0.5, 2.6, 1.25), lens=32)))
    # 5  "So let's settle it, once and for all. Where did football really come from?"
    put(5, S(set="scholar-study", dur=3.1, cast=[C("m", "main", (-1.6, 2.5, 0), 0.35, exprs=[(1, "smug")]), C("t", "two", (0.45, 2.4, 0), -0.35, exprs=[(1, "neutral")]),
                                                 C("k", "king", (-0.6, 2.8, 0), 0, king="edward", exprs=[(1, "happy")])],
             acts=[("m", "point", 0.4, 1.2, 1, 0.2), ("t", "holdup", 0.5, -1), ("k", "nod", 1.2), ("m", "talk", 1.0, 2.6, False)], still=True,
             props=[("leatherball_still", "ball", (-0.55, 0.92, 0.98), 0.16), ("magnifier", "mag", "t", "hand0")],
             cam=push((-1.0, -2.0, 1.9), (-0.7, -1.4, 1.8), (-0.55, 2.0, 1.1), (-0.55, 2.0, 1.1), lens=34)),
        S(set="world-map", cast=[], props=[("bigball", "ball", (-9.2, 2.6), (8.4, -0.9), 0.1, 2.9, 0.42),
                                           ("sign", "s1", "1863", (-8.6, 3.4, 0), 0, 0.4), ("sign", "s2", "1314", (-3.6, 2.9, 0), 0.6, 0.4),
                                           ("sign", "s3", "200 BC", (7.0, 0.6, 0), 2.0, 0.45)],
          cam=keys([(0, (-7.0, -9.5, 9.0), (-6.8, 2.2, 0.2)), (2.9, (6.2, -9.5, 8.0), (6.6, 0.6, 0.4))], lens=30)))
    # 6  "Our story starts in China, more than two thousand years ago."
    by[6]["props"] = list(by[6].get("props", [])) + [("years", "yr", ["2026", "1863", "1314", "960", "618", "200 BC"], 0.3, 0.5)]
    # 7  "In the city of Linzi, people were obsessed with a game called cuju."
    t7 = [0.6, 1.5, 2.4]
    put(7, S(set="song-street", cast=[C("m", "main", (0, 0, 0), 0.1, era="song", exprs=[(1, "happy")]),
                                      N("a", (-2.3, 2.0, 0), PI / 2, 601, "song", hat=None, robe="short", tunic="#7a5a3a"), N("b", (-0.9, 3.4, 0), -PI / 2, 602, "song", hat=None, robe="short", tunic="#5a6a4a"),
                                      N("c", (1.5, 2.6, 0), PI / 2, 603, "song", hat=None, robe="short", tunic="#6a4a5a"), N("d", (2.9, 2.2, 0), -PI / 2, 604, "song", hat=None, robe="short", tunic="#4a5a6a"),
                                      N("e", (-3.4, 5.0, 0), 0.4, 605, "song", hat=None, robe="short"), N("g", (3.4, 5.2, 0), -0.4, 606, "song", hat=None, robe="short")],
             acts=kicks("m", t7) + [("a", "kick", 0.7), ("b", "kick", 2.0), ("c", "kick", 1.1), ("d", "kick", 2.3), ("e", "cheer", 0.4, 4.0), ("g", "cheer", 0.7, 4.2)],
             props=[("cujuball_path", "ball", juggle(0, 0, t7)), ("cujuball_path", "b2", [(0, (-2.0, 2.0, 0.13)), (0.7, (-2.0, 2.0, 0.13)), (2.0, (-1.2, 3.3, 0.13)), (3.4, (-2.2, 2.2, 0.13))]),
                    ("cujuball_path", "b3", [(0, (1.8, 2.6, 0.13)), (1.1, (1.8, 2.6, 0.13)), (2.3, (2.6, 2.3, 0.13)), (3.6, (1.7, 2.6, 0.13))]), ("citygate", "gate", 9.0, "LINZI"), ("sign", "ls", "LINZI", (-2.1, 0.4, 0), 0, 0.42)],
             cam=keys([(0, (0.6, -6.4, 2.6), (0, 4, 2.0)), (4.4, (-0.6, -5.0, 1.8), (0, 2, 1.2))], lens=30)))
    # 8  "It literally means kick ball. Simple name. Simple idea."
    put(8, S(set="han-training-field", dur=2.75, cast=[C("m", "main", (0, 0, 0), 0.15, era="han", exprs=[(1, "smug")])], acts=[("m", "kick", 1.15)], still=True,
             props=[("cujuball_path", "ball", [(0, (0.1, -0.35, 0.13)), (1.15, (0.1, -0.35, 0.13)), (2.2, (0.32, -2.9, 0.72)), (2.7, (0.36, -3.5, 0.6))]),
                    ("hud", "kb", "cuju\n=\nkick + ball", 0.5, 2.5, 0.36, (-1.75, 0.95))],
             cam=push((0.5, -3.9, 0.8), (0.4, -3.4, 0.7), (0.1, 0, 0.65), (0.2, 0, 0.6), lens=30)),
        S(set="han-palace-court", dur=1.4, cast=[N("w", (-0.75, 0.6, 0), 1.1, 611, "song", hat="futou", exprs=[(1, "happy")])], acts=[("w", "point", 0.0, 1.3, 1, 0.1)], still=True,
          props=[("hangscroll", "hs", (0.45, 1.0, 1.12), "蹴鞠", 0.15, 0.4)],
          cam=push((0.2, -3.7, 1.5), (0.2, -3.3, 1.45), (0, 1, 1.08), (0, 1, 1.08), lens=35)),
        S(set="song-street", cast=[N("b", (-0.8, 0.6, 0), 0.9, 612, "song", hat=None, robe="short", tunic="#9a6a3a", exprs=[(1, "happy")])],
          acts=[("b", "kick", 0.35), ("b", "walk", 1.0, 1.75, (0.8, -0.4), True)],
          props=[("cujuball_path", "ball", [(0, (-0.5, 0.35, 0.13)), (0.35, (-0.5, 0.35, 0.13)), (1.6, (2.2, -1.2, 0.13))])],
          cam=push((0.4, -4.2, 1.5), (0.6, -3.8, 1.4), (0, 0.2, 0.75), (0.4, 0, 0.75), lens=32)))
    # 9  "The ball? Leather panels, stitched together and stuffed with feathers. Not exactly a World Cup match ball."
    put(9, old(9, dur=1.5),
        S(set="han-palace-court", dur=4.1, cast=[N("w", (0, 1.4, 0), 0.0, 620, "song", hat=None, robe="short", tunic="#7a5a3a", exprs=[(1, "happy")])],
          acts=[("w", "sew", 0.2, 3.9)], still=True, props=[("table", "tb", (0, 0.6, 0), 2.2, 0.9, 0.62), ("craft", "cr", (0, 0.55, 0.66))],
          cam=push((0.9, -2.2, 1.75), (0.4, -1.5, 1.5), (0, 0.8, 0.85), (0, 0.8, 0.9), lens=38)),
        S(set="han-palace-court", cast=[C("t", "two", (0, 0.9, 0), 0.0, era="han", exprs=[(1, "surprised"), (40, "neutral")])],
          acts=[("t", "glance", 0.1, 0.4), ("t", "shrug", 1.1, 1.2)], still=True,
          props=[("pedestal", "p1", (-1.0, 0, 0)), ("pedestal", "p2", (1.0, 0, 0)), ("cujuball_still", "ball", (-1.0, 0, 1.27), 0.17), ("modernball", "mb", (1.0, 0, 1.29), 0.18)],
          cam=push((0, -4.0, 1.6), (0, -3.4, 1.55), (0, 0.4, 1.1), (0, 0.4, 1.15), lens=35)))
    # 10  "But the emperors loved it. ... Gaozu had a cuju court built right at his palace."
    put(10, S(set="han-palace-court", dur=3.2, cast=[C("k", "king", (0, 27.6, 2.4), 0, king="gaozu", exprs=[(1, "happy")])], acts=[("k", "point", 0.3, 1.2, 1), ("k", "talk", 0.4, 2.6)],
              cam=keys([(0, (0, 22.6, 3.9), (0, 27.6, 3.3)), (3.2, (1.0, 23.6, 3.7), (0, 27.6, 3.2))], lens=35)),
        S(set="han-palace-court", cast=[C("k", "king", (2.6, 4.4, 0), -0.3, king="gaozu", exprs=[(1, "smug")]), N("w1", (-2.6, 2.4, 0), 0.4, 630, "song", hat=None, robe="short", tunic="#7a5a3a"),
                                        N("w2", (-1.0, 2.5, 0), -0.2, 631, "song", hat=None, robe="short", tunic="#5a6a4a"), N("w3", (0.6, 2.4, 0), 0.2, 632, "song", hat=None, robe="short", tunic="#8a7a5a"),
                                        N("w4", (-3.8, 0.6, 0), PI / 2, 633, "song", hat=None, robe="short", tunic="#6a4a5a")],
          acts=[("k", "point", 0.5, 1.6, -1), ("k", "talk", 1.0, 4.5), ("w1", "sew", 0.2, 5.5), ("w2", "sew", 0.6, 5.8), ("w3", "sew", 0.0, 5.0), ("w4", "walk", 0.2, 3.6, (2.4, 0.4)), ("w4", "turn", 3.7, -2.4), ("w4", "walk", 4.2, 5.9, (0.2, 0.2))],
          props=[("bricks", "br", -3.4, 1.8, 1.75, 3, 0.3, 5.2)],
          cam=keys([(0, (-2.6, -5.4, 2.4), (-0.6, 2.2, 0.8)), (6.0, (1.6, -4.4, 2.0), (0, 2.4, 0.9))], lens=32)))
    # 11  "Generals used the game to train their soldiers. It kept them fit, fast and sharp."
    xs = (-2.2, -0.9, 0.4, 1.7, 3.0)
    put(11, S(set="han-training-field", cast=[N("g", (-3.9, 0.2, 0), 0.9, 640, "han", hatcolor="#e0b23a", tunic="#2a3a6a", sleeve="#2a3a6a", beard="#2a1a10", facial=None, exprs=[(1, "angry")])] +
              [C("m", "main", (xs[1], 2.4, 0), 0.0, era="han", exprs=[(1, "angry")]), C("t", "two", (xs[3], 2.4, 0), 0.0, era="han", exprs=[(1, "surprised")])] +
              [N(f"s{i}", (xs[i], 2.4, 0), 0.0, 641 + i, "han") for i in (0, 2, 4)],
              acts=[("g", "point", 0.4, 1.0, 1, 0.0), ("g", "talk", 0.2, 3.2, False), ("g", "point", 3.4, 1.2, 1, 0.0)] + [(c, "kick", 1.5 + 0.06 * i) for i, c in enumerate(("s0", "m", "s2", "t", "s4"))] +
                   [(c, "walk", 2.35 + 0.05 * i, 3.6 + 0.1 * i, (xs[i], 0.2), True) for i, c in enumerate(("s0", "m", "s2", "t", "s4"))] +
                   [(c, "turn", 3.75, PI) for c in ("s0", "m", "s2", "t", "s4")] + [(c, "walk", 4.5, 6.0, (xs[i], 2.6), True) for i, c in enumerate(("s0", "m", "s2", "t", "s4"))] + [(c, "turn", 6.1, 0.0) for c in ("s0", "m", "s2", "t", "s4")],
              props=[("cujuball_path", f"b{i}", [(0, (xs[i] + 0.1, 2.05, 0.13)), (1.5 + 0.06 * i, (xs[i] + 0.1, 2.05, 0.13)), (2.9, (xs[i] + 0.15, -0.9 - 0.2 * (i % 2), 0.13))]) for i in range(5)], still=True,
              cam=keys([(0, (-4.6, -5.2, 2.0), (-0.6, 1.4, 0.9)), (7.0, (1.6, -5.8, 2.1), (-0.2, 1.4, 0.8))], lens=30)))
    # 12  "Over the centuries ... modern. In the Song dynasty, there were cuju clubs, touring teams, and even professional players."
    red, grn = dict(tunic="#c8282a", sleeve="#c8282a", robe="short", hat="futou"), dict(tunic="#2a6a4a", sleeve="#2a6a4a", robe="short", hat="futou")
    put(12, old(12, dur=4.4),
        S(set="song-street", dur=3.3, cast=[N("r1", (-3.2, 1.0, 0), PI / 2, 650, "song", **red), N("r2", (-4.2, 0.4, 0), PI / 2, 651, "song", **red), N("r3", (-5.2, 1.0, 0), PI / 2, 652, "song", **red),
                                            N("g1", (3.4, 1.0, 0), -PI / 2, 653, "song", **grn), N("g2", (4.3, 0.4, 0), -PI / 2, 654, "song", **grn), N("g3", (5.2, 1.0, 0), -PI / 2, 655, "song", **grn)],
          acts=[("r1", "walk", 0.05, 2.3, (-0.9, 1.0)), ("r2", "walk", 0.05, 2.3, (-1.9, 0.3)), ("r3", "walk", 0.05, 2.3, (-2.9, 1.1)), ("g1", "walk", 0.05, 2.3, (0.9, 1.0)), ("g2", "walk", 0.05, 2.3, (1.9, 0.3)), ("g3", "walk", 0.05, 2.3, (2.9, 1.1))] +
               [(c, "turn", 2.35, 0.5 if c[0] == "r" else -0.5) for c in ("r1", "r2", "r3", "g1", "g2", "g3")],
          props=[("teamcart", "cart", (-6.0, 3.4, 0), (-1.4, 3.4, 0), 0.0, 3.0)], still=True,
          cam=push((0, -6.2, 1.9), (0, -5.0, 1.7), (0, 1, 1.1), (0, 1, 1.0), lens=32)),
        S(set="song-street", cast=[C("m", "main", (0.75, 0.4, 0), -0.6, era="song", exprs=[(1, "happy")]), N("o", (-0.75, 0.4, 0), 0.6, 656, "song", beard="#9a9a9a", facial=None, tunic="#6a2a4a", exprs=[(1, "happy")])],
          acts=[("o", "point", 0.2, 2.0, 1, 0.0), ("m", "holdup", 0.2, -1), ("m", "nod", 2.0)],
          props=[("coins", "co", (-0.25, 0.15, 0.95), (0.3, 0.1, 0.92), 0.6, 5)], still=True,
          cam=push((0, -3.4, 1.5), (0, -2.8, 1.45), (0, 0.4, 1.0), (0, 0.4, 1.05), lens=35)))
    # 13  Gao Qiu and the emperor
    t13 = [0.6, 1.4, 2.2, 3.0, 3.8]
    put(13, S(set="han-palace-court", cast=[C("m", "main", (-0.7, 0.2, 0), 0.25, era="song", exprs=[(1, "smug")]), C("k", "king", (1.6, 3.2, 0), -0.1, king="huizong", exprs=[(1, "neutral"), (95, "surprised")])],
              acts=kicks("m", t13) + [("k", "walk", 2.6, 4.2, (1.3, 2.0)), ("k", "turn", 4.25, -0.3), ("k", "cheer", 5.0, 6.4, False)],
              props=[("cujuball_path", "ball", juggle(-0.7, 0.2, t13))], still=True,
              cam=push((0.6, -4.8, 1.7), (0.5, -4.0, 1.6), (0.2, 1.0, 1.0), (0.2, 1.0, 1.0), lens=33)))
    # 14  "Emperor Huizong loved the game, and Gao Qiu rose all the way to Grand Marshal of the army."
    put(14, S(set="han-palace-court", dur=3.0, cast=[C("k", "king", (0.9, 2.0, 0), -0.35, king="huizong", exprs=[(1, "happy")]), C("m", "main", (-0.9, 1.7, 0), 0.5, era="song", exprs=[(1, "surprised"), (60, "happy")])],
              acts=[("k", "holdup", 0.3, -1), ("k", "talk", 0.5, 2.6, False), ("m", "bow", 1.0, 0.8)], props=[("seal", "seal", "k", "hand0")], still=True,
              cam=push((0, -3.2, 1.7), (0.2, -2.6, 1.6), (0, 1.8, 1.05), (0, 1.8, 1.05), lens=35)),
        S(set="han-training-field", cast=[C("m", "main", (0, 0.4, 0), 0.0, era="han", exprs=[(1, "smug")])] + [N(f"s{i}", ((-2.6, -1.4, 1.4, 2.6)[i], 1.2 + 0.4 * (i in (1, 2)), 0), (0.7, 0.4, -0.4, -0.7)[i], 660 + i, "han") for i in range(4)],
          acts=[(f"s{i}", "bow", 0.5 + 0.1 * i, 1.2) for i in range(4)] + [("m", "walk", 0.2, 1.8, (0, -0.6)), ("m", "holdup", 1.9, 1)], props=[("seal", "seal", "m", "hand1")], still=True,
          cam=push((0.4, -4.6, 1.4), (0, -4.0, 1.4), (0, 0.6, 1.0), (0, 0.6, 1.0), lens=33)))
    # 15  "Imagine getting promoted to general because of your keepy-uppies."
    t15 = [0.4, 1.1, 1.8, 2.5, 3.2]
    put(15, S(set="han-training-field", cast=[C("m", "main", (0, 0, 0), 0.1, era="han", exprs=[(1, "smug")])] + [N(f"s{i}", ((-2.4, -1.3, 1.4, 2.5)[i], 2.4, 0), (0.4, 0.2, -0.2, -0.4)[i], 670 + i, "han", exprs=[(1, "surprised")]) for i in range(4)],
              acts=kicks("m", t15) + [("s1", "cheer", 1.0, 4.6), ("s2", "cheer", 1.6, 4.6), ("s0", "shrug", 1.2, 1.2), ("s3", "shrug", 2.4, 1.2)],
              props=[("cujuball_path", "ball", juggle(0, 0, t15))], still=True, cam=push((0.3, -4.0, 1.4), (0, -3.5, 1.35), (0, 0.4, 0.95), (0, 0.4, 0.95), lens=34)))
    # 16  "Then the mood changed. ... Hongwu decided his officers were playing far too much and working far too little."
    ofc = [0.7, 2.0, 3.3]
    put(16, old(16, dur=2.3, cam=keys([(0, (0.8, -3.0, 0.5), (0.3, -1.0, 0.2)), (2.0, (0.5, -2.0, 1.4), (0, 3.0, 1.1))], lens=35), acts=[("k", "point", 0.9, 1.0, 1, -0.3)], still=True),
        S(set="han-palace-court", dur=4.0, cast=[N("o1", (-0.6, 1.0, 0), 1.0, 680, "han", exprs=[(1, "happy")]), N("o2", (1.6, 1.8, 0), -0.9, 681, "han", exprs=[(1, "happy")]), N("o3", (2.2, 0.0, 0), -1.4, 682, "han", exprs=[(1, "happy")])],
          acts=[("o1", "kick", 0.7), ("o2", "kick", 2.0), ("o3", "cheer", 1.0, 3.6)],
          props=[("desk", "dk", (-2.2, 0.6, 0), 0.2), ("cujuball_path", "ball", [(0, (-0.35, 0.75, 0.13)), (0.7, (-0.35, 0.75, 0.13)), (2.0, (1.35, 1.55, 0.13)), (3.4, (2.0, -0.3, 0.13))])], still=True,
          cam=push((-0.4, -5.2, 2.0), (-0.3, -4.6, 1.8), (-0.3, 0.8, 0.8), (-0.3, 0.8, 0.85), lens=33)),
        S(set="han-palace-court", cast=[C("k", "king", (0, 3.0, 0), 0, king="hongwu", exprs=[(1, "angry")])], acts=[("k", "angry", 0.1, 2.2)], still=True,
          cam=push((0.4, -0.6, 1.6), (0.1, 0.0, 1.55), (0, 3.0, 1.1), (0, 3.0, 1.15), lens=35)))
    # 17  "So he banned cuju. And ... the punishment could include losing a foot."
    put(17, S(set="han-palace-court", dur=2.2, cast=[C("k", "king", (0, 3.0, 0), 0, king="hongwu", exprs=[(1, "angry")]), N("s", (1.7, 1.6, 0), -0.5, 400, "han", exprs=[(1, "surprised")])],
              acts=[("k", "point", 0.2, 1.4, 1, 0.0), ("s", "shrug", 0.9, 1.0)], props=[("cujuball_still", "ball", (0.75, 2.1, 0.13))], still=True, cam=push((0.4, -2.6, 1.7), (0.6, -2.2, 1.6), (0.6, 2.6, 1.0), (0.6, 2.6, 1.0), lens=35)),
        S(set="han-palace-court", cast=[N("s", (0.5, 0.4, 0), -0.1, 400, "han", exprs=[(1, "surprised")]), C("k", "king", (-1.7, 3.0, 0), 0.2, king="hongwu", exprs=[(1, "smug")])],
          acts=[("s", "hidefoot", 0.5, 4.2), ("k", "point", 0.8, 1.6, 1, 0.0)], props=[("loneboot", "bt", (-0.45, 0.0, 0), 0.4, "s", 0)], still=True,
          cam=push((-0.2, -3.9, 1.0), (0, -3.5, 1.1), (-0.15, 0.6, 0.65), (-0.1, 0.8, 0.7), lens=35)))
    # 18  "Which, for a football player, is a very serious red card."
    put(18, S(set="han-palace-court", cast=[C("k", "king", (-0.75, 1.2, 0), 0.35, king="hongwu", exprs=[(1, "angry")]), N("s", (1.0, 1.0, 0), -0.6, 400, "han", exprs=[(1, "surprised")])],
              acts=[("k", "holdup", 2.2, 1), ("s", "shrug", 0.5, 1.2), ("s", "bow", 3.2, 1.2)], props=[("redcard", "rc", "k", "hand1", 2.1)], still=True,
              cam=push((0.2, -3.2, 1.6), (0.1, -2.5, 1.55), (0, 1.2, 1.05), (0, 1.2, 1.1), lens=35)))
    # 19  "But here's the twist. FIFA itself calls cuju one of the earliest ball games played with the feet."
    put(19, S(set="han-palace-court", dur=1.7, cast=[], props=[("cujuball_path", "ball", [(0, (-2.2, 6.0, 0.13)), (1.7, (0.2, -2.2, 0.13))])], cam=push((0.4, -4.4, 0.7), (0.5, -4.0, 0.55), (0, 2.0, 0.5), (0.1, -0.5, 0.25), lens=32)),
        S(set="museum", cast=[C("m", "main", (-1.5, 0.5, 0), 0.6, era="modern", exprs=[(1, "surprised")]), C("t", "two", (1.5, 0.6, 0), -0.6, era="modern", exprs=[(1, "happy")])],
          acts=[("t", "point", 0.5, 1.6, -1, 0.1), ("t", "talk", 0.6, 4.6, False), ("m", "nod", 2.4), ("m", "point", 3.4, 1.2, 1, 0.1)], still=True,
          cam=keys([(0, (0, -6.2, 2.6), (0, 3, 2.2)), (2.4, (0.2, -3.0, 1.45), (0, 1.4, 1.0)), (5.6, (0, -2.6, 1.35), (0, 1.5, 0.95))], lens=32)))
    # 20  "And yet there is no evidence that it shaped the game we play today. To find that connection, we have to keep looking."
    mid = ((CHINA[0] + ENGLAND[0]) / 2 + 1.6, 1.4)
    put(20, S(set="world-map", dur=4.8, cast=[], props=[("dots", "dt", (CHINA[0] - 0.6, CHINA[1] + 0.4), mid, 18, 0.3, 2.6, "#c8282a"), ("bigtext", "q", "?", (mid[0] - 1.4, mid[1] + 0.3, 1.7), 2.8, 3.4, "#c8282a"),
                                                       ("sign", "s1", "CHINA", (CHINA[0] - 1.2, CHINA[1] + 1.0, 0), 0, 0.42), ("sign", "s2", "ENGLAND", (-8.6, 2.3, 0), 0, 0.42)],
              cam=keys([(0, (7.0, -9.5, 7.6), (6.8, 0.6, 0.4)), (2.8, (1.6, -8.6, 7.0), (1.0, 1.4, 0.3)), (4.8, (-2.6, -10.5, 8.2), (-2.6, 2.0, 0.2))], lens=30)),
        S(set="world-map", cast=[C("m", "main", (-1.6, -0.5, 0), -PI / 2, era="modern", exprs=[(1, "neutral")]), C("t", "two", (-0.5, 0.3, 0), -PI / 2, era="modern", exprs=[(1, "surprised")])],
          acts=[("m", "walk", 0.1, 2.9, (-4.2, -0.5)), ("t", "walk", 0.1, 2.9, (-3.1, 0.3)), ("m", "holdup", 0.0, 1)], props=[("magnifier", "mag", "m", "hand1"), ("sign", "sg", "GREECE", (-6.9, 0.35, 0), 0, 0.3)],
          cam=keys([(0, (-2.0, -5.0, 1.7), (-1.6, 0.2, 0.8)), (3.4, (-4.6, -4.8, 1.7), (-4.8, 0.6, 0.9))], lens=32)))
