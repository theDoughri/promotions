"""Cut the six takes into one 30 s screen film, and move their touches with it.

    python3 scripts/cut.py

timeline.json: each scene is a list of [from, to] take-seconds played at 1x
(jump cuts skip idle waits; nothing is sped up). A scene shorter than its slot
holds its last frame. Scenes overlap by `overlap` seconds so each melts into
the next with a crossfade. Writes assets/video/screen.mp4 (the first phone),
screen-b.mp4 (the second phone's own screen, Share only; the rest of it black),
and components/touches.js (touch effects per phone on the film's clock).
The loop's closing blend back to the first frame is done by the composition.
"""

import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAP = os.path.join(ROOT, "captures", "iphone")
VID = os.path.join(ROOT, "assets", "video")
os.makedirs(VID, exist_ok=True)
T = json.load(open(os.path.join(ROOT, "timeline.json")))
FPS, SCENE, OVERLAP = T["fps"], T["scene"], T["overlap"]
SIZE = "900x1956"


def run(*args):
    subprocess.run(args, check=True, capture_output=True)


def scene_clip(scene, take, out, start_at):
    """One scene's frames, on its own clock; returns its touches shifted by start_at."""
    length = SCENE + (OVERLAP if scene["id"] != "restock" else 0)
    segs = scene["segments"]
    filters, labels, touches, offset = [], [], [], 0.0
    events = json.load(open(os.path.join(CAP, take + ".sync.json")))["events"]
    for i, (a, b) in enumerate(segs):
        f0, f1 = round(a * FPS), round(b * FPS)
        filters.append(f"[0:v]trim=start_frame={f0}:end_frame={f1},setpts=PTS-STARTPTS[s{i}]")
        labels.append(f"[s{i}]")
        a, b = f0 / FPS, f1 / FPS
        for e in events:
            if not a <= e["t"] < b:
                continue
            move = lambda t: round(start_at + offset + min(max(t, a), b) - a, 3)
            o = dict(e, t=move(e["t"]))
            if "end" in o:
                o["end"] = move(o["end"])
            if "path" in o:
                o["path"] = [[move(t), x, y] for t, x, y in o["path"]]
            touches.append(o)
        offset += b - a
    assert offset <= length + 1e-6, (scene["id"], offset, length)
    graph = ";".join(filters) + f";{''.join(labels)}concat=n={len(labels)}:v=1,tpad=stop_mode=clone:stop_duration={length},trim=duration={length},setpts=PTS-STARTPTS,fps={FPS}[v]"
    run("ffmpeg", "-v", "error", "-y", "-i", os.path.join(CAP, take + ".master.mp4"),
        "-filter_complex", graph, "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "10",
        "-pix_fmt", "yuv420p", out)
    return touches, offset


def film(key, out):
    """Concatenate the scenes with crossfades; scenes without a `key` take are black."""
    parts, touches = [], []
    for i, scene in enumerate(T["scenes"]):
        take = scene.get(key)
        clip = os.path.join(VID, f"{key}-{scene['id']}.mp4")
        if take:
            t, _ = scene_clip(scene, take, clip, i * SCENE)
            touches += t
        else:
            length = SCENE + (OVERLAP if scene["id"] != "restock" else 0)
            run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"color=c=black:s={SIZE}:r={FPS}:d={length}",
                "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", clip)
        parts.append(clip)
    inputs = [a for p in parts for a in ("-i", p)]
    graph, last = [], "[0:v]"
    for i in range(1, len(parts)):
        graph.append(f"{last}[{i}:v]xfade=transition=fade:duration={OVERLAP}:offset={i * SCENE - OVERLAP + OVERLAP}[x{i}]")
        last = f"[x{i}]"
    run("ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(graph), "-map", last,
        "-an", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", "-r", str(FPS), out)
    return touches


touches = {"a": film("take", os.path.join(VID, "screen.mp4"))}
touches["b"] = film("second", os.path.join(VID, "screen-b.mp4"))
# the loop's first frame, laid over the end so the film closes where it opens
run("ffmpeg", "-v", "error", "-y", "-i", os.path.join(VID, "screen.mp4"), "-frames:v", "1",
    os.path.join(VID, "first.png"))
with open(os.path.join(ROOT, "components", "touches.js"), "w") as handle:
    handle.write("window.TOUCHES = " + json.dumps(touches) + ";\n")
print("screen.mp4", len(touches["a"]), "touches A,", len(touches["b"]), "B")
