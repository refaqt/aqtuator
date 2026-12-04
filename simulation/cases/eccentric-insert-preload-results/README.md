<!-- SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors -->
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# eccentric-insert-preload-results

A web page that shows the results of the study of the eccentric countersunk insert. The insert
should push a QEH15SA guide block against the reference shoulder of carriage-bottom. The page
answers whether this works with an M4 12.9 screw, for which offset, and what the screw, the
thread and the carriage see.

**Open it:** <https://refaqt.github.io/aqtuator/preload/>. The link works after the pull request
is merged into `main`. To use it from a local clone, open `index.html` in the browser. No server
is needed. The 3D view and the charts load two libraries from the internet (three.js and Plotly),
so they need a connection.

## What the page shows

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

After a new run of the case, write the data files again and check them:

```bash
python3 modules/compact-stage/simulation/cases/eccentric-insert-preload/export_web.py
```

```bash
node simulation/cases/eccentric-insert-preload-results/check_data.mjs
```
