<!--
SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
SPDX-License-Identifier: CC-BY-SA-4.0
-->
# Seal strip design tool

One tool to design the seal strip of the compact stage and its rollers. It replaces six older
tools (see [`legacy/README.md`](legacy/README.md)).

It answers these questions for a strip thickness, a pull and a place of the rollers:

- **Shape in 3D.** The rollers are short sleeves at the two strip edges only. The tool shows how
  the strip bends between them, along the travel and across the width.
- **Room.** Does the strip keep room to carriage-top and carriage-bottom?
- **Strength.** Yield, fatigue (bending back and forth at each roller), load on the roller bearings.
- **Wiper.** How far does the wiper at the carriage end push the strip down? The page shows the
  cross-section across the width, the wiper section free and pressed in, and a table per
  direction of travel, as the old wiper tool did.
- **Preload bolt.** Since 2026-12-14 an eccentric bolt (NBK SLEC-M4-B) in a slot of the strip
  sets the pull. Does its head deform the slot for good? The page shows the strip end in 3D,
  under load and after unloading. The web page shows one stored 3D run of the default design
  and says so; the PC page runs it for your inputs.
- **Bolt travel.** How far must each preload bolt move its strip end to take the pull from 0 N to
  the set pull? See "Draw-in and bolt travel" below.
- **Forces.** A side drawing shows the rollers, carriage-top, carriage-bottom and the strip, with
  an arrow and a size for the force on each roller.
- **Magnets.** In front of the carriage the magnet strips must hold the strip edge with no more
  pull than they give. Under the carriage the strip edge must not touch them (since 2026-12-15,
  see below).

Since 2026-12-18 the default design is the preset "0.15 mm - slope 19°" (Niels Bosmans): a 0.15 mm
strip at 170 N, rollers 1 and 4 0.6 mm higher with a third roller in the middle, rollers 2 and 3
6 mm further in at their present height, no third roller at rollers 2 and 3, and the slopes of
carriage-top and carriage-bottom at 19° instead of 19.44°, so the strip keeps more room to
carriage-bottom. The model keeps the lower end of the carriage-bottom slope (z 36.852 at x 16) and
the start of the carriage-top slope (at the roller 1 axis) where they are. The CAD does not have
this design yet (270 N, rollers in their old places, 19.44°): `design.json` (see "For the CAD"
below) lists each change. Before, from 2026-12-17, the default was the same design at 19.44°; see
[the log](../../../../../docs/log/2026-12-17_strip-seal-design-t0.15-and-carriage-bottom-groove.md).
The search ranges of the optimization are changes from this default; they cover the same values as
before.

### Draw-in and bolt travel (since 2026-12-17)

Two numbers on the page describe how far a strip end moves. They are very different in size.

- **Draw-in** (1.5 to 2 mm): how far each strip end moves towards the carriage, from the flat strip
  to the set pull. The rollers push the strip into an S-shaped path, which is longer than a
  straight line. This happens almost all when the strip is laid in, at nearly no force: at 10 N
  the 0.25 mm design at 270 N is already drawn in 2.070 mm. The number tells where the slot must be in
  the flat strip. The bolt does not give this travel.
- **Bolt travel** (about 0.1 mm): how far each bolt must move its strip end to take the pull
  from 0 N to the set pull. The strip already lies in its path; it only wraps a little tighter and
  stretches a little. The full model solves the strip again at 0 N, from the solved state, and
  takes the difference of the two draw-ins (`design.bolt_travel`, about 15 to 40 s; it runs with
  the preload bolt, not in the optimization). The 0.25 mm design at 270 N: 2.073 mm at 0 N and
  2.002 mm at 270 N, so 0.071 mm at each end. The default design since 2026-12-17 (0.15 mm,
  170 N): drawn in 1.487 mm, bolt travel 0.116 mm at each end, 0.232 mm for both. One bolt gives
  0.8 mm.
- The web page has no full model. Since 2026-12-17 each stored run holds the bolt travel of the
  full model (`surrogate.py`: the strip at 0 N is solved once for each line of pulls). The page
  interpolates it, and below the lowest pull of the grid (70 N) goes in a straight line to 0.
- Left out: friction of the strip on the base and the magnets, which can hold different pulls
  in different parts of the strip.

