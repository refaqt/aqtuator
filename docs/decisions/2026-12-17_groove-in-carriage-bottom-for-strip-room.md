# A shallow groove in carriage-bottom gives the seal strip its room, not higher rollers 2 and 3

- **Date:** 2026-12-17
- **Status:** Accepted

## Context

The design "0.15 mm - 170N - third roller 1/4 - R2/3 move up 0 mm" (a preset of the seal strip
design tool) passes every limit but one: the room between the strip and carriage-bottom is
0.118 mm, and 0.2 mm is wanted.

The strip comes closest at one edge of carriage-bottom: where the 19.44° strip slope meets the
top face, 42.5 mm from the end face of carriage-bottom. The top of rollers 2 and 3 is level with
that top face, and the edge is only 2.5 mm behind their axis. Rollers 2 and 3 hold the strip at
its two edges only, so the middle of the strip hangs 0.37 mm below the roller line and passes the
edge with little room.

The optimization raised rollers 2 and 3 by 0.08 mm, which gives 0.201 mm of room. Each 0.01 mm
higher gives about 0.01 mm more room, and takes about 0.01 mm of room from carriage-top.

## Decision

Keep rollers 2 and 3 at their height (top level with the top face of carriage-bottom). Make a
shallow groove in carriage-bottom along that edge, at both ends of the carriage (Niels Bosmans,
2026-12-17). The size is in the [log of 2026-12-17](../log/2026-12-17_strip-seal-design-t0.15-and-carriage-bottom-groove.md).

## Other options

- **Rollers 2 and 3 0.08 mm higher.** Not chosen. The margin is 0.001 mm over the limit. It also
  takes 0.09 mm from the room to carriage-top.
- **A third roller in the middle at rollers 2 and 3.** Not chosen here. It takes away the sag, but
  needs a pocket, an axle and screws in carriage-bottom.

## Consequences

- The strip shape does not change: the strip does not touch carriage-bottom in either case. Only
  the room grows.
- The face map of the tool (`cad_faces.json`) must be made again from the CAD after the groove is
  in carriage-bottom. Until then the tool still shows 0.118 mm for this design.
