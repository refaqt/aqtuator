# SPDX-FileCopyrightText: 2025-2026 Refaqt (BE 0804.145.539) and contributors
# SPDX-License-Identifier: GPL-3.0-or-later
"""Figures as plain SVG text (no plotting package), for the report and the page.

- cross_section(): the main figure. Across the width of the stage at the wiper:
  the strip height before the wiper, and the push-down by each wiper.
- wiper(): one wiper section, free and deformed, and its force against press-in.
- top(): the push-down seen from above near the carriage end.

Colours follow a validated categorical order (dataviz reference palette); the
first three slots are kept for the three wiper jobs, so a job keeps its colour
in every figure. Text uses the text inks, not the series colours.
"""
from html import escape
from pathlib import Path

import numpy as np

import engine

SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SERIES_DARK = ["#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263"]
JOB_SLOT = {"static": 2, "slide+": 0, "slide-": 1}
SEQ = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]

STYLE = """<style>
.f{font:12px system-ui,-apple-system,Segoe UI,Roboto,sans-serif;fill:var(--t1)}
svg{--bg:#fff;--t1:#191919;--t2:#666;--grid:#e7e7e7;--axis:#c2c2c2;--zone:rgba(11,11,11,0.05);--ink:#191919;%s}
@media (prefers-color-scheme: dark){svg:where(:not(.light)){--bg:#191919;--t1:#efefef;--t2:#9c9c9c;--grid:#303030;--axis:#474747;--zone:rgba(255,255,255,0.07);--ink:#efefef;%s}}
.t2{fill:var(--t2)} .grid{stroke:var(--grid);stroke-width:1} .axis{stroke:var(--axis);stroke-width:1}
.zone{fill:var(--zone)} .line{fill:none;stroke-width:2;stroke-linejoin:round;stroke-linecap:round}
.hit{fill:transparent;stroke:none} .hit:hover{fill:var(--axis)}
</style>"""


def _style():
    light = "".join(f"--s{i}:{c};" for i, c in enumerate(SERIES))
    dark = "".join(f"--s{i}:{c};" for i, c in enumerate(SERIES_DARK))
    return STYLE % (light, dark)


class Svg:
    def __init__(self, w, h, title):
        self.w, self.h = w, h
        self.parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                      f'role="img" aria-label="{escape(title)}">', _style(),
                      f'<rect width="{w}" height="{h}" style="fill:var(--bg)"/>']

    def add(self, s):
        self.parts.append(s)

    def text(self, x, y, s, cls="f", anchor="start", size=None, weight=None):
        extra = (f' font-size="{size}"' if size else "") + (f' font-weight="{weight}"' if weight else "")
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}"{extra}>{escape(s)}</text>')

    def done(self):
        return "\n".join(self.parts + ["</svg>"])


