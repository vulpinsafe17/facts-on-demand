"""Builds every shot (no render) and writes where heads, hats, boots and texts are on the screen, 6 times a second.
  blender -b -P blender/tests/caption_boxes.py -- --plan full [--scenes 0-87] --out boxes.json
tools/place_captions.py reads the file and puts every caption where it covers none of them."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "film1_3d"))
import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
import render as R

CAST, keep = [], R.A.solve
STEP = 5


def solve(ch, F):
    CAST.append(ch)
    return keep(ch, F)


R.A.solve = solve


def box(sc, cam, o, dg):
    e = o.evaluated_get(dg)
    m = e.matrix_world
    if o.hide_render or e.hide_render or max(abs(v) for v in m.to_scale()) < 0.05:
        return None
    ps = [w2c(sc, cam, m @ Vector(c)) for c in e.bound_box]
    if min(p.z for p in ps) < 0.02:
        return None
    return [min(p.x for p in ps), 1 - max(p.y for p in ps), max(p.x for p in ps), 1 - min(p.y for p in ps)]


def join(bs):
    bs = [b for b in bs if b]
    if not bs:
        return None
    b = [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)]
    return [round(v, 3) for v in b] if b[2] > 0 and b[0] < 1 and b[3] > 0 and b[1] < 1 else None


out = {}
for i in R.parse_scenes(R.arg("scenes")):
    t = R.plan.scene_start(i)
    for seg, F, name in R.plan.segments(i):
        CAST.clear()
        R.build_segment(seg, F, t)
        sc = bpy.context.scene
        sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
        texts = [o for o in bpy.data.objects if o.type == "FONT" and not o.hide_render]
        heads = [[o for o in ch.head.children_recursive if o.type == "MESH" and max(o.dimensions) > 0.3] for ch in CAST]
        boots = [[o for o in ch.root.children_recursive if any(k in o.name for k in ("-sole", "-toe", "-bootshaft"))] for ch in CAST]
        rows = []
        for q in range(1, F + 1, STEP):
            sc.frame_set(q)
            dg = bpy.context.evaluated_depsgraph_get()
            cam = sc.camera.evaluated_get(dg)
            f = lambda groups: [b for b in (join([box(sc, cam, o, dg) for o in g]) for g in groups) if b]
            rows.append({"f": q - 1, "head": f(heads), "boot": f(boots), "text": f([[o] for o in texts])})
        out[name] = rows
        print("BOX", name, flush=True)
        t += F / 30
json.dump(out, open(R.arg("out"), "w"))
print("BOXES DONE", len(out))
