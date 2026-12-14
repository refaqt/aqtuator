# 2026-12-11 — Eccentric clamping screw in place of the rail pins: first calculation, not used

**Role(s):** engineering, simulation

## Decision (2026-12-14)

**We will not use the eccentric clamping screws to fix the rails for now (Niels Bosmans).** The
rail pins stay.

- **Too risky.** The contact of the head on the rail reaches first yield at the highest force, and
  all friction values are estimates without NBK data.
- **No room on the underside.** The thread end stands 2.0 mm below the base, and the base
  underside has no space for a relief.

The calculation stays in the case, so it can be used again if the design changes.

## Outcome

- **Question (Niels Bosmans):** can one NBK SLEC-B clamping screw with an eccentric head replace
  each rail pin and its countersunk screw? That would be 21 parts instead of 42.
- **The force works.** One SLEC-M4-B at 0.4 N·m pushes the rail with about 265 N. A pin gives
  273 N at 0.75 N·m. Over all friction and tolerance cases the force is 193 to 433 N. Even the
  lowest is 1.5 times the 125 N each push point needs.
- **It solves the two weak points of the pins.** No soft pin that dents, and no pin that dents the
  7075 floor. The guide under the head takes the side force, so the screw does not bend.
- **It holds.** The head does not turn back (friction margin 1.9 or more). An equal torque on both
  sides of the second rail does not shift it (ratio 0.68, the same as the pins).
- **Two problems:**
  1. The screw is 2.0 mm too long. Guide and thread need 12 mm; the floor is 10 mm. NBK offers no
     shorter screw. We need a relief under the base, or a thicker floor at each screw.
  2. The head touches the rail over only about 1.85 mm of height. At the highest force the contact
     is at first yield, and 113 % with the side load added. At the nominal force it is 78 %.
- **All friction values are estimates.** NBK page 696 gives no torque or force data. The result is
  a first estimate, not a pass.
- M3 has the same contact problem (137 %). M5 hits the guide blocks.

## Where

- Case: `modules/compact-stage/simulation/cases/eccentric-insert-preload/`, new model
  `eccentric_screw.py`, inputs `[settings.eccentric_screw]` in `case.toml`.
- Summary: `modules/compact-stage/simulation/results/eccentric-insert-preload/summary.md`,
  sections "Eccentric clamping screw".

## Open Questions

- NBK: torque against force data, recommended torque, and whether the head seats on the floor.
  Page 715 (the SKX key) may also say why a normal T15 bit is not advised.
- The edge break of the head (0.3 mm estimated): the NBK CAD model would show it.
- The hardness of the rail side under the head: not confirmed.
- Can the base underside have a relief at each screw, or is it a full mounting face?

## Next Steps

- None for now: the concept is not used (decision of 2026-12-14). If it comes back, first ask
  NBK for torque and force data, and find room for the thread end.

<details><summary>Technical notes</summary>

- Torque per newton of rail force: e sin θ + µ c + µ k (d / 2). c is the bore axis to the rail
  face (NBK E = 3.15 mm, +0.3 mm), θ the cam angle from c = D1/2 + e cos θ, k the integral of
  the guide pressure for a rigid pin with a linear pressure (k ≈ 2.7 for M4).
- Hand check in `python3 eccentric_screw.py --check`: 331.6 N and 1372 MPa at 0.5 N·m, c 3.3 mm,
  µ 0.125.
- The full case run also needs the finite element results of the older insert concept, which
  are not in Git, so the case stays "stale" in `doqs sim list`.

</details>