class Axes:
    """A plot area with linear scales. ydown=True draws larger values lower."""

    def __init__(self, svg, x, y, w, h, xr, yr, ydown=False):
        self.s, self.x, self.y, self.w, self.h = svg, x, y, w, h
        self.xr, self.yr, self.ydown = xr, yr, ydown

    def px(self, v):
        return self.x + (v - self.xr[0]) / (self.xr[1] - self.xr[0]) * self.w

    def py(self, v):
        f = (v - self.yr[0]) / (self.yr[1] - self.yr[0])
        return self.y + (f * self.h if self.ydown else (1 - f) * self.h)

    def grid(self, xt, yt, xlab, ylab, xfmt="{:g}", yfmt="{:g}"):
        s = self.s
        for v in yt:
            y = self.py(v)
            s.add(f'<line class="grid" x1="{self.x}" x2="{self.x + self.w}" y1="{y:.1f}" y2="{y:.1f}"/>')
            lab = yfmt.format(v)
            if lab.lstrip("-").strip("0.") == "":
                lab = lab.lstrip("-")                 # no "-0.00"
            s.text(self.x - 6, y + 4, lab, "f t2", "end")
        for v in xt:
            x = self.px(v)
            s.text(x, self.y + self.h + 16, xfmt.format(v), "f t2", "middle")
        s.add(f'<line class="axis" x1="{self.x}" x2="{self.x + self.w}" y1="{self.y + self.h}" y2="{self.y + self.h}"/>')
        s.text(self.x + self.w / 2, self.y + self.h + 34, xlab, "f t2", "middle")
        s.add(f'<text class="f t2" text-anchor="middle" transform="translate({self.x - 44},{self.y + self.h / 2}) '
              f'rotate(-90)">{escape(ylab)}</text>')

    def zone(self, x0, x1, label=None):
        a, b = self.px(max(x0, self.xr[0])), self.px(min(x1, self.xr[1]))
        if b <= a:
            return
        self.s.add(f'<rect class="zone" x="{a:.1f}" y="{self.y}" width="{b - a:.1f}" height="{self.h}"/>')
        if label:
            self.s.text((a + b) / 2, self.y - 4, label, "f t2", "middle", size=11)

    def vline(self, v, label=None, dash="3 3"):
        x = self.px(v)
        self.s.add(f'<line class="axis" stroke-dasharray="{dash}" x1="{x:.1f}" x2="{x:.1f}" y1="{self.y}" '
                   f'y2="{self.y + self.h}"/>')
        if label:
            self.s.text(x, self.y - 4, label, "f t2", "middle", size=11)

    def hline(self, v, label=None, at="end"):
        """Dashed level line. at: "end" puts the label at the right end, "middle" in the middle."""
        y = self.py(v)
        self.s.add(f'<line class="axis" stroke-dasharray="6 4" style="stroke:var(--t2)" x1="{self.x}" '
                   f'x2="{self.x + self.w}" y1="{y:.1f}" y2="{y:.1f}"/>')
        if label:
            x = self.x + self.w - 4 if at == "end" else self.x + self.w / 2
            self.s.text(x, y - 5, label, "f t2", at, size=11)

    def line(self, xs, ys, slot, tips=None, dash=None):
        pts = " ".join(f"{self.px(a):.1f},{self.py(b):.1f}" for a, b in zip(xs, ys))
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.s.add(f'<polyline class="line" style="stroke:var(--s{slot})"{d} points="{pts}"/>')
        if tips:
            step = max(1, len(xs) // 60)
            for k in range(0, len(xs), step):
                self.s.add(f'<circle class="hit" cx="{self.px(xs[k]):.1f}" cy="{self.py(ys[k]):.1f}" r="6">'
                           f'<title>{escape(tips(k))}</title></circle>')


def _ticks(lo, hi, n=5):
    span = hi - lo
    if span <= 0:
        return [lo]
    raw = span / n
    mag = 10 ** np.floor(np.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=mag * 10)
    start = np.ceil(lo / step - 1e-9) * step
    return [round(v, 10) for v in np.arange(start, hi + step * 1e-6, step)]


def legend(svg, x, y, items):
    """items: [(slot, text)] in one row."""
    for slot, text in items:
        svg.add(f'<line x1="{x}" x2="{x + 18}" y1="{y - 4}" y2="{y - 4}" style="stroke:var(--s{slot});stroke-width:3;stroke-linecap:round"/>')
        svg.text(x + 24, y, text)
        x += 34 + 7 * len(text)


# ---------------------------------------------------------------------------

def cross_section(g, entries, limit, title="Strip across the width of the stage, at the wiper", brass_gap=0.2):
    """entries: [{"label", "slot", "y": [...], "push": [...], "z_before": [...], "press"}], full width."""
    W, H = 980, 600
    s = Svg(W, H, title)
    s.text(70, 26, title, size=15, weight="600")
    s.text(70, 44, "Left half mirrored from the model (the stage is symmetric). Grey bands: top rollers. "
                   "Dashed lines: edges of the open slot.", "f t2")
    y0, y1 = 2 * g["y_mid"] - g["strip_y_max"], g["strip_y_max"]
    rollers = [(g["roller_y"][0], g["roller_y"][1]), (2 * g["y_mid"] - g["roller_y"][1], 2 * g["y_mid"] - g["roller_y"][0])]
    slot = [2 * g["y_mid"] - g["slot_y"], g["slot_y"]]
    # panel 1: strip top before the wiper
    zb = [v for e in entries for v in e["z_before"]]
    presses = sorted({e["press"] for e in entries if "press" in e})
    lo = min([min(zb) - 40.0] + [-p for p in presses])
    hi = max(max(zb) - 40.0, brass_gap)
    pad = max(0.02, 0.15 * (hi - lo))
    a1 = Axes(s, 70, 80, W - 110, 150, (y0, y1), (lo - pad, hi + pad))
    for r0, r1 in rollers:
        a1.zone(r0, r1, "top roller")
    for v in slot:
        a1.vline(v, "slot edge")
    a1.grid(_ticks(y0, y1, 9), _ticks(lo - pad, hi + pad, 4), "", "height above base (mm)", yfmt="{:.2f}")
    # labels in the middle: the strip is lowest there, so they do not sit on the curves
    a1.hline(brass_gap, f"brass scraper underside (+{brass_gap:g})", at="middle")
    for p in presses:
        a1.hline(-p, f"lowest point of the free wiper (-{p:g})", at="middle")
    # one line per run: the strip under that wiper (it differs a little with where the wiper touches)
    for e in entries:
        a1.line(e["y"], [z - 40.0 for z in e["z_before"]], e["slot"], dash=e.get("dash"),
                tips=lambda k, e=e: f"{e['label']}: y {e['y'][k]:.1f} mm, strip top {e['z_before'][k]:.3f} mm")
    s.text(70, 274, "Before the wiper: the strip as laid in by the rollers and the carriage (0: the base top). "
                    "A wiper touches only where the strip is above its lowest point.", "f t2", size=11)
    # panel 2: push-down
    pmax = max([limit] + [max(e["push"]) for e in entries])
    a2 = Axes(s, 70, 312, W - 110, 200, (y0, y1), (0.0, pmax * 1.15), ydown=True)
    for r0, r1 in rollers:
        a2.zone(r0, r1)
    for v in slot:
        a2.vline(v)
    a2.grid(_ticks(y0, y1, 9), _ticks(0, pmax * 1.15, 5), "y across the stage (mm)", "push-down (mm, down)",
            yfmt="{:g}")
    a2.hline(limit, f"limit {limit} mm")
    for e in entries:
        a2.line(e["y"], e["push"], e["slot"], dash=e.get("dash"),
                tips=lambda k, e=e: f"{e['label']}: y {e['y'][k]:.1f} mm, push-down {e['push'][k]:.4f} mm")
    legend(s, 70, 578, [(e["slot"], e["label"]) for e in entries])
    return s.done()


def wiper(wres, press, title=None):
    """Section free and deformed (left), force against press-in (right)."""
    W, H = 980, 420
    title = title or f"Wiper section: {wres['label']}"
    s = Svg(W, H, title)
    s.text(60, 26, title, size=15, weight="600")
    s.text(60, 44, wres["material"], "f t2")
    jobs = wres["jobs"]
    # left: shapes, equal scale
    segs = list(wres["outline"])
    for j in jobs.values():
        segs += j.get("deformed", {}).get("edges", [])
    us = [v for e in segs for v in (e[0], e[2])]
    vs = [v for e in segs for v in (e[1], e[3])]
    umin, umax, vmin, vmax = min(us) - 0.5, max(us) + 0.5, min(vs + [0]) - 0.6, max(vs) + 0.3
    sc = min(380 / (umax - umin), 300 / (vmax - vmin))
    ox, oy = 60, 70 + 300
    X = lambda u: ox + (u - umin) * sc
    Y = lambda v: oy - (v - vmin) * sc

    def path(edges):
        return " ".join(f"M{X(a):.1f},{Y(b):.1f}L{X(c):.1f},{Y(d):.1f}" for a, b, c, d in edges)
    s.add(f'<path d="{path(wres["outline"])}" style="stroke:var(--t2);stroke-width:1;fill:none" stroke-dasharray="3 2"/>')
    for kind, j in jobs.items():
        if "deformed" in j:
            s.add(f'<path d="{path(j["deformed"]["edges"])}" style="stroke:var(--s{JOB_SLOT[kind]});stroke-width:1.5;fill:none">'
                  f'<title>{escape(engine.JOB_LABEL[kind])}: at press-in {j["deformed"]["c"]:.3f} mm</title></path>')
    for kind, j in jobs.items():
        if "deformed" in j:
            v = j["deformed"]["c"]
            s.add(f'<line x1="{X(umin):.1f}" x2="{X(umax):.1f}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" '
                  f'style="stroke:var(--s{JOB_SLOT[kind]});stroke-width:1" stroke-dasharray="2 3"/>')
    s.text(ox, oy + 22, "Dashed grey: free section. Lines: deformed at the largest press-in of each job "
                        "(dotted: strip top). u to the right.", "f t2", size=11)
    # right: curves
    cmax = max(max(j["c"]) for j in jobs.values())
    fmax = max(max(j["f"]) for j in jobs.values()) or 1.0
    a = Axes(s, 560, 70, 380, 270, (0, cmax), (0, fmax * 1.1))
    a.grid(_ticks(0, cmax, 5), _ticks(0, fmax * 1.1, 5), "press-in (mm)", "line force (N per mm of wiper)",
           yfmt="{:.3g}")
    a.vline(press, f"press-in {press:g} mm")
    for kind, j in jobs.items():
        if len(j["c"]) > 1:
            a.line(j["c"], j["f"], JOB_SLOT[kind],
                   tips=lambda k, j=j, kind=kind: f"{engine.JOB_LABEL[kind]}: {j['c'][k]:.3f} mm, "
                                                  f"{j['f'][k]:.4f} N/mm, friction {j['ff'][k]:.4f} N/mm")
    legend(s, 60, 405, [(JOB_SLOT[k], engine.JOB_LABEL[k] + (" (stopped)" if jobs[k].get("error") else ""))
                        for k in jobs])
    return s.done()


def top(g, xs, ys_half, field_half, title):
    """Push-down seen from above (heat map), full width, near the carriage end."""
    W, H = 980, 470
    s = Svg(W, H, title)
    s.text(70, 26, title, size=15, weight="600")
    ys = engine.full_width_y(ys_half, g)
    F = np.array([engine.mirror(row) for row in field_half])        # (n_x, n_y)
    keep = np.asarray(xs) <= 20.0          # the wiper zone; behind roller 1 the strip is in the carriage
    xs, F = list(np.asarray(xs)[keep]), F[keep]
    vmax = max(float(F.max()), 1e-6)
    a = Axes(s, 70, 60, W - 200, 330, (xs[0], xs[-1]), (ys[0], ys[-1]))
    for i in range(len(xs) - 1):
        for j in range(len(ys) - 1):
            v = 0.25 * (F[i, j] + F[i + 1, j] + F[i, j + 1] + F[i + 1, j + 1])
            k = min(len(SEQ) - 1, max(0, int(v / vmax * len(SEQ))))
            x0, x1 = a.px(xs[i]), a.px(xs[i + 1])
            y0, y1 = a.py(ys[j + 1]), a.py(ys[j])
            s.add(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0 + 0.3:.1f}" height="{y1 - y0 + 0.3:.1f}" '
                  f'fill="{SEQ[k] if v > 0.05 * vmax else "var(--bg)"}"><title>x {xs[i]:.1f}, y {ys[j]:.1f} mm: '
                  f'{v:.4f} mm</title></rect>')
    a.grid(_ticks(xs[0], xs[-1], 8), _ticks(ys[0], ys[-1], 8), "x from the carriage end face (mm, + into the carriage)",
           "y across (mm)")
    for x, lab in ((0.0, "end face"), (g["roller1_x"], "roller 1")):
        a.vline(x, lab)
    # colour key
    kx = W - 110
    for k, c in enumerate(SEQ):
        s.add(f'<rect x="{kx}" y="{360 - 40 * (k + 1)}" width="16" height="40" fill="{c}"/>')
    s.text(kx + 22, 364, "0", "f t2")
    s.text(kx - 4, 384, "blank: below 5 %", "f t2", size=11)
    s.text(kx + 22, 360 - 40 * len(SEQ) + 10, f"{vmax:.3f} mm", "f t2")
    s.text(kx - 4, 360 - 40 * len(SEQ) - 10, "push-down", "f t2")
    return s.done()


