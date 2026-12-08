# A felt strip behind the brass scraper, for now

- **Date:** 2026-12-08
- **Status:** Accepted
- **Supersedes:** [the soft wiper behind the brass scraper will be a bought part](2026-12-08_bought-wiper-behind-the-brass-scraper.md)

## Context

Each end of the compact-stage carriage needs a scraper over the seal strip. Our own rubber wipers
pressed too hard on the strip or were not stable. A bought way wiper was the next idea, but none
fits without more work and none has a price yet. Niels Bosmans wants a working scraper now.

## Decision

- A flat brass scraper at the front, 2 mm thick and 188 mm long, in a 0.5 mm step in the end face.
  Four evenly spaced M3 button-head screws hold it, in round Ø3.8 holes. It has 0.5 mm of play
  upward, so it can be set 0.2 mm above the strip. It stops chips.
- Behind it a felt strip, MISUMI FELHA4 (polyamide felt, 4 mm, with adhesive), glued under a
  printed spacer in a pocket of carriage-top. The felt reaches 0.5 mm below the strip top.
- The spacer is printed in several thicknesses, so the press-in can be tried before it is fixed.
- Sizes and checks: [end-wiper-fit results](../../modules/compact-stage/simulation/results/end-wiper-fit/summary.md).

## Consequences

Felt was advised against in the [log of 2026-10-30](../log/2026-10-30_scraper-brass-and-tpu.md).
These risks stay and must be checked on the stage:

- **It soaks up the coolant.** Its friction is different wet and dry.
- **It holds grit** that passes under the brass, and rubs it on the strip. The strip has a small
  fatigue margin.
- **It may push the strip down over the open slot.** Only the strip pull holds the strip there. The
  felt stiffness is not known (MISUMI gives none). If the strip goes down, the gap under the brass
  grows.
- **Its friction drifts** with wear, dirt and permanent set, and it changes direction at each turn
  of the carriage. This is a force the servo loop must handle.

Other consequences:

- carriage-top gets a new pocket and step at each end, and the roller pockets are opened into it;
- the brass and the screw heads stand 3.15 mm outside each end face;
- friction and strip push-down must be measured on the bench before the press-in is fixed;
- a bought wiper can still replace the felt later; the brass and the pocket can stay.
