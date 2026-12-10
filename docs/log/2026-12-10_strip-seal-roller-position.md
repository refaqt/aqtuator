# 2026-12-10 — Seal strip 0.25 mm with the top face of carriage-bottom kept: rollers 2 and 3 moved

**Role(s):** engineering, simulation

## Goal

Niels Bosmans continues the study of a 0.25 mm seal strip (refaqt/aqtuator#239). New layout: the
forcer and the magnet tracks go 3 mm down into a pocket in the base. Carriage-top does not change.
Carriage-bottom keeps its top face at z 51.5; only its slope may change, and the edge between the
slope and the top face may move at most 2 mm inward. Three steps:

1. Write the room for the strip as piecewise boundaries; the strip keeps 0.2 mm to them.
2. Move roller 2 (roller 3 mirrors it) in x and z, and choose the pull, for the lowest bearing load.
   Check the CAD only after the mathematical optimum, then correct it.
3. Bring the slope back to 0.2 mm from the strip.

His choices: any slope angle; the stress limit is 20 % below the fatigue limit (later changed to
10 %, see below); the pull is optimised too; at least 1 mm of material between the moved roller pocket and the guide block screw
counterbores.

## Outcome

**Rerun with 0.1 mm room to the boundaries** (asked by Niels Bosmans, 10 % fatigue margin, 1 mm
walls):

- **The layout now takes the pull tolerance.** Roller 2 0.25 mm inward and 1.2 mm down, pull 270 N
  (today's pull); pulls from 250 to 300 N pass, so ±20 N is enough. Slope 19.9° with the edge 2 mm
  inward. 175 N per bearing, fatigue margin 17 %.
- The load itself drops only a little: 167 N per bearing at the single best pull, against 178 N with
  0.2 mm.
- "Side wings" in the first report meant the outer flanges of carriage-bottom (16 mm wide, above the
  base side walls). It is now called "outer flanges". It has nothing to do with the strip preload.
- The shape model spreads the pull evenly over the strip width. The preload comes from one
  countersunk screw in the middle of each strip end. Not checked, by choice of Niels Bosmans.

**Rerun with a 10 % fatigue margin** (asked by Niels Bosmans after the first run):

- **Now a layout with 1 mm of material everywhere works.** Roller 2 goes 0.56 mm inward and 1.0 mm
  down. Pull 299 N; pulls from 300 to 340 N pass. Slope 20.0° with the edge 1.95 mm inward. Each
  roller bearing carries 178 N. With the pull held to ±10 N: 309 N and 180 N per bearing. With
  ±20 N it does not work.
- The INA HK0306-TV-A needle sleeve chosen the same day (C0r 840 N) carries this with a margin of
  4.7 times. The NSK F692ZZ (C0r 98 N) could not.
- The optimiser always looked for the lowest bearing load, not for a load under a fixed limit. The
  limits are the 0.2 mm gaps, the fatigue margin and the CAD walls.
- At the optimum the binding limit is the 0.2 mm gap, not fatigue: the fatigue margin is 13 %.
- The cases without CAD limits and with open outer flanges do not change, because fatigue did not
  bind there.

**First run, 20 % fatigue margin:**

- **With 1 mm of material over every cut in carriage-bottom, no layout works.** The 0.25 mm strip
  must climb over the roller pocket edge into the 2 mm between the top face (z 51.5) and the
  ceiling of carriage-top (z 53.5). That needs a slope of carriage-bottom of about 24° or more. The
  CAD allows at most 20 to 21°: the forcer pocket and its O-ring groove at one end (3 mm lower now)
  and the outer flanges of carriage-bottom (16 mm wide, 11 mm thick, above the base side walls) are
  under the slope.
- **It works only if the slope cuts through the outer flanges near the carriage ends.** Best layout:
  roller 2 2.06 mm inward and 1.0 mm down, pull 277 N, slope 24.3° with the edge 2 mm inward. Each
  roller bearing then carries about 164 N (today about 95 N; the NSK F692ZZ is rated 98 N static).
  Fatigue margin 23 %. Only pulls from about 280 to 300 N pass, so the pull must be held to about
  ±10 N. With ±20 N nothing works.
- **Without the CAD limits** the lowest load is 123 to 135 N per bearing, with roller 2 7.4 mm
  inward, but the slope becomes a vertical step in front of the roller pocket. That cannot be built.
- The guide block counterbores do not limit anything: the best positions move roller 2 inward, away
  from them. The roller cuts keep 5.7 mm to them.
- Conclusion: keeping the top face at z 51.5 costs too much. The study of 2026-12-09 lowered the top
  face with the rollers, and that is what made 0.25 mm work.

## Work done

- `roller_model.mjs`: the boundaries U(d) and L(d) and the strip check, on the solver of the strip
  seal page. `roller_position.mjs`: the optimisation (lowest passing pull by bisection, a grid over
  x and z, then a compass search), a robust variant for a pull tolerance, and the slope fit.
- `carriage_check.py`: a read-only FreeCAD check of carriage-bottom with the rollers moved, the
  forcer cuts 3 mm lower and the new slope. It also writes the lowest allowed slope height Zmin(d),
  which goes back into the optimisation.
- Section "Rollers 2 and 3 with the magnet tracks 3 mm lower" in the case README
  ([strip-seal-fit](../../modules/compact-stage/simulation/cases/strip-seal-design/legacy/strip-seal-fit/README.md)), with the
  piecewise boundaries, and a drawing
  ([roller_position.svg](../../modules/compact-stage/simulation/results/strip-seal-fit/roller_position.svg)).

## Decisions

- The slope ends flat at z 39.5, today's low end. Without this, a steep slope would cut the carriage
  ends far below the strip for nothing.
- The slope may open a little more of the recess for the base end wall bulge (`PreloadDent`), which
  today's slope already opens. Agent's choice, to be confirmed.

## Open questions

- Which way out, if the pull cannot be held to ±10 N? Lower the top face near rollers 2 and 3 (as on 2026-12-09), a slope in two planes,
  a shorter forcer pocket or O-ring groove at that end, cut the outer flanges open, or a 0.2 mm strip.
- Can the pull be held to ±10 N? The preload screw sets it only to tens of newtons today.
- The walls (1 mm over cuts, 0.5 mm over the M4 heads) are the agent's assumption.

## Next steps

1. Niels Bosmans decides if 0.1 mm room is enough for the part tolerances, and so if the 0.1 mm
   layout (roller 2 0.25 mm in, 1.2 mm down, slope 19.9°, 270 N) is the one to build.
2. Then change carriage-bottom in the CAD (roller cuts and slope) and rerun `carriage_check.py`.

<details>
<summary>Technical notes</summary>

- Boundaries (assembly z, d from roller 1): U = 40.5 + 0.3530·d for d < 28.38, then 53.5.
  L = 51.5 for d ≥ e (36.83 ≤ e ≤ 38.83), no floor in the roller pocket (x2 − 5.5 to x2 + 8),
  max(39.5, 51.5 − s(e − d)) on the slope. Zmin = 39.5 / 41.5 / 42.0 / 43.5 from d 0 / 11.3 / 17.8 / 21.3.
- Roller bounds from the CAD (1 mm wall): dx −2.5 to 8 mm (counterbore; motor cable slot), dz ≥ −1.25 mm
  (axle screw hole to the guide block pocket).
- First runs found two flaws, fixed before the final runs: a top face corner the 0.1 mm grid stepped
  over, and the moved roller pocket cut not reaching the top face in the CAD check.
- The .FCStd is a Git LFS file; it was fetched into a scratch folder and only read.
- The fatigue margin is `MARGIN` in `roller_model.mjs`: 1.1 since the rerun.
- `check_model.mjs` and `bash doqs.sh check` pass. There are no unit tests for this case.

</details>
