"""Builds every shot (no render) and lists every figure that passes through a wall, a house, a post or a piece of furniture.
  blender -b -P blender/tests/wall_check.py -- --plan full [--scenes 0-88]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "film1_3d"))
import bpy
from mathutils import Vector
import render as R

CAST, keep = [], R.A.solve


def solve(ch, F):
    CAST.append(ch)
    return keep(ch, F)


R.A.solve = solve


def solids():
    """Big upright things: at least 0.9 m tall, standing on the ground, not part of a person."""
    out = []
    own = {o for ch in CAST for o in (ch.root, *ch.root.children_recursive)}
    for o in bpy.data.objects:
        if o.type != "MESH" or o.hide_render or o in own or len(o.data.vertices) > 200 or o.name.startswith(("hill", "bush", "tsrf", "KIT_")):
            continue
        up = o.parent
        while up and not (up.animation_data and up.animation_data.action):
            up = up.parent
        if up:                                   # moves (a gate that opens, a cart): not a wall
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo, hi = [min(b[i] for b in bb) for i in range(3)], [max(b[i] for b in bb) for i in range(3)]
        if lo[2] > 0.7 or hi[2] < 0.8 or hi[2] - lo[2] < 0.7 or (o.animation_data and o.animation_data.action):
            continue
        out.append((o.name, lo, hi, o.matrix_world.inverted(), [min(c[i] for c in o.bound_box) for i in range(3)], [max(c[i] for c in o.bound_box) for i in range(3)], o.matrix_world.to_scale()))
    return out


n, bad = 0, 0
for i in R.parse_scenes(R.arg("scenes")):
    t = R.plan.scene_start(i)
    for seg, F, name in R.plan.segments(i):
        if seg.get("cast"):
            CAST.clear()
            R.build_segment(seg, F, t)
            bpy.context.view_layer.update()
            so, n = solids(), n + 1
            names = tuple(p[1] for p in seg.get("props", []))
            mine = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(names) and not o.hide_render and not o.name.startswith(("flh", "rn", "sea", "sp", "ground", "wkd"))] if names else []
            sunk = {}
            for q in range(1, F + 1, 6):                # nothing sinks into the ground
                bpy.context.scene.frame_set(q)
                dg = bpy.context.evaluated_depsgraph_get()
                for o in mine:
                    m = o.evaluated_get(dg).matrix_world
                    if max(abs(v) for v in m.to_scale()) < 0.05:
                        continue
                    lo = min((m @ Vector(c)).z for c in o.bound_box)
                    if lo < -0.05:                  # the box says yes: ask the real points (a rolling wheel has no corners)
                        lo = min((m @ v.co).z for v in o.data.vertices)
                    if -3 < lo < -0.05:
                        sunk[o.name] = min(lo, sunk.get(o.name, 0))
            for nm, lo in sunk.items():
                bad += 1
                print(f"SUNK {name}: {nm} {lo:.2f} m below the ground", flush=True)
            bpy.context.scene.frame_set(1)
            for ch in CAST:
                hit = {}
                for q in range(1, F + 1, 2):
                    p = Vector(ch.root_path[q])
                    for nm, lo, hi, inv, a, b, sc in so:
                        if not (lo[0] - 0.2 < p.x < hi[0] + 0.2 and lo[1] - 0.2 < p.y < hi[1] + 0.2):
                            continue
                        for z in (0.75, 1.15):
                            w = inv @ Vector((p.x, p.y, p.z + z))
                            if all(a[k] - 0.12 / max(1e-4, abs(sc[k])) < w[k] < b[k] + 0.12 / max(1e-4, abs(sc[k])) for k in range(3)):
                                hit.setdefault(nm, q)
                for nm, q in hit.items():
                    bad += 1
                    print(f"WALL {name}: {ch.n} in {nm} at {q / 30:.1f}s", flush=True)
        t += F / 30
print("CHECKED", n, "shots;", "WALLS ALL OK" if not bad else f"{bad} HITS")
