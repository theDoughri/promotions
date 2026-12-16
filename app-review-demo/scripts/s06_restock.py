import rec
from rec import bg, pause, tap, Recording
rec.sim()
ITEMS = ["Apples", "Avocados", "Bananas", "Tomatoes", "Eggs", "Milk", "Bagels", "Baguette"]
rec.reset(lists=[{"name": "Weekly Groceries", "icon": "icon:grocery-market-basket", "items": ITEMS,
                  "checked": 6}], favorites=["Milk", "Eggs", "Apples", "Bagels"])
with Recording("s06_restock"):
    pause(0.8)
    tap("Weekly Groceries", after=2.0)
    tap("tip:Menu", after=1.0)
    tap("Move remaining to Missing", after=2.0)    # what I did not find
    tap("tip:Back", after=1.6)
    tap("Missing", after=2.0)                      # Quick List > Missing
    tap("tip:Save as new list", after=1.4)
    bg.type_text("Restock", 70); pause(0.5)
    bg.tapxy(107, 387); pause(0.6)                 # cart pin
    tap("tip:Create list", after=2.2)
    print("AFTER", [(x["t"],x["y"]) for x in bg.dump() if "icon" not in x["t"]])
    tap("tip:Back", after=1.6)
    tap("Favorites", after=2.0)
    print("FAV", [(x["t"],x["y"]) for x in bg.dump() if "icon" not in x["t"]])
    tap("tip:Back", after=1.6)
    tap("Recent", after=2.0)
    print("REC", [(x["t"],x["y"]) for x in bg.dump() if "icon" not in x["t"]])
