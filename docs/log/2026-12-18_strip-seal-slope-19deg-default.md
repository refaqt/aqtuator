# 2026-12-18 — Seal strip tool: carriage slopes at 19° are the default design, and the CAD gets a hand-off file

**Role(s):** engineering, simulation, software

## What happened

Niels Bosmans looked at a less steep slope for carriage-top and carriage-bottom, so the strip does
not touch carriage-bottom. On the page of the seal strip tool he set the slope to 19° instead of
19.44° and stored it as a preset. He then asked for four things:

- **Preset name.** The preset was stored as "0.15 mm - slope 20°" by mistake. It is now
  "0.15 mm - slope 19°". The slope in it was already 19°.
- **Fewer presets.** Only the three presets with a 0.15 mm strip stay. The presets "Three rollers,
  198 N, rollers 2 and 3 moved" (0.25 mm) and "0.2 mm - 270 mm" are deleted.
- **New default.** The default design is now "0.15 mm - slope 19°". It is the default of
  2026-12-17 with the slope at 19°: a 0.15 mm strip at 170 N, rollers 1 and 4 0.6 mm higher with a
  third roller in the middle, rollers 2 and 3 6 mm further in.
- **Hand-off to the CAD.** An agent that changes the compact-stage CAD must be able to use the
  values of this design. See "For the CAD" below.

## For the CAD

- The design file of the default design,
  `modules/compact-stage/simulation/results/strip-seal-design/design.json`, is written again with
  the full model. It was from tool version 1.4 and the old 0.25 mm default before.
- The file now compares with the values the CAD really has. Before, an input without a CAD
  parameter was compared with the default of the tool. Since 2026-12-17 the default is not the CAD
  design, so the file showed no change for the roller places. Now the slope is linked to the CAD
  parameter `strip_slope_deg`, and `params.json` holds the CAD value of the roller places
  (`cad_now`).
- The rules for every agent (`.agents-local/rules/repo.md`) now say: before a change of
  carriage-top, carriage-bottom, the rollers or the strip, read this design file. The case README
  has a new section "For the CAD" that says how.

The changes the CAD needs for this design:

| Design input | CAD now | Design | CAD parameter or feature |
| --- | --- | --- | --- |
| Pull in the strip | 270 N | 170 N | `strip_pull` |
| Rollers 1 and 4: lowest point above the strip top | 0 mm | 0.6 mm | roller 1/4 axis in carriage-top (z 45 to z 45.6) |
| Underside of carriage-top, from the end face to rollers 1 | 0.5 mm | 1.1 mm | carriage-top underside (follows rollers 1 and 4) |
| Rollers 2 and 3: move towards the carriage middle | 0 mm | 6 mm | `roller_bottom_y` 34 to 40 |
| Slope of both carriage halves | 19.44° | 19° | `strip_slope_deg` |

**Result of the full model for the new default (19°), with the 19.44° design of 2026-12-17 for
comparison:**

| Limit | 19.44° | 19° | Allowed | Result at 19° |
| --- | ---: | ---: | --- | --- |
| Room to carriage-top | 0.324 mm | 0.324 mm | at least 0.2 mm | pass |
| Room to carriage-bottom | 0.118 mm | **0.214 mm** | at least 0.2 mm | **pass** |
| Highest stress / yield strength | 0.323 | 0.323 | at most 1 | pass |
| Fatigue (Goodman, margin 1.1) | 0.792 | 0.792 | at most 1 | pass |
| Load per roller bearing / static rating | 0.133 | 0.133 | at most 1 | pass |
| Magnet pull needed in front of the carriage / magnet pull | 0.883 | 0.883 | at most 1 | pass |
| Strip edge under the carriage, lift above the base | 0.019 mm | 0.019 mm | at least 0 mm | pass |
| Preload bolt slot in 3D: permanent strain / 0.2 % | not run | 367 | at most 1 | fail |
| Preload bolt slot, sheet model: permanent strain / 0.2 % | 12.5 (page) | 12.5 | at most 1 | fail |
| Wiper pushes the strip down | 0.24 mm (page) | 0.243 mm | at most 0.1 mm | fail |

The 19° slope gives the strip 0.1 mm more room to carriage-bottom, enough to pass without the
groove of 2026-12-17. Nothing else changes. The three failures do not come from the slope: the
preload bolt and the wiper do not depend on it, and they fail in the same way at 19.44° for this
0.15 mm, 170 N design. They stay open. The 19.44° column is from
`results/strip-seal-design/r2-level-t0.15/design.json` (strip only) and from the page.

## Checks

- The full model run on the new default design (`python run.py`) ends without errors in
  1311 s. Its model checks pass: the paper test, the search with a trap, the strip edge, the page
  server, and the preload bolt against the Hertz formula (ratio 0.95).
- `node web/check_model.mjs` passes, with the three presets.
- The page in the browser shows the 19° default and the three presets. Its simplified model lists
  the slope as an input that it does not cover.
- `doqs check` passes. The name check gives old warnings about part names only.

## Open points

- **Web page.** The stored runs behind the simplified model of the web page are still those of
  2026-12-17, at 19.44°. Their rebuild was stopped after 15 minutes: at that rate it needed about
  3 hours (the first pull of each line took 7 minutes). The page says that its simplified model
  does not cover the slope. The full model on the PC uses 19°. The rebuild is the next step:
  `python surrogate.py build`, then `python surrogate.py export`, then `node web/check_model.mjs`.
  The stored preload bolt runs do not depend on the slope.
- **Where the slope turns.** The model keeps the lower end of the carriage-bottom slope at x 16 mm
  from the carriage end face. The CAD keeps `strip_slope_end_z` at the end face of carriage-bottom,
  1 mm further out. At 19° that puts the slope about 0.01 mm lower than in the model. Check it in
  the CAD.
- The CAD is not changed. Use the design file and the steps in "For the CAD" of the case README.
