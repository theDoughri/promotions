#!/usr/bin/env python3
"""Capture the timelapse frames: the empty home on an iPhone Duo's cover
screen, one frame per colour scheme and mode, with the status-bar clock
moving on between frames.

Needs the capture app (promotions/baggo-promo-30s/scripts/capture_main.dart,
dev flavor) running on the Duo with BRIDGE_PORT=8770. Writes frames/NN-*.png.
"""
import subprocess, sys, time, urllib.request
from pathlib import Path
from PIL import Image

UDID = sys.argv[1] if len(sys.argv) > 1 else "D2034B02-50BE-4E53-9649-C14BAE6E0915"
BRIDGE = "http://127.0.0.1:8770"
OUT = Path(__file__).resolve().parent.parent / "frames"

# (scheme, mode, clock). Light first, the schemes changing; then the dark.
SHOTS = [
    ("graphite", "light", "7:30"),
    ("apricot", "light", "9:41"),
    ("olive", "light", "12:15"),
    ("mono", "light", "15:20"),
    ("graphite", "dark", "18:45"),
    ("apricot", "dark", "21:10"),
    ("olive", "dark", "23:05"),
    ("midnight", "dark", "1:30"),
]

def hit(path):
    with urllib.request.urlopen(BRIDGE + path, timeout=15) as r:
        return r.read()

def main():
    OUT.mkdir(exist_ok=True)
    hit("/home")
    for i, (scheme, mode, clock) in enumerate(SHOTS):
        subprocess.run(["xcrun", "simctl", "status_bar", UDID, "override", "--time", clock,
                        "--batteryState", "charged", "--batteryLevel", "100",
                        "--wifiBars", "3", "--cellularBars", "4"], check=True)
        hit(f"/theme?scheme={scheme}&mode={mode}")
        time.sleep(2.5)  # the theme's own cross-fade, and the cat settling
        path = OUT / f"{i:02d}-{scheme}-{mode}.png"
        for attempt in range(6):
            subprocess.run(["xcrun", "simctl", "io", UDID, "screenshot", "--display=1", str(path)],
                           check=True, capture_output=True)
            # The camera's disc is sometimes drawn solid black over the status
            # column for a moment; no scheme's ground is pure black, so retake.
            if sum(Image.open(path).convert("RGB").getpixel((1256, 140))) > 0:
                break
            time.sleep(1.5)
        print(path.name, "retakes:", attempt)

main()
