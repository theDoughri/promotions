"""Record every take from the running capture app.

    BAGGO_SIM=<udid> python3 scripts/takes.py grocery install ...

Each take writes captures/iphone/<take>.mov and <take>.json (the app's own
touch log); sync.py lines the two up. Order matters: `grocery` wants only the
default catalog, `install` adds three, `world` and `report` need the rest.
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

# This 402x874 pt screen: the New list sheet and the round controls.
PIN_BASKET = (173, 387)
SHEET_OK = (360, 143)
DISC = (360, 798)


def pause(seconds):
    time.sleep(seconds)


def labels():
    return [e["t"] for e in bg.dump()]


def until(label, wait=90):
    bg.find(label, wait=wait, contains=False)


def home():
    bg.call("home")
    pause(1.5)
    bg.call("status", dark=1)
    pause(0.5)


def to_catalogs():
    home()
    bg.tap("tip:Menu")
    pause(1.2)
    bg.tap("Catalogs")
    pause(1.8)


class Recording:
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        path = os.path.join(OUT, f"{self.name}.mov")
        self.process = subprocess.Popen(
            ["xcrun", "simctl", "io", bg.UDID, "recordVideo",
             "--codec", "h264", "--force", path],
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
        with open(os.path.join(OUT, f"{self.name}.json"), "w") as handle:
            json.dump(log, handle)
        print(self.name, "recorded", len(log), "events")


def grocery():
    home()
    bg.call("seed", data=json.dumps({"wipe": True}))
    pause(3.5)                               # any toast goes
    bg.drag(60, 232, 390, 232, ms=300)
    pause(1.5)
    with Recording("grocery"):
        pause(0.4)
        bg.drag(340, 232, 90, 232, ms=500)   # the category shelves
        pause(0.8)
        bg.tapxy(*DISC)
        pause(0.7)
        bg.type_text("This week", 55)
        pause(0.2)
        bg.tapxy(*PIN_BASKET)
        pause(0.3)
        bg.tapxy(*SHEET_OK)
        pause(1.4)
        bg.drag(350, 158, 60, 158, ms=450)   # category chips
        pause(0.8)
        for item in ["Apples", "Avocados", "Almond Milk"]:
            bg.tap(item)
            pause(0.3)
        bg.drag(200, 700, 200, 360, ms=350)
        pause(1.2)
        for item in ["Bananas", "Basil", "Bay Leaves", "Beef Cubes"]:
            try:
                row = bg.find(item, wait=0.3)
            except LookupError:
                continue
            if 230 < row["y"] < 740:
                bg.tapxy(row["x"], row["y"])
                pause(0.3)
        bg.drag(200, 420, 200, 500, ms=240)  # brings the disc back
        pause(0.7)
        bg.tapxy(*DISC)
        pause(1.5)
        bg.tap("This week")
        pause(2.0)


def install():
    to_catalogs()
    with Recording("install"):
        pause(0.8)
        for name in ["Baby & Kids Essentials", "Pet Care Essentials",
                     "Household Essentials"]:
            bg.tap(name)
            until("Add catalog")
            pause(0.9)
            bg.tap("Add catalog")
            until("Manage Catalogs")
            pause(1.8)


def chip(name):
    """The filter chip for a catalog (its label carries a count)."""
    hit = next(e for e in bg.dump() if e["t"].startswith(name + "  "))
    bg.call("tap", x=hit["x"], y=hit["y"], hold=90)


def filtered(name, previous):
    bg.tap("tip:Filter items")
    pause(1.2)
    if previous:
        chip(previous)
        pause(0.35)
    chip(name)
    pause(0.45)
    bg.tap("tip:Done")
    pause(1.4)


def items_screen():
    home()
    bg.tapxy(363, 168)  # Quick List's grid: every item
    pause(2.0)


def shelves(take, names):
    items_screen()
    with Recording(take):
        previous = None
        for name in names:
            filtered(name, previous)
            previous = name
            bg.drag(200, 690, 200, 330, ms=420)
            pause(1.9)
    bg.tap("tip:Filter items")
    pause(1.0)
    chip(previous)
    pause(0.3)
    bg.tap("tip:Done")


def life():
    shelves("life", ["Baby & Kids Essentials", "Pet Care Essentials",
                     "Household Essentials"])


def world():
    shelves("world", ["Moroccan Grocery", "Japanese Grocery",
                      "Korean Grocery", "Khaliji Grocery",
                      "Asian Essentials"])


def browser():
    to_catalogs()
    with Recording("browser"):
        pause(0.5)
        for _ in range(3):
            bg.drag(200, 700, 200, 300, ms=380)
            pause(0.9)


def report():
    """The capture app answers the report itself: nothing leaves the phone."""
    bg.call("reports")  # today's allowance starts again
    items_screen()
    filtered("Moroccan Grocery", None)
    with Recording("report"):
        pause(0.5)
        bg.tap("Amlou")
        pause(1.5)
        bg.tap("tip:Menu")
        pause(1.1)
        bg.tap("Report an issue", nth=-1)
        pause(1.4)
        bg.tap("Translation not accurate")
        pause(0.8)
        bg.tap("tip:Submit report")
        pause(2.6)
        bg.tap("tip:Menu")
        pause(1.1)
        bg.tap("Moroccan Grocery")
        pause(1.5)
        for _ in range(3):
            if any(e["t"] == "Report an issue" for e in bg.dump()):
                break
            bg.drag(200, 700, 200, 350, ms=380)
            pause(1.0)
        bg.tap("Report an issue")
        pause(1.4)
        bg.tap("Missing items")
        pause(0.8)
        bg.tap("tip:Submit report")
        pause(2.8)


def toast_off():
    """Swipes a standing toast away: it can sit over the action button."""
    for e in bg.dump():
        if e["t"].startswith("Catalog added") or e["t"] == "Catalog removed":
            bg.drag(100, e["y"], 400, e["y"], ms=150)
            pause(1.0)


def regional():
    """Not filmed: installs the shelves `world`, `browser` and `report` need."""
    to_catalogs()
    for name in ["Asian Essentials", "Moroccan Grocery", "Khaliji Grocery",
                 "Japanese Grocery", "Chinese Grocery", "Korean Grocery"]:
        for _ in range(14):
            try:
                if 150 < bg.find(name, wait=0.5)["y"] < 740:
                    break
            except LookupError:
                pass
            bg.drag(200, 700, 200, 420, ms=600)
            pause(1.2)
        toast_off()
        bg.tap(name)
        end = time.time() + 90
        while True:
            seen = labels()
            # A name already in the pantry asks keep-mine first.
            answer = next((a for a in ("Add catalog", "Add and keep mine") if a in seen), None)
            if answer:
                break
            assert time.time() < end, seen
            pause(0.5)
        pause(0.5)
        bg.tap(answer)
        pause(2.0)
        until("Manage Catalogs", wait=200)
        pause(2.0)
        toast_off()
        print("installed", name)


def still():
    """The wall's phone: the catalog browser as it stands."""
    to_catalogs()
    pause(4.0)
    toast_off()
    bg.shot("catalogs-top")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for take in sys.argv[1:]:
        globals()[take]()
