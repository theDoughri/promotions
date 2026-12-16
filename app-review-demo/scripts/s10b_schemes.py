import rec
from rec import bg, pause, Recording
rec.sim()
rec.reset(lists=[{"name": "Weekly Groceries", "icon": "icon:grocery-market-basket",
                  "items": ["Apples", "Avocados", "Bagels", "Baguette", "Milk", "Eggs"], "checked": 2},
                 {"name": "Birthday party", "icon": "icon:birthday-cake", "items": ["Almond Milk", "Apples"]}],
          favorites=["Milk", "Eggs"])
SCHEMES = ["graphite", "apricot", "olive", "midnight", "mono"]
with Recording("s10b_schemes"):
    pause(1.0)
    for mode in ["light", "dark"]:
        for s in SCHEMES:
            bg.call("theme", scheme=s, mode=mode)
            bg.call("status", dark=1 if mode == "light" else 0)
            pause(2.0)
    bg.call("theme", scheme="graphite", mode="light"); bg.call("status", dark=1)
    pause(1.5)
