# 2026-12-02 — The assembly solved to a flipped position

## What happened

The frames IF_readhead_mount (carriage-bottom) and IF_scale_mount (base) were turned 180 degrees
about Z. After a recompute, the FreeCAD assembly reported no error. But the read head and the scale
kept their old rotation: the scale ran out of the base towards −X, and the head sat across the base
wall. Later, a fix script turned the head 180 degrees again without checking first, and flipped it
back to the wrong side.

## Why it went wrong

The solver of the FreeCAD Assembly workbench keeps a Fixed joint with conditions of the form "these
two axes are at right angles". A part turned 180 degrees also meets them. The solver starts from the
saved position, so after a frame turns, it finds the flipped answer. It gives no warning.

## Prevention rule

After you turn an interface frame, check the solved assembly with numbers, not with the absence of
errors: compare the X and Z directions of both joined frames (their dot products must match the
working layout), and check one known direction, such as the cable or the tape. If a part is flipped,
turn it near the right answer and solve again. Only turn a part after a check shows it is flipped.

## Related

- `docs/log/2026-12-02_read-head-and-scale-to-the-other-side.md`