### Presets: stored designs

The menu **Presets** on the page loads a stored design: all its inputs and its optimization
range. "Default design" is always the first choice; **Back to default design** loads it too.
The presets are in `presets.json`, so they are part of the repository.

- **Save:** on the PC page, press **Save as preset…** and give a name and a short note. The page
  writes `presets.json` and `web/presets.js`. Commit both files to keep the preset.
- **On the web page** you can load presets, not save them (the web page cannot write files).
- **Agents:** `python run.py --preset "NAME"`, or `design.save_preset(name, inputs, note)`.
- To remove a preset, delete its entry in `presets.json` and run
  `python -c "import design; design.write_presets(design.load_presets())"`.

### The carriage faces (since 2026-12-14)

The strip touches carriage-top and carriage-bottom as the CAD of 2026-12-14 has them, after the
linear motor went 3 mm lower ([log](../../../../../docs/log/2026-12-14_magnet-tracks-and-forcer-lower.md)):

- **Carriage-bottom.** Its slopes are 3 mm lower, at the same angle (19.44°). The slope now
  reaches the top face (z 51.5) at 42.5 mm from the end of carriage-bottom (x 57.5), just behind
  the pocket of rollers 2.
- **Carriage-top.** Flat (z 40.5) to roller 1, then the 19.44° slope, which ends at x 40.5 with a
  step straight up to the ceiling (z 53.5). Before, the model ran the slope on up to the ceiling.
  In the CAD the slope length is the roller 2 place, so the step moves with rollers 2 and 3.
- **Pockets and holes.** Both faces have pockets and holes under the strip: cable slots, the
  cooling pocket, axle and screw holes. Carriage-bottom also reaches under the strip edge
  (y 190 to 197.8), which the model left out before. `cad_faces.json` marks, on a 0.5 mm grid,
  where each face is really there; the strip only touches a face there, and the room to a face is
  only measured there. The cooling block counts as part of carriage-bottom (its top is at z 51.4,
  0.1 mm under the top face). The roller pockets move with the rollers, as before. The map
  counts them as face, the middle roller pocket of carriage-top too: the model cuts the middle
  pocket only when the middle roller is on.

`cad_faces.py` makes the map from the CAD (`freecadcmd cad_faces.py`, about 60 minutes since the
middle roller pocket was added to carriage-top). Run it
again after a change to carriage-top or carriage-bottom. The assembly STEP leaves carriage-top out,
so the script reads `carriage-top.FCStd` and places it as the assembly fingerprint says.

## Three ways to use it

| Way | How | Model |
| --- | --- | --- |
| On the PC | Double-click `start-strip-seal-design.bat` (Linux, macOS: `start-strip-seal-design.sh`). The page opens in the browser | Full model |
| On the web | <https://refaqt.github.io/aqtuator/strip-seal/> | Simplified model |
| Without a window (agents, CI) | `python run.py`, or `doqs sim run modules/compact-stage/strip-seal-design` | Full model |

GitHub Pages only sends files. It cannot run a solver. So the web page uses a **simplified
model**: it interpolates between runs of the full model on a grid of strip thickness, pull,
the place of rollers 2 and 3, and the middle roller at rollers 1 and 4 (off or on). The page shows how far the simplified model is from the full model
on test points that were kept apart. Outside the grid, and for inputs the grid does not cover,
the page says "first estimate". The grid was built again on 2026-12-17 round the new default
design (strip 0.15 to 0.30 mm, pull 70 to 430 N, rollers 2/3 0 to +6 mm along and −0.5 to +0.5 mm
up; rollers 1/4 stay at 0.6 mm). On the 54 test points the fatigue value is 3.5 % off on average
and 6.8 % at worst with the middle roller on (1.6 % and 4.0 % without it). The bolt travel is
5 % off on average and 16 % (0.016 mm) at worst. Check a design you choose on the PC.

