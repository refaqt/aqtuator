# 2026-12-07 — Sideways fixing of rails and guide blocks: concepts and the rail pin calculation

**Role(s):** engineering, cad, simulation

## Outcome

- **New design (Niels Bosmans).** The reference rail rests on a shoulder in the base along its
  full length. The two tabs at the rail ends go away. Ø3 mm cylinder pins push the rails. The 90°
  cone of an ISO 10642 M5 countersunk screw pushes each pin. The second rail is lined up by the
  carriage, screwed down from the middle, and then gets pins on both sides at the same torque. The
  guide blocks keep their two inner shoulders in carriage-bottom.
- **Force of one pin on a rail: about 290 N** at 1.0 N·m (M5, 12.9, friction 0.125). This is in the
  THK needle roller layout (layout B, drawing 2). The screw is then at 11 % of its yield. The limit
  is the pin pressing into the 7075 floor: it starts to dent at about 1.3 N·m.
- **M5 fits.** In layout B the head sits 0.5 mm under the guide blocks. M4 is not needed.
- **Micro-slip is stopped.** Every path from the carriage to the base is now a contact. Only the
  joint of the guide block on the unloaded side is friction. It carries at most 250 N of the
  500 N side load (STG-13) and grips about 1375 N: a slip safety of 5.5.
- **Do not use layout A** (drawing 1, the sketch of today): the screw bends and yields at about
  1.5 N·m, and the head hits the base wall on the outer side of the second rail.
- The calculation is in the case `eccentric-insert-preload` (file `rail_pin.py`) and on the
  results page <https://refaqt.github.io/aqtuator/preload/> (live after the merge). The eccentric
  insert from 2026-12-03 moved down on that page, marked as not feasible.

## The THK needle roller layout against the sketch layout

![](images/2026-12-07-01.png)

Drawing 1, layout A: the head stands on the floor and touches only the pin. The pin pushes the
head sideways, 5.1 mm off the screw axis, so the screw bends at the floor.

![](images/2026-12-07-02.png)

Drawing 2, layout B (THK needle roller layout): the head sits in a countersink in a base land. It
presses the pin on one side and the countersink wall on the other side. The side forces cancel,
so the screw stays straight. Half of the cone force goes into the base, so the rail force is
lower than in A at the same torque, but the screw can take far more torque.

![](images/2026-12-07-03.png)

Drawing 3, plan view of the second rail: the pins sit between the M4 rail screws (60 mm pitch),
with one M5 screw each. The guide block passes over the pins and the heads.

![](images/2026-12-07-04.png)

Drawing 4, load paths in the new layout. Top: load towards the reference shoulder. Bottom: load
away from it. Both are contact; only the block joints on the unloaded side are friction.

| Result (M5, 1.0 N·m, friction 0.125) | Layout A | Layout B |
| --- | ---: | ---: |
| Screw force | 742 N | 821 N |
| Force on the rail, per pin | 577 N | 289 N |
| Screw use (of yield) | 68 % | 11 % |
| Torque at which the screw yields | 1.47 N·m | 9.2 N·m |
| Torque at first yield of the 7075 floor | 0.65 N·m | 1.3 N·m |
| Head clearance under the blocks | 0.9 mm | 0.5 mm |

Other results:

- One pin holds about 907 N before the rail pushes it back up the cone (friction 0.16). It needs
  125 N (250 N per block, two pins), so a factor of 7.3.
- Equal torque on both sides of the second rail: friction scatter (0.08 to 0.16) can make the two
  pin forces differ by 252 N. One M4 rail screw grips 858 N, so the lined-up rail does not shift.
- The pin touches the head cone in a point. This contact dents a little at any useful force.
  Tighten each screw twice.

## The CAD today

![](images/2026-12-07-05.png)

Section of the assembly at x = 156 mm. The flat side of the EGR15U rail foot is only 1.8 mm high
(0.7 to 2.5 mm above the floor). The block underside is 4 mm above the floor. Between the second
rail and the base wall there is 11.5 mm; on the inner sides there is 18.5 mm.

## Why a load away from the old tabs could slip

![](images/2026-12-07-06.png)

1\. The layout before this change: the reference rail is pushed outwards against two tabs in the
base. Both blocks sit against an inner shoulder of carriage-bottom.

![](images/2026-12-07-07.png)

2\. Load towards the tabs: every step is contact, so no slip.

![](images/2026-12-07-08.png)

3\. Load away from the tabs: every path has a friction joint (block bolts, rail screws). Each
cycle above the friction limit rubs the joint (fretting), even if the parts move back.

![](images/2026-12-07-09.png)

4\. The fix: a stop on the outside of the second rail, set last with no built-in force. The rail
pins of the new design do this job.

## Where the push must react, and six ways to push a block

![](images/2026-12-07-10.png)

![](images/2026-12-07-11.png)

A push element must react against carriage-bottom, never against the other block. A wedge
between the blocks pushes them apart and bends both rails sideways.

| Concept | Image | Good | Watch |
| --- | --- | --- | --- |
| 1. Taper strip (gib) | ![](images/2026-12-07-12.png) | even push along the block | the taper must lock itself |
| 2. Needle roller in a tapered slot | ![](images/2026-12-07-13.png) | very compact, line contact | close to the catalogue method |
| 3. Eccentric cam | ![](images/2026-12-07-14.png) | few parts, set from the top | point contact; can turn back unless locked |
| 4. Flexure tongue | ![](images/2026-12-07-15.png) | no loose parts | wire-cut slot in 7075; needs a finite element check |
| 5. Cast shim (metal-filled epoxy) | ![](images/2026-12-07-16.png) | no screws, full contact | hard to take apart; creep must be confirmed |
| 6. Tight pocket | ![](images/2026-12-07-17.png) | simplest | needs a tight block width tolerance (not confirmed) |

All six need room on the outer side of the block. The current carriage has no room there, so the
blocks keep only their inner shoulders, and the rails are fixed with pins instead.

## Inner shoulders on both rails: over-constrained?

![](images/2026-12-07-18.png)

A. A shoulder adds no new constraint. Bolted blocks already fix the carriage sideways by
friction; the shoulder does the same as form fit, only stiffer and without slip.

![](images/2026-12-07-19.png)

B. No force at assembly: the second rail follows the carriage while its screws are tightened one
by one (normal HIWIN order).

![](images/2026-12-07-20.png)

C. What still loads the rails is heat: if carriage-bottom gets warmer than the base, the distance
between the shoulders grows and the rails bend sideways. Example, to be checked: 2 K over 138 mm
of aluminium is about 6 µm.

![](images/2026-12-07-21.png)

D. If C is too large: a thin flexure blade as the shoulder of the second rail. Only needed if a
calculation or a measurement shows a problem.

## Correction

Earlier in the chat I said the base had no rail shoulders. That was wrong: the base has two tabs
at the ends of the reference rail (x = 30–50 mm and 390–410 mm). The new design replaces them with
a full-length shoulder.

## Open Questions

- Rp0.2 of the 40 mm thick 7075-T651 base plate: 470 MPa was used, not confirmed from the maker's
  data sheet.
- Hardness of the rail side under the pin: not confirmed.
- VDI 2230 slip safety factor for alternating side load (1.8 used): not confirmed.

## Next Steps

- Finite element check of layout B (pin, head, countersink and floor).
- CAD: full-length shoulder, base lands with countersinks and pin grooves. Add the interface in
  `architecture/compact-stage.sysml` in the same change.
- Re-run the whole case when the finite element results are available; until then it shows as
  "stale" in `doqs check`.
