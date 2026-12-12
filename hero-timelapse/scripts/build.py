#!/usr/bin/env python3
"""Cross-fade the captured frames into the hero timelapse.

frames/NN-*.png, in order: the light schemes changing, then the dark. The
first frame is appended once more so the loop closes on itself. Writes
renders/hero-timelapse.{mp4,webm} and renders/hero-timelapse-poster.webp.
"""
import glob, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import device
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
RAW = sorted(glob.glob(str(ROOT / "frames" / "*.png")))
TMP = ROOT / "renders" / "framed"
TMP.mkdir(parents=True, exist_ok=True)
FRAMES = []
for f in RAW:
    out_f = TMP / Path(f).name
    device.frame(Image.open(f)).save(out_f)
    FRAMES.append(str(out_f))
HOLD, FADE = 1.2, 0.8        # seconds a scheme stays, seconds it takes to change
W, H = device.size()         # the Duo in its frame, on the site's ground colour
FPS = 30

inputs = FRAMES + FRAMES[:1]
clip = HOLD + FADE
cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
for f in inputs:
    cmd += ["-loop", "1", "-t", f"{clip}", "-i", f]
parts = [f"[{i}:v]scale={W}:{H}:flags=lanczos:out_color_matrix=bt709:out_range=tv,fps={FPS},format=yuv420p,setsar=1[v{i}]" for i in range(len(inputs))]
last = "v0"
for k in range(1, len(inputs)):
    out = f"x{k}"
    parts.append(f"[{last}][v{k}]xfade=transition=fade:duration={FADE}:offset={k * HOLD:.3f}[{out}]")
    last = out
graph = ";".join(parts)
out = ROOT / "renders"
out.mkdir(exist_ok=True)
# Stop the instant the last fade has landed on frame 0 again: the loop then
# goes straight into the first frame's own hold, with no second pause.
LENGTH = (len(inputs) - 1) * HOLD + FADE
base = cmd + ["-filter_complex", graph, "-map", f"[{last}]", "-an", "-t", f"{LENGTH:.3f}"]
subprocess.run(base + ["-c:v", "libx264", "-preset", "slow", "-crf", "24", "-movflags", "+faststart",
                       "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                       str(out / "hero-timelapse.mp4")], check=True)
subprocess.run(base + ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "36", "-row-mt", "1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                       str(out / "hero-timelapse.webm")], check=True)
Image.open(FRAMES[0]).convert("RGB").save(out / "hero-timelapse-poster.webp", quality=90)
print("done")
