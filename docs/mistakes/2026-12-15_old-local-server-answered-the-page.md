# 2026-12-15 — An old local server answered the seal strip page, so every fix seemed not to work

## What happened

On 2026-12-15 Niels Bosmans ran the seal strip optimization on his laptop after the fix of the
same day (owner refaqt, repository aqtuator, [pull request 270](https://github.com/refaqt/aqtuator/pull/270)).
He saw four faults: no chart of the score during the search, no magnet strips in the 3D view,
no number for the magnet pull, and 270 N as the best pull in every optimization.

None of the four was in the code on disk. Three copies of `app.py` listened on port 8766 at the
same time, started at 09:23, 13:17 and 14:18. The browser always reached the first one. That
server still ran version 1.3 of the tool, from before the changes of that day:

- Its search had one stage, from the start design only. Near 270 N no step of the pull lowered
  the score, so the search moved only rollers 2 and 3, and the pull stayed at 270 N (five
  finished searches, all at 270 N). The two-stage search of version 1.4 first searches the
  whole range on a coarse grid.
- It sent no history of the runs, so the page drew no chart.
- Its strip model had no edge hold, so it gave no magnet pull, and the 3D view drew no magnet
  strips.

The page files (`web/`) came fresh from disk, because the old server reads them for each
request. So the page was new and the model behind it was old, and nothing on the page said so.

## Why it went wrong

- Python's web server sets the socket option `SO_REUSEADDR`. On Windows this lets a second
  server take a port that a first server still uses. The new server started without an error,
  and the browser went on talking to the old one.
- The `.bat` window of the old server was still open from the morning. Nothing told the user to
  close it.
- The page asked the server only "are you the strip seal designer?", not "do you run the code
  that is on disk now?".

## Prevention rule

**A local server for a page must refuse to start when its port is in use, and the page must
check that the server runs the code on disk.** In `strip-seal-design`: `app.py` binds its port
for itself alone (`SO_EXCLUSIVEADDRUSE` on Windows) and stops with a message when an older
server answers. `/api/ping` sends a fingerprint of the Python files and `stale` when they
changed since the start; the page then uses the simplified model and says why. When a user
reports that a fix "does not work" on a page with a local server, first ask the server for its
version (`curl http://127.0.0.1:8766/api/ping`) and list what listens on the port
(`netstat -ano | findstr 8766`).

## Related

- [`strip-seal-design/app.py`](../../modules/compact-stage/simulation/cases/strip-seal-design/app.py): `Server`, `ping()`, `code_print()`
- [`strip-seal-design/web/app.js`](../../modules/compact-stage/simulation/cases/strip-seal-design/web/app.js): `findServer()`
- [Mistake of 2026-12-15: the optimization result was not shown in the 3D view](2026-12-15_optimization-result-not-shown-in-the-3d-view.md)
- [Mistake of 2026-09-28: the page ran against a cached model file](2026-09-28_page-ran-against-a-cached-model.md)
