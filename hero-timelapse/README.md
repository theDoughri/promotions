# Hero timelapse

The home hero on the website: the real Baggo app on an iPhone Duo's cover
screen (empty home), cross-fading through the colour schemes — light first
(Graphite, Apricot, Olive, Mono), then dark (Graphite, Apricot, Olive,
Midnight) — with the status-bar clock running on from morning to night.
The video ends on its own first frame, so it loops without a pause or a jump.

The older 30-second film lives in `../hero/` and is kept.

1. Run the capture app on the Duo (dev flavor, `BRIDGE_PORT=8770`), as in
   `../baggo-promo-30s/scripts/capture_main.dart`. The Duo must be the one
   that boots portrait with the cover screen live (`--display=1`).
2. `python3 scripts/capture.py [udid]` writes `frames/NN-scheme-mode.png`
   (retaking a frame when the camera disc is drawn solid black).
3. `python3 scripts/build.py` writes `renders/hero-timelapse.{mp4,webm}` and
   the poster (ffmpeg with libx264 and libvpx-vp9). Copy them to
   `baggo_web/public/media/hero/`.

Timing is in `build.py`: a scheme holds 1.2 s and takes 0.8 s to change.
