# 2026-12-11 — A new CAD parameter was not in the case inputs, so `doqs sim run` failed

## What happened

The new 3D preload hole model (`modules/compact-stage/simulation/cases/strip-seal-design/screw3d.py`)
reads seven CAD parameters, for example `preload_screw_x`. Run by hand, it found them in
`cad/params/default.csv`. Run with `doqs sim run`, it stopped: "CAD parameters not found for the
3D preload hole".

## Why it went wrong

Under `doqs sim run` the model gets its CAD values only from the file that `DOQS_INPUTS` names.
doqs writes into that file only the parameters listed in `[inputs] params` of `case.toml`. The
new parameters were in `[settings.screw3d]`, not in that list. All tests ran the model by hand,
so they read the CSV file and did not see the gap.

## Prevention rule

When a simulation case reads a new CAD parameter, add it to `[inputs] params` in its `case.toml`
in the same change, and run the case once with `doqs sim run` before the pull request.

## Related

- [`strip-seal-design/case.toml`](../../modules/compact-stage/simulation/cases/strip-seal-design/case.toml)
