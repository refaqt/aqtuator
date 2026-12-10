<!--
SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
SPDX-License-Identifier: CC-BY-SA-4.0
-->
# Old seal strip tools

These six tools were moved here on 2026-12-10. The [seal strip design tool](../README.md)
replaces them. They stay for reference: decisions and log entries point at their results.

| Folder | What it was | Came from | State |
| --- | --- | --- | --- |
| `strip-seal-designer/` | Web page with a side-view model (rollers as wide as the strip) | `simulation/cases/` | `node check_model.mjs` passes |
| `strip-seal-fatigue/` | Fatigue of the strip, Python | `simulation/cases/` | not re-run |
| `strip-seal-preload/` | Preload of the strip, Python | `simulation/cases/` | not re-run |
| `strip-pull/` | Pull against roller load | `modules/compact-stage/simulation/cases/` | paths repaired, not re-run |
| `strip-seal-fit/` | Roller places, strip end, thickness study | `modules/compact-stage/simulation/cases/` | `node fit.mjs` runs; results stay in `results/strip-seal-fit/` |
| `wiper-strip-deflection/` | Wiper page and batch run | `modules/compact-stage/simulation/cases/` | imports repaired, not re-run. Its models (`engine.py`, `wiper_fe.py`, `strip_fe.py`, …) are now in the folder above |

Know this before you use a number from them:

- The side-view model has no shape across the width. The real rollers sit at the strip edges only.
- The old 3D picture showed only the wiper line in front of rollers 1, where the strip middle is
  low. At the roller lines the middle is high at rollers 1 and low at rollers 2
  (see `docs/mistakes/2026-12-10_strip-shape-shown-on-one-line-only.md`).
- `strip-seal-fit/strip_end.py` used a 5 mm preload hole. The CAD has 7.2 mm.
