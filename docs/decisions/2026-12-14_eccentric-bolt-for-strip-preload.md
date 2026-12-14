# An eccentric bolt sets the seal strip pull, not a countersunk screw

- **Date:** 2026-12-14
- **Status:** Accepted

## Context

A countersunk screw ISO 10642 M4 at each strip end set the pull in the seal strip. Its cone
pushed the outer side of the strip hole outwards. The 3D model of the seal strip tool showed that
the cone also pushes the hole edge down into the countersink: the strip keeps a dent of 0.56 mm
after the first pull. The screw also gave only 0.42 mm of travel.

## Decision

- Niels Bosmans chose the **NBK SLEC-M4-B**: a clamping screw with an eccentric head (7 × 3 mm,
  0.4 mm off the axis) and a ground guide (4.5 mm g7) under the head. The guide takes the side
  load, not the thread.
- It stays a fitting tool. One bolt at each strip end, on the same axis as before (8.25 mm from
  the base end). It comes out after the end clamps are tight.
- The base hole gets a counterbore 8.4 mm across (the turning head plus 0.3 mm), deep enough for
  the head never to touch the floor. Under it: a guide bore 4.5 mm H8, then the M4 thread.
- At mid-stroke the middle of the strip is at the middle of the head height.
- The strip gets a slot across the strip instead of a round hole. Its outer side touches the
  head. Each bolt gives 0.8 mm of travel, so 1.6 mm for the strip.
- Our own model of the bolt, drawn from the NBK data sheet, is in stoq
  ([refaqt/stoq#56](https://github.com/refaqt/stoq/pull/56)).

## Other options

- **Ganter GN 418.3** (Germany): the same M4 head (7 × 3 mm, 0.4 mm offset), but no guide, so the
  thread takes the side load. Kept as a second choice.
- Fabory, norelem, KIPP and Halder: no matching product was found.

## Consequences

- The head pushes sideways, not down, so the dent into the countersink is gone.
- On the straight side of the slot the contact pressure is high (Hertz estimate 3300 to
  4250 MPa; the seal strip tool uses a yield strength of 1975 MPa for the strip steel). The slot edge gets a small local mark at the first pull.
- The seal strip design tool still models the old countersunk hole. The bolt is added to it
  later.
- See [the log](../log/2026-12-14_eccentric-preload-bolt.md).
