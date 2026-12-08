<!-- SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors -->
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# eccentric-insert-preload-results

A web page about fixing the guides sideways, so they do not micro-slip. The top part shows the
current design: DIN 7 pins (Ø3 × 8 mm), pushed by the cone of an M4 countersunk screw, hold the
rails. It gives the force on a rail, the fit under the blocks and the micro-slip check. The lower
part shows the older concept, the eccentric countersunk insert. It is not feasible: it lines up
the block but gives no real preload.

**Open it:** <https://refaqt.github.io/aqtuator/preload/>. The link works after the pull request
is merged into `main`. To use it from a local clone, open `index.html` in the browser. No server
is needed. The 3D view and the charts load two libraries from the internet (three.js and Plotly),
so they need a connection.

## What the page shows

- **Rail pins:** short answer and tiles, drawings of the two pin layouts (A: head on the pin
  only; B: the THK needle roller layout), the head fit, the micro-slip load paths and a table of
  rail force against screw torque.

Then the eccentric insert:

- **Short answer** and tiles for the main numbers, coloured against their limits.
- **How the joint works:** a section sketch and the three phases of tightening.
- **Try it:** sliders for e, the start gap s, the floor thickness, the friction and the insert
  material. They drive the hand model (`preload_model.js`, the same formulas as `model.py`).
- **3D finite element model:** a table of all runs, and a 3D view with stress or plastic strain.
- **All checks**, **other issues** and **method, sources and limits**.

## Files

| File | Made by |
| --- | --- |
| `index.html`, `page.js`, `preload_model.js`, `check_data.mjs` | by hand |
| `preload_data.js`, `fem_fields.js` | `modules/compact-stage/simulation/cases/eccentric-insert-preload/export_web.py` |
| `pin_page.js` | by hand |
| `pin_data.js` | `modules/compact-stage/simulation/cases/eccentric-insert-preload/rail_pin.py` |
| `pin-*.png` | screenshots of the drawings on the concept page (log entry of 2026-12-07) |

After a new run of the case, write the data files again and check them:

```bash
python3 modules/compact-stage/simulation/cases/eccentric-insert-preload/export_web.py
```

```bash
python3 modules/compact-stage/simulation/cases/eccentric-insert-preload/rail_pin.py
```

```bash
node simulation/cases/eccentric-insert-preload-results/check_data.mjs
```
