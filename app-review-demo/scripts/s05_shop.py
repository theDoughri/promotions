import rec
from rec import bg, pause, tap, Recording
rec.sim()
ITEMS = ["Apples", "Avocados", "Bananas", "Tomatoes", "Eggs", "Milk", "Bagels", "Baguette"]
rec.reset(lists=[{"name": "Weekly Groceries", "icon": "icon:grocery-market-basket", "items": ITEMS}],
          favorites=["Milk", "Eggs"])

def swipe_done(name):
    y = bg.find(name, wait=2.0)["y"]
    bg.drag(40, y, 330, y, ms=350)

with Recording("s05_shop"):
    pause(0.8)
    tap("Weekly Groceries", after=2.0)
    tap("tip:Menu", after=1.0)
    tap("Store Layout", after=1.4)                 # the store's walking order
    tap("Supermarket", after=2.2)
    pause(1.0)
    for name in ["Apples", "Avocados", "Bananas"]:  # check off while walking the aisles
        swipe_done(name); pause(1.0)
    tap("tip:Collapse category", nth=0, after=1.2) # collapse a category ...
    tap("tip:Expand category", nth=0, after=1.2)   # ... and open it again
    for name in ["Tomatoes", "Bagels", "Baguette"]:
        swipe_done(name); pause(1.0)
    pause(1.5)                                     # progress bar; Eggs and Milk still to buy
