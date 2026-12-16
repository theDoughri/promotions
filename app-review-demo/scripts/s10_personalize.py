import rec
from rec import bg, pause, tap, Recording
rec.sim()
rec.reset(lists=[{"name": "Weekly Groceries", "icon": "icon:grocery-market-basket",
                  "items": ["Apples", "Avocados", "Bagels", "Baguette", "Milk", "Eggs"], "checked": 2}],
          favorites=["Milk", "Eggs"])

def scheme(name, home=True):
    tap("Color scheme", after=1.0); tap(name, after=1.6)

with Recording("s10_personalize"):
    pause(0.6)
    tap("tip:Menu", after=1.2)
    tap("Appearance", after=1.4)
    for name in ["Apricot", "Olive", "Midnight", "Mono", "Graphite"]:
        scheme(name)
    tap("Theme", after=1.0); tap("Dark", after=1.8)       # light and dark
    scheme("Apricot"); pause(0.6)
    tap("Theme", after=1.0); tap("Light", after=1.4)
    scheme("Graphite", False)
    tap("Text size", after=1.0); tap("Large", after=2.0)   # adjustable text size
    tap("Text size", after=1.0); tap("Medium", after=1.4)
    tap("tip:Back", after=1.2)
    tap("Language & region", after=1.4)
    tap("Language", after=1.6)                             # the available languages
    print([x["t"] for x in bg.dump() if "icon" not in x["t"]])
    bg.drag(200, 650, 200, 300, ms=500); pause(1.2)
    bg.drag(200, 650, 200, 300, ms=500); pause(1.2)
    tap("tip:Cancel", after=1.0)
    tap("tip:Back", after=1.2)
    tap("Units", after=1.8)
    pause(1.0)
