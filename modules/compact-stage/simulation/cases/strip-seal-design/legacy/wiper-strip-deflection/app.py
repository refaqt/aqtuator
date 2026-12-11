# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Local page for the wiper-strip-deflection case: change the inputs, press Run.

Start it from the repository root:

    python modules/compact-stage/simulation/cases/wiper-strip-deflection/app.py

Then open http://127.0.0.1:8765 (it opens by itself). The page runs Gmsh and
CalculiX on this PC through this program, so the page only works while this
program runs. It listens on this PC only (127.0.0.1). Stop it with Ctrl+C.

Needs Python 3.11 or newer with numpy (pip install numpy), and gmsh and ccx:
FreeCAD of any version ships both, or set GMSH and CCX to the programs. Results are cached in
results/wiper-strip-deflection/work/: a second wiper on the same strip is quick.
"""
import argparse
import json
import math
import os
import sys
import threading
import time
import traceback
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[1]))   # the models now live in the new case folder

import numpy as np  # noqa: E402
import checks   # noqa: E402
import engine   # noqa: E402
import figs     # noqa: E402
import tools    # noqa: E402
import run as batch  # noqa: E402  (read_params only; run.py runs nothing on import)

WEB = HERE / "web"
WORK = batch.RESULTS / "work"
JOBS = {}
LOCK = threading.Lock()          # one CalculiX job at a time: they use all cores
MAX_WIPERS = 4


# ---------------------------------------------------------------------------
# inputs

def defaults():
    case = engine.load_case()
    S = case["settings"]
    params = batch.read_params(case)
    strip_req, runs = engine.default_requests(case, params)
    return {
        "strip": strip_req,
        "wipers": [{"name": r["name"], "section": r["section"], "material_key": r["material_key"],
                    "mu": r["mu"], "press": r["press"]} for r in runs],
        "materials": S["materials"],
        "sections": S["sections"],
        "geometry": S["geometry"],
        "limit": S["limits"]["push_down_max"],
        "params": params,
    }


def _num(d, key, lo, hi, what):
    try:
        v = float(d[key])
    except (KeyError, TypeError, ValueError):
        raise ValueError(f"{what}: give a number")
    if not (lo <= v <= hi) or math.isnan(v):
        raise ValueError(f"{what}: {v:g} is outside {lo:g} to {hi:g}")
    return v


def parse(body):
    """Check the request from the page and turn it into engine requests."""
    case = engine.load_case()
    S = case["settings"]
    mats = S["materials"]
    st = body.get("strip", {})
    mkey = st.get("material")
    if mkey not in mats or mats[mkey].get("kind", "elastic") != "elastic":
        raise ValueError("strip material: choose one of the steels in the list")
    strip_req = {
        "material": mkey, "E": float(mats[mkey]["E"]), "nu": float(mats[mkey].get("nu", 0.3)),
        "t": _num(st, "t", 0.05, 0.6, "strip thickness (mm)"),
        "pull_n": _num(st, "pull_n", 20, 1000, "strip pull (N)"),
        "front": _num(st, "front", 150, 1000, "strip in front of the carriage (mm)"),
        "mesh": "fine" if st.get("mesh") == "fine" else "normal",
    }
    wipers = body.get("wipers", [])
    if not 1 <= len(wipers) <= MAX_WIPERS:
        raise ValueError(f"give 1 to {MAX_WIPERS} wipers")
    runs = []
    for k, w in enumerate(wipers):
        name = str(w.get("name") or f"wiper-{k + 1}")[:40]
        what = f"wiper '{name}'"
        sec = dict(w.get("section") or {})
        shape = sec.get("shape")
        if shape == "rect":
            sec = {"shape": "rect", "w": _num(sec, "w", 0.5, 20, what + " width"),
                   "h": _num(sec, "h", 0.5, 20, what + " height")}
        elif shape == "hemw_b":
            keys = {"H": (2, 30), "S": (1, 30), "W": (0.5, 10), "T": (1, 20), "lip_root_u": (0, 10),
                    "body_cut_v": (0, 30), "tip_face_h": (0, 10)}
            sec = {"shape": "hemw_b", **{kk: _num(sec, kk, lo, hi, f"{what} {kk}") for kk, (lo, hi) in keys.items()},
                   "insert_u": [float(v) for v in sec["insert_u"]], "insert_v": [float(v) for v in sec["insert_v"]]}
        elif shape == "polygon":
            pts = [[float(a), float(b)] for a, b in sec.get("points", [])]
            cl = [[[float(v) for v in a], [float(v) for v in b]] for a, b in sec.get("clamped", [])]
            if len(pts) < 3 or len(pts) > 200 or not cl:
                raise ValueError(f"{what}: a polygon needs 3 to 200 points and at least one clamped edge")
            sec = {"shape": "polygon", "points": pts, "clamped": cl}
        else:
            raise ValueError(f"{what}: unknown section shape")
        engine.sections.make(sec)           # raises with a plain message if the shape is wrong
        sec["x0"] = _num(w["section"], "x0", -5, 30, what + " position x0")
        sec["dir"] = 1 if float(w["section"].get("dir", 1)) >= 0 else -1
        sec["label"] = w["section"].get("label", "")
        mkey = w.get("material_key")
        if mkey == "custom":
            mat = w.get("material") or {}
            kind = mat.get("kind")
            if kind == "rubber":
                mat = {"name": "custom rubber", "kind": "rubber", "nu": 0.49,
                       **({"E": _num(mat, "E", 0.1, 500, what + " E")} if mat.get("E") not in (None, "") else
                          {"shore_a": _num(mat, "shore_a", 30, 95, what + " Shore A")})}
            elif kind == "elastic":
                mat = {"name": "custom elastic", "kind": "elastic", "E": _num(mat, "E", 0.1, 300000, what + " E"),
                       "nu": _num(mat, "nu", 0.0, 0.45, what + " nu")}
            elif kind == "felt":
                strain = [float(v) for v in mat.get("strain", [])]
                stress = [float(v) for v in mat.get("stress_kpa", [])]
                if len(strain) < 3 or len(strain) != len(stress) or strain[0] != 0 or stress[0] != 0 \
                        or any(b <= a for a, b in zip(strain, strain[1:])) or max(strain) >= 0.9:
                    raise ValueError(f"{what}: felt table needs rising strain from 0 (below 0.9) and a stress for each")
                mat = {"name": "custom felt", "kind": "felt", "strain": strain, "stress_kpa": stress, "nu": 0.01}
            else:
                raise ValueError(f"{what}: custom material needs kind rubber, elastic or felt")
        elif mkey in mats:
            mat = dict(mats[mkey])
        else:
            raise ValueError(f"{what}: choose a material")
        runs.append({"name": name, "section": sec, "material_key": mkey, "material": mat,
                     "insert": dict(mats["steel"]), "mu": _num(w, "mu", 0.0, 2.0, what + " friction"),
                     "press": _num(w, "press", 0.05, 3.0, what + " press-in (mm)")})
    return case, strip_req, runs


# ---------------------------------------------------------------------------
# jobs

def start_job(fn, *args):
    jid = uuid.uuid4().hex[:10]
    job = {"state": "waiting", "log": [], "result": None, "error": None, "t0": time.time()}
    JOBS[jid] = job

    def log(text):
        if tools.CANCEL.is_set():
            raise tools.Cancelled("stopped by the user")
        job["log"].append(f"{time.time() - job['t0']:6.0f} s  {text}")
        print(text, flush=True)

    def work():
        with LOCK:
            tools.CANCEL.clear()
            job["state"] = "running"
            try:
                job["result"] = fn(log, *args)
                job["state"] = "done"
            except tools.Cancelled:
                job["error"] = "Stopped by you. Nothing of the stopped step was kept; finished steps stay in the cache."
                job["state"] = "error"
            except Exception as e:      # noqa: BLE001 - every error goes to the page as text
                traceback.print_exc()
                job["error"] = str(e) or e.__class__.__name__
                job["state"] = "error"
    threading.Thread(target=work, daemon=True).start()
    return jid


def do_run(log, case, strip_req, runs):
    params = batch.read_params(case)
    h = case["settings"]["model"]["wiper_h"]
    wres = []
    for r in runs:
        log(f"wiper '{r['name']}'")
        wres.append(engine.wiper(engine.wiper_request(r, h), WORK, log))
    sres = engine.strip(case, strip_req, WORK, log)
    resp = engine.response(sres)
    g = case["settings"]["geometry"]
    lim = case["settings"]["limits"]["push_down_max"]
    results, out_runs, view_runs = [], [], []
    for r, w in zip(runs, wres):
        c = engine.couple_run(r, w, sres, resp, case, params)
        res = {"run": r, "wiper": w, "couple": c, "ys": sres["ys"]}
        results.append(res)
        jobs = {}
        for kind, v in c["jobs"].items():
            if "push_max" not in v:
                jobs[kind] = {"label": engine.JOB_LABEL[kind], "error": v.get("error")}
                continue
            jobs[kind] = {k: v[k] for k in ("label", "push_max", "push_max_y", "gap_brass_min", "gap_brass_max", "touch_y", "force_per_wiper",
                                            "friction_per_wiper", "beyond_reach", "reach", "wiper_error",
                                            "x_contact", "push_line", "z_line_before")}
            jobs[kind]["roller1_n"] = v["roller_force"]["ROLL1"][2]
        worst = max((v for v in c["jobs"].values() if "push_max" in v), key=lambda v: v["push_max"], default=None)
        kind_w = next((k for k, v in c["jobs"].items() if v is worst), None)
        out_runs.append({
            "name": r["name"], "label": w["label"],
            "color": figs.SERIES[len(out_runs) % 8], "color_dark": figs.SERIES_DARK[len(out_runs) % 8], "material": w["material"], "press": r["press"], "mu": r["mu"],
            "jobs": jobs, "push_max": c["push_max"], "pass": (c["push_max"] or 0) <= lim,
            "fig_wiper": figs.wiper(w, r["press"], f"Wiper section of {r['name']}: {w['label']}"),
            "fig_top": figs.top(g, sres["xs"], sres["ys"], worst["field"],
                                f"Push-down from above: {r['name']}, {engine.JOB_LABEL[kind_w]}") if worst else "",
        })
        view_runs.append({"name": r["name"], "worst": kind_w, "jobs": {
            k: {"label": v["label"], "push_max": v["push_max"], "x_contact": v["x_contact"],
                "field": np.round(np.asarray(v["field"]), 5).tolist()}
            for k, v in c["jobs"].items() if "push_max" in v}})
    log("done")
    return {"view3d": view3d(g, sres, view_runs), "limit": lim, "y": engine.full_width_y(sres["ys"], g), "ys_half": sres["ys"],
            "runs": out_runs, "strip": strip_req, "strip_seconds": sres["seconds"],
            "fig_cross": figs.cross_section(g, figs.run_entries(g, results), lim,
                                            brass_gap=params.get("scraper_gap", 0.2)),
            "fig_cross_all": figs.cross_section(g, figs.run_entries(g, results, worst_only=False), lim,
                                                "Every direction of travel", brass_gap=params.get("scraper_gap", 0.2))}


def view3d(g, sres, view_runs):
    """Data of the 3D view: the laid-in strip (half width, heights above the base top),
    the wiper push-down of each run and direction on the same grid, and the rollers.
    The page mirrors the half width about y_mid."""
    z = np.asarray(sres["z_base"]) - g["base_top_z"]
    rollers = [{"x": g[f"roller{k}_x"], "z": g[f"roller{k}_axis_z"] - g["base_top_z"],
                "r": g["roller_r"], "y": g["roller_y"]} for k in (1, 2)]
    return {"xs": np.round(np.asarray(sres["xs"]), 4).tolist(), "ys": list(sres["ys"]),
            "z_base": np.round(z, 4).tolist(), "y_mid": g["y_mid"], "slot_y": g["slot_y"],
            "rollers": rollers, "runs": view_runs}


def do_check(log, case, strip_req, runs):
    params = batch.read_params(case)
    h = case["settings"]["model"]["wiper_h"]
    r = runs[0]
    w = engine.wiper(engine.wiper_request(r, h), WORK, log)
    sres = engine.strip(case, strip_req, WORK, log)
    resp = engine.response(sres)
    c = engine.couple_run(r, w, sres, resp, case, params)
    ratio, text = checks.full_check(case, strip_req, {"run": r, "couple": c}, sres, resp, WORK, log)
    log(text)
    return {"ratio": ratio, "text": text, "ok": ratio is not None and 0.95 <= ratio <= 1.05}


# ---------------------------------------------------------------------------
# server

class Handler(BaseHTTPRequestHandler):
    # HTTP/1.1: the browser keeps the connection and closes it itself. With HTTP/1.0 the
    # server closes it after the answer, and on Windows (Python 3.14, tested 2026-12-10) the
    # last tens of kB of an answer over about 2 MB were lost (connection reset). Every
    # answer must then carry its Content-Length, as _send does.
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else (json.dumps(body) if ctype == "application/json" else body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?")[0]
        files = {"/": ("index.html", "text/html"), "/app.js": ("app.js", "text/javascript"),
                 "/view3d.js": ("view3d.js", "text/javascript"),
                 "/style.css": ("style.css", "text/css")}
        if path in files:
            name, ctype = files[path]
            return self._send(200, (WEB / name).read_bytes(), ctype)
        if path == "/api/defaults":
            try:
                return self._send(200, defaults())
            except Exception as e:      # noqa: BLE001
                return self._send(500, {"error": str(e)})
        if path.startswith("/api/job/"):
            job = JOBS.get(path.rsplit("/", 1)[-1])
            if not job:
                return self._send(404, {"error": "no such job (was app.py restarted?)"})
            return self._send(200, {k: job[k] for k in ("state", "log", "result", "error")})
        self._send(404, {"error": "not found"})

    def do_POST(self):
        path = self.path.split("?")[0]
        if self.headers.get("Origin") not in (None, f"http://{self.headers.get('Host')}"):
            self.close_connection = True        # the body is not read: do not reuse the connection
            return self._send(403, {"error": "requests from other sites are refused"})
        if path == "/api/cancel":
            self.close_connection = True        # the body (if any) is not read
            tools.CANCEL.set()
            return self._send(200, {"ok": True})
        try:
            n = int(self.headers.get("Content-Length", 0))
            if n > 1_000_000:
                self.close_connection = True
                raise ValueError("request too large")
            body = json.loads(self.rfile.read(n) or b"{}")
            case, strip_req, runs = parse(body)
        except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
            return self._send(400, {"error": str(e)})
        if path == "/api/run":
            return self._send(200, {"job": start_job(do_run, case, strip_req, runs)})
        if path == "/api/check":
            return self._send(200, {"job": start_job(do_check, case, strip_req, runs)})
        self._send(404, {"error": "not found"})


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    WORK.mkdir(parents=True, exist_ok=True)
    try:
        tools = [engine.tools.find_tool("gmsh", "GMSH"), engine.tools.find_tool("ccx", "CCX")]
    except RuntimeError as e:
        print("Warning:", e)
        tools = []
    srv = ThreadingHTTPServer(("127.0.0.1", a.port), Handler)
    url = f"http://127.0.0.1:{a.port}"
    print(f"Wiper and strip page: {url}  (this PC only; Ctrl+C stops it)")
    for t in tools:
        print("  uses", t)
    if tools:
        print("  versions:", engine.solvers())
    print("  cache:", WORK)
    if not a.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("stopped")


if __name__ == "__main__":
    main()
