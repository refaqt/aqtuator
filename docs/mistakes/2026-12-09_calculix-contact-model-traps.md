# 2026-12-09 — CalculiX contact model of the seal strip: traps that cost runs

## What happened

The new case `modules/compact-stage/simulation/cases/wiper-strip-deflection/` lays a thin steel
strip (0.25 mm) into the carriage with rigid rollers and faces, then presses soft wipers on it.
Many CalculiX 2.24 runs failed or gave wrong results before the model worked:

1. Rigid contact faces larger than about 1 × 2 mm made CalculiX crash (segfault, "realloc():
   invalid next size").
2. The LINEAR contact law keeps a small pull at a distance. Over large faces this lifted the
   free strip by about 9 N, and step 1 thrashed.
3. The EXPONENTIAL law gives pressure p0 at zero clearance. The rigid faces must start c0 away
   from the strip, or the strip is pushed at the start.
4. A deck that repeats the full model before `*RESTART, READ` made CalculiX crash. The follow-up
   deck must hold only `*RESTART, READ` and the new steps. Even then, the restart crashed
   (segfault) once the model had the nonlinear edge springs. The case now runs every step in one
   job and keeps no restart files.
5. In a `*SPRING, NONLINEAR` table, a number without a decimal point is read as a degree of
   freedom ("a degree of freedom was specified ... no decimal point").
6. A `*BOUNDARY` line without a value sets the value to zero. After `*BOUNDARY, OP=NEW`, a
   support that was moved (for example lifted 11.7 mm) goes back to zero unless its line
   carries the value again. This may have caused one diverged release; that was not proven.
7. `*BOUNDARY, OP=NEW` and `*MODEL CHANGE, TYPE=ELEMENT, REMOVE` let go of a support at once,
   with no ramp. Let go this way, the laid-in strip diverged.
8. A linear `*SPRING` with stiffness against temperature acted as zero stiffness. A
   `*SPRING, NONLINEAR` table with a temperature column works. `*INITIAL CONDITIONS,
   TYPE=TEMPERATURE` must cover every node (an `NSET` with `GENERATE`; `Nall` does not exist
   yet at that point of the deck).

Two more lessons on convergence:

- The strip edge with only weak magnet springs under it did not converge while the strip was
  laid in. Holding the edge with stiff springs during the lay works. To let go, the springs
  soften to zero over a step: their stiffness depends on the temperature, and
  `*TEMPERATURE, AMPLITUDE=` ramps the temperature. Kinks in the magnet spring curve near zero
  lift stalled this step; a smooth curve fixed it.
- Soft felt (Hyperfoam) sliding with friction diverged with C3D8I elements and a stick slope of
  20 E, and with a 0.25 mm mesh. Plain C3D8, a stick slope of 0.2 E and a 0.5 mm mesh work.
- The rubber lip pushed against its own direction jams and stops at 0.125 mm press-in. The
  case flags results that go beyond the computed press-in as extrapolated.
- A job that stops making progress can hang for a long time. The case runner now stops a job
  whose status file has not changed for 240 s.

## Why it went wrong

CalculiX gives few warnings for these cases. Some traps are in the manual only as a side remark;
others were found only by testing.

## Prevention rule

Before a CalculiX contact model of a thin sheet or a soft body, test each new keyword on a
model of a few elements first, and write every number in `*SPRING` tables with a decimal point
and every `*BOUNDARY` line after `OP=NEW` with its value. Let go of a support by ramping a
spring to zero, not by removing it.

## Related

- Case README: `modules/compact-stage/simulation/cases/wiper-strip-deflection/README.md`
- Log: [2026-12-09 wiper and seal strip model](../log/2026-12-09_wiper-strip-deflection.md)
