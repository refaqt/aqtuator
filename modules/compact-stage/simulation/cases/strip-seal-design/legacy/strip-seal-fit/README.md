# strip-seal-fit

How far must seal strip rollers 2 and 3 go down, and which pull keeps the 0.15 mm strip off both
carriage halves with an infinite fatigue life? There is no plastic strip on the ceiling of
carriage-top.

**Tool:** Node 18 or newer, no packages. It uses the solver of the seal strip designer page,
[`strip_model.js`](../../../../../simulation/cases/strip-seal-designer/strip_model.js). The plot
needs Python with matplotlib.

```bash
node modules/compact-stage/simulation/cases/strip-seal-fit/fit.mjs
python modules/compact-stage/simulation/cases/strip-seal-fit/fig_strip.py
python modules/compact-stage/simulation/cases/strip-seal-fit/strip_end.py
```

`strip_end.py` needs numpy, scipy, matplotlib and the `gmsh.exe` that comes with FreeCAD (set
`GMSH` to its path if FreeCAD is not in `C:\Program Files\FreeCAD 1.1`).

It takes about 30 seconds. It writes `sweep.csv`, `fit.json`, `profile.csv` and `strip_fit.png`
to [`results/strip-seal-fit/`](../../results/strip-seal-fit/). The strip part
(`cad/parts/sealing-strip/build_model.py`) reads `profile.csv`.

## Inputs, from the CAD of 2026-10-29

| Input | Value | From |
| --- | --- | --- |
| Strip | EN 1.4310 (301), 0.15 mm, 185.6 mm wide | decision of 2026-10-28; 0.2 mm room on each side of the 186 mm slope openings |
| Strip pocket floor (the model profile) | z = 39.85 | base `Pocket005`, 0.15 mm deep |
| Rollers 1 and 4 | axis z = 45, bottom on the strip at z = 40 | assembly |
| Rollers 2 and 3 | axis z = 47 minus the drop | assembly, carriage-bottom `axle_slot_depth` |
| Roller 1 to 2, roller 2 to 3 | 36.83 mm, 112 mm | assembly |
| Carriage-top | underside z = 40.5 at roller 1, 19.44° slope, flat ceiling z = 53.5 | carriage-top |
| Carriage-bottom | 19.44° slope, flat top z = 51.5; it does not move with the rollers | carriage-bottom |
| Strip length between the preload screws | 427 mm | base `Hole002`, screws 6.5 mm from the base ends |
| Magnet bed under rollers 1 and 4 | 20 N/mm³, 0.005 N/mm² | page defaults, estimates |

The model has a new input for this: `stick23`, the stick-out of rollers 2 and 3 alone. Lowering
the rollers by a drop sets `dz = 2 − drop` and `stick23 = 0.5 − drop`, so carriage-bottom stays
where it is.

## Choice rule

1. No contact with carriage-top or carriage-bottom, and an infinite fatigue life.
2. The highest Goodman stress amplitude stays 20 % or more below the fatigue limit.
3. The pull is set by the hole positions, to tens of newtons. So the drop with the widest window
   of pulls that meet 1 and 2 wins, and the pull goes in the middle of that window.

## Results

| Drop of rollers 2 and 3 | Pulls with no contact | Pulls that also keep 20 % margin | Lowest stress (at the lowest pull) |
| --- | --- | --- | --- |
| 0 mm | 205 to 400 N | 205 to 315 N | 762 MPa at 205 N |
| **0.5 mm** | **190 to 400 N** | **190 to 350 N** | **718 MPa at 190 N** |
| 1.0 mm or more | none | none | the strip lies on the flat top of carriage-bottom (89 N) |

**Chosen: rollers 2 and 3 go 0.5 mm down, and the pull is 270 N.**

| At 270 N, drop 0.5 mm | Value |
| --- | --- |
| Highest stress (pull plus bending) | 796 MPa |
| Highest Goodman stress amplitude | 683 MPa |
| Fatigue limit at 0.15 mm (extrapolated) | 903 MPa: 32 % above the amplitude |
| Tightest radius | 17.6 mm |
| Smallest gap to carriage-top | 0.51 mm, at rollers 1 and 4 |
| Smallest gap to carriage-bottom | 0.09 mm, on the slope next to rollers 2 and 3 |
| Force on rollers 1 / 2 (both rollers of one place) | 380 N / 112 N |
| Travel of both strip ends together, from no pull | 0.21 mm |

