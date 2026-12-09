# 2026-12-09 — FreeCAD said 12 models were corrupted: a FreeCAD bug, the models are fine

**Role(s):** cad, software

## What happened

When FreeCAD started on 9 December, it showed the "Document Recovery" window. It listed 12
compact-stage models, each with the status "Original file corrupted": `roller-sleeve`,
`end-scraper`, `cooling-block`, `wiper-spacer`, `carriage-top`, `carriage-bottom`,
`read-head-cable-clamp`, `compact-stage`, `wiper-felt`, `roller`, `motor-cable-clamp` and
`sealing-strip-clamp`.

The models in the repository are not damaged:

- Every model in `modules/compact-stage/cad/` is a valid zip file, and its `Document.xml` and
  `GuiDocument.xml` are well-formed.
- All 14 compact-stage models open in FreeCAD 1.1.4 without an error and without an invalid
  object.

The message comes from a bug in FreeCAD 1.1.4. FreeCAD keeps recovery copies of open documents.
After FreeCAD stops without closing them (here on 8 December, around 16:53), the next start checks
each original file. FreeCAD 1.1.4 gives that check only the file name, without its folder. The
check then cannot find the file and calls it corrupted. FreeCAD fixed this in its development
code on 25 June 2026 (commit `1d70f987ab`, "Gui: validate recovery project using absolute path").
The installed build, 1.1.4 from the 1.1 branch, does not have that fix.

The recovery copies hold no lost work. Compared with the saved models, they differ only in object
visibility and in rounding at the 16th decimal place (for example 0.7071067811865475 against
0.7071067811865476).

## Decisions

- Nothing in the models needs a repair. Do not press "Start Recovery": it would only bring back
  the old open documents with the same content.

## Next Steps

- In the recovery window, press **Cleanup**. This removes the recovery copies, and the window does
  not come back.
- If the window shows "Original file corrupted" again after a later crash, first open the model
  itself. If it opens, it is the same false alarm.
- A FreeCAD release with the fix will stop the false alarm. Which 1.1.x release gets it is not
  confirmed.

<details>
<summary>How it was checked</summary>

- Recovery copies: `%LOCALAPPDATA%\Temp\FreeCAD\v1-1\Cache\FreeCAD_Doc_*`. Each has
  `fc_recovery_file.fcstd` and `fc_recovery_file.xml`; the XML file gives the original path and
  the status `Corrupted`.
- FreeCAD source, `src/Gui/DocumentRecovery.cpp`, function `isValidProject`. In the 1.1.4 build
  (commit `4fd3bf320`) it calls `zipDataIsValid(fi.fileName())` and
  `xmlFilesAreValid(fi.fileName())`. `QFileInfo::fileName()` returns the name without the folder.
  The current code uses `fi.absoluteFilePath()`.
- Models opened with `freecadcmd` with `App.openDocument(path, hidden=True)`. Nothing was saved.
- Saved models and recovery copies compared property by property in `Document.xml`.

</details>
