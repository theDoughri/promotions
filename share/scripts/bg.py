"""Talk to the capture app (../baggo-promo-30s/scripts/capture_main.dart) and record the simulator.

    python3 scripts/bg.py dump               # what a finger can reach
    python3 scripts/bg.py tap "Milk"         # real tap on that text
    python3 scripts/bg.py tapxy 360 800
    python3 scripts/bg.py shot name          # captures/screenshots/name.png
"""

import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "http://127.0.0.1:" + os.environ.get("BAGGO_PORT", "8765")
UDID = os.environ.get("BAGGO_SIM", "booted")


def call(path, **params):
    url = f"{BASE}/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=60) as response:
        return json.load(response)


def dump():
    return call("dump")


def find(label, nth=0, contains=False, wait=4.0):
    """The nth reachable text (top to bottom) matching label."""
    end = time.time() + wait
    while True:
        hits = [
            e
            for e in dump()
            if (label in e["t"] if contains else e["t"] == label)
        ]
        hits.sort(key=lambda e: (e["y"], e["x"]))
        if len(hits) > (nth if nth >= 0 else -nth - 1):
            return hits[nth]
        if time.time() > end:
            raise LookupError(f"not on screen: {label!r}")
        time.sleep(0.2)


def tap(label, nth=0, contains=False, dx=0, dy=0, hold=90):
    e = find(label, nth, contains)
    call("tap", x=e["x"] + dx, y=e["y"] + dy, hold=hold)


def tapxy(x, y, hold=90):
    call("tap", x=x, y=y, hold=hold)


def drag(x1, y1, x2, y2, ms=300):
    call("drag", x1=x1, y1=y1, x2=x2, y2=y2, ms=ms)


def type_text(text, gap=70):
    call("type", text=text, gap=gap)


def shot(name):
    path = os.path.join(ROOT, "captures", "screenshots", f"{name}.png")
    subprocess.run(
        ["xcrun", "simctl", "io", UDID, "screenshot", path],
        check=True,
        capture_output=True,
    )
    return path


def show():
    for e in dump():
        print(f'{e["x"]:4} {e["y"]:4} {e["w"]:4}x{e["h"]:<4} {e["t"]!r}')


if __name__ == "__main__":
    command, args = sys.argv[1], sys.argv[2:]
    if command == "dump":
        show()
    elif command == "tap":
        tap(args[0], int(args[1]) if len(args) > 1 else 0)
    elif command == "tapxy":
        tapxy(float(args[0]), float(args[1]))
    elif command == "drag":
        drag(*map(float, args[:4]), ms=int(args[4]) if len(args) > 4 else 300)
    elif command == "type":
        type_text(args[0])
    elif command == "shot":
        print(shot(args[0]))
