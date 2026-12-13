# Hero timelapse

The home hero on the website: the real Baggo app on an iPhone Duo's cover
screen (empty home), through one day. The colour scheme changes at every
keyframe (Graphite, Apricot, Olive, Mono, ... Midnight) while the theme goes
from light to dark a little at a time, like dusk across a sky: each keyframe
is captured in both themes and mixed by `dark` (0..1) with a soft line that
moves down the screen (`dusk()` in `build.py`). The status-bar clock runs from
06:30 to 01:30; two dawn frames bring it back to the first, so the loop has no
jump. The Duo is drawn around it (`device.py`).

The older 30-second film lives in `../hero/` and is kept.

1. Run the capture app on the Duo (dev flavor, `BRIDGE_PORT=8770`), as in
   `../baggo-promo-30s/scripts/capture_main.dart`. The Duo must be the one
   that boots portrait with the cover screen live (`--display=1`).
2. `python3 scripts/capture.py [udid]` writes `frames/NN-scheme-mode.png` for the
   keyframes in `capture_keys.py` (`--fresh` retakes all; otherwise it resumes).
   `simctl status_bar` refuses a clock on the hour ("13:00"): use 13:05.
3. `python3 scripts/build.py` writes `renders/hero-timelapse.{mp4,webm}` and
   the poster (ffmpeg with libx264 and libvpx-vp9). Copy them to
   `baggo_web/public/media/hero/`.

Timing is in `build.py`: a keyframe holds 0.9 s and fades 1.1 s into the next,
so the change never stops.
