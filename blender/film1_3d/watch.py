"""Watch the renders grow: opens Blender with a window and shows every frame as it is rendered.
  blender -P blender/film1_3d/watch.py -- --plan full --scenes 45 --out DIR --w 960 --h 540 --samples 16
Same scenes and settings as render.py; finished scenes are written to DIR."""
import os, sys, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from bpy.app.handlers import persistent
import render as R

os.makedirs(R.OUT, exist_ok=True)
jobs = []
for i in R.parse_scenes(R.arg("scenes")):
    start = R.plan.scene_start(i)
    for seg, F, fname in R.plan.segments(i):
        jobs.append((seg, F, start, os.path.join(R.OUT, fname)))
        start += F / 30.0
state = {"busy": False}
reset = R.k.reset


@persistent
def done(*_):
    state["busy"] = False


def step():
    if state["busy"] or bpy.app.is_job_running("RENDER"):
        return 0.5
    if not jobs:
        print("ALL DONE", flush=True)
        return None
    seg, F, start, out = jobs.pop(0)
    try:
        sc = reset(F, R.W, R.H, R.ENGINE, R.SAMPLES)      # a new file first, then everything is built inside its window
        R.k.reset = lambda *a_, **kw: sc
        w = bpy.context.window_manager.windows[0]
        with bpy.context.temp_override(window=w, screen=w.screen, scene=sc, view_layer=sc.view_layers[0]):
            R.build_segment(seg, F, start)
        for h in (bpy.app.handlers.render_complete, bpy.app.handlers.render_cancel):
            if done not in h:
                h.append(done)
        bpy.context.preferences.view.render_display_type = "WINDOW"
        sc.render.image_settings.file_format = "FFMPEG"
        sc.render.ffmpeg.format = "MPEG4"
        sc.render.ffmpeg.codec = "H264"
        sc.render.ffmpeg.constant_rate_factor = "HIGH"
        sc.render.filepath = out
        state["busy"] = True
        win = bpy.context.window_manager.windows[0]
        with bpy.context.temp_override(window=win, area=win.screen.areas[0]):
            print("SHOWING", os.path.basename(out), bpy.ops.render.render("INVOKE_DEFAULT", animation=True), flush=True)
    except Exception:
        traceback.print_exc()
        state["busy"] = False
    return 1.0


bpy.app.timers.register(step, first_interval=2.0, persistent=True)
