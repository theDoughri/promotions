#!/usr/bin/env python3
"""Cross-fade the captured frames into the hero timelapse.

frames/NN-*.png, in order: the light schemes changing, then the dark. The
first frame is appended once more so the loop closes on itself. Writes
renders/hero-timelapse.{mp4,webm} and renders/hero-timelapse-poster.webp.
"""
import glob, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRAMES = sorted(glob.glob(str(ROOT / "frames" / "*.png")))
HOLD, FADE = 1.2, 0.8        # seconds a scheme stays, seconds it takes to change
W, H = 700, 1018             # the Duo cover screen, 1398x2034, halved (even sizes)
FPS = 30

inputs = FRAMES + FRAMES[:1]
clip = HOLD + FADE
cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
for f in inputs:
    cmd += ["-loop", "1", "-t", f"{clip}", "-i", f]
parts = [f"[{i}:v]scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p,setsar=1[v{i}]" for i in range(len(inputs))]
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
                       "-pix_fmt", "yuv420p", str(out / "hero-timelapse.mp4")], check=True)
subprocess.run(base + ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "36", "-row-mt", "1",
                       str(out / "hero-timelapse.webm")], check=True)
from PIL import Image
Image.open(FRAMES[0]).convert("RGB").resize((W, H), Image.LANCZOS).save(out / "hero-timelapse-poster.webp", quality=88)
print("done")
