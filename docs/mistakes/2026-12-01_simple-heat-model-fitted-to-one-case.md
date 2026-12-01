# 2026-12-01 — A simple heat model fitted to the cooled case was 30 K too cool without water

## What happened

To estimate the compact stage without cooling water (pump failure), a simple heat network
(three nodes: coil, carriage, base) was fitted to the main case of the full model, which has
water. It matched all 26 cooled cases of the full model within 1.6 K. Without water it gave a
coil of 130 °C and a carriage average of 33 °C. The full model gave 160 °C and 59 °C. The first
answer to the user ("the cooling block stays well below the resin limit") was based on the
simple model and was wrong: the block reaches 72 °C, at the heat deflection temperature of the
resin.

Two smaller failed attempts in the same work: an Aitken relaxation and then Anderson
acceleration of the water-temperature loop, which both stalled at zero flow. The working fix
was to make the still water part of the linear system.

## Why it went wrong

- In the cooled case most of the heat goes into the water. The paths to the base and the table
  carry little, so one case cannot tell them apart. The fit put the heat on the wrong paths. A
  check against many cases of the same kind (all with water) did not show this.
- A number from the simple model was given before the full model had run, as if it were the
  answer.

## Prevention rule

**Fit a reduced model to at least one case of each kind you will ask it about, and check it on a
case of that kind. Until then, call its results "first estimate" and do not draw a pass or fail
from them.** Here: fit the heat network to a case with water and a case without water.

## Related

- Case: `modules/compact-stage/simulation/cases/forcer-cooling-thermal/` (`lumped.py`,
  `scenarios.toml`, key `fit_no_flow`)
- Results: `modules/compact-stage/simulation/results/forcer-cooling-thermal/scenarios/summary.md`