![The strip in the channel](../../results/strip-seal-fit/strip_fit.png)

- From 1 mm down, rollers 2 and 3 sit below the flat top of carriage-bottom. The strip then lies on
  the edge of that flat top, whatever the pull.
- At 0.5 mm the rollers are level with the flat top. The arch over them keeps the strip off it,
  but the gap to the slope of carriage-bottom stays small, about 0.09 mm.
- Without a drop, the gaps are larger (about 0.2 mm to both halves at 260 N), but the pull
  window is narrower (205 to 315 N).

## The strip end at the preload screw

While the pull is set, the cone of the countersunk screw pushes the outer edge of the strip hole
towards the strip end. The strip between the hole and the strip end (the bridge) then carries the
whole pull of that end, 270 N. `strip_end.py` is a plane stress model of that corner: linear
triangles down to 0.005 mm at the hole, the pull as a pressure on the hole edge over a short arc
(the 4.3 mm cone in a 5 mm hole touches over a short arc only; ±15° and ±40° bound it), and the
strip held 40 mm further in. A finer mesh changes the results by less than 2 %.

| Preload screw from the base end | Bridge | Highest stress at the strip end | Highest stress away from the contact |
| --- | --- | --- | --- |
| 4 mm (first drawing) | 0.85 mm | 3480 to 5080 MPa | same |
| 4.5 mm (M4 hole 0.5 mm from the magnet ring) | 1.35 mm | 2060 to 2790 MPa | same |
| 5.5 mm | 2.35 mm | 1000 to 1230 MPa | 1050 to 1710 MPa |
| **6.5 mm (magnet ring cut in two)** | **3.35 mm** | **630 to 730 MPa** | **810 to 1660 MPa** |
| 7 mm | 3.85 mm | 530 to 600 MPa | 750 to 1640 MPa |

The steel yields at 1975 MPa (Alleima 11R51). Only moving the hole 0.5 mm is not enough: the
bridge still yields. With the magnet ring cut in two, the screw can go to 6.5 mm, and the bridge
has a factor of 2.7 to yield. The higher values near the contact sit within about 0.5 mm of the
cone. There the steel may yield a little, which a one-time load can take. 7 mm gains little and
leaves only 1 mm of aluminium between the M4 thread and the slot face at 10 mm; 6.5 mm leaves
1.5 mm.

![Stress at the strip end](../../results/strip-seal-fit/strip_end.png)

The load is static: the preload screws come out once the corner screws are tight.

## Thicker strip: 0.2 or 0.25 mm (2026-12-09)

Can the strip be 0.2 or 0.25 mm thick? A thicker strip pushes back harder on the wiper. Today it
would touch carriage-top, or it would need a much higher pull. The idea: sink the two magnet tracks
into a pocket in the base floor. Then the forcer, the middle of carriage-bottom and rollers 2 and 3
all go down by the pocket depth (the drop). Rollers 2 and 3 can also move inward, towards each
other (the shift). Both make the strip slope from roller 1 to roller 2 lower.

```bash
node modules/compact-stage/simulation/cases/strip-seal-fit/thickness.mjs
python modules/compact-stage/simulation/cases/strip-seal-fit/stator_thread.py
```

`thickness.mjs` takes about 90 seconds. It writes `thickness_sweep.csv` and `thickness.json` to
[`results/strip-seal-fit/`](../../results/strip-seal-fit/). It uses the same solver and the same
choice rule as `fit.mjs`. Carriage-top keeps its ceiling at z 53.5 and its 19.44° slopes.
Carriage-bottom keeps its 19.44° slope and its flat top at the height of the roller 2 and 3 tops.
The strip pocket is as deep as the strip, so the strip top stays at z 40.

### The strip

