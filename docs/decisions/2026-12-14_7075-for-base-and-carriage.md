# EN AW-7075 aluminium for the base, carriage-bottom and carriage-top of the compact stage

- **Date:** 2026-12-14
- **Status:** Accepted

## Context

The three large milled parts of the compact stage are the base, carriage-bottom and carriage-top.
Their material was not written down in the module. Some simulation cases already used EN AW-7075
for carriage-bottom (for example `eccentric-insert-preload`, with the BIKAR EN AW-7075 data sheet).

Since the motor moved 3 mm lower, some walls are thin: 1.09 mm between the underside cable slot
and the guide block relief in carriage-bottom, and 0.65 mm above the roller 2/3 pins.

## Decision

Niels Bosmans, 2026-12-14: the base, carriage-bottom and carriage-top are made of EN AW-7075
aluminium, because it is stronger.

It is written in `modules/compact-stage/okh.toml` (`material` of each part) and in the part
definitions `Base`, `CarriageBottom` and `CarriageTop` in
`modules/compact-stage/architecture/compact-stage.sysml`.

## Consequences

- The temper (for example T651) is not chosen yet. Strength values for a calculation must come from
  the data sheet of the plate that is bought.
- The simulation cases must use EN AW-7075 for these three parts. Cases that use another material
  for them must be checked when they are run again.
