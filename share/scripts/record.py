"""Record the Share take: two real accounts on two simulators, dev project only.

    scripts/run_app_cloud.sh <udid-A> 8766      # account A, the main one (recorded)
    scripts/run_app_cloud.sh <udid-B> 8767      # account B, the friend (off-screen)
    BAGGO_SIM_A=<udid-A> BAGGO_SIM_B=<udid-B> TEST_PASSWORDS=<json> python3 scripts/record.py

Only A's screen is recorded; B is driven through its own bridge so A's screen
shows a friend really accepting and ticking items off a shared list. The
accounts are the two system-test accounts on baggo_dev (`tool/system_tests`),
given a temporary password for the take (see README.md). Writes
captures/iphone/share.mov and share.json.

Story: invite a friend by User ID; once they join, what they collect appears
on your list, credited to them, as it happens.
"""

import json
import os
import signal
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bg  # noqa: E402

NAME = "share"
OUT = os.path.join(bg.ROOT, "captures", "iphone")
UDID_A = os.environ["BAGGO_SIM_A"]
UDID_B = os.environ["BAGGO_SIM_B"]
A_UID = "704e9823-aeb8-46c6-962c-010d134b37e4"   # systest-a, the main account
B_UID = "6e29edb1-8d87-401b-99f2-bf2b9e3f226b"   # systest-b, User ID "maya"
FRIEND_ID = "maya"
LIST = {"name": "Sunday barbecue", "icon": "icon:grocery-market-basket",
        "items": ["BBQ Sauce", "Beef Steak", "Chicken Wings", "Cola", "Sausages", "Watermelon"]}


def on_a():
    bg.BASE, bg.UDID = "http://127.0.0.1:8766", UDID_A


def on_b():
    bg.BASE, bg.UDID = "http://127.0.0.1:8767", UDID_B


def pause(seconds):
    time.sleep(seconds)


def sql(statement):
    subprocess.run(["supabase", "db", "query", "--linked", statement],
                   check=True, capture_output=True, cwd=os.path.join(bg.ROOT, "..", ".."))


def swipe_done(name):
    y = bg.find(name, wait=2.0)["y"]
    bg.drag(40, y, 330, y, ms=350)


def reset():
    """Both accounts back to a stranger's state: no friendship, no seat, one list."""
    on_a(); bg.call("home")
    on_b(); bg.call("home")
    pause(1.0)
    # The server's side of the last take (baggo_dev, the two test accounts only).
    sql(f"delete from public.shopping_list_members where user_id = '{B_UID}';"
        f"delete from public.friends where user_id in ('{A_UID}','{B_UID}') "
        f"and friend_id in ('{A_UID}','{B_UID}')")
    for who in (on_a, on_b):
        who()
        bg.call("theme", scheme="graphite", mode="light")
        bg.call("status", dark=1)
    # B is never wiped: it holds A's shared list, which it may not delete (the
    # server refuses its tombstones); losing the seat is how its copy goes.
    on_a()
    bg.call("seed", data=json.dumps({"wipe": True, "favorites": [], "collections": [], "lists": [LIST]}))
    pause(1.0)
    bg.call("sync"); pause(2.0)
    on_b(); bg.call("sync"); pause(2.0)
    on_a(); bg.call("sync"); pause(2.0)


class Recording:
    def __enter__(self):
        self.process = subprocess.Popen(
            ["xcrun", "simctl", "io", bg.UDID, "recordVideo", "--codec", "h264",
             "--force", os.path.join(OUT, NAME + ".mov")],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
        )
        for line in self.process.stderr:
            if "Recording started" in line:
                break
        pause(1.0)
        bg.call("clear")
        bg.call("mark")
        pause(1.0)
        return self

    def __exit__(self, kind, value, trace):
        pause(1.0)
        on_a()
        log = bg.call("log")
        self.process.send_signal(signal.SIGINT)
        self.process.wait(timeout=60)
        with open(os.path.join(OUT, NAME + ".json"), "w") as handle:
            json.dump(log, handle)
        print(NAME, "recorded", len(log), "events")


FAVORITES = ["Milk", "Eggs", "Bread", "Apples", "Coffee"]
LISTS = [{"name": "Weekly groceries", "icon": "icon:grocery-market-basket",
          "items": ["Milk", "Eggs", "Bread", "Bananas"]}]
EGG_PIN = (233, 450)    # the toast-and-egg pin, second row of the icon grid
SAVE = (360, 139)       # the sheet's round check


def share():
    reset()
    on_a()
    with Recording():
        pause(0.9)                      # the home, one list on it
        bg.tap("Sunday barbecue")
        pause(1.6)
        bg.tap("tip:Menu")
        pause(1.0)
        bg.tap("Invite members")
        pause(1.3)
        bg.tap("field:", contains=True)
        pause(0.5)
        bg.type_text(FRIEND_ID, 90)     # a friend's User ID
        pause(0.8)
        bg.tap("tip:Save")
        pause(2.2)                      # "Invitation sent"
        # --- off-screen: the friend joins ---
        on_b(); bg.call("sync"); pause(3.0)
        swipe_done("Sunday barbecue")           # accept
        pause(2.5); bg.call("sync"); pause(1.5)
        bg.tap("Sunday barbecue"); pause(2.0)   # and opens the list
        on_a(); bg.call("sync"); pause(3.0)
        # --- back on A: the friend shops, A sees it as it happens ---
        # (A's own sync stands in for the live update, which the simulators
        # only deliver on a slow schedule.)
        for name in ["Beef Steak", "Watermelon"]:
            on_b(); swipe_done(name)
            pause(0.8)
            on_a(); bg.call("sync"); pause(2.2)
        swipe_done("Chicken Wings")     # one of A's own
        pause(1.8)
        on_b(); swipe_done("Cola")
        pause(0.8)
        on_a(); bg.call("sync"); pause(2.2)
        bg.tap("tip:Expand category")   # everything collected so far
        pause(3.0)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    share()
