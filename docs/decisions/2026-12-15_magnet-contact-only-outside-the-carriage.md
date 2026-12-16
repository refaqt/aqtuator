# The seal strip touches the magnet strips only in front of the carriage, and the magnet pull is a limit

- **Date:** 2026-12-15
- **Status:** Accepted. It changes
  [the decision of the same day](2026-12-15_strip-edge-held-on-the-magnet-strips.md): the hold
  now ends at the carriage end face, not at the front of rollers 1, and the magnet pull is a
  pass-or-fail limit, not only information.

## Context

The seal strip lies with its two edges on magnet strips of the base. The seal strip design tool
held the strip edge on the magnet strips from the end clamp to the front of rollers 1, under the
carriage. It reported the pull the magnets must give for this, but did not judge it: the pull of
the magnet strip was an estimate (0.005 MPa).

On 2026-12-15 Niels Bosmans gave the pull of the magnet strip and two rules for the optimization:

- The magnet strip pulls with 1.5 N per cm², and it is 3 mm wide. So one magnet strip gives
  0.045 N per mm of strip length.
- Too large a force on the magnets is a limit. It is judged only in front of the carriage.
- The magnets pull the strip down and hold it in full contact only in front of the carriage.

## Decision

- **The hold ends at the carriage end face.** From the end clamp to the carriage end face, the
  model holds the strip edge on the magnet strips, up and down. Under the carriage the edge is
  free: the magnets pull it down with 1.5 N per cm² (fading to nothing at 1 mm lift, as before),
  and the base stops it from going down.
- **Limit 1, the magnet pull.** In front of the carriage, the pull the magnets must give to hold
  the edge must not be more than the magnet strip gives: at most 0.045 N per mm. With the hold
  switched off, the limit is instead that the edge lifts at most 0.01 mm in front of the
  carriage.
- **Limit 2, no contact under the carriage.** Under the carriage the strip edge must not touch
  the base. The tool gives the lowest lift of the edge above the base there; it must be more
  than 0.
- The pull of the magnet strip is a design input (`magnet_pull`, N per cm²), so it can change
  when a data sheet or a pull test gives a better value.

## Other options

- **Hold the edge up to the front of rollers 1, as before.** Not chosen: it makes the strip touch
  the magnets under the carriage, which the new rule forbids.
- **No hold: only the magnet pull holds the edge everywhere, and the limit is the lift in front of
  the carriage.** Kept as the setting with the hold switched off. Not the default, because the
  hold gives a number for how far the design is from the limit, which helps the optimization.

## Consequences

- The default design does not meet the magnet limit: in front of the carriage it needs about
  16 times the pull of the magnet strip (coarse grid). The optimization now has to bring this
  down. The results are in the log of 2026-12-15 on the magnet limits.
- With rollers 1 and 4 on the base top (0 mm), the strip edge touches the base under the
  carriage, just behind the carriage end face. Raising rollers 1 and 4 lifts it clear. So the
  optimization now also searches the height of rollers 1 and 4, from 0 to 0.5 mm.
  On 2026-12-16 Niels Bosmans widened this to 0 to 1 mm. Carriage-top in front of rollers 1
  then moves up with rollers 1 and 4 (input `top_follows_r1`).
- The 1.5 N per cm² comes from Niels Bosmans. No data sheet of the magnet strip is in the
  repository. Check it with the data sheet or a pull test.
- The grid of the web page knows neither limit. The web page gives no magnet results; the page
  on the PC does.
