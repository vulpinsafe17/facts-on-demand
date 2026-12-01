"""Builds every shot that has a moving ball (no render) and lists the ones where the ball would pass through somebody.
  blender -b -P blender/tests/ball_check.py -- --plan full [--scenes 0-88]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "film1_3d"))
import render as R

n = 0
for i in R.parse_scenes(R.arg("scenes")):
    t = R.plan.scene_start(i)
    for seg, F, name in R.plan.segments(i):
        if any(p[0].endswith("_path") for p in seg.get("props", [])):
            print("SHOT", name, flush=True)
            R.build_segment(seg, F, t)
            n += 1
        t += F / 30
print("CHECKED", n)
