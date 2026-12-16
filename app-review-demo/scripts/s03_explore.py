import rec
from rec import bg, pause, tap, Recording
rec.sim()
rec.reset(lists=[{"name": "Weekly Groceries", "icon": "icon:grocery-market-basket",
                  "items": ["Apples", "Avocados", "Bagels", "Baguette"]}], favorites=["Apples"])
with Recording("s03_explore"):
    pause(0.8)
    bg.tapxy(378, 168); pause(2.0)                # the Items view: illustrated products
    bg.drag(200, 650, 200, 330, ms=500); pause(1.0)
    bg.drag(200, 650, 200, 330, ms=500); pause(1.0)
    tap("tip:Back", after=1.2)
    tap("tip:Menu", after=1.2)
    tap("Catalogs", after=1.8)                    # Manage Catalogs
    bg.drag(200, 700, 200, 250, ms=500); pause(1.4)
    e = bg.find("Japanese Grocery"); bg.tapxy(360, e["y"]); pause(2.6)   # its details
    tap("Add catalog", after=5.0)                 # needs the internet
    pause(1.0)
    tap("tip:Back", after=1.0); tap("tip:Back", after=1.4)
    tap("Weekly Groceries", after=1.8)
    tap("tip:Edit list", after=1.6)
    tap("field:", after=0.5)
    bg.type_text("miso", 90); pause(1.2)
    tap("Miso Paste", after=0.8)
    bg.type_text("\n"); pause(0.8)                    # keyboard's check key: done searching
    bg.drag(200, 400, 200, 520, ms=250); pause(0.8)   # the action disc returns on a pull down
    tap("tip:Save", after=2.4)
