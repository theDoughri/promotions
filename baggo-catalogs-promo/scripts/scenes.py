"""Write the scene files that hold a phone (scenes/grocery|life|world|report.html).

    python3 scripts/scenes.py

intro.html and outro.html are the first promo's own; wall.html is hand-written.
"""

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "timeline.json")) as handle:
    duration = {s["id"]: s["duration"] for s in json.load(handle)["scenes"]}
LEAD = 0.35


def scene(name, width, top, ground, extra_css, extra_html, script, reveal, float_to=(-8, 7)):
    left = (1080 - round(width * 1.056)) // 2
    html = f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; }}
    #{name}-world {{ background: {ground}; }}
{extra_css}
  </style>
  <div id="root" data-composition-id="{name}" data-width="1080" data-height="1920">
    <div class="world" id="{name}-world">
{extra_html}
      <div class="stage">
        <div class="rig" id="{name}-rig" style="left:{left}px;top:{top}px">
          <div class="phone" style="--w:{width}px">
            <div class="screen">
              <video id="{name}-video" class="clip" src="assets/video/{name}.mp4" data-start="0" data-duration="{duration[name] + LEAD:.3f}" data-track-index="1" muted playsinline></video>
              <div class="touches" id="{name}-touches"></div>
            </div>
          </div>
        </div>
      </div>
      <div id="{name}-floaters" data-layout-ignore></div>
    </div>
  </div>
  <script>
    (() => {{
      const tl = gsap.timeline({{ paused: true }});
      const $ = (s) => document.querySelector(s);
      const L = window.Baggo.LEAD;
      const D = window.DATA.duration["{name}"];
      const C = window.CATALOGS;
      window.Baggo.reveal(tl, $("#{name}-world"), {reveal[0]}, {reveal[1]});
      window.Baggo.float(tl, $("#{name}-rig"), D + L, {float_to[0]}, {float_to[1]});
      window.Baggo.touches(tl, $("#{name}-touches"), "{name}", {width}, L);
      const swapCaption = (id, key, at, until) => {{
        window.Baggo.caption(tl, $(id), key, at);
        if (until) tl.to(id, {{ opacity: 0, y: -30, duration: 0.16, ease: "power2.in" }}, until - 0.16);
      }};
{script}
      window.__timelines["{name}"] = tl;
    }})();
  </script>
