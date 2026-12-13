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

sys.path.insert(0, str(Path(__file__).resolve().parent))

UDID = next((a for a in sys.argv[1:] if not a.startswith("--")), None) or "D2034B02-50BE-4E53-9649-C14BAE6E0915"
BRIDGE = "http://127.0.0.1:8770"
OUT = Path(__file__).resolve().parent.parent / "frames"

from capture_keys import KEYS

def hit(path):
    with urllib.request.urlopen(BRIDGE + path, timeout=15) as r:
        return r.read()

def shoot(scheme, mode, clock, path):
    for _ in range(5):  # simctl now and then refuses one call and takes the next
        done = subprocess.run(["xcrun", "simctl", "status_bar", UDID, "override", "--time", clock,
                               "--batteryState", "charged", "--batteryLevel", "100",
                               "--wifiBars", "3", "--cellularBars", "4"], capture_output=True)
        if done.returncode == 0:
            break
        time.sleep(1.5)
    else:
        raise SystemExit("status_bar override refused: " + done.stderr.decode())
    hit(f"/theme?scheme={scheme}&mode={mode}")
    time.sleep(2.5)  # the theme's own cross-fade, and the cat settling
    for attempt in range(6):
        subprocess.run(["xcrun", "simctl", "io", UDID, "screenshot", "--display=1", str(path)],
                       check=True, capture_output=True)
        # The camera's disc is sometimes missing or solid on one frame and not
        # the next; the film draws its own, so use the status column's ground
        # as the check: never pure black.
        if sum(Image.open(path).convert("RGB").getpixel((1256, 140))) > 0:
            break
        time.sleep(1.5)
    print(path.name, "retakes:", attempt)


def main():
    OUT.mkdir(exist_ok=True)
    if "--fresh" in sys.argv:
        for old in OUT.glob("*.png"):
            old.unlink()
    hit("/home")
    for i, (scheme, clock, dark) in enumerate(KEYS):
        modes = [m for m, wanted in (("light", dark < 1), ("dark", dark > 0)) if wanted]
        for mode in modes:
            path = OUT / f"{i:02d}-{scheme}-{mode}.png"
            if not path.exists():  # resumable: --fresh retakes everything
                shoot(scheme, mode, clock, path)


main()