| Strip | Layout | Pulls that meet the choice rule | Fatigue margin at 270 N | Force on rollers 1 (one place) |
| --- | --- | --- | --- | --- |
| 0.15 mm | today (no drop) | 200 to 340 N | 32 % | 380 N |
| 0.20 mm | today | none | contact | — |
| 0.20 mm | drop 1 mm | 140 to 340 N | 29 % | 512 N |
| 0.20 mm | drop 2 mm | 80 to 480 N | 42 % | 466 N |
| 0.25 mm | today | none | contact | — |
| 0.25 mm | drop 2 mm | 160 to 320 N | 25 % | 643 N |
| 0.25 mm | drop 2 mm, shift 4 mm | 120 to 560 N | 47 % | 548 N |
| 0.25 mm | drop 3 mm | 80 to 500 N | 40 % | 578 N |
| 0.25 mm | drop 3 mm, shift 4 mm | 60 to 820 N | 65 % | 492 N |

The full table (drop 0 to 4 mm, shift 0 to 12 mm) is printed by the script.

- **A 0.25 mm strip works at today's pull of 270 N** with a drop of 2 mm and a shift of 4 mm, or
  with a drop of 3 mm alone (rollers 2 and 3 and the flat top 3 mm lower, not moved inward). The gaps at 270 N are the same as today: 0.50 mm to carriage-top at
  rollers 1 and 4, about 0.1 mm to carriage-bottom next to rollers 2 and 3.
- **No higher pull is needed.** At 270 N, the stress at the strip end (see below) goes with pull
  divided by thickness, so it is 40 % lower at 0.25 mm than today. The preload screw and the hole
  stay as they are.
- The fatigue limit at 0.25 mm is the value Alleima measured (775 MPa). At 0.15 mm it is
  extrapolated.
- **The limit is the arch over rollers 2 and 3 under the flat ceiling of carriage-top.** Do not
  lower that ceiling with the rollers. A run with the ceiling lowered too needed 280 N or more for
  0.25 mm.
- **Carriage-bottom must not get a gentler flat slope.** A run with carriage-bottom sloped along
  the line from roller 1 to roller 2 put the strip on carriage-bottom near roller 1 at every pull up
  to about 500 N (0.2 mm) and 1080 N (0.25 mm). Where carriage-bottom cannot follow the 19.44°
  plane (above the end-stop dampers), its top must follow the strip with a gap.

![The 0.25 mm strip at 270 N in six layouts](../../results/strip-seal-fit/thickness_strip.svg)

*The 0.25 mm strip at 270 N, drawn from `thickness_fig.mjs`. The strip is solved without carriage
walls, so a contact shows as the strip crossing a carriage face. A: the strip seal page in its
default layout. B: today's CAD. C: a 3 mm pocket. D: a 2 mm pocket and 4 mm inward. E and F: the
alternatives below. Heights are drawn 4 times larger than lengths.*

**Check it on the strip seal page.** The page has no pocket input. Set the thickness to 0.25 mm,
"Height 2/3 above 1/4" to −1.5 mm (today 1.5 mm, minus the 3 mm drop) and the pull to about 270 N.
The arch then stays about 2.4 mm under the ceiling. In its default layout (1.85 mm), the page shows
the arch 3.07 mm above rollers 2 and 3 and into the ceiling: panel A, which is right.

### Alternatives that do not work (`alternatives.mjs`)

```bash
node modules/compact-stage/simulation/cases/strip-seal-fit/alternatives.mjs
```

It takes about 90 seconds and writes `alternatives.json`. Strip 0.25 mm, pull 270 N, unless noted.

**Rollers 2 and 3 at today's height, only moved inward.** With a 3 mm pocket the forcer and the flat
top of carriage-bottom can go 3 mm lower, but the rollers stay where they are.

| Inward move | Free strip: room under the ceiling | With walls: push from carriage-top | Pulls that work |
| --- | --- | --- | --- |
| 0 mm | −1.24 mm (contact) | 27 N | none |
| 4 mm | −0.87 mm | 21 N | none |
| 8 mm (the most the cable slot allows) | −0.56 mm | 12 N | 420 to 460 N |
| 12 mm | −0.30 mm | 6 N | 360 to 680 N |
| 20 mm | +0.15 mm | 0 | 240 to 800 N |

