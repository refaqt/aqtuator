# 2026-12-10 — One seal strip design tool: 3D bending over the edge rollers, wiper, preload hole and an optimiser

**Role(s):** engineering, simulation, software

## Goal

Niels Bosmans asked for one tool to design the seal strip of the compact stage and its rollers,
instead of six. His paper test showed that the strip models bend the wrong way across the width.
He asked for: a correct 3D model, all parameters open, an "Optimization" button for the pull and
the place of rollers 2 and 3, the wiper, and the stress at the hole of the countersunk preload
screw. Default: the current design, with a 0.25 mm strip.

## Outcome

**The tool** is in `modules/compact-stage/simulation/cases/strip-seal-design/` (see its README).

- On a PC it runs the full model: double-click `start-strip-seal-design.bat`.
- On GitHub Pages the same page runs a simplified model. GitHub Pages cannot run a solver.
- An agent runs `python run.py --optimize --out design.json` and gets the CAD parameters to change.

**Why the bending looked wrong.** There was no sign error. The old 3D picture showed only the
wiper line in front of rollers 1, where the strip middle is low. On the roller lines the same
model agrees with the paper test. The side-view model has rollers as wide as the strip, so it has
no shape across the width at all
([mistake note](../mistakes/2026-12-10_strip-shape-shown-on-one-line-only.md)).

**What the 3D model says about the current design with a 0.25 mm strip at 270 N.** The rollers are
18.4 mm sleeves at the strip edges only.

| Check | Result | Limit | Verdict |
| --- | --- | --- | --- |
| Room to carriage-top | 0 mm: the strip middle touches the ceiling between rollers 2 and 3 | 0.2 mm | fail |
| Room to carriage-bottom | 0 mm: the strip rests on the top face next to the pocket of rollers 2 | 0.2 mm | fail |
| Highest stress / yield strength | 0.51 | 1 | pass |
| Fatigue amplitude / limit, with a margin of 1.1 | 1.47 (1038 MPa against 775 MPa) | 1 | fail |
| Load per roller bearing / static rating of the NSK F692ZZ | 0.44 (43 N) | 1 | pass |
| Preload hole: largest permanent strain / 0.2 % | 0.46 | 1 | pass |
| Felt wiper pushes the strip down | 0.007 mm | 0.1 mm | pass |

- **Shape across the width:** the middle is 0.52 mm above the roller line at rollers 1 and 4, and
  0.10 mm below it at rollers 2 and 3. This is what the paper test showed.
- **The strip touches the ceiling.** Behind rollers 2 the stiff strip keeps rising in a wide arch,
  about 2 mm above the roller top. The room there is 2 mm.
- **The highest fatigue stress is at the inner end of each roller sleeve**, not in the middle of
  the strip. A side-view model cannot see this.
- **The roller load is much lower than in the side-view model:** 86 N on a sleeve of rollers 1,
  so 43 N per bearing. The study of the same day with the side-view model gave about 175 N per
  bearing. With edge rollers the strip middle is free to lift, so the rollers do not have to
  press the whole width flat.
- **Preload hole:** the countersunk screw does not deform the hole for good, by the 0.2 % rule:
  the largest permanent strain is 0.09 %, and the hole stays 0.6 µm longer. The 45° cone first
  touches the top corner of the hole; an estimate says this corner is pressed flat over about
  0.1 mm. That is a local mark.
- **A thinner strip does not carry 270 N at the hole.** Largest permanent strain at 270 N: 0.09 %
  for 0.25 mm, 0.32 % for 0.20 mm (the hole deforms for good). For 0.15 mm, the thickness in the
  CAD, the steel next to the hole yields through just before the full pull. At 190 N: 0.02 % for
  0.20 mm and 0.27 % for 0.15 mm. At 110 N every thickness stays elastic.

**Optimization** (pull 150 to 470 N, rollers 2 and 3 from 4 mm towards the carriage end to 6 mm
towards the middle, 2 mm down to 1 mm up; the CAD geometry is not checked):

| Strip | Best design found | Room top / bottom (mm) | Fatigue with margin | Limits met? |
| --- | --- | --- | --- | --- |
| 0.25 mm | 150 N, rollers 2/3 0.6 mm towards the carriage end | 0 / 0.06 | 1.36 | no |
| 0.20 mm | 150 N, rollers 2/3 1.1 mm towards the carriage end | 0 / 0.21 | 1.19 | no |
| 0.15 mm | 190 N, rollers 2/3 2 mm towards the carriage end | 0.19 / 0.20 | 1.14 | no (close) |

No strip thickness meets every limit with the current sleeves. One more run shows a way: sleeves
twice as long (36.8 mm, inner end 42.9 mm from the middle of the stage) lower the fatigue value
without margin from 1.34 to 1.12 for 0.25 mm at 270 N, and to 0.77 for 0.15 mm at 190 N.

**Checks of the model**

- Paper test set-up: bump up at rollers 1 (+0.32 mm), down at rollers 2 (−0.32 mm). Niels Bosmans
  confirmed that the figure matches what he saw.
- Against CalculiX on the same set-up: heights within 0.06 mm (rms) over a range of 15 mm.
- Grid size: a grid twice as fine changes the main results by 4 % at most.
- Preload hole without yield: 2047 MPa against 2131 MPa from the Hertz formula.
- Simplified model against the full model on 25 designs that were kept apart: stresses, fatigue,
  bearing load, force on rollers 1 and the wiper are within 10 %. The room to the carriage faces is
  within 0.05 mm. The forces of the strip on the carriage faces, the force on rollers 2 and the dip
  at rollers 2 are only a first estimate (errors up to 48 %): they switch on and off with contact.
  The page shows this table.
- The page: opened from disk and through the local server in a browser, no errors; the interface
  gates of the skill `design-quality` pass (contrast, target size, no sideways scroll at 320 px,
  axe rules). No second person has reviewed the page yet.

## Decisions

- [One tool, two modes, own strip solver](../decisions/2026-12-10_one-seal-strip-design-tool-with-two-modes.md).
  This differs from the plan, which named a corrected CalculiX model for the strip.

## Open Questions

- **The fatigue result is new and not confirmed.** The model has a sharp end on each sleeve. A
  rounded sleeve end will lower the stress. Before a design change, check it: with a strain
  measurement, a fatigue test, or a finer local model.
- The strip model is not compared with a measurement on the steel strip. Only the paper test
  confirms the shape.
- In front of rollers 1 the strip middle hangs 1.2 mm below the base top, in the open slot. Is
  there room under it?
- The yield curve of the strip steel after the 0.2 % point is an assumption (1 % plastic strain at
  the tensile strength). The fatigue limit is the value the old fatigue tool used.
- The `.bat` starter is not tested on Windows.
- The old results folders (`strip-pull`, `strip-seal-fit`, `strip-seal-fatigue`,
  `strip-seal-preload`) stay where they were, because decisions and the CAD script point at them.

## Next Steps

- Niels Bosmans: start the tool once on Windows and say whether it opens.
- Decide between a thinner strip, longer roller sleeves, or more room above rollers 2 and 3, and
  run the tool with that choice. A thinner strip also needs a lower pull or a stronger strip end
  (a larger screw contact or a washer), because of the hole.
- Measure the strip shape on the stage across the width at rollers 1 and 2.
