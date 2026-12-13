"""The six hero takes, one per pillar, on the local-only capture app.

    BAGGO_SIM=<udid> python3 scripts/takes.py plan|explore|collect|shop|restock|all

Share is two online accounts and lives in share_take.py. Each take writes
captures/iphone/<name>.mov and <name>.json.
"""

import sys

from lib import *  # noqa: F401,F403

WEEKEND = {"name": LIST, "icon": ICON, "items": []}


def plan():
    """An empty list; the picker fills it in seconds."""
    reset([WEEKEND])
    with Recording("plan"):
        pause(0.8)
        bg.tap(LIST)
        pause(1.2)
        bg.tapxy(*DISC)                 # Edit list: the item picker
        pause(1.3)
        for name in ["Milk", "Bread", "Eggs", "Bananas"]:
            pick(name)
            pause(0.5)
        bg.tapxy(*DISC)                 # save
        pause(2.2)                      # the list, ready


def explore():
    reset([{**WEEKEND, "items": ["Milk", "Bread", "Eggs", "Bananas"]}])
    with Recording("explore"):
        pause(0.8)
        bg.tap("tip:Menu")
        pause(1.0)
        bg.tap("Catalogs")
        pause(1.6)
        bg.drag(200, 700, 200, 430, ms=700)
        pause(0.6)
        bg.drag(200, 430, 200, 700, ms=600)
        pause(0.6)
        bg.tap("Household Essentials")
        pause(1.8)
        bg.tap("Add catalog")
        pause(5.0)                      # preparing, then added (cut in the edit)
        bg.tap("Household Essentials")
        pause(1.6)
        bg.tapxy(200, 393)              # its items
        pause(1.4)
        bg.drag(200, 650, 200, 300, ms=800)
        pause(1.5)


def collect():
    reset([{**WEEKEND, "items": ["Milk", "Eggs", "Bread"]}], collections=[STAPLES],
          notes={"Bananas": "Firm, not fully ripe"})
    with Recording("collect"):
        pause(0.8)
        bg.tap("Weekly staples")        # a collection of the products used most
        pause(1.8)
        bg.tap("Bananas")               # one of them, made personal: photo and note
        pause(2.2)
        bg.tap("Add to a list")
        pause(1.2)
        bg.tap(LIST)
        pause(2.2)


def shop():
    reset([{**WEEKEND, "items": ["Bananas", "Milk", "Eggs", "Bread", "Tomatoes", "Chicken Breast", "Rice", "Coffee"]}])
    with Recording("shop"):
        pause(0.8)
        bg.tap(LIST)
        pause(1.5)
        bg.tap("tip:Menu")
        pause(0.9)
        bg.tap("Store Layout")
        pause(1.0)
        bg.tap("Supermarket")           # the shelves follow the store
        pause(2.0)
        for name in ["Bananas", "Bread", "Eggs"]:
            swipe(name)                 # into the basket
            pause(1.2)
        pause(0.8)


def restock():
    reset([{**WEEKEND, "items": ["Milk", "Eggs", "Bread", "Bananas"], "checked": 3}])
    with Recording("restock"):
        pause(0.8)
        bg.tap(LIST)
        pause(1.4)
        swipe("Bananas", right=False)   # the one still to buy: left lane
        pause(1.0)
        bg.tap("Missing")               # flag it as missing by hand
        pause(1.6)
        bg.tap("tip:Back")
        pause(1.4)
        bg.tap("Missing")               # the Quick List: what to bring back
        pause(3.8)


TAKES = {"plan": plan, "explore": explore, "collect": collect, "shop": shop, "restock": restock}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    for name in (TAKES if which == "all" else [which]):
        TAKES[name]()