The strip touches the ceiling in the middle until about 18 mm inward. Lowering the flat top changes
nothing: the contact is above the strip. The 420 N that works at 8 mm puts 167 N on each bearing of
roller 1 (C0r 98 N), and it is more than the about 273 N that the M4 preload screw gives (case
eccentric-insert-preload). Panel E.

**Rollers 2 and 3 outward and down along today's slope, carriage-bottom kept.** The rollers move
outward and 0.35 mm down per mm, so they stick out of the slope face as today. The flat top stays at
z 51.5.

- Sharp edge: from 2 mm outward the strip lies on the edge between the slope and the flat top, now
  higher than the rollers. Carriage-bottom carries 220 N (0.15 mm) or 520 N (0.25 mm) at 270 N.
- Edge rounded R 40 or 80 mm: the strip clears the ceiling from 4 mm outward, but 0.25 mm still
  presses about 160 N on the lower slope, about 10 mm from roller 1. That contact is also there today.
- Rounded R 80 mm and the lower slope cut 2 mm deeper: the strip is free (panel F), but the fatigue
  margin is −2 to −4 % and no pull up to 800 N meets the rule. Roller 1 carries about 790 N. For
  0.2 mm, only 140 to 200 N works, with 13 to 16 % margin at 270 N.
- Why: the strip still climbs at 19.44°, and the span from roller 1 to roller 2 gets shorter
  (36.8 to 32.8 mm at 4 mm outward). The strip must bend as much in a shorter length, and roller 1
  must press it flat harder. Only lowering the rollers *and* the flat top makes the climb gentler.

A small radius on the edge between the slope and the flat top (about 5 mm) is still good in the pocket
layouts: the strip never runs over a sharp corner.

The solver has optional inputs for a carriage-bottom that stays in place: `edgeA`, `flatH`, `edgeR`,
`reliefTo` and `reliefDepth` (`strip_model.js`). Unset, nothing changes; `check_model.mjs` checks this.

### How deep can the pocket be?

The M5 screws of the magnet tracks go into threads tapped through the floor. The floor under the
tracks is 9.5 mm: 10 mm, less the 0.5 mm recess in the base bottom. About 1 mm is lost at the start
and the exit of the thread. So a pocket of depth p leaves 8.5 − p mm of thread. Base alloy:
EN AW-7075-T651 (Niels Bosmans, 2026-12-09), Rm 530 MPa (EN 485-2, 25 to 50 mm plate).

| Screw class | Breaks at | Thread for a thread stronger than the screw | Deepest pocket |
| --- | --- | --- | --- |
| 8.8 | 11.4 kN | 3.5 mm | 5.0 mm |
| 10.9 | 14.8 kN | 4.5 mm | 4.0 mm |
| 12.9 | 17.3 kN | 5.3 mm | 3.2 mm |

**A 3 mm pocket works with every screw class** and leaves 6.5 mm of floor. The real load is far
below these values: the 963 N attraction of the forcer is about 240 N per screw. The thread shear
estimate uses τ = 0.6 Rm and a factor 0.75: both are common estimates, not confirmed.

### How far can rollers 2 and 3 move inward?

Both must move by the same amount: one strip runs over both, and the stage is symmetric. Read from
the assembly:

- Roller 2 meets the motor cable slot in the top of carriage-bottom (x ≈ 179.7 mm on side b). Its
  outer end is at 167.67 mm. With a wall, about 8 mm is the most.
- Roller 3 alone has about 22 mm, up to the read head cable clamp (x 241.6 mm).
- Rollers 2 and 3 sit above the guide blocks. Moving inward takes them away from the block screws.

Plan for 4 mm. More needs the motor cable slot moved.

### What else blocks this

- **Roller bearings, a blocker.** NSK gives the F692ZZ a static load rating C0r of 98 N and a
  dynamic rating Cr of 365 N (stoq table, from the NSK web table). Today each bearing of rollers 1
  and 4 carries about 95 N (380 N over four bearings): C0r / load = 1.03. With 0.25 mm it carries
  123 to 161 N (C0r / load 0.6 to 0.8). The rollers need a bearing with a higher rating, from the
  maker's own table. This also needs a look for today's 0.15 mm strip. The roller forces come from
  the model with an estimated magnet bed (20 N/mm³), so they must be checked.