# ---------------------------------------------------------------------------

def run_entries(g, results, worst_only=True):
    """Cross-section lines: per run its worst job (or every job)."""
    out = []
    for n, res in enumerate(results):
        c = res["couple"]
        jobs = [(k, v) for k, v in c["jobs"].items() if "push_line" in v]
        if worst_only:
            jobs = [max(jobs, key=lambda kv: kv[1]["push_max"])] if jobs else []
        for k, v in jobs:
            out.append({"label": f"{res['run']['name']}" + ("" if worst_only else f", {k}"),
                        "slot": n % 8 if worst_only else JOB_SLOT[k],
                        "y": engine.full_width_y(res["ys"], g), "push": engine.mirror(v["push_line"]),
                        "z_before": engine.mirror(v["z_line_before"]), "press": float(res["run"]["press"])})
    return out


def write_all(results_dir, case, params, strip_req, results, sres, resp):
    g = case["settings"]["geometry"]
    lim = case["settings"]["limits"]["push_down_max"]
    for res in results:
        res["ys"] = sres["ys"]
    d = Path(results_dir)
    (d / "fig_cross_section.svg").write_text(cross_section(g, run_entries(g, results), lim,
                                                           brass_gap=params.get("scraper_gap", 0.2)), encoding="utf-8")
    done = set()
    for res in results:
        key = engine.digest(res["wiper"]["request"])
        if key not in done:
            done.add(key)
            name = res["run"]["name"]
            (d / f"fig_wiper_{name}.svg").write_text(wiper(res["wiper"], res["run"]["press"]), encoding="utf-8")
        c = res["couple"]
        kind, v = max(((k, v) for k, v in c["jobs"].items() if "field" in v), key=lambda kv: kv[1]["push_max"])
        (d / f"fig_top_{res['run']['name']}.svg").write_text(
            top(g, sres["xs"], sres["ys"], v["field"], f"Push-down from above: {res['run']['name']}, {engine.JOB_LABEL[kind]}"),
            encoding="utf-8")
