# 2026-12-15 — Two figures of the same line used a different zero, and the caption named the wrong one

## What happened

The page of the seal strip design tool showed the strip under the wiper in two figures. The
wiper figure gave about 0.9 mm below the base top. The figure "Shape across the width" gave
about 0.3 mm. Niels Bosmans saw the difference and could not tell which was right.

Both were right. The wiper figure gave the height above the base top. The other figure gave the
height compared with the strip at the rollers, and on that line the strip at the rollers is
itself about 0.6 mm below the base top. Its axis said so, but its caption said "above the base
top".

## Why it went wrong

Each figure was made at a different time, with its own zero. No check compared them. The caption
was written from memory and not from the code of the figure.

## Prevention rule

On one page, give every height from the same zero, and name that zero the same way in the axis
label and in the caption. When two figures show the same line, add a check that compares one
number of both (in `strip-seal-design`: `checks.hold()` and check 8 of `web/check_model.mjs`).

## Related

- [`strip-seal-design/web/app.js`](../../modules/compact-stage/simulation/cases/strip-seal-design/web/app.js), `drawAcross`
- [Mistake of 2026-12-10: the strip shape shown on one line only](2026-12-10_strip-shape-shown-on-one-line-only.md)
