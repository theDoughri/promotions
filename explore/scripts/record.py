"""Record the Explore take from the running capture app.

    BAGGO_SIM=<udid> python3 scripts/record.py

The app is the real dev-flavor Baggo (../baggo-promo-30s/scripts/run_app.sh),
local-only, with demo data. Writes captures/iphone/explore.mov and explore.json (the
app's own touch log). Every run resets the demo data first.

Story: open the catalogs, add Pet Care Essentials, look through its illustrated items.
"""

import json
import os
import signal
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bg  # noqa: E402

OUT = os.path.join(bg.ROOT, "captures", "iphone")

FAVORITES = ["Milk", "Eggs", "Bread", "Apples", "Coffee"]
EXISTING = {
    "name": "Weekly groceries",
    "icon": "icon:grocery-market-basket",
    "items": ["Milk", "Eggs", "Bread", "Bananas"],
}


def pause(seconds):
    time.sleep(seconds)



def reset():
    bg.call("home")
    pause(1.0)
    bg.call("theme", scheme="graphite", mode="light")
    bg.call("seed", data=json.dumps({
        "wipe": True, "favorites": FAVORITES, "collections": [], "lists": [EXISTING],
    }))
    bg.call("clearrecent")
    bg.call("status", dark=1)
    pause(2.0)
    # Catalogs survive a wipe: take Pet Care out again so each run starts the same.
    bg.tap("tip:Menu")
    pause(1.0)
    bg.tap("Catalogs")
    pause(1.5)
    if any(e["t"].startswith("48 items") for e in bg.dump()):
        bg.tap("Pet Care Essentials")
        pause(1.5)
        bg.tap("Remove")
        pause(1.0)
        bg.tap("tip:Remove")
        pause(2.0)
    bg.call("home")
    pause(1.5)


class Recording:
    def __enter__(self):
        self.process = subprocess.Popen(
            ["xcrun", "simctl", "io", bg.UDID, "recordVideo", "--codec", "h264",
             "--force", os.path.join(OUT, "explore.mov")],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
        )
        for line in self.process.stderr:
            if "Recording started" in line:
                break
        pause(1.0)
        bg.call("clear")
        bg.call("mark")
        pause(1.0)
        return self

    def __exit__(self, kind, value, trace):
        pause(1.0)
        log = bg.call("log")
        self.process.send_signal(signal.SIGINT)
        self.process.wait(timeout=60)
        with open(os.path.join(OUT, "explore.json"), "w") as handle:
            json.dump(log, handle)
        print("explore recorded", len(log), "events")


def explore():
    reset()
    with Recording():
        pause(0.9)                      # the home
        bg.tap("tip:Menu")
        pause(1.1)
        bg.tap("Catalogs")              # the ready-made catalogs
        pause(1.5)
        bg.drag(200, 700, 200, 430, ms=700)   # look through them
        pause(0.7)
        bg.drag(200, 430, 200, 700, ms=600)
        pause(0.8)
        bg.tap("Pet Care Essentials")   # one that fits
        pause(2.0)
        bg.tap("Add catalog")
        pause(4.6)                      # added, it joins the installed ones
        bg.tap("Pet Care Essentials")
        pause(1.8)
        bg.tapxy(200, 393)              # its items
        pause(1.5)
        bg.drag(200, 650, 200, 300, ms=800)
        pause(0.5)
        bg.drag(200, 650, 200, 300, ms=800)
        pause(1.2)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    explore()
