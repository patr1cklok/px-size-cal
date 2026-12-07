# PX Cal — Position Size Calculator

A risk-based position sizing calculator, rebuilt from the original `pxcal.py` Tkinter desktop
script as an installable Progressive Web App with a bento card UI.

**Live:** https://patr1cklok.github.io/px-size-cal/

## Install on iPhone

1. Open the live link in **Safari**.
2. Tap the **Share** button (the square with an arrow).
3. Choose **Add to Home Screen**, then **Add**.

The app opens full-screen, works offline after the first load, and keeps your last inputs on
the device (nothing is sent anywhere).

## Features

- Risk amount → **shares** (from a dollar stop) or **position size** (from a percentage stop)
- Dollar stop and percent stop are mutually exclusive, with a visible indicator of the active one
- Position size for 1% – 5% risk tiers
- Bento grid layout: 2 columns on phones, 4 columns on tablets and desktop
- Dark GitHub-inspired theme, Inter typography, tabular figures
- Inputs persist locally; app shell is cached by a service worker for offline use
- Safe-area aware layout (notch / Dynamic Island / home indicator), 44px+ touch targets,
  keyboard focus states, reduced-motion support, inline validation messages

## Local development

No build step — plain HTML, CSS, and JavaScript.

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

Service workers need `localhost` or HTTPS to register.

To regenerate the PNG icons after changing the mark:

```bash
python3 -m pip install pillow
python3 tools/make_icons.py
```

When shipping changed assets, bump `CACHE_VERSION` in `sw.js` so installed copies refresh.

## Files

| Path | Purpose |
| --- | --- |
| `index.html` | App shell and bento markup |
| `styles.css` | Design tokens, grid, components, responsive rules |
| `app.js` | Calculation, validation, persistence, install tip, SW registration |
| `manifest.webmanifest` | PWA metadata (name, icons, standalone display) |
| `sw.js` | Offline app-shell cache |
| `icons/` | App icons (192/512 PWA, maskable, Apple touch icon, favicon) |
| `tools/make_icons.py` | Icon generator (Pillow) |
| `pxcal.py` | Original Tkinter desktop script, kept for reference |

## Calculation

- `shares = risk amount ÷ dollar stop per unit`
- `position size = risk amount ÷ (percent stop ÷ 100)`
- Risk tier table: `risk amount ÷ (1% … 5%)`, rounded down to whole dollars

Same formulas as the original desktop script.
