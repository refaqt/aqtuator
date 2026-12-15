# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""The strip seal designer page with the full model, on this computer.

    python app.py            (or double-click start-strip-seal-design.bat)

It serves web/ on http://127.0.0.1:8766 and opens the browser. The page then sends
"Calculate" and "Optimization" here, asks how far the run is, and can stop it ("Stop").
It also stores a design as a preset (presets.json). Only this computer can reach it.
Only one server runs on a port: when one already runs with the same code, this opens the
browser at it; when it runs older code, this says so and stops (close the old window first).
Needs Python with numpy and scipy. The preload bolt and the wiper also need Gmsh and
CalculiX (FreeCAD brings both); without them those two parts say so and the rest works.
"""
import argparse
import hashlib
import json
import os
import socket
import sys
import threading
import time
import traceback
import webbrowser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import parse_qs, urlparse
from urllib.request import urlopen

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import design     # noqa: E402
import optimize   # noqa: E402
import progress   # noqa: E402
import tools      # noqa: E402

JOBS = {}
LOCK = threading.Lock()          # one model run at a time


def code_print():
    """A short fingerprint of the Python files of the tool as they are on disk now."""
    h = hashlib.sha1()
    for f in sorted(HERE.glob("*.py")):
        h.update(f.name.encode())
        h.update(f.read_bytes())
    return h.hexdigest()[:12]


# The code this server runs. A server that runs for hours keeps its old code in memory, while
# the page files come fresh from disk: the page then shows results of the old code
# (mistake 2026-12-15_old-local-server-answered-the-page).
CODE = code_print()


def _work(job, req):
    t0 = time.time()
    log = lambda text: job["log"].append(str(text))
    try:
        with LOCK:
            tools.CANCEL.clear()
            job["running"] = True
            if job["stop"]:                 # pressed while the job waited for the one before
                raise tools.Cancelled("stopped by the user")
            pr = job["progress"] = progress.Progress()
            if req["kind"] == "optimise":
                res = optimize.optimise(req.get("inputs"), req.get("ranges"), log=log, progress=pr)
                # the full strip result of the optimised design, so the page shows its 3D view,
                # checks and magnet pull. Before, the page kept the picture it had before the
                # search (often the simplified model, which has no edge hold). It starts from
                # the strip of the last run, so it takes seconds.
                log("optimised design: full strip model for the 3D view")
                best = design.evaluate(res["inputs"], log=log, parts=("strip",), progress=pr)
                best["design"] = design.cad_design(design.fill(res["inputs"]), best)
                res["result"] = best
            else:
                res = None
                for parts in (("strip", "screw", "wiper"), ("strip",)):
                    try:
                        res = design.evaluate(req.get("inputs"), log=log, parts=parts, progress=pr)
                        break
                    except RuntimeError as e:
                        # Gmsh or CalculiX missing or stopped: still give the strip
                        if parts == ("strip",):
                            raise
                        log(f"preload bolt or wiper not calculated: {e}")
                        pr = job["progress"] = progress.Progress()
                res["design"] = design.cad_design(design.fill(req.get("inputs")), res)
        job.update(state="done", result=res)
    except tools.Cancelled:
        job.update(state="stopped")
    except Exception as e:            # shown on the page
        traceback.print_exc()
        job.update(state="error", error=f"{type(e).__name__}: {e}")
    finally:
        job["running"] = False
        tools.CANCEL.clear()
    job["seconds"] = time.time() - t0


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(HERE / "web"), **k)

    def log_message(self, *a):
        pass

    def _json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")     # never an old model file
        super().end_headers()

    def do_GET(self):
        u = urlparse(self.path)
        if u.path == "/api/ping":
            # stale: the files on disk changed since this server started, so it runs old code
            return self._json({"tool": "strip-seal-design", "version": design.VERSION, "code": CODE,
                               "stale": code_print() != CODE})
        if u.path == "/api/presets":
            return self._json({"presets": design.load_presets()})
        if u.path == "/api/job":
            job = JOBS.get(parse_qs(u.query).get("id", [""])[0])
            if not job:
                return self._json({"state": "error", "error": "unknown job", "log": [], "seconds": 0}, 404)
            out = {k: job.get(k) for k in ("state", "error", "result")}
            out["progress"] = job["progress"].snapshot() if job.get("progress") else {"percent": 0.0, "stage": "waiting"}
            out["log"] = job["log"][-30:]
            out["seconds"] = job.get("seconds") or time.time() - job["t0"]
            return self._json(out)
        return super().do_GET()

    def do_POST(self):
        u = urlparse(self.path)
        if u.path == "/api/stop":
            job = JOBS.get(parse_qs(u.query).get("id", [""])[0])
            if not job:
                return self._json({"error": "unknown job"}, 404)
            job["stop"] = True
            if job.get("running"):
                tools.CANCEL.set()          # the run checks it and stops; CalculiX is killed
            return self._json({"stopping": True})
        if u.path not in ("/api/run", "/api/presets"):
            return self._json({"error": "unknown address"}, 404)
        req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if u.path == "/api/presets":
            # store a design in presets.json and web/presets.js (the user commits both)
            try:
                design.save_preset(req.get("name", ""), req.get("inputs"), req.get("note", ""), req.get("ranges"),
                                   overwrite=bool(req.get("overwrite")))
            except ValueError as e:
                return self._json({"error": str(e), "exists": "exists" in str(e)}, 409)
            except KeyError as e:
                return self._json({"error": str(e)}, 400)
            return self._json({"presets": design.load_presets()})
        jid = f"j{len(JOBS) + 1}"
        JOBS[jid] = job = {"state": "running", "log": [], "t0": time.time(), "stop": False, "running": False}
        threading.Thread(target=_work, args=(job, req), daemon=True).start()
        self._json({"job": jid})


class Server(ThreadingHTTPServer):
    """Python's web server sets SO_REUSEADDR. On Windows that lets a second server take the same
    port while the first one still runs, and the browser keeps talking to the first, old one.
    Here a port in use always stops the start."""
    allow_reuse_address = os.name != "nt"

    def server_bind(self):
        if os.name == "nt":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def ping(port):
    """What answers on the port: the ping of a strip seal designer, {} for another program,
    None for nothing."""
    try:
        with urlopen(f"http://127.0.0.1:{port}/api/ping", timeout=2) as r:
            return json.loads(r.read())
    except (URLError, OSError, ValueError):
        try:
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                return {}
        except OSError:
            return None


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--port", type=int, default=8766)
    ap.add_argument("--no-browser", action="store_true")
    a = ap.parse_args()
    url = f"http://127.0.0.1:{a.port}/"
    other = ping(a.port)
    if other is not None and other.get("tool") == "strip-seal-design" and other.get("code") == CODE \
            and not other.get("stale"):
        print(f"The strip seal designer already runs with this code: {url}", flush=True)
        if not a.no_browser:
            webbrowser.open(url)
        return 0
    try:
        srv = Server(("127.0.0.1", a.port), Handler)
    except OSError:
        if other and other.get("tool") == "strip-seal-design":
            print(f"An older strip seal designer still runs on port {a.port} (version {other.get('version', '?')}).\n"
                  "The page would show its results, not the results of the code on disk.\n"
                  "Close the window of the old one (or end 'python app.py' in the Task Manager),\n"
                  "then start this file again.", flush=True)
        else:
            print(f"Another program uses port {a.port}. Close it, or start with: python app.py --port 8767", flush=True)
        return 1
    print(f"Strip seal designer: {url}  (close this window to stop)", flush=True)
    if not a.no_browser:
        threading.Timer(0.5, webbrowser.open, args=(url,)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
