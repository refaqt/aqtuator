# The seal strip model holds the strip edge on the magnet strips, up to the front of rollers 1

- **Date:** 2026-12-15
- **Status:** Accepted

## Context

The seal strip lies with its two edges on magnet strips of the base. In the seal strip design
tool, the base only stopped the strip edge from going down. An estimated magnet pull (0.005 MPa,
not confirmed, and fading to zero at 1 mm lift) held it down. With that estimate the strip edge
lifted about 0.15 mm in front of the carriage, because the middle of the strip dips about 1 mm
into the open slot there and levers the edge up.

Niels Bosmans asked on 2026-12-15 whether the edge is fully held and in contact with the base in
the model, and to make sure it is.

## Decision

- From the end clamp to the front of the sleeves of rollers 1, the model holds the strip edge on
  the magnet strip: it cannot lift and cannot go down (Niels Bosmans, 2026-12-15).
- The tool reports the pull the magnets must give for this, in N per mm of strip length. It is
  information, not a pass or fail.
- The design input "Strip edge held on the magnet strips" switches the hold off.

## Other options

- **Keep the magnet estimate and add a pass-or-fail limit on the edge lift.** Not chosen: the
  result would rest on a magnet pull that nobody has confirmed.
- **Hold the edge up to the axis of rollers 1.** Tried first and dropped. Behind the front of the
  sleeves the strip edge rises towards rollers 2. A hold there carried the load of rollers 1:
  about 68 N per mm at its last grid line, the force on one edge roller 1 fell from 65 N to 21 N,
  and the fatigue value rose from 1.3 to 2.3 (coarse grid). No magnet strip does that.

## Consequences

- With the hold, the results of the strip change little (coarse grid, default design: fatigue
  value 1.30 against 1.29, force on roller 1 65 N against 63 N).
- The magnets must give about 1.2 N per mm at the worst place, at the end of the hold, and 0.2 to
  0.7 N per mm in front of the carriage (coarse grid, default design). The estimate of the magnet
  strip is 0.015 N per mm (0.005 MPa on a 3 mm strip). **So the hold needs far more than the
  estimate.** Either the real magnets are much stronger than the estimate, or the real strip
  edge lifts a little, as the model without the hold says. This must be checked on the real
  parts or with the data sheet of the magnet strip.
- The grid of the web page was built without the hold. The web page says so.