A Calculate run on the PC shows how far it is in percent, with the stage and an estimate of the
time left. An Optimization run shows no percent, because nobody knows how many runs a search
needs. It shows how the search converges: the score of every run in a chart, the step sizes now
and at the end, and a table with the best design so far and the last run (inputs, every limit
with pass or fail, the forces). When the search is done, the page shows the full strip result of
the optimised design: the checks, the 3D view, the charts and the magnet pull. (Until
2026-12-15 it only filled the comparison table, and the 3D view kept the picture from before
the search.) The preload bolt and the wiper of the optimised design need "Use the optimised
design". The **Stop** button ends a Calculate or Optimization run and puts back the inputs and
results from before the run. A stopped CalculiX run is not stored, so the next run starts it
again.

**One server at a time.** A server keeps the code it started with. After a `git pull`, close the
window of the old server before you start the `.bat` file again. Since 2026-12-15 the start stops
with a message when an older server still runs, and the page uses the simplified model (and says
why) when its server runs older code than the files on disk. Before that, Windows let a second
server start on the same port, and the page kept talking to the old one
([mistake](../../../../../docs/mistakes/2026-12-15_old-local-server-answered-the-page.md)).

The PC needs Python 3.10 or newer with `numpy` and `scipy` (the `.bat` file installs them when
they are missing). The wiper and the preload bolt also need Gmsh and CalculiX, which come with
FreeCAD 1.0. Without them, the page on the PC still runs the strip model and says what is missing.
The `.bat` file is not tested on Windows yet.

## For an agent

```bash
python modules/compact-stage/simulation/cases/strip-seal-design/run.py --optimize --out design.json
```

- `--set key=value` sets a design input. The keys, units and limits are in `params.json`.
- `--optimize` searches the pull, the place of rollers 2 and 3 and, since 2026-12-15, the height
  of rollers 1 and 4 (`pull`, `r2_dx`, `r2_dz`, `r1_bottom`; the height from 0 to 1 mm above
  the base top, since 2026-12-16; before, 0 to 0.5 mm).
  Carriage-top in front of rollers 1 moves up with rollers 1 and 4 (input `top_follows_r1`, on
  by default): the room above the roller bottom stays `top_room`. Without it, carriage-top there
  stops the strip above 0.5 mm. `design.json` gives the new height of that underside in the row
  `top_room`.
  It first searches with the 3D model on a coarse grid (about a second per run), then refines
  with the full model around the best designs. Every number in the result is from the full model.
  `--no-rough` uses the full model for every run, from the current design only, as before 2026-12-15.
- **More than one start (since 2026-12-16).** A search from one design can stop at a design that
  is only the best nearby (a local optimum). So the rough search first scans 81 designs spread
  over the range (3 values of each of the 4 inputs). It then searches from the current design and
  from the 3 best scan designs that are not next to each other. The full model refines the 2 best
  end designs that differ. `summary.md` lists where each start ended: when the starts end at
  different designs, the score has more than one low point in the range. This makes a local
  optimum less likely, but it does not prove that the best design in the range was found. The
  web page does the same with the simplified model. `python checks.py` tests it on a made-up score
  with a trap near the current design.
  By default the pull goes from 80 to 470 N. `--range pull=-100,150` sets the search range around
  the current design. The limits of the search are the room to both carriage halves, yield,
  fatigue, the bearing load and the two magnet limits. The search does not check the CAD geometry.
- `design.json` lists each input with its CAD parameter (or the CAD feature to move), the CAD
  value now, the design value and `change: true` or `false`. Copy the changed values into
  `modules/compact-stage/cad/params/default.csv`, run the parameter sync in FreeCAD, and check
  pockets and walls. Never edit a `.FCStd` file directly.
- The results are in `results/strip-seal-design/`: `summary.md`, `design.json`, `outputs.json`.
- When no design meets every limit, `summary.md` has a table "Which limit blocks most": how far
  the best design misses each limit, as a share of the limit, and the closest any run of the
  search came to it.

### A third roller in the middle at rollers 1 and 4

The input `r1_middle` (rollers group, on by default since 2026-12-15) adds a third sleeve on the line of
rollers 1 and 4, centred on the width: same diameter, length, height and edge radius as the
edge sleeves. Rollers 2 and 3 keep their two edge sleeves. Carriage-top gets a pocket for it,
3.8 mm wider than the sleeve on each side, like the edge pockets (`case.toml`,
`roller_mid_pocket_margin`). The model cuts the strip on the middle line, so it holds half of
the middle sleeve; the results give the force on the whole sleeve (`roller1m_force`). The room
in the CAD is in [the log of 2026-12-12](../../../../../docs/log/2026-12-12_middle-roller-at-rollers-1-and-4.md).

