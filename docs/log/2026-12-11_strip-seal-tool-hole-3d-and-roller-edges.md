# 2026-12-11 — Seal strip tool: the preload hole in 3D, the roller sleeve edges, roller forces and a Stop button

**Role(s):** engineering, simulation, software

## Goal

Niels Bosmans asked for six changes to the seal strip design tool of 2026-12-10
([log](2026-12-10_seal-strip-design-tool.md)):

1. The stress and the deformation of the preload hole in 3D.
2. In the 3D strip view, the height compared with the line through the middle of the roller
   sleeves, and only that height drawn larger.
3. The wiper cross-section and the rest of the old wiper tool.
4. Is the stress peak at the sharp roller sleeve ends made by the model?
5. How far a run is, in percent.
6. A side drawing with the rollers, the carriage faces, the strip and the roller forces.

He also asked for a Stop button that puts back the values from before the run.

## Outcome

All six are in the tool, on branch `claude/eloquent-meitner-ev5sh4`
([refaqt/aqtuator#249](https://github.com/refaqt/aqtuator/pull/249), not yet merged).

**The stress peak at the rollers is real, not made by the sharp edge of the model.** With sharp
sleeve ends, a grid 16 times finer across the strip raises the peak by 2 % only (958 to
980 MPa). Round sleeve ends of 0.2, 0.5 and 1 mm give 985, 986 and 979 MPa. The peak sits on
the sleeve, 1 to 3 mm in from its inner end, above roller 1. A round end only lowers the stress
right at the end (959 to 829 MPa). So the fatigue result (1.27 to 1.31 times the limit, 1.40 to 1.44 with the
margin, a fail) comes from how the strip bends over the rollers. A round sleeve end does not
solve it. The strip model is a thin sheet, so it cannot show the local contact stress of a
truly sharp edge in the steel surface. The edge radius is now an input; its default of 0.5 mm
is not confirmed.

**The preload hole in 3D fails, where the 2D sheet model passed.** The new model is the one
Niels described: the strip end as a solid sheet under the pull, the hole edge sliding on the
45° face of the countersunk head (no friction), and the base holding the strip in z outside the
countersink. Result at 270 N with a 0.25 mm strip:

| Result | Under load | After unloading |
| --- | --- | --- |
| Hole edge at the screw pushed down | 0.80 mm | 0.56 mm |
| Hole longer | 0.22 mm | 0.11 mm |
| Highest stress (von Mises) | 2420 MPa (yield strength 1975 MPa) | |
| Largest plastic strain | | 39 % at the corner the cone touches first (depends on the mesh) |

The cone pushes the hole edge down with about the same force as the pull, 270 N. Between the
hole edge (2.5 mm from the screw axis) and the edge of the countersink (4.6 mm) the strip has
no support, so it bends down and yields. A hand check agrees: the bending moment there is about
560 N·mm, and the strip would need about 18 mm of width to stay elastic. In other words, the
strip gets a permanent dent into the countersink at the first pull. The 2D model could not show
this, because it has no push down.

Not in the 3D model, so these numbers are a first estimate: friction on the cone (with a
friction value of 0.15 the push down would be about 26 % lower), the end clamp on top of the
strip, and the 7° slope of the ramp.

**Other changes**

- The page shows the percent of a run, the stage and an estimate of the time left. Stop ends a
  Calculate or Optimization run, ends CalculiX, and puts back the inputs and the results from
  before.
- The 3D strip view colours the height compared with the roller line. A slider draws only that
  height up to 200 times larger; the roller line, the rollers and the carriage stay at true
  scale. The place of the highest stress is marked.
- The side drawing shows the force of the strip on each roller sleeve with its size and its
  angle. Full model: roller 1 91 N, 10° from the vertical; roller 2 70 N, 13° from the
  vertical.
- The wiper section shows the push-down, the force and the friction per direction of travel,
  the cross-section across the width, the wiper section and the push-down seen from above.
  These are the figures of the old wiper tool; the figure code moved to the new tool.
- The first strip run now takes about 3 to 4 minutes instead of about 1 minute, because the
  grid is finer at the sleeve ends.

## Decisions

- The 3D hole model uses one-sided slide links on the nodes, not a screw body with contact.
  This was Niels's suggestion. It is fast and stable in CalculiX, and the model finds where the
  cone touches.
- The edge radius of the sleeve is an input with a range from 0 to 2 mm, default 0.5 mm, not
  confirmed.

## Open Questions

- Does the dent at the preload hole matter? After the first pull the strip may settle and stay
  elastic on later pulls. A second load step in the model would show this. A support under the
  hole edge (a flat-head screw, a washer, or a base without countersink under the strip) would
  avoid the dent.
- The real edge radius of the roller sleeves.

## Next Steps

- Decide how the preload screw holds the strip end.
- Rebuild the simplified web model for the new edge input (about one hour or more).

<details>
<summary>Files and commands</summary>

- New: `screw3d.py` (3D hole, CalculiX and Gmsh), `progress.py` (percent and Stop).
- Moved: `figs.py` from `legacy/wiper-strip-deflection/` into the case folder.
- Edge study: `python checks.py --edge`; table in
  `modules/compact-stage/simulation/results/strip-seal-design/edge_study.md`.
- Full run with all parts: about 10 minutes the first time (strip 3 to 4 minutes, 3D hole about
  5 minutes), then the hole and the wiper come from the cache.

</details>
