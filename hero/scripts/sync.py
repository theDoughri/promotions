"""A constant-frame-rate master of a take, and its touch log on the video's clock.

    python3 scripts/sync.py plan [explore ...]

captures/iphone/<name>.mov + <name>.json -> <name>.master.mp4 + <name>.sync.json.
The capture app flashes magenta once at the start of a take; the first magenta
frame is where the log's "mark" timestamp lands. The master is the bare screen
(no phone), 30 fps, 900 x 1956: the hero is composed at 30 fps.
"""

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "captures", "iphone")
FPS = 30
SIZE = (900, 1956)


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


def sync(name):
    master = os.path.join(OUT, name + ".master.mp4")
    run("ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, name + ".mov"),
        "-vf", f"fps={FPS},scale={SIZE[0]}:{SIZE[1]}:flags=lanczos",
        "-an", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", master)
    with open(os.path.join(OUT, name + ".json")) as handle:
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
    with open(os.path.join(OUT, name + ".sync.json"), "w") as handle:
        json.dump({"marker": at, "events": events}, handle)
    print(name, f"flash at {at:.3f}s")
    for e in events:
        if e["kind"] != "key":
            print(f'  {e["t"]:7.3f} {e["end"]:7.3f} {e["kind"]} ({e["x"]:.0f},{e["y"]:.0f})')


if __name__ == "__main__":
    for each in sys.argv[1:]:
        sync(each)
