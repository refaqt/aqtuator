# 2026-12-14 — Two model-tree faults after scripted edits reached review

## What happened

Niels Bosmans opened pull request [refaqt/aqtuator#263](https://github.com/refaqt/aqtuator/pull/263)
in FreeCAD and found two faults that no check had reported:

- **The base showed an old state.** The body showed the base as it was halfway through its
  features. The new feature `PreloadGuideBore` sat in the middle of the body and was saved as
  visible, and the last feature (`StatorPocket`, the Tip) was saved as hidden.
- **Two joints were in the main tree.** `Fixed_roller_top_mid_start` and
  `Fixed_roller_top_mid_end` were in the assembly, but not in its `Joints` folder. They came from
  an earlier change on `main` (the middle roller of carriage-top).

## Why it went wrong

Both edits were made by script, and the base was saved headless (`FreeCADCmd`). That breaks the
rule of [2026-12-02](2026-12-02_headless-save-hid-every-part.md) a second time.

- A body in the display mode "Through" shows the feature that is visible. A script that inserts a
  feature does not hide it or show the Tip, as the window does.
- A joint made by script with `assembly.newObject(...)` goes into the assembly, not into the
  `Joints` folder. The window puts it in the folder.

The geometry was right, so the fingerprint, the STEP file and `doqs check` all passed.

## Prevention rule

**After every scripted edit of a model, check the tree, not only the shape.** Each Body shows only
its Tip (no other feature is visible). Each joint has the `Joints` folder as its parent group
(`joint.getParentGroup().Name == "Joints"`). Make the edit in FreeCAD with a window when one runs,
and create joints with `joint_group.newObject(...)`.

## Related

- [A headless save hid every part of the assembly](2026-12-02_headless-save-hid-every-part.md)
- `docs/log/2026-12-14_eccentric-preload-bolt.md`
