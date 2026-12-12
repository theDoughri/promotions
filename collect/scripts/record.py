"""Record the Collect take from the running capture app.

    BAGGO_SIM=<udid> python3 scripts/record.py

The app is the real dev-flavor Baggo (../baggo-promo-30s/scripts/run_app.sh),
local-only, with demo data. Writes captures/iphone/collect.mov and collect.json
(the app's own touch log). Every run resets the demo data first.

Story: Favorites become a collection: an item is added to a new "Breakfast" collection, which joins the Quick List.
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


NAME = "collect"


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


FAVORITES = ["Milk", "Eggs", "Bread", "Apples", "Coffee"]
LISTS = [{"name": "Weekly groceries", "icon": "icon:grocery-market-basket",
          "items": ["Milk", "Eggs", "Bread", "Bananas"]}]
EGG_PIN = (233, 450)    # the toast-and-egg pin, second row of the icon grid
SAVE = (360, 139)       # the sheet's round check


def collect():
    reset(FAVORITES, LISTS)
    with Recording():
        pause(0.9)                      # the home
        bg.tap("Favorites")             # the products you love
        pause(1.5)
        bg.tap("Apples")                # one of them, its own page
        pause(1.8)
        bg.tap("Add to a collection")
        pause(1.0)
        bg.tap("New collection")
        pause(1.0)
        bg.type_text("Breakfast", 55)
        pause(0.3)
        bg.tapxy(*EGG_PIN)
        pause(0.5)
        bg.tapxy(*SAVE)
        pause(2.2)                      # "Added to Breakfast"
        bg.tap("tip:Back")
        pause(0.8)
        bg.tap("tip:Back")
        pause(1.4)                      # home: Breakfast is in the Quick List
        bg.tap("Breakfast")
        pause(2.0)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    collect()