- **End-stop dampers.** They sit in the ends of carriage-bottom with their top at z 38. They can go
  down by the pocket depth with the magnet tracks. Check in the CAD that carriage-bottom keeps a wall
  over them.
- **Base floor.** A 6.5 mm floor bends about (9.5 / 6.5)³ = 3.1 times more under the attraction.
  Hand estimate, a 150 mm wide strip of floor between the rails (138 mm) with 963 N in the middle,
  ends clamped: 17 µm at 9.5 mm, 35 µm at 7.5 mm, 54 µm at 6.5 mm (four times that with free ends).
  This moves with the forcer. It must be checked with a finite element model against STG-05 and
  STG-06. Not done.
- **The wiper.** Over the 176 mm open slot, the pull gives most of the stiffness against the wiper.
  The extra bending stiffness of a 0.25 mm strip must be added to the wiper estimate, not assumed.
- **End ramp.** The strip bends once over the R15 ramp under the end clamp: E·t / 2R = 1540 MPa at
  0.25 mm (1230 MPa at 0.2 mm), against Rp0.2 1975 MPa. A one-time load, so it is acceptable.
- **CAD:** the magnet track holes (base `Hole001`) are plain 5.5 mm holes, but the architecture
  says threaded M5. Fix this with the pocket.

Not checked: collisions in the CAD (dampers, cable slots, block screws under rollers 2 and 3), the
bend of carriage-bottom with a lower top, the base floor, and the strip pocket, clamp and scraper
heights for a thicker strip.

## Rollers 2 and 3 with the magnet tracks 3 mm lower (2026-12-10)

New layout: the forcer and the magnet tracks go 3 mm down (pocket in the base). Carriage-top does
not change. Carriage-bottom keeps its top face at z 51.5. Only its slope may change: any angle, but
the edge between the slope and the top face may move at most 2 mm inward. Strip 0.25 mm. Where must
roller 2 go (roller 3 mirrors it), and which pull, for the lowest load on the roller bearings?

