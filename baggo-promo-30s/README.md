# Baggo — 30-second promo (1080×1920, 60 fps)

Outputs: `renders/baggo-promo-30s.mp4` and `renders/baggo-promo-preview.mp4`.
All app footage is the real dev-flavor Baggo running on an iPhone 18 Pro
simulator (iOS 27.2), local-only, with demo data.

## Change words or timing

Edit `timeline.json` (copy: `|` breaks a line, `*words*` take the accent;
scene starts/lengths; footage segments in each take's own seconds), then:

```bash
python3 scripts/cut.py      # only if "clips" changed
python3 scripts/build.py    # writes index.html, data.js, assets/video/
scripts/hf.sh check
scripts/hf.sh render --quality delivery --fps 60 -o renders/baggo-promo-30s.mp4
ffmpeg -y -i renders/baggo-promo-30s.mp4 -vf scale=540:960,fps=30 -c:v libx264 \
  -crf 28 -c:a aac -b:a 96k -movflags +faststart renders/baggo-promo-preview.mp4
```

Layout lives in `scenes/*.html`; `index.html` is generated, don't edit it.
`scripts/hf.sh preview` opens the editor.

`cut.py` needs the `*.master.mp4` files, which are not committed (nor are the
raw `.mov` takes). On a fresh clone, re-record first.

## Re-record the app

```bash
U=$(xcrun simctl create "Baggo Promo" "iPhone 18 Pro" com.apple.CoreSimulator.SimRuntime.iOS-27-2)
xcrun simctl boot $U && xcrun simctl bootstatus $U -b
xcrun simctl status_bar $U override --time 9:41 --batteryState discharging \
  --batteryLevel 100 --wifiBars 3 --cellularBars 4 --operatorName "" --dataNetwork wifi
for k in DidShowContinuousPathIntroduction DidShowGestureKeyboardIntroduction; do
  xcrun simctl spawn $U defaults write com.apple.keyboard.preferences $k -bool true
done
scripts/run_app.sh $U                 # leave running (first launch needs network)
# in a second terminal:
BAGGO_SIM=$U python3 scripts/takes.py # or: takes.py shop   (one take)
python3 scripts/sync.py               # prints each touch's time in each take
```

After re-recording, check the printed times against `clips` in `timeline.json`,
then run the commands above. Takes use fixed coordinates for this 402×874 pt
screen (list pins, round buttons); another device needs them updated.

## Pieces

| | |
|---|---|
| `scripts/capture_main.dart` | The real app plus a loopback server that sends pointer events and logs them |
| `scripts/takes.py`, `bg.py` | Demo data and the scripted interactions |
| `components/kit.js` | Touch effects, captions, circular reveal, phone motion |
| `components/ui.css` | Palette, phone frame |
| `components/handwriting.js` | The paper list (an illustration, drawn stroke by stroke) |
| `scenes/` | One file per storyboard scene |

The phone frame, product checklist and logo animation live in `ui.css`, the
footage itself and the intro/outro scenes; there is no separate file for each.

## Capture-only differences

- Touches are injected inside the app (the simulator has no tap command). The
  app handles them as real pointer events; the rings are drawn afterwards from
  its log.
- Status-bar text is forced dark (see REVIEW.md). Nothing in `lib/` changed.

## Licences

- Music: "Positive Weekend" by Antenalosmusic, CC0 —
  https://freesound.org/people/Antenalosmusic/sounds/713065 (the HQ preview
  file; download the original from Freesound for a lossless master).
- Effects: Pixabay Content License (`assets/audio/SFX-CREDITS.md`).
- Inter: the app's bundled copy (SIL OFL).
