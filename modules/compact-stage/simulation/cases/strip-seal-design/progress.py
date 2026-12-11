# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""How far a run is, in percent, and the place where the Stop button stops it.

A run has stages (the strip, the preload hole in 2D and in 3D, the wiper). Each stage has a
weight: its usual run time in seconds on four cores, measured on 2026-12-11. A stage that
comes from the cache is taken out at once. Inside a stage the model says how far it is: the
share of the rise of roller 2 for the strip, the time in the status file of CalculiX for
the others. So the percent counts steps, not seconds, and the time left is an estimate.

check() raises tools.Cancelled when the user pressed Stop (tools.CANCEL is set).
"""
import threading
import time

import tools

WEIGHT = {"strip": 200.0, "screw": 160.0, "screw3d": 300.0, "wiper": 300.0}
LABEL = {"strip": "strip in 3D", "screw": "preload hole, sheet model", "screw3d": "preload hole in 3D",
         "wiper": "wiper"}


class Progress:
    def __init__(self, stages=(), on_change=None):
        self.lock = threading.Lock()
        self.stages = {k: {"w": WEIGHT.get(k, 60.0), "f": 0.0, "done": False, "text": ""} for k in stages}
        self.current = None
        self.t0 = time.time()
        self.outer = None                 # (share done, share of one run) for the optimiser

    # -- stages ----------------------------------------------------------------------
    def start(self, key, text=""):
        self.check()
        with self.lock:
            st = self.stages.setdefault(key, {"w": WEIGHT.get(key, 60.0), "f": 0.0, "done": False, "text": ""})
            st.update(f=0.0, done=False, text=text)
            self.current = key

    def set(self, frac, text=None, key=None):
        """Share done of the stage (0 to 1). Never goes back. It does not raise, so a
        watcher thread of CalculiX can call it."""
        with self.lock:
            st = self.stages.get(key or self.current)
            if st is None:
                return
            st["f"] = max(st["f"], min(1.0, max(0.0, float(frac))))
            if text is not None:
                st["text"] = text

    def finish(self, key=None):
        with self.lock:
            st = self.stages.get(key or self.current)
            if st:
                st.update(f=1.0, done=True)

    def cached(self, key):
        """The stage came from the cache: it takes no time, so it no longer counts."""
        with self.lock:
            st = self.stages.get(key)
            if st:
                st.update(w=0.0, f=1.0, done=True, text="from the cache")

    def drop(self, key):
        with self.lock:
            self.stages.pop(key, None)

    def check(self):
        if tools.CANCEL.is_set():
            raise tools.Cancelled("stopped by the user")

    # -- for the optimiser: one run of the model is a part of the whole --------------------
    def outer_share(self, done, part):
        """The optimiser is `done` (0 to 1) of the way, and one model run is `part` of it."""
        with self.lock:
            self.outer = (max(self.outer[0] if self.outer else 0.0, done), part)
            for st in self.stages.values():
                st.update(f=0.0, done=False)

    # -- what the page shows ---------------------------------------------------------------
    def inner(self):
        if not self.stages:
            return 0.0
        tot = sum(st["w"] for st in self.stages.values())
        if tot <= 0:                      # every stage from the cache
            return 1.0
        return sum(st["w"] * st["f"] for st in self.stages.values()) / tot

    def snapshot(self):
        with self.lock:
            f = self.inner()
            if self.outer:
                f = min(1.0, self.outer[0] + self.outer[1] * f)
            cur = self.stages.get(self.current, {})
            el = time.time() - self.t0
            left = el * (1 - f) / f if f > 0.03 else None
            return {"percent": round(100 * f, 1),
                    "stage": LABEL.get(self.current, self.current or "starting"),
                    "text": cur.get("text", ""), "seconds_left": None if left is None else round(left)}


class Null(Progress):
    """For runs without a page: only the Stop check."""

    def __init__(self):
        super().__init__(())
