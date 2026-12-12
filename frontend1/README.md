# Drishti — Frontend Structure

Your original `index.html` (6,972 lines) had the Firebase config, all CSS,
all markup, and three separate `<script>` blocks glued into one file. It's
now split into a standard static-site layout:

```
frontend1/
├── index.html          Markup only + <link>/<script src> references
├── css/
│   └── style.css        All app styles (was the single <style> block)
├── js/
│   ├── firebase.js       Firebase init + all window.db* Firestore helpers (ES module)
│   ├── app.js             Main app logic: translations, screens, navigation,
│   │                       search, routing, object finder, OCR, alerts, etc.
│   ├── assistant.js       Global voice assistant (mic FAB, speech recognition,
│   │                       command parsing, TTS)
│   ├── route-sync.js      Small poller that mirrors the route meters/minutes
│   │                       onto the pill widget
│   └── sos-queue.js       ⚠️ NOT included in this export — copy your existing
│                           sos-queue.js from your frontend1 folder into js/
└── assets/
    ├── icons/            (empty — move any icon files here)
    └── images/           (empty — move any image files here)
```

## What to do with your existing `frontend1` folder

You already have several same-purpose files sitting next to the old
`index.html` (`app.js`, `firebase.js`, `database.js`, `sos-queue.js`,
`nav-pill-sync.js`, `live_location.js`, `cleanup.js`, `drishti-app.js`).
Those were likely earlier/partial extraction attempts. Before you drop this
export in:

1. **Back up** your current `frontend1` folder (rename it or zip it) — some
   of those files may contain code this export doesn't have (e.g.
   `live_location.js`, `nav-pill-sync.js`, `database.js`, `cleanup.js` aren't
   referenced by the old `index.html` at all, so check if another page uses
   them, or if they're dead/older versions).
2. Copy your real `sos-queue.js` into the new `js/` folder — the new
   `index.html` expects it at `js/sos-queue.js`.
3. Replace `index.html`, `css/`, and `js/app.js`, `js/firebase.js`,
   `js/assistant.js`, `js/route-sync.js` with this export's versions.
4. Open `index.html` in a local server (not `file://`, since
   `type="module"` scripts and `fetch`-based Firebase calls need `http(s)://`)
   — e.g. `npx serve .` or the VS Code "Live Server" extension.

## Notes on the split

- **No behavior was changed.** This is a mechanical split: the same code,
  same order of execution, same global functions. All 102 `onclick="..."`
  and 3 `oninput="..."` attributes in your HTML still work because `app.js`
  and `assistant.js` are loaded as plain (non-module) scripts, so their
  top-level `function` declarations remain on `window` exactly like before.
- `firebase.js` is loaded with `type="module"` (same as the original inline
  block), so it still defers automatically until the HTML is parsed.
- Load order in `index.html` is preserved: Leaflet/Tesseract → Firebase
  module → page markup → `app.js` → `assistant.js` → `route-sync.js` →
  `sos-queue.js`.
- Firebase API keys in `js/firebase.js` are the same ones from your original
  file. Firebase web config keys are meant to be public (security is
  enforced by Firestore rules, not by hiding this key), but it's still worth
  double-checking your Firestore security rules are locked down.

## Suggested next steps (optional, not done here)

`app.js` is ~3,800 lines and mixes many concerns (translations, screen
routing, search, live navigation, object detection, OCR, alerts). If you
want to go further, a natural next split would be:

```
js/
├── i18n.js          translation strings + V()/A() helpers
├── router.js        go(), screen show/hide logic
├── navigation.js     search, routing, live location, distance/duration
├── object-finder.js  camera + detection logic
├── ocr.js            Tesseract text reading feature
└── app.js            bootstrap/init that wires the above together
```
