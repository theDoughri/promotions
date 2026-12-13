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

EDGE = 0.45  # how soft the line between day and night is, as a share of the screen's height


def dusk(day, night, t, from_top=True):
    w, h = day.size
    mask = Image.new("L", (1, h))
    for y in range(h):
        a = (t * (1 + EDGE) - y / h) / EDGE
        mask.putpixel((0, y if from_top else h - 1 - y), int(255 * max(0.0, min(1.0, a))))
    return Image.composite(night, day, mask.resize((w, h)))


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import capture_keys  # noqa: E402  (KEYS without running the capture)

ROOT_FRAMES = ROOT / "frames"
TMP = ROOT / "renders" / "framed"
TMP.mkdir(parents=True, exist_ok=True)
for stale in TMP.glob("*.png"):
    stale.unlink()
FRAMES = []
for i, (scheme, clock, dark) in enumerate(capture_keys.KEYS):
    light = ROOT_FRAMES / f"{i:02d}-{scheme}-light.png"
    night = ROOT_FRAMES / f"{i:02d}-{scheme}-dark.png"
    if dark <= 0:
        raw = Image.open(light).convert("RGB")
    elif dark >= 1:
        raw = Image.open(night).convert("RGB")
    else:
        # The same screen in both themes, the evening coming on from the top of
        # the screen down like dusk across a sky. (A plain mix of the two would
        # meet in the middle as grey on grey: dark text on a dark page.)
        raw = dusk(Image.open(light).convert("RGB"), Image.open(night).convert("RGB"), dark)
    out_f = TMP / f"{i:02d}-{scheme}.png"
    device.frame(raw).save(out_f)
    FRAMES.append(str(out_f))
# Back round to morning: the dark gives way from the top, the day rising behind
# it, through two frames between the last night and the first morning.
last_night = Image.open(ROOT_FRAMES / f"{len(capture_keys.KEYS) - 1:02d}-{capture_keys.KEYS[-1][0]}-dark.png").convert("RGB")
first_day = Image.open(ROOT_FRAMES / f"00-{capture_keys.KEYS[0][0]}-light.png").convert("RGB")
for n, share in enumerate((0.7, 0.35), start=len(FRAMES)):
    out_f = TMP / f"{n:02d}-dawn.png"
    device.frame(dusk(first_day, last_night, share, from_top=False)).save(out_f)
    FRAMES.append(str(out_f))
HOLD, FADE = 0.9, 1.1        # a fade longer than the hold: the change never stops, it drifts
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
subprocess.run(base + ["-c:v", "libvpx-vp9", "-b:v", "0", "-crf", "36", "-row-mt", "1", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                       str(out / "hero-timelapse.webm")], check=True)
Image.open(FRAMES[0]).convert("RGB").save(out / "hero-timelapse-poster.webp", quality=90)
print("done")