```bash
DOQS_RESULTS_DIR=modules/compact-stage/simulation/results/strip-seal-design/middle-roller-t0.25 python modules/compact-stage/simulation/cases/strip-seal-design/run.py --optimize --set r1_middle=true --set t=0.25 --set gap_min=0.1
```

With the carriage of 2026-12-14 (motor 3 mm lower): `lower-motor-middle-roller-t0.25/`, pull
from 50 N ([log](../../../../../docs/log/2026-12-14_strip-optimization-with-the-lower-motor.md)).
With the old carriage: `middle-roller-t0.25/`, `middle-roller-t0.20/` (pull from 80 N) and
`middle-roller-t0.15/` (pull from 50 N: add `--range pull=-220,200`). For the 0.15 mm strip every
limit of the strip passes except the room to carriage-top
([log of 2026-12-13](../../../../../docs/log/2026-12-13_middle-roller-strip-optimization-t0.15.md)).

### A third roller in the middle at rollers 2 and 3

The input `r2_middle` (rollers group, since 2026-12-15) adds a third sleeve on
the line of rollers 2 and 3, centred on the width, the same as `r1_middle` does at rollers 1 and
4. It rises into place with rollers 2. Carriage-bottom gets a pocket for it, with the same margin
of 3.8 mm on each side, and as long as the edge pockets of rollers 2. The results give the force
on the whole sleeve (`roller2m_force`).

**It touches the strip.** Without it, the strip middle sags between the two edge sleeves of
rollers 2: 0.35 mm below the roller line (full grid, default design; the paper test shows the
same). The middle sleeve takes 54 N and lifts the middle back to the roller line (0.005 mm below
it). The edge sleeves of rollers 2 then carry 49 N instead of 79 N
([log](../../../../../docs/log/2026-12-15_strip-seal-magnet-limits.md)).

It is an option only, off by default (Niels Bosmans, 2026-12-16). The default design has no
middle roller at rollers 2 and 3.

**Not checked:** the room for the pocket, the axle and its screws in carriage-bottom (the cooling
pocket and the linear motor sit below). The simplified model of the web page has no middle
roller at rollers 2 and 3: use the page on the PC.

```bash
python modules/compact-stage/simulation/cases/strip-seal-design/run.py --optimize --set r2_middle=true --set gap_min=0.1 --range pull=-220,200
```

## For the CAD

An agent or a person who changes the compact-stage CAD to the design of this tool starts here.

- **The design file of the default design** is
  [`results/strip-seal-design/design.json`](../../results/strip-seal-design/design.json). The
  stored default run (`python run.py`, or `doqs sim run modules/compact-stage/strip-seal-design`)
  writes it. A preset gives its own file: `python run.py --preset "NAME" --out design.json`.
- Each row of `parameters` is one design input: `cad_parameter` (the alias in
  `modules/compact-stage/cad/params/default.csv`) or, when there is none, `feature` (the CAD
  feature to move), then `cad_now` (the value in the CAD), `design` (the value of the design) and
  `change`. Only the rows with `change: true` need work.
- `cad_now` comes from the CAD parameter, or for an input without one from `cad_now` in
  `params.json` (rollers 1/4 height and rollers 2/3 place: 0 in the CAD). Update that value in
  `params.json` when the CAD changes, or the design file shows a change that is already made.
- `results` holds the checks of the full model for this design, so you can see what the CAD
  change is for.
- The slope (`strip_slope_deg`): the model turns the carriage-bottom slope about its lower end at
  x 16 mm from the carriage end face (z 36.852 in the model frame), and starts the carriage-top
  slope at the roller 1 axis. The CAD keeps `strip_slope_end_z` at the end face of carriage-bottom,
  1 mm further out: at 19° that puts the slope about 0.01 mm lower than in the model. Check in the
  CAD that the carriage-top slope also starts at the roller 1 axis, and that the slope still meets
  the top face of carriage-bottom before the roller 2 pocket.
