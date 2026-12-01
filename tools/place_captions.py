"""Puts every burned-in caption where it covers no text in the picture, no face or hat and no boots.
  python tools/place_captions.py <boxes.json> [<boxes2.json> ...]   (boxes from blender/tests/caption_boxes.py)
Writes remotion/src/shots/film-1/captions_pos.json: {chunk start: [x, y, size]}  (x,y = middle of the caption, pixels)."""
import json, re, sys
F1 = "remotion/src/shots/film-1/"
load = lambda p: json.load(open(p, encoding="utf-8"))
boxes = {}
for p in sys.argv[1:]:
    boxes.update(load(p))
style, man, tl = load(F1 + "captions.json"), load(F1 + "manifest_full.json"), load(F1 + "timeline_full.json")
vo = load("films/film-1-football-full/beats.json")["vo"]
norm = lambda w: re.sub(r"[^a-z0-9']", "", w.lower())
big = {norm(w) for k in ("hero", "stamp") for w in style[k]}

chunks = []                                  # same split as buildChunks() in filmCaptions.tsx
for line in vo:
    cur = []
    for w in line.get("words") or []:
        cur.append(w)
        if re.search(r"[.,!?;:][\"']?$", w["w"]) or len(cur) >= 5:
            chunks.append(cur); cur = []
    if cur:
        chunks.append(cur)

rows = []                                    # (time, boxes) over the whole film
for sc in tl["scenes"]:
    at = round(sc["start"] * 30)
    for c in man.get(str(sc["i"]), []):
        for r in boxes.get(c["file"], []):
            rows.append(((at + r["f"]) / 30, sc["i"], r))
        at += c["frames"]
rows.sort(key=lambda r: r[0])

# best first: normal place, higher, smaller, bottom, then the corners
PLACES = [(960, 130, 84), (960, 72, 84), (960, 1000, 84), (960, 62, 66), (960, 1012, 66), (960, 240, 84),
          (430, 110, 66), (1490, 110, 66), (430, 1000, 66), (1490, 1000, 66)]
LIKE = [0, 0.01, 0.04, 0.06, 0.08, 0.2, 0.3, 0.3, 0.3, 0.3]       # how much worse than the normal place


def size_of(ch, size, x):
    w = [(len(c["w"]) * 0.5 + 0.1) * size * (1.2 if norm(c["w"]) in big or re.search(r"\d", c["w"]) else 1) for c in ch]
    room = 1760 if x == 960 else 780
    lines, cur = [], 0
    for v in w:
        if cur and cur + size * 0.36 + v > room:
            lines.append(cur); cur = v
        else:
            cur += (size * 0.36 if cur else 0) + v
    lines.append(cur)
    h = len(lines) * size * 1.2 + (len(lines) - 1) * size * 0.1
    return max(lines), h


def cover(a, b):
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    return w * h / ((a[2] - a[0]) * (a[3] - a[1])) if w > 0 and h > 0 else 0


out, last, moved, bad = {}, None, 0, []
for i, ch in enumerate(chunks):
    t0 = ch[0]["start"]
    t1 = min(chunks[i + 1][0]["start"], ch[-1]["end"] + 0.7) if i + 1 < len(chunks) else ch[-1]["end"] + 1
    mine = [r for r in rows if t0 - 0.2 <= r[0] <= t1 + 0.05]
    best = None
    for k, (x, y, size) in enumerate(PLACES):
        w, h = size_of(ch, size, x)
        b = [(x - w / 2) / 1920, (y - h / 2) / 1080, (x + w / 2) / 1920, (y + h / 2) / 1080]
        out_of = max(0, -b[1], b[3] - 1) * 5
        hit = [sum(cover(b, q) for q in r[2]["text"]) * 10 + sum(cover(b, q) for q in r[2]["head"]) * 8 + sum(cover(b, q) for q in r[2]["boot"]) * 5 for r in mine]
        pure = (max(hit) * 0.5 + sum(hit) / len(hit)) if hit else 0
        cost = pure + out_of + LIKE[k] + (0.06 if last and last != PLACES[k] else 0)
        if best is None or cost < best[0]:
            best = (cost, pure, PLACES[k])
    last = best[2]
    out[f"{t0:.3f}"] = list(last)
    moved += last != PLACES[0]
    if best[1] > 0.25:
        bad.append((round(best[1], 2), round(t0, 1), mine[0][1] if mine else None, " ".join(c["w"] for c in ch), last))
json.dump(out, open(F1 + "captions_pos.json", "w"), indent=0)
print(len(chunks), "captions,", moved, "moved,", len(bad), "still cover something")
for b in sorted(bad, reverse=True):
    print(*b)
