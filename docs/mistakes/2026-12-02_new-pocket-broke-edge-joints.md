# 2026-12-02 — A new pocket broke joints that point at edges by name

## What happened

A clamp slot was added to carriage-bottom as a new pocket. After that, the three cooling block
screw joints in the assembly showed "Broken link in: Reference1". The assembly was saved in that
state once, and repaired before the commit.

## Why it went wrong

These joints point at hole edges of carriage-bottom by number (for example `Body.Edge948`). A new
feature renumbers the edges, and FreeCAD could not follow the old names.

## Prevention rule

After you add or remove a feature in a part, recompute the assembly and look for "Broken link"
before you save it. Repair each joint by finding the edge with the same circle centre and radius in
the new shape. Joints on `IF_` frames do not have this problem, so prefer frames for new joints.

## Related

- `docs/log/2026-12-02_read-head-and-scale-to-the-other-side.md`
