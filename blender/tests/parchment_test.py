"""Checks the falling decrees: nothing floats, nothing is inside anything else, some on the table and some on the floor.
  blender -b -P blender/tests/parchment_test.py"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path[:0] = [os.path.join(ROOT, "blender"), os.path.join(ROOT, "blender", "film1_3d")]
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import fod3d as k
import sets as SETS

bad = []
for name, F in (("decree-table", 132), ("decree-table-2", 329)):
    k.reset(F, 320, 180, "eevee", 1)
    info = SETS.SETS[name](F)
    rec, top, sc = info["rec"], info["top"], bpy.context.scene
    solid = [bpy.data.objects["dttop"], bpy.data.objects["floor"], bpy.data.objects["backwall"]]
    for f in sorted({F // 2, F}):
        sc.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get()
        items = [o for o in rec if not o.hide_render]
        W = {o: [o.matrix_world @ v.co for v in o.data.vertices] for o in items + solid}
        T = {o: BVHTree.FromPolygons(W[o], [p.vertices[:] for p in o.data.polygons]) for o in items + solid}
        low = {o: min(v.z for v in W[o]) for o in items}
        depth = [0.0]
        n = 0
        pairs = []
        for i, a in enumerate(items):
            for b in items[i + 1:] + solid:
                if T[a].overlap(T[b]):
                    n += 1
                    pairs.append((a.name, b.name))
        # below the table surface only counts inside the table's outline (a decree may tip over the edge)
        under = max([0.0] + [top - v.z for o in items for v in W[o]
                             if abs(v.x) < 1.12 and 0.43 < v.y < 1.57 and top - 0.08 < v.z < top] + [-z for z in low.values() if z < 0])
        on = sum(1 for o, m in rec.items() if o.name.startswith("decree") and not o.hide_render and m[f - 1].translation.z > top - 0.02)
        fl = sum(1 for o, m in rec.items() if o.name.startswith("decree") and not o.hide_render and m[f - 1].translation.z < 0.4)
        if n or under > 0.005:
            bad.append((name, f, pairs))
        print(f"PARCH {name} frame {f}: visible {len(items)} on table {on} on floor {fl} touching-through pairs {n} sunk {under * 100:.2f} cm", pairs[:6], flush=True)
    spd = max((m[F - 1].translation - m[F - 4].translation).length / 3 * 30 for o, m in rec.items())
    far = [o.name for o, m in rec.items() if not (-4 < m[-1].translation.x < 4 and -5 < m[-1].translation.y < 4 and m[-1].translation.z > -0.05)]
    print(f"PARCH {name} fastest at the end {spd:.2f} m/s, lost {far}", flush=True)
    fast = max((m[j + 1].translation - m[j].translation).length * 30 for m in rec.values() for j in range(len(m) - 1))
    if fast > 9 or far or not (12 <= on <= 28) or fl < 3:
        bad.append((name, "fast", round(fast, 1), "lost", far, "on", on, "floor", fl))
print("PARCH ALL OK" if not bad else f"PARCH FAILED {bad}", flush=True)
