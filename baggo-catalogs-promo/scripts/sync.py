"""Step 1: constant-frame-rate masters, and touch logs on the video's clock.

    python3 scripts/sync.py grocery install life world browser report

captures/iphone/<take>.mov + .json  ->  <take>.master.mp4 + <take>.sync.json
The capture app flashes magenta once at the start of a take; the first magenta
frame is where the log's "mark" timestamp lands.
"""

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "captures", "iphone")
FPS = 60


def run(*args, **kwargs):
    return subprocess.run(args, check=True, capture_output=True, **kwargs)


def marker_time(path):
    raw = run(
        "ffmpeg", "-v", "error", "-i", path, "-vf", "scale=1:1:flags=area",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
    ).stdout
    for index in range(len(raw) // 3):
        r, g, b = raw[index * 3 : index * 3 + 3]
        if r > 220 and g < 60 and b > 220:
            return index / FPS
    raise SystemExit(f"no sync flash in {path}")


for take in sys.argv[1:]:
    master = os.path.join(OUT, f"{take}.master.mp4")
    run(
        "ffmpeg", "-v", "error", "-y", "-i", os.path.join(OUT, f"{take}.mov"),
        "-vf", f"fps={FPS},scale=804:1748:flags=lanczos,tpad=stop_mode=clone:stop_duration=3",
        "-an",
        "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", master,
    )
    with open(os.path.join(OUT, f"{take}.json")) as handle:
        log = json.load(handle)
    mark = next(e for e in log if e["kind"] == "mark")
    at = marker_time(master)

    def video(ms):
        return round(at + (ms - mark["t"]) / 1000, 3)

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
    with open(os.path.join(OUT, f"{take}.sync.json"), "w") as handle:
        json.dump({"marker": at, "events": events}, handle)
    keys = [e["t"] for e in events if e["kind"] == "key"]
    print(f"== {take}: flash at {at:.3f}s; keys {keys[:1]}..{keys[-1:]}")
    for event in events:
        if event["kind"] != "key":
            where = f'({event["x"]:.0f},{event["y"]:.0f})'
            print(f'  {event["t"]:7.3f} {event["end"]:7.3f} {event["kind"]} {where}')
