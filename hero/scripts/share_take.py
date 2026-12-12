"""The hero's Share take: two real accounts, both screens recorded, dev project only.

    BAGGO_SIM_A=<udid> BAGGO_SIM_B=<udid> python3 scripts/share_take.py

Needs run_app_cloud.sh running for A (8766) and B (8767), both signed in to the
dev system-test accounts, already sharing "Weekend Groceries" (see prepare()).
Writes captures/iphone/share-a.mov/.json and share-b.mov/.json. Offline notes:
the list is live only while both phones are online; the simulators deliver
Realtime slowly, so each tick is followed by the other phone's own sync.
"""

import json
import os
import signal
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bg  # noqa: E402
from lib import LIST, ICON, OUT, pause  # noqa: E402

UDID = {"a": os.environ.get("BAGGO_SIM_A"), "b": os.environ.get("BAGGO_SIM_B")}
PORT = {"a": "http://127.0.0.1:8766", "b": "http://127.0.0.1:8767"}
A_UID = "704e9823-aeb8-46c6-962c-010d134b37e4"
B_UID = "6e29edb1-8d87-401b-99f2-bf2b9e3f226b"
ITEMS = ["Milk", "Eggs", "Bread", "Bananas", "Tomatoes", "Coffee"]


def on(who):
    bg.BASE, bg.UDID = PORT[who], UDID[who]


def sql(statement):
    subprocess.run(["supabase", "db", "query", "--linked", statement], check=True,
                   capture_output=True, cwd=os.path.join(bg.ROOT, "..", ".."))


def prepare():
    """B holds a seat on A's list; both look at it, nothing ticked."""
    for who in "ab":
        on(who); bg.call("home"); bg.call("theme", scheme="graphite", mode="light"); bg.call("status", dark=1)
    sql(f"delete from public.shopping_list_members where user_id = '{B_UID}';"
        f"delete from public.friends where user_id in ('{A_UID}','{B_UID}') "
        f"and friend_id in ('{A_UID}','{B_UID}')")
    on("a")
    bg.call("seed", data=json.dumps({"wipe": True, "favorites": [], "collections": [],
                                     "lists": [{"name": LIST, "icon": ICON, "items": ITEMS}]}))
    pause(1.0); bg.call("sync"); pause(2.0)
    # A invites B by User ID, B accepts: setup, not filmed.
    on("a"); bg.tap(LIST); pause(1.6); bg.tap("tip:Menu"); pause(1.0); bg.tap("Invite members"); pause(1.3)
    bg.tap("field:", contains=True); pause(0.5); bg.type_text("maya", 90); pause(0.8)
    bg.tap("tip:Save"); pause(2.5); bg.call("home"); pause(1.0)
    on("b"); bg.call("sync"); pause(3.0)
    y = bg.find(LIST, wait=4.0)["y"]; bg.drag(40, y, 330, y, ms=350); pause(2.5)
    bg.call("sync"); pause(2.0)
    on("a"); bg.call("sync"); pause(2.0)
    for who in "ab":
        on(who); bg.call("home"); pause(0.8); bg.tap(LIST); pause(2.0)


def record(name, who):
    on(who)
    p = subprocess.Popen(["xcrun", "simctl", "io", UDID[who], "recordVideo", "--codec", "h264",
                          "--force", os.path.join(OUT, f"{name}.mov")],
                         stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    for line in p.stderr:
        if "Recording started" in line:
            break
    return p


def finish(name, who, p):
    on(who)
    log = bg.call("log")
    p.send_signal(signal.SIGINT); p.wait(timeout=60)
    json.dump(log, open(os.path.join(OUT, f"{name}.json"), "w"))


def swipe(who, name):
    on(who)
    y = bg.find(name, wait=2.0)["y"]
    bg.drag(40, y, 330, y, ms=350)


def film():
    pa = record("share-a", "a"); pb = record("share-b", "b")
    pause(1.0)
    for who in "ab":
        on(who); bg.call("clear"); bg.call("mark")
    pause(2.0)
    # B collects, A's list answers; then A collects, B's list answers.
    for who, other, name in [("b", "a", "Milk"), ("a", "b", "Bread"), ("b", "a", "Eggs")]:
        swipe(who, name); pause(0.8)
        on(other); bg.call("sync"); pause(2.6)
    pause(1.5)
    finish("share-a", "a", pa); finish("share-b", "b", pb)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    if "--film" not in sys.argv:
        prepare()
    if "--prepare" not in sys.argv:
        film()
