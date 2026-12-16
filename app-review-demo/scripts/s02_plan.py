import json, rec
from rec import bg, pause, tap, Recording
rec.sim()
FAV = ["Milk", "Eggs", "Bread", "Apples"]
rec.reset(favorites=FAV)
with Recording("s02_plan"):
    pause(0.8)
    tap("tip:Add a new list", after=1.0)
    bg.type_text("Weekly Groceries", 60); pause(0.6)
    bg.tapxy(43, 387); pause(0.8)                 # a list pin
    tap("tip:Create list", after=1.8)
    for i in ["Almond Milk", "Apples", "Avocados", "Bagels", "Baguette"]:
        tap(i, after=0.45)
    pause(0.6)
    tap("tip:Save", after=1.6)
    tap("Weekly Groceries", after=1.8)             # open the list
    tap("tip:Menu", after=1.0)
    tap("Add note", after=0.8)
    tap("field:", after=0.5)
    bg.type_text("Sunday shop, the corner market", 55); pause(0.8)
    tap("tip:Done", after=1.2)
    # quantity and unit
    tap("kg", after=1.4)
    tap("tip:Increase", after=0.5); tap("tip:Increase", after=0.8)
    tap("tip:Save", after=1.3)
    tap("tip:Back", after=1.4)
    # a second list, for an occasion
    tap("tip:Add a new list", after=1.0)
    bg.type_text("Birthday party", 60); pause(0.5)
    bg.tapxy(107, 450); pause(0.6)                # the cake pin
    tap("tip:Create list", after=1.6)
    for i in ["Almond Milk", "Apples"]:
        tap(i, after=0.45)
    tap("tip:Save", after=1.6)
    # pin a frequently used list: swipe right on the list card
    y = bg.find("Weekly Groceries")["y"]
    bg.drag(40, y, 140, y, ms=350); pause(1.0)    # short swipe parks the actions
    bg.shot("rv-pin")
    print([e["t"] for e in bg.dump()])
    tap("Pin", dy=-14, after=2.0)
