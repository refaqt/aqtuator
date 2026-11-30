# We may build our own servo drive for R&D, not for sale

- **Date:** 2026-11-30
- **Status:** Accepted

## Context

The buying rules in [`servo-drive-selection.md`](../servo-drive-selection.md) said "No drive that
we build ourselves". On 2026-11-30 the team asked whether we can build our own drive for the
MAXWELL MK21 stage, from open-source designs and ready-made parts. A feasibility study is in the
[log of 2026-11-30](../log/2026-11-30_self-built-drive-feasibility.md).

The study shows that an R&D drive from ready modules can meet the technical requirements on
paper. It cannot meet DRV-11 (CE marking) and DRV-12 (Safe Torque Off certified by a testing
body). For a drive that we sell, Refaqt would be the maker. It would have to do the CE work and
pay for the certification.

## Decision

1. An R&D drive that we build ourselves is allowed, for our own test bench and stages. It is not
   sold or shipped with a stage.
2. The rule "no drive that we build ourselves" still holds for the drive that goes with a stage we
   sell. That drive must meet every hard requirement, including DRV-11 and DRV-12.
3. The R&D drive gets its safe stop from bought, certified parts: a safety relay (the study names
   the Pilz PNOZ s5) and contactors in the motor leads. It is never run at full voltage without
   them.
4. The R&D drive does not copy GPL code (for example from STMBL) into its firmware. Then a later
   product drive is not forced to publish its control code.
5. The Copley XEC stays the drive for the compact stage. The R&D drive does not replace the drive
   search.

## Consequences

- The study recommends a TI LAUNCHXL-F28P65X controller, an Infineon EVAL-M1-IM523 power board
  and one carrier board of our own, made by JLCPCB or PCBWay.
- Starting the work is a separate choice. The first work package needs no high voltage.
- A product drive would need a new decision, a risk assessment, CE work and a certified STO.