- After the CAD change: run the parameter sync in FreeCAD (never edit a `.FCStd` file directly),
  make the face map again (`freecadcmd cad_faces.py`), set `cad_now` in `params.json` back to the
  new CAD values, and run this tool again.

## The models

| File | What it does |
| --- | --- |
| `strip3d.py` | The strip in 3D: a thin sheet with large deflection, pulled over the roller sleeves, with contact to the carriage and the base, gravity and the magnets. Our own solver: about 3 to 4 minutes for a first run (the grid is finer at the sleeve ends since 2026-12-11), seconds for the next one |
| `cad_faces.py`, `cad_faces.json` | Where the faces of carriage-top and carriage-bottom are really there, from the CAD (pockets, holes, the part under the strip edge) |
| `life.py` | Fatigue of the strip (rainflow count, Goodman, Basquin) |
| `screw3d.py` | The strip end at the eccentric preload bolt in 3D (see below). About 10 to 20 minutes the first time, then stored |
| `screw_fe.py` | The same as a flat sheet in 2D: the head as a steel disk against the straight slot side, contact model in CalculiX, steel with yield, load and unload. About a minute. Kept as a check against the Hertz formula |
| `wiper_fe.py`, `wiper_link.py`, `engine.py`, `couple.py`, `sections.py`, `materials.py` | The wiper cross-section in CalculiX and its push on the strip |
| `figs.py` | The wiper figures (cross-section, section, push from above), moved here from the old wiper tool |
| `progress.py` | The percent of a run, the state of a search for the page, and the place where Stop stops it |
| `presets.json`, `web/presets.js` | The stored designs of the menu Presets |
| `design.py` | All results and limits for one set of inputs; writes the design file |
| `optimize.py` | The search behind the "Optimization" button: a scan and a rough search from more than one start on a coarse grid, then the full model |
| `surrogate.py` | Runs the grid for the simplified model and writes `web/surrogate_data.js`; `python surrogate.py bolt` writes `web/bolt_data.js` (the sheet model on a grid of thickness and pull, and the stored 3D run of the default design) |
| `checks.py` | Checks of the models (paper test, Hertz formula, grid size) |
| `app.py`, `web/` | The page and its local server |

`strip_fe.py` is the older CalculiX model of the strip. The wiper code still uses its load
patches. It also served as the reference for the new strip model.

## The strip edge on the magnet strips

Since 2026-12-15 the magnet strips hold the strip edge **only in front of the carriage**, and
the magnet pull is a limit of the design
([decision](../../../../../docs/decisions/2026-12-15_magnet-contact-only-outside-the-carriage.md)).

- **Result (2026-12-15):** with 1.5 N per cm² no design in the search range meets the magnet
  limit; the best needs about 6 times the pull of the magnet strip
  ([log](../../../../../docs/log/2026-12-15_strip-seal-magnet-limits.md)). The number depends
  on the grid by up to a factor of about 2: the grid near the carriage end face is still coarse.
- **The magnet strip.** 1.5 N per cm², 3 mm wide (Niels Bosmans, 2026-12-15), so 0.045 N per mm
  of strip length for one edge. It is the input **Pull of the magnet strip** (group Magnet
  strips). No data sheet of the magnet strip is in the repository.
- **In front of the carriage** the model holds the strip edge on the magnet strips, up and down,
  from the end clamp to the carriage end face. The page gives **the pull the magnets must give**
  for this, in N per mm of strip length, at the worst place in front of the carriage. **Limit:**
  at most what the magnet strip gives.
- **Under the carriage** the edge is free. The magnets pull it down with 1.5 N per cm² (full pull
  up to 0.2 mm of lift, none beyond 1 mm: an assumption), and the base stops it from going
  down. **Limit:** the edge must not touch the base there. The page gives the lowest lift of the
  edge above the base under the carriage; it must be more than 0. With rollers 1 and 4 on the
  base top, the edge touches just behind the carriage end face; raising rollers 1 and 4 lifts it
  clear.
- From 2026-12-15 (morning) to this change, the hold went on to the front of the sleeves of
  rollers 1, under the carriage
  ([older decision](../../../../../docs/decisions/2026-12-15_strip-edge-held-on-the-magnet-strips.md)).
  Never hold further: behind that line the strip edge rises towards rollers 2, and a hold up to
  the axis of rollers 1 carried the load of rollers 1 (about 68 N per mm at its last grid line).
