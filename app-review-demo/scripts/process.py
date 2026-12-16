"""Step 1: recordings/<take>.mov + .json -> constant-rate masters and touch logs on the video clock.

    python3 scripts/process.py [take ...]

The capture app flashes magenta once at the start of a take; the first magenta frame is
where the log's "mark" timestamp lands. Output: recordings/<take>.master.mp4 (30 fps,
804x1748, audio-free) and recordings/<take>.sync.json (touches in video seconds).
The raw .mov files stay out of git (see .gitignore); the masters and sync logs are the
editable source of the composition.
"""
import glob, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(ROOT, "recordings")
FPS = 30


def run(*a):
    return subprocess.run(a, check=True, capture_output=True).stdout


def marker_time(path):
    raw = run("ffmpeg", "-v", "error", "-i", path, "-vf", "scale=1:1:flags=area",
              "-f", "rawvideo", "-pix_fmt", "rgb24", "-")
    for i in range(len(raw) // 3):
        r, g, b = raw[i * 3: i * 3 + 3]
        if r > 220 and g < 60 and b > 220:
            return i / FPS
    raise SystemExit(f"no sync flash in {path}")


takes = sys.argv[1:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(REC, "*.mov")))
for take in takes:
    master = os.path.join(REC, f"{take}.master.mp4")
    run("ffmpeg", "-v", "error", "-y", "-i", os.path.join(REC, f"{take}.mov"),
        "-vf", f"fps={FPS},scale=804:1748:flags=lanczos", "-an",
        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", "-movflags", "+faststart", master)
    log = json.load(open(os.path.join(REC, f"{take}.json")))
    mark = next(e for e in log if e["kind"] == "mark")
    at = marker_time(master)
    video = lambda ms: round(at + (ms - mark["t"]) / 1000, 3)
    events = []
    for e in log:
        if e["kind"] == "mark":
            continue
        o = {"kind": e["kind"], "t": video(e["t"])}
        if "end" in e: o["end"] = video(e["end"])
        if "x" in e: o["x"], o["y"] = e["x"], e["y"]
        if "path" in e: o["path"] = [[video(t), x, y] for t, x, y in e["path"]]
        events.append(o)
    dur = float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", master))
    json.dump({"marker": at, "duration": dur, "events": events}, open(os.path.join(REC, f"{take}.sync.json"), "w"))
    print(f"{take}: flash {at:.2f}s, {dur:.1f}s, {len(events)} events")
