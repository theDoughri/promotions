import rec
from rec import bg, pause, tap, Recording
rec.sim()
rec.reset(lists=[{"name": "Weekly Groceries", "icon": "icon:grocery-market-basket",
                  "items": ["Apples", "Avocados", "Bagels", "Baguette"]}])
with Recording("s04_collect"):
    pause(0.8)
    bg.tapxy(378, 168); pause(1.8)                 # Items
    tap("Avocados", after=2.2)                     # an item: Missing / Favorites / lists / collections
    tap("Favorites", dy=0, after=1.4)              # mark as a favorite
    tap("tip:Back", after=1.2)
    # a custom collection
    tap("tip:Add", after=1.0)
    tap("New collection", after=1.4)
    bg.type_text("Breakfast", 70); pause(0.5)
    bg.tapxy(107, 450); pause(0.6)
    tap("tip:Save", after=1.6)
    for i in ["Almond Milk", "Bagels", "Baguette"]:
        tap(i, after=0.45)
    tap("tip:Save", after=2.0)
    # a product of my own
    tap("tip:Add", after=1.0)
    tap("New item", after=1.6)
    bg.type_text("Homemade granola", 70); pause(0.5)
    tap("Unit", after=1.2); tap("bag", after=1.0)
    tap("Category", after=1.3); tap("Bakery", after=1.0)
    bg.drag(200, 500, 200, 200, ms=400); pause(0.8)   # a drag closes the keyboard
    tap("field:", nth=-1, after=0.6)
    bg.type_text("Crunchy, with honey. Not the sweet kind.", 55); pause(1.0)
    tap("tip:Save", after=2.2)
    # retrieve it from the personal library
    tap("field:", after=0.6)
    bg.type_text("granola", 90); pause(1.8)
