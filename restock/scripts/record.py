"""Record the Restock take from the running capture app.

    BAGGO_SIM=<udid> python3 scripts/record.py

The app is the real dev-flavor Baggo (../baggo-promo-30s/scripts/run_app.sh),
local-only, with demo data. Writes captures/iphone/restock.mov and restock.json
(the app's own touch log). Every run resets the demo data first.

Story: A trip ends: what is left moves to Missing, and Missing becomes the next list.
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


def pause(seconds):
    time.sleep(seconds)


def drop_catalog(name="Pet Care Essentials"):
    """Catalogs survive a wipe: take one the Explore take added back out."""
    bg.tap("tip:Menu")
    pause(1.0)
    bg.tap("Catalogs")
    pause(1.5)
    if any(e["t"].startswith("48 items") for e in bg.dump()):
        bg.tap(name)
        pause(1.5)
        bg.tap("Remove")
        pause(1.0)
        bg.tap("tip:Remove")
        pause(2.0)
    bg.call("home")
    pause(1.5)


def reset(favorites, lists):
    bg.call("home")
    pause(1.0)
    drop_catalog()
    bg.call("theme", scheme="graphite", mode="light")
    bg.call("seed", data=json.dumps({
        "wipe": True, "favorites": favorites, "collections": [], "lists": lists,
    }))
    bg.call("clearrecent")  # seeding lists makes "Recent"; a first run has none
    bg.call("status", dark=1)
    pause(2.5)


NAME = "restock"


class Recording:
    def __enter__(self):
        self.process = subprocess.Popen(
            ["xcrun", "simctl", "io", bg.UDID, "recordVideo", "--codec", "h264",
             "--force", os.path.join(OUT, NAME + ".mov")],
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
        with open(os.path.join(OUT, NAME + ".json"), "w") as handle:
            json.dump(log, handle)
        print(NAME, "recorded", len(log), "events")


FAVORITES = ["Milk", "Eggs", "Bread"]
LISTS = [{"name": "Weekend shop", "icon": "icon:grocery-market-basket",
          "items": ["Milk", "Eggs", "Bread", "Bananas", "Tomatoes", "Coffee"]}]
BASKET_PIN = (170, 387)
CREATE = (360, 143)


def swipe_done(name):
    y = bg.find(name, wait=1.0)["y"]
    bg.drag(40, y, 330, y, ms=350)


def restock():
    reset(FAVORITES, LISTS)
    with Recording():
        pause(0.9)
        bg.tap("Weekend shop")
        pause(1.6)
        swipe_done("Tomatoes")          # a little got bought
        pause(1.1)
        bg.tap("tip:Menu")
        pause(1.0)
        bg.tap("Move remaining to Missing")
        pause(2.6)                      # "5 items moved to Missing"
        bg.tap("tip:Back")
        pause(1.5)                      # home: Missing carries the count
        bg.tap("Missing")
        pause(1.8)
        bg.tapxy(360, 798)              # Save as new list
        pause(1.2)
        bg.type_text("Next shop", 55)   # replaces the suggested name
        pause(0.3)
        bg.tapxy(*BASKET_PIN)
        pause(0.5)
        bg.tapxy(*CREATE)
        pause(1.6)                      # Missing is empty: it all moved to the list
        bg.tap("tip:Back")
        pause(1.6)                      # home: the next list is there
        bg.tap("Next shop")
        pause(2.2)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    restock()
