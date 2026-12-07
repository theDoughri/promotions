"""Record every take of the video from the running capture app.

    python3 scripts/takes.py [compare create shop reuse stills]

Each video take writes captures/iphone/<take>.mov and <take>.json (the app's own
touch log). process.py lines the two up. Every take resets the demo data first,
so any one of them can be re-recorded on its own.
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
BREAKFAST = {
    "name": "Breakfast",
    "icon": "icon:breakfast-plate",
    "items": ["Oats", "Greek Yogurt", "Bananas", "Honey", "Orange Juice"],
}
WEEKEND = {
    "name": "Weekend groceries",
    "icon": "icon:grocery-market-basket",
    "items": [
        "Bananas", "Strawberries", "Avocados", "Tomatoes", "Milk",
        "Mozzarella", "Baguette", "Spaghetti", "Olive Oil",
    ],
}
BBQ = {
    "name": "Friday barbecue",
    "icon": "icon:barbecue-grill",
    "items": ["Sausages", "Chicken Wings", "BBQ Sauce", "Cola", "Lemons"],
    "checked": 2,
}
PASTA = {
    "name": "Pasta night",
    "icon": "icon:pasta-bowl",
    "items": ["Spaghetti", "Tomato Sauce", "Parmesan", "Basil", "Garlic"],
}

# Where the pins sit on the New list sheet, and the two round controls.
PINS = {"bag": (45, 387), "cart": (107, 387), "taco": (357, 450)}
SHEET_OK = (360, 143)
DISC = (360, 798)


def pause(seconds):
    time.sleep(seconds)


def reset(lists=(), favorites=FAVORITES, collections=(BREAKFAST,)):
    bg.call("home")
    pause(1.0)
    bg.call("theme", scheme="graphite", mode="light")
    bg.call(
        "seed",
        data=json.dumps(
            {
                "wipe": True,
                "favorites": list(favorites),
                "collections": list(collections),
                "lists": list(lists),
            }
        ),
    )
    bg.call("status", dark=1)
    pause(2.5)


class Recording:
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        path = os.path.join(OUT, f"{self.name}.mov")
        self.process = subprocess.Popen(
            ["xcrun", "simctl", "io", bg.UDID, "recordVideo",
             "--codec", "h264", "--force", path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            text=True,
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
        with open(os.path.join(OUT, f"{self.name}.json"), "w") as handle:
            json.dump(log, handle)
        print(self.name, "recorded", len(log), "events")


def new_list(name, pin, gap):
    bg.tapxy(*DISC)
    pause(0.55)
    bg.type_text(name, gap)
    pause(0.12)
    bg.tapxy(*PINS[pin])
    pause(0.22)
    bg.tapxy(*SHEET_OK)


def compare():
    reset()
    with Recording("compare"):
        new_list("Groceries", "bag", 40)
        pause(0.75)
        bg.tap("Favorites")
        pause(0.4)
        for item in FAVORITES:
            bg.tap(item)
            pause(0.16)
        pause(0.15)
        bg.tapxy(*DISC)
        pause(2.0)


def create():
    reset(lists=(WEEKEND,))
    with Recording("create"):
        pause(0.3)
        new_list("Taco night", "taco", 55)
        pause(1.1)
        for item in ["Avocados", "Tomatoes"]:
            bg.tap(item)
            pause(0.3)
        bg.call("drag", x1=200, y1=700, x2=200, y2=420, ms=300, hold=140)
        pause(0.7)
        rows = [e for e in bg.dump() if 90 < e["x"] and 230 < e["y"] < 700
                and e["h"] == 20]
        for row in [r for r in rows if r["y"] > 260][0:6:2]:
            print("tap", row["t"], row["y"])
            bg.tapxy(row["x"], row["y"])
            pause(0.3)
        # The action disc hides while scrolling down; a short pull brings it back.
        bg.drag(200, 420, 200, 500, ms=240)
        pause(0.6)
        bg.tapxy(*DISC)
        pause(1.6)
        bg.tap("Taco night")
        pause(2.0)


def shop():
    reset(lists=(WEEKEND,))
    bg.tap("Weekend groceries")
    pause(2.0)
    with Recording("shop"):
        pause(0.4)
        for item in ["Avocados", "Bananas", "Strawberries", "Tomatoes"]:
            row = bg.find(item)
            bg.drag(70, row["y"], 375, row["y"], ms=240)
            pause(0.75)
        bg.drag(200, 680, 200, 300, ms=380)
        pause(1.1)
        for item in ["Spaghetti", "Olive Oil"]:
            try:
                row = bg.find(item, wait=0.5)
                bg.drag(70, row["y"], 375, row["y"], ms=240)
                pause(0.8)
            except LookupError:
                print("skipped", item)
        pause(0.8)


def reuse():
    reset(lists=(WEEKEND,))
    with Recording("reuse"):
        pause(0.3)
        bg.tap("Breakfast")
        pause(1.2)
        bg.tap("tip:Back")
        pause(0.8)
        bg.tap("Favorites")
        pause(1.2)
        bg.tapxy(*DISC)
        pause(0.9)
        bg.tapxy(*PINS["cart"])
        pause(0.4)
        bg.tapxy(*SHEET_OK)
        pause(1.0)
        bg.tap("tip:Back")
        pause(1.8)


def stills():
    lists = (PASTA, BBQ, WEEKEND)
    reset(lists=lists)
    bg.shot("home-lists")
    bg.tap("Friday barbecue")
    pause(2.0)
    bg.shot("list")
    bg.call("home")
    pause(1.0)
    bg.tap("Breakfast")
    pause(2.0)
    bg.shot("collection")
    bg.call("home")
    pause(1.0)
    bg.tapxy(*DISC)
    pause(0.8)
    bg.type_text("Sunday", 30)
    bg.tapxy(*PINS["bag"])
    pause(0.3)
    bg.tapxy(*SHEET_OK)
    pause(2.5)
    bg.shot("catalog")
    for scheme, mode in [("apricot", "light"), ("olive", "light"),
                         ("midnight", "dark")]:
        reset(lists=lists)
        bg.call("theme", scheme=scheme, mode=mode)
        bg.call("status", dark=0 if mode == "dark" else 1)
        pause(2.0)
        bg.shot(f"home-{scheme}")
    reset(lists=lists)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for take in sys.argv[1:] or ["compare", "create", "shop", "reuse", "stills"]:
        globals()[take]()
