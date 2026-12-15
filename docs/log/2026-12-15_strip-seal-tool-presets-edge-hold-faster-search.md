# 2026-12-15 — Seal strip tool: presets, the strip edge held on the magnets, and a faster optimization

**Role(s):** engineering, simulation, software

## Goal

Niels Bosmans used the seal strip design tool and asked for six changes: the third roller in the
middle on by default; an answer on two figures that seemed to disagree; presets stored in the
repository; a strip edge that stays on the magnet strips; a faster optimization; and a better
view of how far an optimization is.

## Outcome

- **The optimization is much faster.** It found the same design as the study of 2026-12-14
  (pull 197 N, rollers 2 and 3 moved 3.88 mm inward and 0.50 mm down; then: 198 N, 3.88 mm,
  0.50 mm) in about 10 minutes. The study of 2026-12-14 needed 74 runs of the full model, at
  about 5 minutes each in the container used today.
- **The two figures did not disagree.** They used a different zero. Now every figure gives the
  height above the base top.
- **The strip edge is held on the magnet strips in the model, but the magnets may be too weak
  for this.** To hold the edge, the magnets must pull with up to 0.8 N per mm of strip length in
  front of the carriage. The estimate of the magnet strip in the tool is 0.015 N per mm (not
  confirmed). See "Open questions".
- The third roller in the middle is on by default.
- Designs can be stored as presets in the repository and loaded from a menu.
- During an optimization the page shows a chart of the score of every run, the step sizes, and a
  table with the limits and forces of the best design so far and of the last run.

## Work done

### Faster optimization

The search now has two stages:

1. **Rough search.** The same 3D model on a coarse grid, over the whole range.
2. **Refine.** The full model at the start design and at the best design of the rough search,
   then the same search with smaller steps.

Measured today (0.25 mm strip, three rollers, room wanted 0.1 mm, pull 50 to 470 N):

| Stage | Runs | Time | Time per run |
| --- | --- | --- | --- |
| Rough search, coarse grid | 41 | 26 s | 10 s for the first run, then under 1 s |
| Refine, full model | 53 | 567 s | 334 s for the first run, then about 4 s |

The later runs are fast because each run now starts from the strip shape of the run before,
also when a moved roller changed the grid lines. Before, such a run started from the flat strip.

The coarse grid against the full grid, on the two designs that ran on both:

| Design | Room to carriage-bottom (mm) | Fatigue with margin | Load per bearing / rating |
| --- | --- | --- | --- |
| Start: 270 N, 0 mm, 0 mm | 1.12 / 1.03 | 1.43 / 1.28 | 0.38 / 0.40 |
| Rough best: 162 N, +4.00 mm, −0.50 mm | 0.111 / 0.122 | 1.00 / 0.92 | 0.22 / 0.23 |

So the coarse grid is up to 12 % off (fatigue). It only chooses where the full model starts.
Every number in the result is from the full model.

### The strip edge on the magnet strips

See [the decision](../decisions/2026-12-15_strip-edge-held-on-the-magnet-strips.md). The hold
runs from the end clamp to the front of the sleeves of rollers 1. A first try, up to the axis
of rollers 1, made the hold carry the load of rollers 1 (68 N per mm), so it was dropped.

### Two figures, one zero

See [the mistake note](../mistakes/2026-12-15_two-figures-with-different-zero.md).

### Presets

The menu "Presets" holds "Default design" and the stored designs. One preset is stored: the best
design of 2026-12-14. The page on the PC saves a preset into two files of the tool; they must
be committed to stay in the repository. "Back to default design" replaces "Back to the current
design".

## Open Questions

- **Can the real magnet strip hold the strip edge?** The model needs up to 0.8 N per mm in front
  of the carriage and about 24 N in total for one edge at one carriage end (design of 197 N).
  That is about 50 times the estimate in the tool. If the magnets are as weak as the estimate,
  the real edge lifts about 0.15 mm, as the model says with the hold switched off. Needed: the
  data sheet of the magnet strip, or a pull test on the real parts.
- The best design still touches carriage-top (as on 2026-12-14), and its room to
  carriage-bottom is 0.099 mm against 0.1 mm wanted.

## Not confirmed

- The web page (simplified model) still uses the grid of runs built with the old carriage and
  without the edge hold. It says so. Building it again takes about 2.5 hours and was not done.
- The `.bat` file was not tested on Windows. The page was tested in Chromium on Linux only.
- The run times are from a cloud container with four cores, not from the PC of Niels Bosmans.
- Magnet pull, fatigue data, sleeve edge, wiper data: as before. The steel strip is not measured.

## Next Steps

1. Niels Bosmans: find the pull of the magnet strip (data sheet or test) and compare it with the
   number on the page.
2. Build the grid of the web page again (`python surrogate.py build`, then `export`).
