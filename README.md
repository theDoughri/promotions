# promotions

Promotion videos for Baggo. One folder per project (each a HyperFrames project);
shared tooling lives in `common/`.

- `baggo-launch/` — the launch trailer. `index.html` is the proof of concept
  (a real list card lifted out of the real home screen); `assets/widgets/`
  holds PNGs exported from the real app.
- `baggo-promo-30s/` — the 30-second vertical promo, with real simulator
  captures. See its `README.md` and `REVIEW.md`.
- `baggo-catalogs-promo/` — the 56-second vertical film about the catalogs,
  reusing the 30-second promo's intro, closing and motion pieces. See its
  `README.md` and `REVIEW.md`.
- `common/tools/` — browser helpers (CDP over Brave on :9222).

## The real app as a source of widgets

`tool/promo/` in the app repo is the promotional build (never shipped): the real
Baggo, local-only, with a bridge `window.baggoPromo`
(`createList(name, icon)`, `deleteList(id)`, `exportPng('screen'|'card:N', ratio)`,
`info()`).

```bash
tool/promo/run_promo.sh                       # app repo root: serves :8090
brave --user-data-dir=/tmp/promo-profile --remote-debugging-port=9222 \
  --remote-allow-origin='*' --disable-web-security http://localhost:8090
node common/tools/emulate-iphone.mjs &       # holds 393x852 @2x while it runs
node common/tools/drive.mjs '[{"save":"card.png","expr":"window.baggoPromo.exportPng(\"card:0\",4)"}]'
node common/tools/clipshot.mjs out.png       # browser screenshot (see below)
```

Known behaviour of the web build:
- A list pin (catalog icon, `icon:<slug>`) and the Quick List pictures export as
  black squares from `toImage` in some states (the empty home does). The live
  page draws them, so use `clipshot.mjs` there (it returns 6x; downscale).
- Use `createList(name, 'icon:fruits')` — a catalog pin, never the default bag.
- Use a fresh origin/port: the main :8080 origin holds a real session.

## HyperFrames

Run the CLI through the plugin's launcher
(`~/.claude/plugins/marketplaces/hyperframes/skills/hyperframes/scripts/plugin-cli.mjs`)
inside `baggo-launch/`: `check`, `snapshot --at …`, `preview --background`,
`render --quality draft|looks|delivery -o renders/x.mp4`. `renders/` and
`.hyperframes/` are git-ignored.
