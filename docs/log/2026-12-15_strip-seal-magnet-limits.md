# 2026-12-15 — Seal strip tool: a middle roller at rollers 2 and 3, the roller 1/4 height, and the magnet limits

**Role(s):** engineering, simulation, software

## Goal

Niels Bosmans asked for four changes to the seal strip optimization:

1. An option for a third roller in the middle at rollers 2 and 3.
2. The height of rollers 1 and 4 may change from 0 to 0.5 mm in the optimization.
3. The magnet strip pulls with 1.5 N per cm² and is 3 mm wide. Too large a force on the magnets is
   a limit, judged only in front of the carriage.
4. The magnets pull the strip down and make full contact only in front of the carriage.

He also asked whether a middle roller at rollers 2 and 3 touches the strip, or whether the strip
just goes over it.

## Outcome

- **The middle roller at rollers 2 and 3 touches the strip.** Without it, the strip middle sags
  0.35 mm below the roller line at rollers 2 (full grid, default design). With it, the middle
  roller carries 54 N and the sag is 0.005 mm. The force on each edge roller 2 drops from 79 N to
  49 N, and the fatigue value from 1.28 to 1.21. The middle roller of rollers 1 then carries more
  (88 N instead of 63 N), so the load per bearing rises from 39 N to 44 N.
- **No design in the search range meets the magnet limit.** The magnet strip gives 0.045 N per
  mm of strip length. In front of the carriage the strip edge needs about 6 to 7 times that, at
  the best design of the search, and about 30 times at the default design.
- **The search ends at the edge of its range:** the highest pull (470 N) and rollers 1 and 4 at
  about 0.5 mm. A higher pull and higher rollers 1 and 4 lower the magnet pull the strip needs.
- **Raising rollers 1 and 4 keeps the strip edge off the magnets under the carriage.** At 0 mm
  the edge touches the base just behind the carriage end face. At 0.47 to 0.49 mm it is 0.012 to
  0.015 mm clear at the best designs.
- **The strip still touches carriage-top and carriage-bottom** at the best designs (by up to
  0.02 mm). The room to carriage-top failed in earlier searches too
  ([log of 2026-12-13](2026-12-13_middle-roller-strip-optimization-t0.15.md)).

| Search (0.25 mm strip, room wanted 0.1 mm, pull 50 to 470 N) | Without middle roller at 2/3 | With middle roller at 2/3 |
| --- | --- | --- |
| Pull | 470 N | 470 N |
| Rollers 2/3 along / up | +4.38 mm / −0.56 mm | +6.00 mm / −0.88 mm |
| Rollers 1/4 above the base top | 0.49 mm | 0.47 mm |
| Magnet pull needed / given | 6.6 | 6.1 |
| Strip edge above the base under the carriage | 0.012 mm | 0.015 mm |
| Room to carriage-top / carriage-bottom | −0.004 / −0.006 mm | −0.005 / −0.022 mm |
| Force per sleeve: roller 1 / middle 1 / roller 2 / middle 2 | 49 / 43 / 53 / – N | 38 / 53 / 0 / 0 N |
| Strip presses on carriage-bottom (whole carriage) | 97 N | 287 N |
| Fatigue (with margin 1.1) | 0.999 | 0.76 |

With the middle roller at 2/3, the best design of the search is not a useful design: rollers 2 and
the middle roller carry nothing, and the strip lies on carriage-bottom. The middle roller does
not help the magnet limit.

## What changed in the tool

- New input: a third roller in the middle at rollers 2 and 3, with a pocket in carriage-bottom.
- The optimization also searches the height of rollers 1 and 4, from 0 to 0.5 mm.
- New input: the pull of the magnet strip, 1.5 N per cm².
- The model holds the strip edge on the magnets from the end clamp to the carriage end face
  only. Before, the hold went on to the front of rollers 1
  ([decision](../decisions/2026-12-15_magnet-contact-only-outside-the-carriage.md)).
- Two new limits: the magnet pull in front of the carriage, and no contact of the strip edge with
  the base under the carriage.
- In the search, the magnet miss is weighed on a log scale. Weighed linearly, a pull 5 times too
  high counted as much as 5 mm of missing room. The first two searches then laid the strip on
  carriage-bottom, and rollers 2 carried no load.

## Not confirmed

- The 1.5 N per cm² comes from Niels Bosmans. No data sheet of the magnet strip is in the
  repository. How the pull fades when the edge lifts (full to 0.2 mm, none beyond 1 mm) is an
  assumption.
- **The magnet number depends on the grid.** At the default design: 16.5 times the magnet pull
  on the coarse grid, 29.8 times on the full grid. At a best design: 0.19 against 0.28 N per mm.
  Near the carriage end face the grid lines are still 3.75 mm apart on the full grid. So the
  numbers above can be off by up to a factor of about 2. Every grid gives far more than the
  magnets give, so the conclusion holds.
- **The contact under the carriage is a matter of microns.** With rollers 1 and 4 at 0.5 mm (default
  design otherwise), the coarse grid gives the edge 0.005 mm clear, the full grid 0.002 mm into
  the base, 2 mm behind the end face.
- The room in carriage-bottom for a middle roller at rollers 2 and 3 (pocket, axle, screws) is
  not checked. The cooling pocket and the linear motor sit below.
- The page on the PC was not run with the new options. The web page loads without errors, and
  its model checks pass.

## Next Steps

1. Find the real pull of the magnet strip: data sheet or a pull test. The strip needs about
   0.3 N per mm at each edge, that is about 10 N per cm² on 3 mm (coarse estimate, see above).
2. Decide whether a stronger or wider magnet strip, or a strip edge held another way, is
   possible. With 1.5 N per cm², no design in the range holds the edge.
3. Decide whether a pull above 470 N is allowed (the preload bolt and the strip end were checked
   at 270 N).

<details>
<summary>Technical notes</summary>

- Results: `modules/compact-stage/simulation/results/strip-seal-design/magnet-limits-t0.25/` and
  `magnet-limits-r2-middle-t0.25/` (`summary.md`, `design.json`, `outputs.json`).
- Commands:
  `python run.py --optimize --strip-only --no-checks --set t=0.25 --set gap_min=0.1 --range pull=-220,200`,
  the second with `--set r2_middle=true`.
- Full grid, default design (82 × 67 grid): roller 1 64 N, middle 1 63 N, roller 2 79 N; magnet
  30 times; edge 0.008 mm into the base 6 mm behind the end face; fatigue 1.28. With
  `r2_middle`: 51 / 88 / 49 / 54 N, fatigue 1.21, bearing 0.45 of the rating.
- Model checks: paper test and edge hold pass. The Hertz check of the bolt did not run (no
  CalculiX here); this change does not touch the bolt model.
- Code: `strip3d.py` (contact `ROLL2M`), `design.py` (`magnet_checks`, `edge_gap_inside`,
  `magnet_use`), `optimize.py` (`VARS` with `r1_bottom`, log weight of the magnet miss).

</details>
