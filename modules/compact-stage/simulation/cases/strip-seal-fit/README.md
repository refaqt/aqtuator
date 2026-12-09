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
  with a drop of 3 mm alone. The gaps at 270 N are the same as today: 0.50 mm to carriage-top at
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

## Limits

- The fatigue limit of 903 MPa at 0.15 mm is extrapolated from the Alleima values measured at
  0.25 and 0.50 mm. It also depends on the edge quality of the strip.
- The model is a 2D strip, the same across the width. In the CAD, rollers 1 and 4 sit over the
  open slot of the base, not on magnets. The magnet bed of the model is an estimate.
- The pull is taken as equal along the strip. Friction on the magnets is left out.