</template>
"""
    with open(os.path.join(ROOT, "scenes", f"{name}.html"), "w") as handle:
        handle.write(html)


scene(
    "grocery", 540, 560, "var(--lime)",
    "    #grocery-title { top: 226px; font-size: 76px; }",
    '      <div class="caption" id="grocery-title"></div>',
    """      swapCaption("#grocery-title", "grocery", L);
      window.Baggo.floaters(tl, $("#grocery-floaters"), C.grocery.art, 0.7, D + L - 0.25);""",
    (540, 1100),
)

scene(
    "life", 540, 560, "#e6efff",
    "    .life-title { top: 290px; font-size: 90px; }",
    "\n".join(f'      <div class="caption life-title" id="life-title-{i}"></div>' for i in range(3)),
    """      const beats = [["lifeBaby", "baby-kids", "#e6efff"], ["lifePet", "pet-care", "#ffeeda"], ["lifeHome", "household", "#ddf3ee"]];
      beats.forEach(([key, folder, tint], i) => {
        const from = i ? L + i * 2.5 : L;
        const to = i < 2 ? L + (i + 1) * 2.5 : 0;
        swapCaption(`#life-title-${i}`, key, from, to);
        if (i) tl.to("#life-world", { backgroundColor: tint, duration: 0.3 }, from - 0.15);
        // The pictures arrive once the catalog is on the phone.
        window.Baggo.floaters(tl, $("#life-floaters"), C[folder].art, from + 0.85, L + (i + 1) * 2.5 - 0.25,
          [[26, 700, 210, -10], [848, 860, 210, 9], [30, 1320, 200, 8], [850, 1450, 205, -8]]);
        // A small turn of the phone marks each new catalog.
        if (i) tl.fromTo("#life-video", { scale: 1.04 }, { scale: 1, duration: 0.35, ease: "power2.out", immediateRender: false }, from);
      });""",
    (925, 1500),
)

WORLD = [  # catalog, starts at (clip seconds), ground
    ("moroccan", 1.5, "#f8e3d3"), ("japanese", 4.3, "#f9e4e8"), ("korean", 6.2, "#e2ecf8"),
    ("khaliji", 8.0, "#f4ead0"), ("asian-groceries", 9.7, "#e2f1d8"),
]
cards = "\n".join(
    f'      <div class="chip" id="world-chip-{i}"><img alt="" /><span></span></div>' for i in range(len(WORLD))
)
scene(
    "world", 520, 590, "var(--ground)",
    """    .world-title { top: 232px; font-size: 70px; }
    .chip { position: absolute; z-index: 5; left: 0; right: 0; top: 440px; margin: 0 auto; width: max-content;
      display: flex; align-items: center; gap: 20px; padding: 12px 38px 12px 18px; border-radius: 999px;
      background: #fff; box-shadow: 0 18px 40px rgba(17,18,20,0.16); font-size: 46px; font-weight: 900; opacity: 0; }
    .chip img { width: 96px; height: 96px; }""",
    '      <div class="caption world-title" id="world-title-0"></div>\n'
    '      <div class="caption world-title" id="world-title-1"></div>\n' + cards,
    f"""      const stops = {json.dumps(WORLD)};
      swapCaption("#world-title-0", "worldAsk", L, L + 4.3);
      swapCaption("#world-title-1", "worldSay", L + 4.3);
      stops.forEach(([folder, start, tint], i) => {{
        const from = L + start;
        const to = i + 1 < stops.length ? L + stops[i + 1][1] : D + L;
        const chip = $(`#world-chip-${{i}}`);
        chip.querySelector("img").src = C[folder].icon;
        chip.querySelector("span").textContent = C[folder].name;
        tl.to("#world-world", {{ backgroundColor: tint, duration: 0.28 }}, from - 0.1);
        tl.fromTo(chip, {{ opacity: 0, y: 70, scale: 0.7 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(1.8)", immediateRender: false }}, from);
        if (i + 1 < stops.length) tl.to(chip, {{ opacity: 0, y: -50, duration: 0.14, ease: "power2.in" }}, to - 0.14);
        window.Baggo.floaters(tl, $("#world-floaters"), C[folder].art, from + 0.05, to - 0.2);
        if (i) tl.fromTo("#world-video", {{ x: 90, opacity: 0.35 }}, {{ x: 0, opacity: 1, duration: 0.24, ease: "power3.out", immediateRender: false }}, from);
      }});""",
    (540, 1100), (7, -7),
)

scene(
    "report", 540, 560, "#eaeede",
    """    .report-title { top: 292px; font-size: 76px; }
    #report-glow { position: absolute; left: -60px; top: 500px; width: 1200px; height: 1200px; border-radius: 50%;
      background: radial-gradient(circle, rgba(200,240,74,0.5) 0%, rgba(200,240,74,0.16) 42%, rgba(200,240,74,0) 68%); }""",
    '      <div id="report-glow" data-layout-allow-overflow data-layout-ignore></div>\n'
    '      <div class="caption report-title" id="report-title-0"></div>\n'
    '      <div class="caption report-title" id="report-title-1"></div>',
    """      swapCaption("#report-title-0", "reportAsk", L, L + 5.2);
      swapCaption("#report-title-1", "reportSay", L + 5.2);
      tl.fromTo("#report-glow", { scale: 0.75, opacity: 0.5 }, { scale: 1.08, opacity: 1, duration: D + L, ease: "sine.inOut" }, 0);""",
    (540, 1100), (-5, 5),
)
print("scenes written")