**Result (fatigue margin 10 %, rerun 2026-12-10): a layout with 1 mm of material everywhere now
works,** but only with the pull held to about ±10 N. Roller 2 goes 0.56 mm inward and 1.0 mm down,
the pull is 299 N, and each roller bearing carries 178 N. With a 20 % margin (the first run) no
layout with 1 mm walls worked. With 0.1 mm room instead of 0.2 mm, the same walls take ±20 N on
the pull: roller 2 0.25 mm in and 1.2 mm down, 270 N, 175 N per bearing (section "Room 0.1 mm
instead of 0.2 mm"). The objective is the lowest bearing load: the optimiser searches for
the smallest load, not for a load under a fixed limit.

| Case | Roller 2 | Pull (pulls that pass) | Load per bearing | Fatigue margin | Slope of carriage-bottom |
| --- | --- | --- | --- | --- | --- |
| Without CAD limits, exact | 7.44 mm in, 1.0 mm down | 208 N (only this pull) | 123 N | 61 % | a vertical step: not buildable |
| Without CAD limits, pull ±20 N | 7.44 mm in, 0.88 mm down | 250 N (230 to 290 N) | 135 N | 52 % | a vertical step: not buildable |
| **CAD, 1.0 mm everywhere, exact** | **0.56 mm in, 1.0 mm down** | **299 N (300 to 340 N)** | **178 N** | **13 %** | **20.0°, edge 1.95 mm in** |
| CAD, 1.0 mm everywhere, pull ±10 N | 0.56 mm in, 1.0 mm down | 309 N | 180 N | 13 % | 20.0°, edge 1.95 mm in |
| CAD, 1.0 mm everywhere, pull ±20 N | — | — | none works | — | — |
| CAD, 0.5 mm over the outer flanges, exact | 1.0 mm in, 1.0 mm down | 311 N (320 to 360 N) | 177 N | 14 % | 20.9°, edge 2 mm in |
| CAD, 0.5 mm over the outer flanges, pull ±20 N | 1.0 mm in, 1.0 mm down | 331 N | 182 N | 13 % | 20.9°, edge 2 mm in |
| CAD, outer flanges cut open, exact | 2.06 mm in, 1.0 mm down | 277 N (280 to 330 N) | 164 N | 23 % | 24.3°, edge 2 mm in |
| CAD, outer flanges cut open, pull ±20 N | 2.06 mm in, 1.0 mm down | 297 N | 171 N | 21 % | 24.3°, edge 2 mm in |

**Outer flanges:** the two outer edges of carriage-bottom, about 16 mm wide (local x 0 to 16 and
192 to 208), along its whole length. Their underside is at z 40.5, above the base side walls, so they
are only 11 mm thick. They are still under the 185.6 mm strip, so the slope runs over them and cuts
into them near the carriage ends. They have nothing to do with the strip preload.

**Strip pull:** the shape model spreads the pull evenly over the 185.6 mm width. The real pull comes
from one countersunk preload screw in the middle of each strip end, so near the ends it is higher in
the middle than at the edges. This is not checked here.

Load per bearing = force on one roller place / 4 (two rollers, two bearings each); roller 1
carries the most. Today (0.15 mm strip) it is about 95 N. The bearings change to the INA
HK0306-TV-A needle sleeve (C0r 840 N, see the
[log of 2026-12-10](../../../../../docs/log/2026-12-10_roller-bearings-for-the-thicker-strip.md)),
so every load here has a margin of more than 4.5 times. At each optimum the binding limit is the
0.2 mm gap (to carriage-top in the middle, or to the top face of carriage-bottom), not the fatigue
limit: the margin is 13 % or more, where 10 % is wanted. The open-flange optima do not change from the
20 % run, because there the fatigue limit was not binding either.

![The strip in three layouts](../../results/strip-seal-fit/roller_position.svg)

### Room 0.1 mm instead of 0.2 mm

The binding limit above is the 0.2 mm gap, so the same optimisation was run with 0.1 mm room to
both carriage halves (`--gap 0.1`, 10 % fatigue margin, 1 mm walls everywhere unless noted):

| Case | Roller 2 | Pull (pulls that pass) | Load per bearing | Fatigue margin | Slope of carriage-bottom |
| --- | --- | --- | --- | --- | --- |
| 1 mm walls, exact | 0.13 mm in, 1.25 mm down | 244 N (250 to 270 N) | 167 N | 20 % | 20.0°, edge 2 mm in |
| 1 mm walls, pull ±10 N | 0.13 mm in, 1.25 mm down | 254 N | 170 N | 19 % | 20.0°, edge 2 mm in |
| **1 mm walls, pull ±20 N** | **0.25 mm in, 1.2 mm down** | **270 N (250 to 300 N)** | **175 N** | **17 %** | **19.9°, edge 2 mm in** |
| Outer flanges cut open, exact | 1.69 mm in, 1.25 mm down | 224 N (230 to 240 N) | 153 N | 31 % | 24.3°, edge 2 mm in |
| Without CAD limits, exact | 7.44 mm in, 1.13 mm down | 176 N (180 to 190 N) | 116 N | 69 % | a vertical step: not buildable |

- **0.1 mm buys pull tolerance, not much load.** With 1 mm walls, the load drops from 178 to 167 N
  per bearing (6 %). But the layout now works with the pull anywhere from 250 to 300 N, so ±20 N is
  enough, at today's pull of 270 N.
- The ±20 N row comes from a run with the lower bound for roller 2 at −1.45 mm (the real CAD limit:
  axle screw hole to the guide block pocket 2.48 + dz ≥ 1); the other rows use −1.25 mm. In that run
  the exact case gave 168 N at 0.25 mm in and 1.2 mm down, 1 N more than the row above: the grid
  steps fall differently. The first ±20 N run, with the bound at −1.25 mm, stopped at another point
(0.88 mm in, 1.0 mm down, 299 N, 179 N per bearing). So the optimum is flat and the compass search
can stop in a nearby dip: these loads are good to about 2 %.
- CAD check of the ±20 N layout (`carriage_check_cad_w1_g01_dz145_robust.json`): every check
  passes. Roller cuts 3.9 mm to the counterbores, axle screw hole 1.28 mm to the guide block pocket,
  at least 1.15 mm under the new slope (outer flanges at local x 16 and 192), 6.07 mm over the M4 heads.
- Whether 0.1 mm is enough for the flatness and tolerances of the parts is not checked.

### The room for the strip

d is the distance from roller 1 along the strip, z the assembly height, both in mm. The strip is
symmetric about the middle (d = 92.83). The strip keeps 0.2 mm to both boundaries.

Upper boundary, carriage-top (does not change):

    U(d) = 40.5 + 0.3530·d     for 0 ≤ d < 28.38   (slope 19.44°)
    U(d) = 53.5                for 28.38 ≤ d

Lower boundary, carriage-bottom, with the edge at e (36.83 ≤ e ≤ 38.83) and the slope tan s:

    L(d) = max(39.5, 51.5 − s·(e − d))   for 2.83 ≤ d < e   (the slope, flat at today's low end)
    L(d) = 51.5                          for d ≥ e          (the top face)
    no floor in the roller pocket opening, x2 − 5.5 < d < x2 + 8 (x2 = roller 2 axis)

The slope must stay on or above the CAD limit Zmin(d): the material over every cut below it
(`carriage_limits.json`, from `carriage_check.py`):

    Zmin(d) = 39.5   for d < 11.3
    Zmin(d) = 41.5   for 11.3 ≤ d < 17.8   outer flanges: underside z 40.5 + 1 mm (no limit if they may open)
    Zmin(d) = 42.0   for 17.8 ≤ d < 21.3   forcer pocket at end B, 3 mm lower: top z 41.0 + 1 mm
    Zmin(d) = 43.5   for d ≥ 21.3          forcer O-ring groove at end B, 3 mm lower: top z 42.5 + 1 mm

The M4 heads in the guide block counterbores (top z 40.0) need z 40.5 and never set the limit. The
forcer pocket reaches under the slope only at end B (local y 143 to 165), so that end sets the limit.
One plane through the edge, flat at z 39.5, can then be at most 21.4° steep (edge where it is today)
to 20.0° (edge 2 mm in); with the outer flanges open, 26.6° to 24.3°. With a 20 % fatigue margin the
strip needed about 24° or more: roller 2 sits under the top face, and the strip must climb over the
pocket edge into the 2 mm between the top face (51.5) and the ceiling (53.5). With 10 % margin a
20.0° slope is enough, so the 1 mm walls hold.

### How it was optimised

```bash
node modules/compact-stage/simulation/cases/strip-seal-fit/roller_position.mjs --tag free_exact --theta 90
node modules/compact-stage/simulation/cases/strip-seal-fit/roller_position.mjs --tag free_robust --theta 90 --band 20
node modules/compact-stage/simulation/cases/strip-seal-fit/roller_position.mjs --tag cad_w1_exact --side-wall 1 \
  --limits modules/compact-stage/simulation/results/strip-seal-fit/carriage_limits.json --dxmin -2.5 --dxmax 8 --dzmin -1.25 --dzmax 1
node modules/compact-stage/simulation/cases/strip-seal-fit/roller_position_fig.mjs cad_w1_band10 cad_w1_g01_dz145_robust cad_open_exact
```

Each run takes 3 to 5 minutes and writes `roller_position_<tag>.json` and `_grid.csv`. The other
cases use `--side-wall 0.5` or `--side-wall open`, and `--band 10` or `--band 20`. The fatigue
margin is `MARGIN` in `roller_model.mjs` (1.1: 10 %).

- **Variables:** roller 2 inward dx, up dz, and the pull T. **Objective:** the highest load per
  bearing. **Limits:** 0.2 mm to U and L (top face corners checked exactly), Goodman amplitude
  10 % below the fatigue limit (775 MPa at 0.25 mm) and infinite life, and a slope plane that fits
  (with CAD limits: above Zmin).
- **Algorithm:** the roller forces rise with the pull at every point tried, so for each (dx, dz) the
  best pull is the lowest pull that passes (scan in 10 N, then bisection to 1 N). A full grid over
  (dx, dz) in 0.5 × 0.25 mm finds the best region (the solver has contacts, so no gradients), then a
  compass search refines (dx, dz, T) down to 0.05 mm and 1 N.
- **Robust variant (`--band`):** the pull is set only to tens of newtons. Every limit must then also
  hold at the pull ± the band, and the load counts at the pull + the band.
- **Slope fit (step 3):** at the optimum, the steepest plane through (e, 51.5) that stays 0.2 mm
  under the strip is s* = max over d of (51.5 − underside(d) + 0.2) / (e − d). It touches the
  0.2 mm band at one point. The smallest edge move e that fits is used.
- **CAD check afterwards (`carriage_check.py`, FreeCAD, read-only):** the roller cuts of all four
  places moved by (dx, dz), the forcer cuts 3 mm lower, and the new slope cut into the real
  carriage-bottom. It measures the walls from the roller cuts to every other cut, the material
  under the slope against today, and the cover over the screw heads. With `LIMITS=` it writes Zmin.
  The CAD limits then go back into the optimisation as bounds: dx −2.5 to 8 mm (lip to the counterbore
  3.68 + dx ≥ 1; pocket to the motor cable slot 9.3 − dx ≥ 1), dz ≥ −1.25 mm (axle screw hole to the
  guide block pocket 2.48 + dz ≥ 1), and the slope above Zmin.

### What the CAD check found at the 1 mm wall optimum (10 % margin)

`carriage_check_cad_w1_exact.json`: roller 2 0.56 mm in, 1.0 mm down, slope 20.0° with the edge
1.95 mm inward. Every check passes.

- The part stays one valid solid.
- The roller cuts keep 4.2 mm to the counterbores. The axle screw hole keeps 1.48 mm to the guide
  block pocket below and 1.8 mm to the underside.
- The thinnest material under the new slope is 1.11 mm, in the outer flanges at local x 16 and 192,
  y 9 and 171 (today 2.18 mm there). Nowhere is it below 1 mm.
- The M4 heads keep 6.05 mm of cover.

The 0.5 mm flange wall optimum (`carriage_check_cad_w05_exact.json`) leaves 0.65 mm in the same flange
spots: it meets its own 0.5 mm rule, not the 1 mm rule. It gives no lower load, so the 1 mm
layout is the better choice.

### What the CAD check found at the open-flange optimum

- The roller cuts keep 5.7 mm to the counterbores, 1.48 mm from the axle screw hole to the guide
  block pocket below, 1.8 mm to the underside. The part stays one valid solid.
- The M4 heads keep 4.7 mm of cover.
- The slope cuts through the outer flanges at local x 12 to 16 and 192 to 196, local y 12 to 14 (and
  166 to 168): a notch in each flange edge next to the slope. That is the price of this layout.
- The slope also opens a little more of the recess for the base end wall bulge (`PreloadDent`),
  which today's slope already opens.

### What this means

- A 0.25 mm strip with the top face kept at z 51.5 has very little room: 2 mm between the top face
  and the ceiling, and the strip must climb over the roller pocket edge. The study of 2026-12-09 lowered
  the top face with the rollers; that is what made it work.
- The best layout loads each bearing with about 164 N, 1.7 times today, and the pull must stay
  within about 280 to 300 N. With a ±20 N tolerance on the pull nothing works.
- Ways out, not studied here: lower the top face of carriage-bottom near rollers 2 and 3, a slope in
  two planes (steep near the edge, gentle over the forcer), a shorter forcer pocket or O-ring groove at
  end B, the outer flanges cut open, or a 0.2 mm strip.

Not checked: the bend of carriage-bottom with the new slope and the notches, the forcer and cooling
block after the 3 mm drop, the bearing choice, and the end-stop dampers. `carriage_check.py` lists at
most the 20 thinnest points under the slope. Four of the 154 cross-sections for Zmin failed to build
(rows d 19.8 and 27.8, both ends); the rows around them, 0.5 mm away, are used.

## Limits

- The fatigue limit of 903 MPa at 0.15 mm is extrapolated from the Alleima values measured at
  0.25 and 0.50 mm. It also depends on the edge quality of the strip.
- The model is a 2D strip, the same across the width. In the CAD, rollers 1 and 4 sit over the
  open slot of the base, not on magnets. The magnet bed of the model is an estimate.
- The pull is taken as equal along the strip. Friction on the magnets is left out.
