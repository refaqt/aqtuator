# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Small helpers shared by the wiper and strip models: find Gmsh and CalculiX,
run them, and read the CalculiX .dat file.

The case needs only the two programs gmsh and ccx, of any source: FreeCAD ships
both, but a separate Gmsh or CalculiX works the same.
"""
import functools
import glob
import os
import re
import shutil
import subprocess
import threading
import time
from pathlib import Path

# install folders searched after the environment variable and the PATH; {exe} is
# gmsh or ccx. Any version: the newest one wins (see _version_key).
_SEARCH = [
    "C:/Program Files/FreeCAD*/bin/{exe}.exe",
    "C:/Program Files (x86)/FreeCAD*/bin/{exe}.exe",
    "{LOCALAPPDATA}/Programs/FreeCAD*/bin/{exe}.exe",
    "C:/Program Files/gmsh*/{exe}.exe",
    "C:/Program Files/CalculiX*/**/{exe}*.exe",
    "/opt/freecad/bin/{exe}",
    "/usr/lib/freecad/bin/{exe}",
    "/Applications/FreeCAD*.app/Contents/Resources/bin/{exe}",
]


def _version_key(path):
    """Sort key: the version numbers in the folder names, so FreeCAD 26.3 comes
    before a folder left by FreeCAD 1.1."""
    return [int(n) for n in re.findall(r"\d+", str(Path(path).parent))]


def find_tool(name, env):
    """Gmsh or CalculiX (name "gmsh" or "ccx"): the program in the environment
    variable env, else on the PATH, else the newest one in the install folders."""
    if os.environ.get(env):
        path = os.environ[env]
        if not Path(path).is_file() and not shutil.which(path):
            raise RuntimeError(f"{env} is set to {path}, but that program does not exist")
        return path
    found = shutil.which(name)
    if found:
        return found
    local = os.environ.get("LOCALAPPDATA", "")
    hits = []
    for pattern in _SEARCH:
        if "{LOCALAPPDATA}" in pattern and not local:
            continue
        hits += glob.glob(pattern.format(exe=name, LOCALAPPDATA=local), recursive=True)
    hits = [h for h in hits if Path(h).is_file() and Path(h).stem.lower().startswith(name)]
    if hits:
        return str(Path(max(hits, key=_version_key)))
    raise RuntimeError(f"{name} not found. Install FreeCAD (it ships gmsh and ccx), or put {name} "
                       f"on the PATH, or set {env} to the program")


@functools.lru_cache(maxsize=None)
def tool_version(name, env):
    """One line such as "CalculiX 2.23" or "Gmsh 4.15.2", for the report and the cache key."""
    exe = find_tool(name, env)
    flag = "-v" if name == "ccx" else "--version"
    try:
        p = subprocess.run([exe, flag], capture_output=True, text=True, timeout=30)
        text = (p.stdout or "") + (p.stderr or "")
    except (OSError, subprocess.TimeoutExpired):
        return f"{name} (version unknown)"
    m = re.search(r"Version\s+(\S+)", text) if name == "ccx" else re.search(r"(\d+\.\d+\.\d+)", text)
    label = "CalculiX" if name == "ccx" else "Gmsh"
    return f"{label} {m.group(1)}" if m else f"{name} (version unknown)"


class Cancelled(Exception):
    """The user pressed Cancel on the page."""


# set by the page's Cancel button; run_ccx stops the running CalculiX job
CANCEL = threading.Event()


def sta_time(path):
    """Total time of the last increment in a CalculiX status file (.sta), or None."""
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    for ln in reversed(lines):
        f = ln.split()
        if len(f) >= 7 and f[0].isdigit() and f[1].isdigit():
            try:
                return float(f[4])
            except ValueError:
                return None
    return None


def run_ccx(job, work, threads=None, on_line=None, stall=None, on_time=None):
    """Run CalculiX on work/job.inp. Returns the return code. The output goes to
    work/job.log; on_line(text) gets each line while it runs (for the page).
    stall: stop the job when its status file (job.sta) has not changed for this many
    seconds. A diverging contact job can spend hours on one increment.
    on_time(t) gets the total time of the last increment now and then (for the percent).
    When CANCEL is set, the job is stopped and Cancelled is raised, so nothing is cached."""
    if CANCEL.is_set():
        raise Cancelled("stopped by the user")
    ccx = find_tool("ccx", "CCX")
    env = dict(os.environ)
    env["OMP_NUM_THREADS"] = str(threads or os.environ.get("OMP_NUM_THREADS") or max(1, (os.cpu_count() or 2)))
    log = Path(work) / (job + ".log")
    sta = Path(work) / (job + ".sta")
    sta.unlink(missing_ok=True)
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
                if on_time and sta.exists():
                    t = sta_time(sta)
                    if t is not None:
                        on_time(t)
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
