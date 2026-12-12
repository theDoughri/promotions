"""Shared pieces of the hero takes: reset, recording, the app's own touch log.

Every take starts from the same demo account state, so the six scenes tell one
story about one list: "Weekend Groceries".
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
LIST = "Weekend Groceries"
ICON = "icon:grocery-market-basket"
STAPLES = {"name": "Weekly staples", "icon": "icon:grocery-market-basket",
           "items": ["Milk", "Eggs", "Bread", "Bananas", "Oat Milk"]}
FAVORITES = ["Milk", "Eggs", "Bread", "Bananas"]
DISC = (360, 798)           # the round action button


def pause(seconds):
    time.sleep(seconds)


def drop_catalogs(names=("Household Essentials", "Pet Care Essentials")):
    """Catalogs survive a wipe: take the ones a take added back out."""
    bg.tap("tip:Menu")
    pause(1.0)
    bg.tap("Catalogs")
    pause(1.5)
    for name in names:
        rows = {e["t"]: e for e in bg.dump()}
        installed = [e for e in bg.dump() if "items ·" in e["t"] and name != ""]
        # an installed catalog sits in the top block, with its item count under it
        top = [e for e in bg.dump() if e["t"] == name and e["y"] < 330]
        if top:
            bg.tap(name)
            pause(1.5)
            bg.tap("Remove")
            pause(1.0)
            bg.tap("tip:Remove")
            pause(2.0)
    bg.call("home")
    pause(1.5)


def reset(lists, collections=(), favorites=FAVORITES, notes=None):
    bg.call("home")
    pause(1.0)
    bg.call("theme", scheme="graphite", mode="light")
    drop_catalogs()
    bg.call("seed", data=json.dumps({
        "wipe": True, "favorites": list(favorites),
        "collections": list(collections), "lists": list(lists),
    }))
    for item, text in (notes or {}).items():
        bg.call("note", item=item, text=text)
    bg.call("clearrecent")
    bg.call("status", dark=1)
    pause(2.5)


class Recording:
    """simctl records the screen; the app logs every touch against its own clock."""

    def __init__(self, name):
        self.name = name

    def __enter__(self):
        self.process = subprocess.Popen(
            ["xcrun", "simctl", "io", bg.UDID, "recordVideo", "--codec", "h264",
             "--force", os.path.join(OUT, self.name + ".mov")],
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
        with open(os.path.join(OUT, self.name + ".json"), "w") as handle:
            json.dump(log, handle)
        print(self.name, "recorded", len(log), "events")


def swipe(name, right=True):
    y = bg.find(name, wait=2.0)["y"]
    if right:
        bg.drag(40, y, 330, y, ms=350)
    else:
        bg.drag(360, y, 250, y, ms=300)


def pick(name):
    """Tap an item in a picker, paging down to it only if it is not on screen."""
    for _ in range(10):
        try:
            e = bg.find(name, wait=0.5)
            bg.tapxy(e["x"], e["y"])
            return
        except LookupError:
            bg.call("drag", x1=200, y1=720, x2=200, y2=380, ms=330, hold=140)
            pause(0.5)
    raise LookupError(name)
