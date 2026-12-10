# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Small helpers shared by the wiper and strip models: find Gmsh and CalculiX,
run them, and read the CalculiX .dat file.

The pattern of find_tool() is the one of cases/eccentric-insert-preload/fea.py.
"""
import os
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path


def find_tool(name, env):
    """Gmsh or CalculiX: from an environment variable, the PATH, or FreeCAD."""
    if os.environ.get(env):
        return os.environ[env]
    found = shutil.which(name)
    if found:
        return found
    candidates = [Path("/opt/freecad/bin") / name,
                  Path("C:/Program Files/FreeCAD 1.1/bin") / (name + ".exe"),
                  Path("C:/Program Files/FreeCAD 1.0/bin") / (name + ".exe")]
    for c in candidates:
        if c.is_file():
            return str(c)
    raise RuntimeError(f"{name} not found: install FreeCAD 1.1, or set {env} to the program")


class Cancelled(Exception):
    """The user pressed Cancel on the page."""


# set by the page's Cancel button; run_ccx stops the running CalculiX job
CANCEL = threading.Event()


def run_ccx(job, work, threads=None, on_line=None, stall=None):
    """Run CalculiX on work/job.inp. Returns the return code. The output goes to
    work/job.log; on_line(text) gets each line while it runs (for the page).
    stall: stop the job when its status file (job.sta) has not changed for this many
    seconds. A diverging contact job can spend hours on one increment.
    When CANCEL is set, the job is stopped and Cancelled is raised, so nothing is cached."""
    if CANCEL.is_set():
        raise Cancelled("stopped by the user")
    ccx = find_tool("ccx", "CCX")
    env = dict(os.environ)
    env["OMP_NUM_THREADS"] = str(threads or os.environ.get("OMP_NUM_THREADS") or max(1, (os.cpu_count() or 2)))
    log = Path(work) / (job + ".log")
    sta = Path(work) / (job + ".sta")
    stalled = threading.Event()
    # SPOOLES appends to spooles.out: clear it, so an old message is not shown for this run
    (Path(work) / "spooles.out").unlink(missing_ok=True)
    with open(log, "w", encoding="utf-8") as f:
        p = subprocess.Popen([ccx, "-i", job], cwd=work, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT, env=env, text=True, errors="replace")
        t_start = time.time()

        def watch():
            while p.poll() is None:
                if CANCEL.is_set():
                    p.kill()
                    return
                last = sta.stat().st_mtime if sta.exists() else t_start
                if stall and time.time() - max(last, t_start) > stall:
                    stalled.set()
                    p.kill()
                    return
                time.sleep(1)
        threading.Thread(target=watch, daemon=True).start()
        own_error = False                 # CalculiX wrote its own *ERROR text
        for line in p.stdout:
            own_error = own_error or "*ERROR" in line
            f.write(line)
            if on_line:
                on_line(line.rstrip())
        p.wait()
        if stalled.is_set():
            f.write(f"\n*ERROR: stopped by run_ccx, no progress for {stall:.0f} s\n")
        if CANCEL.is_set():
            f.write("\n*ERROR: stopped by the user\n")
        elif p.returncode != 0 and not stalled.is_set() and not own_error:
            # a crash leaves no error text of CalculiX itself; say so, so ccx_failed sees it.
            # Windows gives the code unsigned (4294967295 is -1, a "stop" of CalculiX).
            code = p.returncode - 2 ** 32 if p.returncode >= 2 ** 31 else p.returncode
            # the SPOOLES solver writes some messages only to spooles.out, for example
            # "matrix found to be singular"; CalculiX then stops with -1 and no text
            spo = Path(work) / "spooles.out"
            note = [ln.strip() for ln in spo.read_text(encoding="utf-8", errors="replace").splitlines()
                    if ln.strip()] if spo.exists() else []
            why = f": {note[0]} (in {spo.name})" if note else " (it may have crashed)"
            f.write(f"\n*ERROR: CalculiX stopped with exit code {code}{why}\n")
    if CANCEL.is_set():
        raise Cancelled("stopped by the user")
    return p.returncode


def ccx_failed(work, job):
    """A reason when CalculiX did not finish, else None. CalculiX can exit 0 after an error."""
    log = (Path(work) / (job + ".log")).read_text(encoding="utf-8", errors="replace")
    for key in ("*ERROR", "Job aborted", "too many cutbacks", "increment size smaller"):
        if key in log:
            tail = [ln for ln in log.splitlines() if ln.strip()][-6:]
            return key + ": " + " | ".join(tail)
    return None


_STEP = re.compile(r"\s*(displacements|forces|stresses|total force)\s*\(.*?\)\s*for set\s+(\S+)\s+and time\s+(\S+)", re.I)


def read_dat(path):
    """Tables of a CalculiX .dat file: a list of blocks
    {kind, set, time, rows: {id: [values]}} in file order. Totals have id 0."""
    blocks = []
    cur = None
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        m = _STEP.match(line)
        if m:
            cur = {"kind": m.group(1).lower(), "set": m.group(2).upper(), "time": float(m.group(3)), "rows": {}}
            blocks.append(cur)
            continue
        if cur is None:
            continue
        parts = line.split()
        if not parts:
            continue
        try:
            vals = [float(v) for v in parts]
        except ValueError:
            cur = None
            continue
        if cur["kind"] == "total force":
            cur["rows"][0] = vals
        else:
            cur["rows"][int(vals[0])] = vals[1:]
    return blocks


def chunk(ids, n=12):
    ids = list(ids)
    return "\n".join(", ".join(map(str, ids[i:i + n])) for i in range(0, len(ids), n))
