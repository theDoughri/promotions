import rec
from rec import bg, pause, tap, Recording
rec.sim()
rec.reset()
with Recording("s09_pro"):
    pause(0.8)
    tap("tip:Menu", after=1.4)
    tap("Baggo Pro", after=5.0)     # introductory offer: everything free, nothing to buy
