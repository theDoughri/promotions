"""Shared recorder for the review demo: talks to the capture app's bridge
(promotions/baggo-promo-30s/scripts/capture_main.dart) and records a simulator.
Each take writes recordings/<name>.mov + <name>.json (the app's own touch log).
"""
import json, os, signal, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "..", "baggo-promo-30s", "scripts"))
import bg  # noqa: E402

OUT = os.path.join(ROOT, "recordings")
os.makedirs(OUT, exist_ok=True)
DISC = (360, 798)


def pause(s):
    time.sleep(s)


def sim(port=8765, udid=None):
    bg.BASE = f"http://127.0.0.1:{port}"
    bg.UDID = udid or open(os.path.join(HERE, ".simA")).read().strip()


def reset(lists=(), favorites=(), collections=(), scheme="graphite", mode="light"):
    bg.call("home"); pause(1.0)
    bg.call("theme", scheme=scheme, mode=mode)
    bg.call("seed", data=json.dumps({"wipe": True, "favorites": list(favorites),
                                      "collections": list(collections), "lists": list(lists)}))
    bg.call("status", dark=1 if mode == "light" else 0)
    pause(2.5)


class Recording:
    def __init__(self, name):
        self.name = name

    def __enter__(self):
        self.p = subprocess.Popen(
            ["xcrun", "simctl", "io", bg.UDID, "recordVideo", "--codec", "h264", "--force",
             os.path.join(OUT, f"{self.name}.mov")],
            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
        for line in self.p.stderr:
            if "Recording started" in line:
                break
        pause(1.0); bg.call("clear"); bg.call("mark"); pause(1.0)
        return self

    def __exit__(self, *a):
        pause(3.0)
        log = bg.call("log")
        self.p.send_signal(signal.SIGINT); self.p.wait(timeout=60)
        json.dump(log, open(os.path.join(OUT, f"{self.name}.json"), "w"))
        print(self.name, "recorded", len(log), "events")


def tap(label, nth=0, after=0.9, **kw):
    bg.tap(label, nth, **kw); pause(after)
