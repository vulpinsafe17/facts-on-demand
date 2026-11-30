"""A held ball is gripped: both mittens touch it in every held frame, the ball never sits inside the body, arms never snap.
  blender -b -P blender/tests/grip_test.py"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "blender"), os.path.join(ROOT, "blender", "film1_3d")]
import bpy
import fod3d as k
import cast3d as c3
import acting as A
import body as B

CASES = {
    "catch": (lambda c, F: A.catch(c, 0.8, 2.5), 100),
    "throw": (lambda c, F: A.throw(c, 1.0), 70),
    "catch-throw": (lambda c, F: (A.catch(c, 0.6, 1.6), A.throw(c, 2.2)), 100),
    "carry-run": (lambda c, F: (A.carry(c, F), A.walk(c, 0.2, 2.2, (0, -4), True)), 90),
    "jump-catch": (lambda c, F: (A.jump(c, 0.6), A.catch(c, 0.9, 2.5)), 100),
}
bad = 0
for who in ("main", "two", "king"):
    for name, (fn, F) in CASES.items():
        k.reset(F, 320, 180, "eevee", 1)
        ch = c3.Character(who, (0, 0, 0), 0.4, name="x")
        A.idle(ch, F)
        fn(ch, F)
        A.solve(ch, F)
        hands = [bpy.data.objects[f"x-hand{s}"] for s in (-1, 1)]
        sc, gap, deep, snap, held, prev = bpy.context.scene, 0.0, 0.0, 0.0, 0, None
        for f in range(1, F + 1):
            sc.frame_set(f)
            hw = [h.matrix_world.translation.copy() for h in hands]
            if prev:
                snap = max(snap, max((a - b).length for a, b in zip(hw, prev)))
            prev = hw
            b = B.grip_at(ch, f)
            if b is None:
                continue
            held += 1
            for h in hw:
                d = (h - b).length - B.BALL_R - B.MITT
                gap, deep = max(gap, d), min(deep, d)
        ok = held > 10 and gap < 0.004 and deep > -0.03 and snap < 0.25
        bad += not ok
        print(f"{'ok ' if ok else 'BAD'} {who:5s} {name:12s} held {held:3d}  gap {gap * 100:5.1f} cm  pressed {-deep * 100:4.1f} cm  fastest hand {snap * 30:4.1f} m/s")
print("GRIP ALL OK" if not bad else f"GRIP {bad} BAD")
