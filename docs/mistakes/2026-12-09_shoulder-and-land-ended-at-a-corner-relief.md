# 2026-12-09 — The rail shoulder and the outer land ended at a corner relief with a sharp corner

## What happened

On 2026-12-08 the shoulder and the lands in the base of the compact stage were made to run from
end wall to end wall, "so they can be milled". The shoulder and the outer land were plain
rectangles. Their ends met the R6 corner reliefs of the cavity with a sharp 90° inside corner,
3.5 mm high, at all four corners. No end mill can cut that. Niels Bosmans found it on 2026-12-09.

## Why it went wrong

Each new sketch was checked on its own, and its own corners had radii. The corners that count are
where the new pad meets walls that were already there. Nobody checked the result of the pad.

## Prevention rule

When a new pad, land or pocket meets an existing wall, run a corner check on the resulting solid,
not only on the new sketch: find every vertical straight edge between two faces with a concave
angle. The count must be 0, or each one must be explained. Draw an arc that must follow an
existing wall as a true arc linked to a parameter, not as external geometry.

## Related

- [Log of the fix](../log/2026-12-09_millable-rail-ends-in-the-base.md)
- [A milled pocket with sharp corners](2026-11-09_milled-pocket-with-sharp-corners.md)
