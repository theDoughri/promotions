"""Record the Plan take from the running capture app.

    BAGGO_SIM=<udid> python3 scripts/record.py

The app is the real dev-flavor Baggo (../baggo-promo-30s/scripts/run_app.sh),
local-only, with demo data. Writes captures/iphone/plan.mov and plan.json (the
app's own touch log). Every run resets the demo data first.

Story: a list for a birthday, made and filled in seconds.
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

# This 402x874 pt screen: the round + button, the New list sheet's check, and
# the birthday-cake pin (second row, second column of the pins).
DISC = (360, 798)
SHEET_OK = (360, 143)
CAKE = (107, 450)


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


def reset():
    bg.call("home")
    pause(1.0)
    drop_catalog()
    bg.call("theme", scheme="graphite", mode="light")
    bg.call("seed", data=json.dumps({
        "wipe": True, "favorites": FAVORITES, "collections": [], "lists": [EXISTING],
    }))
    bg.call("clearrecent")  # seeding lists makes "Recent"; a first run has none
    bg.call("status", dark=1)
    pause(2.5)


class Recording:
    def __enter__(self):
        self.process = subprocess.Popen(
            ["xcrun", "simctl", "io", bg.UDID, "recordVideo", "--codec", "h264",
             "--force", os.path.join(OUT, "plan.mov")],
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
        with open(os.path.join(OUT, "plan.json"), "w") as handle:
            json.dump(log, handle)
        print("plan recorded", len(log), "events")


scrolled = False


def pick(name):
    """Tap an item in the catalog, scrolling down to it only if it is not on screen.

    The catalog lists recently used items first, so where an item sits depends
    on earlier takes; looking for it keeps every run the same story."""
    global scrolled
    for _ in range(10):
        try:
            bg.tapxy(*_where(name))
            return
        except LookupError:
            bg.call("drag", x1=200, y1=720, x2=200, y2=380, ms=330, hold=140)
            scrolled = True
            pause(0.5)
    raise LookupError(name)


def _where(name):
    e = bg.find(name, wait=0.5)
    return e["x"], e["y"]


def plan():
    reset()
    with Recording():
        pause(0.9)                      # the home, one list already on it
        bg.tapxy(*DISC)                 # a new list
        pause(0.75)
        bg.type_text("Birthday party", 55)
        pause(0.25)
        bg.tapxy(*CAKE)                 # its pin
        pause(0.45)
        bg.tapxy(*SHEET_OK)
        pause(1.2)                      # the catalog opens to fill it
        for name in ["Eggs", "Milk", "Baking Powder", "Butter"]:
            pick(name)
            pause(0.4)
        if scrolled:                    # scrolling down hides the round button
            bg.drag(200, 400, 200, 480, ms=240)
            pause(0.5)
        bg.tapxy(*DISC)                 # save
        pause(1.8)                      # back home, the list is there
        bg.tap("Birthday party")        # and open it
        pause(2.4)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    plan()
