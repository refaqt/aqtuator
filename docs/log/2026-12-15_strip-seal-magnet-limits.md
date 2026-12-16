# 2026-12-15 — Seal strip tool: the roller 1/4 height and the magnet limits

**Role(s):** engineering, simulation, software

## Goal

Niels Bosmans asked for four changes to the seal strip optimization:

1. An option for a third roller in the middle at rollers 2 and 3.
2. The height of rollers 1 and 4 may change from 0 to 0.5 mm in the optimization.
3. The magnet strip pulls with 1.5 N per cm² and is 3 mm wide. Too large a force on the magnets is
   a limit, judged only in front of the carriage.
4. The magnets pull the strip down and make full contact only in front of the carriage.

He also asked whether a middle roller at rollers 2 and 3 touches the strip, or whether the strip
just goes over it. After the test below he decided: **do not add the middle roller at rollers 2
and 3 to the model.** The option was taken out of the tool again.

## Outcome

- **A middle roller at rollers 2 and 3 would touch the strip** (a test, not in the tool). Without
  it, the strip middle sags 0.35 mm below the roller line at rollers 2 (full grid, default
  design). With it, the middle roller carried 54 N and the sag was 0.005 mm. In a search with the
  magnet limits it did not help: rollers 2 and the middle roller ended without load, and the strip
  lay on carriage-bottom.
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

Best design of the search (0.25 mm strip, room wanted 0.1 mm, pull 50 to 470 N):

| Result | Value |
| --- | --- |
| Pull | 470 N |
| Rollers 2/3 along / up | +4.38 mm / −0.56 mm |
| Rollers 1/4 above the base top | 0.49 mm |
| Magnet pull needed / given | 6.6 |
| Strip edge above the base under the carriage | 0.012 mm |
| Room to carriage-top / carriage-bottom | −0.004 / −0.006 mm |
| Force per sleeve: roller 1 / middle roller 1 / roller 2 | 49 / 43 / 53 N |
| Strip presses on carriage-bottom (whole carriage) | 97 N |
| Fatigue (with margin 1.1) | 0.999 |

**Rollers 1 and 4 higher than 0.5 mm** (a test asked by Niels Bosmans). Default design (0.25 mm
strip, 270 N, rollers 2 and 3 not moved). Only the height of rollers 1 and 4 changes. The room
under carriage-top in front of rollers 1 is set to 3 mm, so that carriage-top does not stop the
strip there. Full grid:

| Rollers 1/4 above the base top | Magnet pull needed, worst place (N per mm) | Needed / given | Hold force, one edge (N) | Strip edge above the base under the carriage |
| --- | --- | --- | --- | --- |
| 0 mm | 1.34 | 29.8 | 23.9 | touches (−0.008 mm) |
| 0.5 mm | 0.48 | 10.7 | 15.2 | touches (−0.002 mm) |
| 0.62 mm | 0.43 | 9.6 | 13.7 | +0.013 mm |
| 0.75 mm | 0.51 | 11.4 | 12.8 | +0.032 mm |
| 0.88 mm | 1.00 | 22.2 | 13.2 | +0.047 mm |
| 1.0 mm | 2.35 | 52 | 16.6 | +0.063 mm |
| 1.25 mm | 5.39 | 120 | 24.8 | +0.096 mm |

- Raising rollers 1 and 4 helps up to about 0.6 to 0.75 mm. There the magnets must give about a
  third of what they must give at 0 mm. The coarse grid gives the same shape, with its best
  point at 0.75 mm (6.1 times).
- Above about 0.8 mm it gets worse fast. The strip then wants to leave the base before the
  carriage end face, and the magnets must pull it down at the last held point.
- No height meets the magnet limit on its own: the best point still needs about 10 times the
  1.5 N per cm².
- Room under carriage-top in front of rollers 1 at 3 mm or 0.5 mm: no difference at 0 mm, a
  small one at 0.5 mm (coarse grid: 8.5 against 9.5 times).

## The pull of 270 N on the PC

The page on the PC gave 270 N in every optimization. The cause was found and fixed on main the
same day: an old server answered the page
([mistake note](../mistakes/2026-12-15_old-local-server-answered-the-page.md)). Its search never
moved the pull from the start value, 270 N. The current code, from the command line, 0.2 mm
strip and the default inputs, finds 228 N (rollers 2/3 +2.00 / −0.59 mm, all limits met). It took
13.5 minutes: 80 coarse runs, then 52 full runs. The first full run alone took 8 minutes.

## What changed in the tool

- The optimization also searches the height of rollers 1 and 4, from 0 to 0.5 mm.
- New input: the pull of the magnet strip, 1.5 N per cm².
- The model holds the strip edge on the magnets from the end clamp to the carriage end face
  only. Before, the hold went on to the front of rollers 1
  ([decision](../decisions/2026-12-15_magnet-contact-only-outside-the-carriage.md)).
- Two new limits: the magnet pull in front of the carriage, and no contact of the strip edge with
  the base under the carriage.
- In the search, the magnet miss is weighed on a log scale. Weighed linearly, a pull 5 times too
  high counted as much as 5 mm of missing room. The first search then laid the strip on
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
- The page on the PC was not run with the new options. The web page loads without errors, and
  its model checks pass.

## Next Steps

1. Find the real pull of the magnet strip: data sheet or a pull test. The strip needs about
   0.3 N per mm at each edge, that is about 10 N per cm² on 3 mm (coarse estimate, see above).
2. Decide whether a stronger or wider magnet strip, or a strip edge held another way, is
   possible. With 1.5 N per cm², no design in the range holds the edge.
3. Decide whether a pull above 470 N is allowed (the preload bolt and the strip end were checked
   at 270 N).
4. Decide whether the search range of rollers 1 and 4 goes to about 0.75 mm instead of 0.5 mm,
   and whether carriage-top in front of rollers 1 may get more room. Above about 0.8 mm the
   magnet pull rises again.

<details>
<summary>Technical notes</summary>

- Results: `modules/compact-stage/simulation/results/strip-seal-design/magnet-limits-t0.25/`
  (`summary.md`, `design.json`, `outputs.json`).
- Command:
  `python run.py --optimize --strip-only --no-checks --set t=0.25 --set gap_min=0.1 --range pull=-220,200`.
- Full grid, default design (82 × 67 grid): roller 1 64 N, middle 1 63 N, roller 2 79 N; magnet
  30 times; edge 0.008 mm into the base 6 mm behind the end face; fatigue 1.28. The test with a
  middle roller at rollers 2 and 3 (removed again): 51 / 88 / 49 / 54 N (roller 1 / middle 1 /
  roller 2 / middle 2), fatigue 1.21, bearing 0.45 of the rating.
- Height sweep: `design.evaluate(design.fill({"r1_bottom": h, "top_room": 3.0}), parts=("strip",), grid=...)`
  for each height, in one Python process (warm start from the run before). The worst place is
  the last held grid line (x = 0, the carriage end face), or 7.5 mm in front of it at 0.5 and
  0.62 mm. The value in N per mm there is a point value and depends on the grid. The hold force
  in N depends less on it.
- 270 N check: origin/main 487bb7f, `run.py --optimize --strip-only --no-checks --set t=0.2`.
- Model checks: paper test and edge hold pass. The Hertz check of the bolt did not run (no
  CalculiX here); this change does not touch the bolt model.
- Code: `design.py` (`magnet_checks`, `edge_gap_inside`,
  `magnet_use`), `optimize.py` (`VARS` with `r1_bottom`, log weight of the magnet miss).

</details>
