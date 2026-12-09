# 2026-12-09 — Mounting frames no longer cover the compact stage, and CI keeps it that way

**Role(s):** cad

## Outcome

- **The compact-stage assembly shows only its parts.** The mounting frames (`IF_...`) were
  already hidden, but each frame owns seven more objects: three axes, three planes and a point.
  Those were saved visible: 42 frames in 12 of our files, and 48 frames in 31 stoq parts. They
  covered the parts, and Niels had to hide them by hand after each change. They are now saved
  hidden. The shapes did not change.
- **A pull request now fails when a frame, its axes or a joint is saved visible.** CI runs
  `doqs check --strict-visibility`. The message names the files and the command that fixes them.
- **One command fixes it:** `python doqs/doqs.py hide-frames`, after you close the documents in
  FreeCAD. A build in doqs now also creates new frames and joints hidden.

![The compact-stage assembly in FreeCAD after the change: only the parts, no frame axes or planes.](images/2026-12-09-3.png)

## What you need to do

- To see a frame while you work, select it in the tree and press the space bar. Hide it again
  before you save, or run the command above.
- This needs the doqs and stoq pull requests below. Merge them first.

## How it was checked

- `doqs check --strict-visibility` failed before the change (42 frames in 12 files) and passes
  after it. All other gates pass, as before.
- The compact-stage assembly was opened in the FreeCAD 1.1 window with all 29 files it links.
  All 88 links resolve, all 108 joints keep their view providers, the solver succeeds for the
  compact stage and the roller, and no object is in error. No frame, axis, plane or joint is
  visible. The documents were closed without saving.
- `compact-stage.FCStd` and `carriage-bottom.FCStd` had nothing to hide and did not change.

<details>
<summary>Technical notes</summary>

- doqs: [refaqt/doqs#69](https://github.com/refaqt/doqs/pull/69), ADR-026. The command changes
  only the `Visibility` flags of each frame, its `OriginFeatures` and each joint, in
  Document.xml and GuiDocument.xml, and moves the digest in the fingerprint.
- stoq: [refaqt/stoq#53](https://github.com/refaqt/stoq/pull/53) hides the frames of the
  library parts. `modules/stoq` moves from `de7abd5` to its head, which also brings the stoq
  `main` commits since `de7abd5`.
- FreeCAD skill: [refaqt/refaqt-agents#33](https://github.com/refaqt/refaqt-agents/pull/33).
- `doqs` moves to `4dd38d9`, the head of refaqt/doqs#69.
- Files changed: `roller.FCStd`, and the parts `base`, `carriage-top`, `cooling-block`,
  `end-scraper`, `motor-cable-clamp`, `read-head-cable-clamp`, `roller-sleeve`,
  `sealing-strip`, `sealing-strip-clamp`, `wiper-felt`, `wiper-spacer`, each with its
  fingerprint.

</details>
