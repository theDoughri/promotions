# Baggo — catalog discovery promo (1080×1920, 60 fps, 56.25 s)

Outputs: `renders/baggo-catalogs-promo.mp4` and
`renders/baggo-catalogs-promo-preview.mp4`.

The app footage is the real dev-flavor Baggo on an iPhone 18 Pro simulator
(iOS 27.2), local-only, installing the published catalogs from
`catalog.baggo.dev`. The intro and closing animations, phone, touch effects,
type and palette come from `../baggo-promo-30s/` (copied, so that project is
untouched).

## Change words or timing

Edit `timeline.json`, then:

```bash
python3 scripts/collect.py   # only if catalogs or the floating pictures changed
python3 scripts/cut.py       # only if "clips" changed (needs the masters)
python3 scripts/scenes.py    # only if scene layout or beat times changed
python3 scripts/build.py     # music splice, index.html, data.js, assets/video/
scripts/hf.sh check
scripts/hf.sh render --quality delivery --fps 60 -o renders/baggo-catalogs-promo.mp4
ffmpeg -y -i renders/baggo-catalogs-promo.mp4 -vf scale=540:960,fps=30 -c:v libx264 \
  -crf 28 -c:a aac -b:a 96k -movflags +faststart renders/baggo-catalogs-promo-preview.mp4
```

`scripts/build.py` needs `captures/iphone/*.clip.mp4`; these, the masters and
the raw `.mov` takes are not committed, so a fresh clone re-records first.

`index.html` and `scenes/{grocery,life,world,report}.html` are generated.
`intro.html`, `outro.html` and `wall.html` are edited by hand. Beat times
inside the life and world scenes are in `scripts/scenes.py` and must match the
segment lengths in `timeline.json`.

## Re-record the app

Use a new simulator: the takes expect a fresh install.

```bash
U=$(xcrun simctl create "Baggo Catalogs Promo" "iPhone 18 Pro" com.apple.CoreSimulator.SimRuntime.iOS-27-2)
xcrun simctl boot $U && xcrun simctl bootstatus $U -b
xcrun simctl status_bar $U override --time 9:41 --batteryState discharging \
  --batteryLevel 100 --wifiBars 3 --cellularBars 4 --operatorName "" --dataNetwork wifi
for k in DidShowContinuousPathIntroduction DidShowGestureKeyboardIntroduction; do
  xcrun simctl spawn $U defaults write com.apple.keyboard.preferences $k -bool true
done
scripts/run_app.sh $U     # leave running; needs the network
# second terminal, in this order (each step builds on the last):
export BAGGO_SIM=$U
python3 scripts/takes.py grocery install life regional world browser still report
python3 scripts/sync.py grocery install life world browser report
```

Then compare the printed touch times with `clips` in `timeline.json`. Taps use
fixed points on this 402×874 pt screen.

## Reports never leave the phone

`scripts/capture_main.dart` gives the running app a `ReportService` whose HTTP
client answers "filed" by itself. The sheet, the reasons and the toast are the
app's own; no issue is created anywhere. Never film this with the normal app.

## Licences

- Music: "The Room - 1 Min. EDM Loop" by Cloud-10, CC0 —
  https://freesound.org/s/634684/ (`assets/audio/theroom.mp3` is the HQ preview
  file; download the original for a lossless master). The film uses its first
  39.4 s and then its own ending.
- Effects: Pixabay Content License (`assets/audio/SFX-CREDITS.md`).
- Google Play badge: Google's artwork, from `baggo_web/public/badges/`.
- Catalog icons and product pictures: the `catalogs/` submodule.
- Inter: the app's bundled copy (SIL OFL).
