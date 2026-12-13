"""Step 1: a constant-frame-rate master, and the touch log on the video's clock.

    python3 scripts/sync.py

captures/iphone/restock.mov + restock.json  ->  restock.master.mp4 + restock.sync.json
The capture app flashes magenta once at the start of a take; the first magenta
frame is where the log's "mark" timestamp lands. The master is the bare screen
(no phone): the website lays the phone's frame over it.
"""

import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "captures", "iphone")
FPS = 60
SIZE = (720, 1566)  # the screen's 402x874 pt, at 1.79x


def run(*args):
    return subprocess.run(args, check=True, capture_output=True)


def marker_time(path):
    raw = run("ffmpeg", "-v", "error", "-i", path, "-vf", "scale=1:1:flags=area",
              "-f", "rawvideo", "-pix_fmt", "rgb24", "-").stdout
    for index in range(len(raw) // 3):
        r, g, b = raw[index * 3 : index * 3 + 3]
        if r > 220 and g < 60 and b > 220:
            return index / FPS
    raise SystemExit(f"no sync flash in {path}")


master = os.path.join(OUT, "restock.master.mp4")
run("ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, "restock.mov"),
    "-vf", f"fps={FPS},scale={SIZE[0]}:{SIZE[1]}:flags=lanczos,tpad=stop_mode=clone:stop_duration=3",
    "-an", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", master)
with open(os.path.join(OUT, "restock.json")) as handle:
    log = json.load(handle)
mark = next(e for e in log if e["kind"] == "mark")
at = marker_time(master)
video = lambda ms: round(at + (ms - mark["t"]) / 1000, 3)

events = []
for event in log:
    if event["kind"] == "mark":
        continue
    out = {"kind": event["kind"], "t": video(event["t"])}
    if "end" in event:
        out["end"] = video(event["end"])
    if "x" in event:
        out["x"], out["y"] = event["x"], event["y"]
    if "path" in event:
        out["path"] = [[video(t), x, y] for t, x, y in event["path"]]
    events.append(out)
with open(os.path.join(OUT, "restock.sync.json"), "w") as handle:
    json.dump({"marker": at, "events": events}, handle)
print(f"flash at {at:.3f}s")
for e in events:
    if e["kind"] != "key":
        print(f'  {e["t"]:7.3f} {e["end"]:7.3f} {e["kind"]} ({e["x"]:.0f},{e["y"]:.0f})')
keys = [e["t"] for e in events if e["kind"] == "key"]
if keys:
    print("typing", keys[0], "->", keys[-1])