- The input **Strip edge held on the magnet strips** (Model group) switches the hold off. Then
  the magnets only pull everywhere, and the limit in front of the carriage is that the edge
  lifts at most 0.01 mm.
- The page shows the pull in a tile, in the table of an optimization, and in the chart "Pull
  the magnets must give to hold the strip edge" along the strip, against what the magnet strip
  gives. The 3D view draws the magnet strips where the edge is held (magenta lines).
- The 3D view draws the strip from a reference line: the roller line, but never below the base
  top. The height compared with this line is drawn larger. A held edge then lies on the base
  top in the view. Until 2026-12-15 the reference was the roller line only. In front of the
  carriage that line dips up to about 0.6 mm into the open slot, so the held edge was drawn far above
  the base and looked lifted.
- The simplified model (the web page without the PC) has no edge hold, gives no magnet pull and
  judges neither magnet limit.

## One zero for every height

Every figure gives heights above the base top. Until 2026-12-15 the figure "Shape across the
width" gave the height compared with the strip at the rollers, so its wiper line read about
0.6 mm higher than the wiper figure
([mistake note](../../../../../docs/mistakes/2026-12-15_two-figures-with-different-zero.md)).
`checks.py` and `web/check_model.mjs` now compare the two.

## How we know the strip model is right

- **Paper test** (2026-12-10). A sheet of paper over rollers at the edges makes a bump up
  between the two rollers 1 and goes down between the two rollers 2. The model shows the same.
  `checks.py` repeats this on every run.
- **CalculiX.** On the same set-up, the heights of the two models differ by 0.06 mm (rms) over a
  range of 15 mm.
- **Grid size.** A finer grid changes the main results by a few percent (`python checks.py --grid`).

The steel strip itself is not measured yet.

## The preload bolt in 3D

Since 2026-12-14 an eccentric bolt, NBK SLEC-M4-B, sets the strip pull (see
[the decision](../../../../../docs/decisions/2026-12-14_eccentric-bolt-for-strip-preload.md)).
Its round head, 7 mm across and 0.4 mm off the screw axis, stands in a slot of the strip. It
pushes the outer side of the slot towards the strip end. `screw3d.py` models the strip end
round the slot as a solid sheet:

- **Strip.** The whole width that is modelled, laid on the R15 ramp and the floor as in the
  CAD. At the head the strip slopes about 20°.
- **Slot.** As the CAD: 7.4 mm along the strip, a straight part of 0.8 mm, round ends.
- **Head.** A rigid upright cylinder. The input `bolt_turn` places it: 0° is mid-stroke (the head
  meets the slot side where it turns into the round end), 90° is the end of the stroke (the head
  meets the middle of the straight side). The default is 90°, the end of the stroke, where the
  strip is pulled furthest. The slot side may slide on the head, but not into it. No friction.
- **Support.** The base holds the underside along its normal, outside the counterbore and
  before the cavity. Over the counterbore, round the slot, the strip has no support.
- **Load.** The full pull, then back to 2 % of it. What stays is the permanent deformation.

First result for the default design (270 N pull, 0.25 mm strip, bolt at 90°, 2026-12-14):

| Result | Under load | After unloading |
| --- | --- | --- |
| Slot longer | 68 µm | 42 µm |
| Slot edge at the head lifted | 23 µm | 17 µm |
| Largest plastic strain | | 60 % (at the lower corner) |

The upright head touches only the lower corner of the sloping slot side, over 1.1 mm along
the side. That corner yields: the bolt presses a mark into it, and the slot stays about 0.04 mm
longer. So after the first pull the strip slackens by about 0.04 mm at each end. Set the bolt
again after the first pull.

How far to trust the numbers:

- The largest plastic strain sits at a sharp corner against a rigid head, so that one number
  depends on the mesh. With a mesh at the contact twice as coarse (0.06 mm instead of 0.03 mm)
  it is 55 % instead of 60 %. The longer slot, the lift and the contact length change by less
  than 2 %.
- The highest stress (2500 MPa) is above the tensile strength (2050 MPa). It is the stress
  extrapolated to a node at that corner. The steel itself does not carry more than its
  tensile strength in the model.
