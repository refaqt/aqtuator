# 2026-12-02 — Read head and scale on the side away from the rail grease

## Status

Accepted

## Context

With the stage on its side, grease from the rails can reach the scale of the linear encoder. The
scale was on the wall next to the second rail.

## Decision

Put the scale on the opposite wall of the base (y = 193 mm). Put the read head on the opposite side
of carriage-bottom. The head position turns 180 degrees about the vertical axis through the centre of
carriage-bottom. The motor cable slot moves up by 10 mm to make room for the screws.

## Consequences

- The head cable now leaves towards the start of the base. The scale tape runs towards +X.
- The head cable slot and the cavity through the carriage are no longer needed.
- Other parts of the carriage-bottom top face keep their place. The motor cable clamp moves with the exit.
- The assembly is updated and checked: see the log entry
  `docs/log/2026-12-02_read-head-and-scale-to-the-other-side.md`.
- The route of the head cable to its clamp at the side face is still open.
