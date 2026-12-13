"""Record the Shop take from the running capture app.

    BAGGO_SIM=<udid> python3 scripts/record.py

The app is the real dev-flavor Baggo (../baggo-promo-30s/scripts/run_app.sh),
local-only, with demo data. Writes captures/iphone/shop.mov and shop.json
(the app's own touch log). Every run resets the demo data first.

Story: A list walked in store order: pick the Supermarket layout, then swipe items off as they go in the basket.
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


NAME = "shop"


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


LISTS = [{"name": "Saturday shop", "icon": "icon:grocery-market-basket",
          "items": ["Bananas", "Tomatoes", "Milk", "Eggs", "Bread", "Chicken Breast", "Rice", "Coffee"]}]


def swipe_done(name):
    """Swipe a row to the right: Done."""
    y = bg.find(name, wait=1.0)["y"]
    bg.drag(40, y, 330, y, ms=350)


def shop():
    reset([], LISTS)
    with Recording():
        pause(0.9)
        bg.tap("Saturday shop")
        pause(1.8)                      # the list, shelf by shelf
        bg.tap("tip:Menu")
        pause(1.0)
        bg.tap("Store Layout")
        pause(1.1)
        bg.tap("Supermarket")           # the shelves follow the store's aisles
        pause(2.2)
        for name in ["Bananas", "Bread", "Eggs", "Milk"]:
            swipe_done(name)            # into the basket as they go in
            pause(1.2)
        pause(0.6)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    shop()