- Left out: friction (it lowers the push on the corner), the end clamp on top of the strip (it
  is loose while the bolt is set), and the stress of bending the strip onto the ramp.

The sheet model in 2D (`screw_fe.py`) has no slope. It spreads the load evenly over the
thickness, so it gives a much smaller permanent strain. Its peak contact pressure without yield
is 0.96 times the Hertz formula for a cylinder on a flat edge (`checks.py`).

## The stress at the roller sleeve ends

The CAD sleeve is a plain cut tube with a sharp end. A rigid support that ends in a sharp edge
can make a stress peak in a thin plate that keeps rising when the grid gets finer. That peak
would come from the model, not from the steel. So `python checks.py --edge` runs the sharp end
on finer and finer grids, and then round ends of 0.2, 0.5 and 1 mm. The table is in
`results/strip-seal-design/edge_study.md`.

**Answer (2026-12-11): the peak is not made by the sharp edge.**

| Sleeve end | Grid across at the end | Highest stress | Where, from the inner sleeve end | At the sleeve end |
| --- | --- | --- | --- | --- |
| sharp | 2.4 mm | 958 MPa | 0 mm | 958 MPa |
| sharp | 0.15 mm | 980 MPa | 1.4 mm onto the sleeve | 971 MPa |
| round, 0.2 mm | 0.07 mm | 985 MPa | 1.6 mm onto the sleeve | 959 MPa |
| round, 0.5 mm | 0.17 mm | 986 MPa | 2.1 mm onto the sleeve | 918 MPa |
| round, 1 mm | 0.3 mm | 979 MPa | 2.7 mm onto the sleeve | 829 MPa |

A grid 16 times finer raises the peak by only 2 %, and a round end does not lower it. The peak
sits on the sleeve, 1 to 3 mm in from its inner end, above roller 1: there the strip bends over
the roller along the travel, and probably also across the width. A round end only lowers the stress right
at the end of the sleeve. So the high stress, and the fatigue result, come from how the strip
bends over the rollers. A round sleeve end does not solve them.

One limit of the model: the strip model is a thin sheet. It cannot show the local contact
stress that a truly sharp edge presses into the steel surface. A small round or chamfer on the
sleeve end still makes sense against that wear.

The new input `roller_edge_r` (rollers group) sets the edge radius of the sleeve. Its default,
0.5 mm, is **not confirmed**: measure the real sleeves.

## Not ported from the old tools

- The "Check (slow)" button of the old wiper page: a CalculiX run of about 15 minutes of the
  whole wiper against the strip. Run `legacy/wiper-strip-deflection/` for it.
- The simplified web model has no wiper figures. Its 3D bolt view is one stored run of the
  default design: when your inputs differ, the page says so and asks for the full model.

## Refresh the simplified model

**Out of date since 2026-12-14:** the grid of the web page was built with the old carriage faces
(the slope of carriage-bottom 3 mm higher, no pockets), and since 2026-12-15 also without the
hold of the strip edge on the magnet strips. It has no axis for the height of rollers 1 and 4
and no middle roller at rollers 2 and 3, so the web search keeps the height of rollers 1 and 4
as it is. Until it is built again, the web page gives results
for the old carriage and a strip edge that may lift, and says so. Use the page on the PC.

After a change to a model or to the geometry in `case.toml`:

```bash
python surrogate.py build --jobs 3
python surrogate.py export
```

The first command takes about 2.5 hours with `--jobs 2` on four cores (8750 s on 2026-12-12).

After a change to the preload bolt models or to the bolt and slot sizes:

```bash
python surrogate.py bolt --jobs 2
```

It runs the sheet model 24 times and the 3D model once for the default design, and writes
`web/bolt_data.js`. It does not need the strip grid.

## Not confirmed

- Strengths and the fatigue limit of the strip: as in the old fatigue tool (Alleima 11R51 data).
  The plastic strain at the tensile strength (1 %) is an assumption.
- The magnet pull under the strip edges (1.5 N per cm², given by Niels Bosmans on 2026-12-15;
  no data sheet), and how it fades when the edge lifts. The felt stiffness, the shape and
  hardness of the HEMW lip, and the friction values.
