# 2026-12-15 — Seal strip tool: the laptop page talked to an old server

**Role(s):** engineering, simulation, software

## Goal

Niels Bosmans reported four faults in the seal strip optimization on his laptop, after the fix of
the same day: no chart of the score, no magnet strips in the 3D view, no number for the magnet
pull, and 270 N as the best pull in every optimization.

## Outcome

- **The four faults came from one cause: an old server answered the page.** Three copies of the
  page server (`app.py`) ran on port 8766, started at 09:23, 13:17 and 14:18. The browser always
  reached the one of 09:23, which ran version 1.3 of the tool: from before the changes of
  2026-12-15. That version has no chart data, no edge hold and no magnet pull, and its search
  never moved the pull from 270 N (five finished searches, all at 270 N). The page files came
  fresh from disk, so the page looked new
  ([mistake note](../mistakes/2026-12-15_old-local-server-answered-the-page.md)).
- **Why three servers could run.** Python's web server lets a second server take a port that is
  in use, on Windows. So a new start of the `.bat` file gave no error.
- **Fixed:**
  - The server now takes its port alone. When an older server runs, the start stops with a
    message that says to close the old window first.
  - The page asks the server whether it runs the code that is on disk now. If not, the page
    uses the simplified model and says in red why, and what to do.
  - A new quick check (`checks.py`, `server()`) tests both.
- **The current code finds 160 N, not 270 N.** An optimization on the page with the current
  code, default design and default range, took 11 minutes (80 runs: 60 on the coarse grid, 20
  with the full model):

  | | Start | Optimised |
  | --- | --- | --- |
  | Pull (N) | 270 | 160 |
  | Rollers 2 and 3 towards the carriage middle (mm) | 0 | 3.62 |
  | Rollers 2 and 3 up (mm) | 0 | −0.50 |
  | Load per roller bearing (N) | 39.4 | 22.5 |
  | Room to carriage-bottom (mm, at least 0.2 wanted) | 1.03 | 0.20 |
  | Fatigue with a margin of 1.1 (at most 1) | 1.28 | 0.95 |
  | Room to carriage-top (mm, at least 0.2 wanted) | 0.00 | 0.00 |
  | Pull the magnets must give, worst place (N per mm) | 0.94 | 0.83 |
  | Pull the magnets must give, one edge at one carriage end (N) | 28 | 25 |

  Every limit passes except the room to carriage-top: the strip lies on carriage-top in every
  design the search tried. The page showed the score chart during the search, and after it the
  3D view with the magnet strips, the magnet pull tiles and the chart of the pull along the
  strip.

## Not confirmed

- AVG Antivirus on this computer sometimes cuts off the download of `web/bolt_data.js` from the
  local server (also with Python's plain file server). The page then waits about 30 seconds and
  shows no stored bolt data. Not fixed here.
- The `.bat` file itself was not started; `app.py` was started from Git Bash, on the same
  Windows computer, and the page ran in the browser pane of the Claude app.
- The magnet pull itself is still not confirmed (no data sheet, no pull test). The page needs
  55 times the estimate of the magnet strip.

## Open Questions

- The strip lies on carriage-top in every design of the range. Is 0.2 mm of room to carriage-top
  a real need? If yes, carriage-top needs more room (input "Room under carriage-top"), which
  the search does not change.

## Next Steps

1. Niels Bosmans: close the three old server windows (or end `python app.py` in the Task
   Manager), pull the change, and start `start-strip-seal-design.bat` once.
2. Run the optimization again and look at the chart, the 3D view and the magnet pull.
