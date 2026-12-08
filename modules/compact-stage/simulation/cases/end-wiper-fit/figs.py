"""Dimensioned sketches of the brass scraper and the felt wiper. Side views use mm from the carriage
end face along x (xr); the bottom view looks up at the underside of carriage-top."""
from design import *  # noqa: F401,F403
import numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Circle, Rectangle, PathPatch
from shapely.geometry import Polygon
from matplotlib.path import Path

C = {'base': '#c9ced6', 'strip': '#333333', 'carriage-bottom': '#9fb7d9', 'carriage-top': '#b9c9a8',
     'brass': '#d9a521', 'spacer (printed)': '#5aa469', 'felt FELHA4': '#f2f2f2', 'screw ISO 7380-1 M3x8': '#4b5263',
     'top roller': '#1f5fa8', 'strip clamp (printed)': '#e07b39'}
FS = 7


def build():
    return {'top2': carriage_top_new(), 'brass': brass(), 'spacer': spacer(), 'felt': felt(),
            'felt_p': felt(pressed=True), 'screws': screws(), 'rollers': rollers()}


def parts(S, pressed=False):
    p = [('base', BASE), ('strip', STRIP), ('carriage-bottom', BOT), ('carriage-top', S['top2']),
         ('brass', S['brass']), ('spacer (printed)', S['spacer']),
         ('felt FELHA4', S['felt_p'] if pressed else S['felt'])]
    p += [('screw ISO 7380-1 M3x8', s) for s in S['screws']] + [('top roller', r) for r in S['rollers']]
    return p


def draw(ax, g, color, lw=0.5, alpha=1.0, hatch=None, zorder=2):
    if g is None or g.is_empty:
        return
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon':
            continue
        verts, codes = [], []
        for ring in [p.exterior] + list(p.interiors):
            c = list(ring.coords)
            verts += c
            codes += [Path.MOVETO] + [Path.LINETO] * (len(c) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), fc=color, ec='k', lw=lw, alpha=alpha, hatch=hatch, zorder=zorder))


def dim(ax, a, b, text, off=(0, 0), fs=FS, color='#b00020', ext=True, tpos=0.5, ha='center', va='center'):
    """Dimension line from a to b, moved by off, with extension lines and a label."""
    a2 = (a[0] + off[0], a[1] + off[1]); b2 = (b[0] + off[0], b[1] + off[1])
    ax.annotate('', xy=b2, xytext=a2, arrowprops=dict(arrowstyle='<->', lw=0.6, color=color, shrinkA=0, shrinkB=0),
                zorder=8)
    if ext and off != (0, 0):
        ax.plot([a[0], a2[0]], [a[1], a2[1]], color=color, lw=0.3, zorder=8)
        ax.plot([b[0], b2[0]], [b[1], b2[1]], color=color, lw=0.3, zorder=8)
    tx = a2[0] + (b2[0] - a2[0]) * tpos; ty = a2[1] + (b2[1] - a2[1]) * tpos
    ax.text(tx, ty, text, fontsize=fs, color=color, ha=ha, va=va, zorder=9,
            bbox=dict(fc='white', ec='none', alpha=0.85, pad=0.5))


def note(ax, xy, text, xytext, fs=FS):
    ax.annotate(text, xy=xy, xytext=xytext, fontsize=fs, zorder=9, arrowprops=dict(arrowstyle='->', lw=0.6),
                bbox=dict(fc='white', ec='none', alpha=0.85, pad=1))


def side(ax, S, y, xlim=(-6, 16), zlim=(38.5, 61), title='', legend=False, pressed=False, extra=()):
    used = set()
    win = sbox(xlim[0], zlim[0], xlim[1], zlim[1])
    for name, s in list(parts(S, pressed)) + list(extra):
        g = section_poly(s, (0, y, 0), (0, 1, 0), 0, 2)
        if g is None or g.is_empty:
            continue
        g = affinity.translate(g, -X0, 0)
        if not g.intersects(win):
            continue
        draw(ax, g, C[name], hatch='....' if name.startswith('felt') else None)
        if name not in used:
            ax.plot([], [], 's', color=C[name], label=name, ms=7, mec='k')
            used.add(name)
    ax.set_xlim(*xlim); ax.set_ylim(*zlim); ax.set_aspect('equal'); ax.grid(alpha=.2)
    ax.set_title(title, fontsize=9)
    ax.set_xlabel('x from the carriage end face [mm]', fontsize=FS); ax.set_ylabel('z [mm]', fontsize=FS)
    ax.tick_params(labelsize=FS)
    if legend:
        ax.legend(fontsize=FS, loc='upper right', framealpha=0.95)


# ---------------------------------------------------------------- 1. side sections
def fig_sections(S, out):
    fig, axs = plt.subplots(2, 2, figsize=(15, 13.5))
    fz0, fz1 = felt_z()
    s0, s1 = spacer_z()
    # A: through a screw
    a = axs[0, 0]
    y = SCREW_Y[1]
    side(a, S, y, title=f'A. Side section at y = {y:.0f} mm, through a screw (felt drawn free, before it is pressed)',
         legend=True)
    dim(a, (0, Z_TOPFACE), (POCKET_XR, Z_TOPFACE), f'pocket {POCKET_XR:.1f} from the end face', off=(0, -4.0))
    dim(a, (BR_X[0], Z_TOPFACE), (0, Z_TOPFACE), '1.5 out', off=(0, -2.0), fs=6)
    dim(a, (BR_X[0], Z_BR_UNDER), (BR_X[1], Z_BR_UNDER), f'{BR_T:.0f}', off=(0, -1.0), fs=6)
    dim(a, (BR_X[1], 53), (POCKET_XR, 53), '5.5 room\nspacer 5.6', off=(0, 0), ext=False, fs=6)
    dim(a, (-4.8, Z_STRIP), (-4.8, Z_STEP_TOP), f'{Z_STEP_TOP - Z_STRIP:.1f}\nstep top', fs=6)
    dim(a, (-3.6, Z_BR_UNDER), (-3.6, Z_BR_TOP), f'brass {Z_BR_TOP - Z_BR_UNDER:.1f}', fs=6, tpos=0.75)
    dim(a, (-0.5, Z_BR_TOP), (-0.5, Z_STEP_TOP), f'{BR_TOP_PLAY} play', off=(0, 0), ext=False, fs=6, ha='left',
        tpos=3.0)
    dim(a, (8.2, Z_STRIP), (8.2, Z_CEIL), f'{Z_CEIL - Z_STRIP:.1f}\nceiling\nover strip', fs=6)
    dim(a, (11.0, Z_UNDER), (11.0, Z_CEIL), f'{Z_CEIL - Z_UNDER:.1f}\ndeep', fs=6)
    dim(a, (13.8, Z_STRIP), (13.8, SCREW_Z), f'{SCREW_Z - Z_STRIP:.1f}\nscrew\naxis', fs=6)
    note(a, (BR_X[0] - HEAD_K / 2, SCREW_Z + 2), f'ISO 7380-1 M3x8\nbutton head, round\nhole Ø{HOLE_D} in the brass',
         (-5.8, 56.0))
    note(a, (BR_X[1] + 3, SCREW_Z), f'M3 tapped {TAP_DEPTH} deep\n(drill {DRILL_DEPTH})', (5.0, 50.3))
    note(a, (0.25, Z_STEP_TOP), f'step 0.5 mm deep, up to\nz {Z_STEP_TOP:.0f}: {BR_TOP_PLAY} mm play\nabove the brass',
         (1.5, 56.5))
    note(a, (BR_X[0] + 1, Z_BR_UNDER), f'{GAP} mm above the strip', (-5.8, 39.0))
    note(a, (3.2, (s0 + s1) / 2), f'spacer {SPACER_T} mm', (6.5, 47.0))
    note(a, (3.2, fz0 + 0.2), 'felt 4 mm: free bottom\n0.5 mm below the strip top', (6.8, 38.7))
    # B: in front of a top roller
    a = axs[0, 1]
    y = ROLLER_Y[0]
    side(a, S, y, title=f'B. Side section at y = {y} mm, through a top roller: roller pocket opened up')
    note(a, (6.4, 43.0), 'roller pocket opened into\nthe spacer pocket with one\nstraight cut (z 40.5 to 45)', (7.0, 55.0))
    note(a, (ROLLER_XR, 41.5), 'top roller Ø10', (12.5, 39.0))
    dim(a, (FELT_X[1], 41.0), (ROLLER_XR - ROLLER_R * 0.85, 41.0), '1.4', ext=False, fs=6)
    # C: middle M5 hole
    a = axs[1, 0]
    y = 105.0
    side(a, S, y, title='C. Side section at y = 105 mm: middle M5 cross-table hole above the pocket')
    note(a, (M5_XR, 45.8), 'M5 drill point at z 45.8:\n0.74 mm above the pocket\nceiling. The hole stays\nas it is.',
         (7.5, 52.0))
    # D: stack detail, free and pressed
    a = axs[1, 1]
    side(a, S, 70.0, xlim=(-2.5, 8.5), zlim=(38.8, 46.6), title='D. Detail of the stack at y = 70 mm, pressed '
         '(felt flat on the strip)', pressed=True)
    a.plot([FELT_X[0], FELT_X[1]], [fz0, fz0], color='#b00020', lw=0.8, ls='--')
    a.text(FELT_X[1] + 0.1, fz0, 'free felt bottom', fontsize=6, color='#b00020', va='center')
    gz = Z_CEIL - SPACER_T - GLUE_T
    for xx, z0, z1, t in [(6.5, s0, s1, f'spacer {SPACER_T}'), (7.0, gz, s0, f'adhesive {GLUE_T}'),
                          (6.5, Z_STRIP, gz, f'felt pressed {gz - Z_STRIP:.2f}\n(free {FELT_T:.1f})')]:
        dim(a, (xx, z0), (xx, z1), t, fs=6, ha='left', tpos=0.5)
    dim(a, (-2.0, Z_STRIP), (-2.0, Z_CEIL), 'stack 5.0 pressed\n5.5 free', fs=6)
    dim(a, (BR_X[1], 46.0), (POCKET_XR, 46.0), 'spacer 5.6 in 5.5:\nclamped 0.1 by the brass', ext=False, fs=6)
    dim(a, (FELT_X[0], 39.2), (FELT_X[1], 39.2), f'felt cut {FELT_X[1] - FELT_X[0]:.1f}', ext=False, fs=6)
    fig.suptitle('Brass scraper and felt wiper at the start end of carriage-top: side sections (sketch, 2026-12-08)\n'
                 'Sizes in mm. Strip, base, carriage-top and rollers from the CAD. The other end is the same, turned 180°.',
                 fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(out, dpi=130); plt.close(fig)


# ---------------------------------------------------------------- 2. bottom view and front view
def add_poly(ax, g, fc, ec='k', lw=0.6, alpha=1.0, hatch=None, ls='-', zorder=2):
    for p in getattr(g, 'geoms', [g]):
        if p.is_empty or p.geom_type != 'Polygon':
            continue
        ax.add_patch(MPoly(np.array(p.exterior.coords), closed=True, fc=fc, ec=ec, lw=lw, alpha=alpha,
                           hatch=hatch, ls=ls, zorder=zorder))


def bottom(ax, xlim, ylim):
    """Looking up at the underside. The carriage-top outline is its section just above the underside."""
    mat = affinity.translate(section_poly(TOP, (0, 0, Z_UNDER + 0.3), (0, 0, 1), 0, 1), -X0, 0)
    add_poly(ax, mat.intersection(sbox(-1, 0, xlim[1] + 1, 210)), C['carriage-top'], lw=0.4, zorder=1)
    add_poly(ax, roller_pockets_plan(), 'white', ec='#556b2f', lw=0.6, zorder=2)
    add_poly(ax, pocket_plan().intersection(sbox(0, 0, 30, 210)), 'white', ec='#556b2f', lw=1.0, zorder=2)
    add_poly(ax, opening_plan(), '#ffd6d6', ec='#b00020', lw=0.8, hatch='xxx', zorder=3)
    add_poly(ax, spacer_plan(), C['spacer (printed)'], alpha=0.5, zorder=3)
    add_poly(ax, felt_plan(), C['felt FELHA4'], hatch='....', alpha=0.9, zorder=4)
    add_poly(ax, step_plan().intersection(sbox(-0.01, 0, 1, 210)), 'none', ec='#556b2f', lw=0.8, ls='--', zorder=5)
    add_poly(ax, brass_plan(), C['brass'], zorder=5)
    for y in SCREW_Y:
        ax.add_patch(Rectangle((BR_X[0] - HEAD_K, y - HEAD_D / 2), HEAD_K, HEAD_D, fc=C['screw ISO 7380-1 M3x8'],
                               ec='k', lw=0.4, zorder=6))
        ax.plot([BR_X[1], BR_X[1] + TAP_DEPTH], [y, y], color='k', lw=0.4, ls='--', zorder=6)
    for y in ROLLER_Y:
        ax.add_patch(Rectangle((ROLLER_XR - ROLLER_R, y - ROLLER_L / 2), 2 * ROLLER_R, ROLLER_L, fc=C['top roller'],
                               ec='k', lw=0.5, alpha=0.6, zorder=3))
    for y in M5_Y:
        ax.add_patch(Circle((M5_XR, y), M5_DRILL / 2, fc='none', ec='k', ls=':', lw=0.7, zorder=6))
    for yy in STRIP_Y:
        ax.axhline(yy, color=C['strip'], lw=0.7, ls='-.', zorder=7)
    ax.axvline(0, color='k', lw=0.8)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect('equal'); ax.grid(alpha=.2)
    ax.set_xlabel('x from the carriage end face [mm]', fontsize=FS); ax.set_ylabel('y [mm]', fontsize=FS)
    ax.tick_params(labelsize=FS)


def fig_bottom(out):
    fig = plt.figure(figsize=(16, 15))
    gs = fig.add_gridspec(2, 3, width_ratios=[1.0, 1.25, 1.25], height_ratios=[1, 1])
    a = fig.add_subplot(gs[:, 0])
    bottom(a, (-5, 17), (0, 210))
    a.set_title('A. Bottom view, whole width', fontsize=9)
    dim(a, (BR_X[0], BR_Y[0]), (BR_X[0], BR_Y[1]), f'brass, spacer, felt {BR_Y[1] - BR_Y[0]:.0f}', off=(-1.5, 0),
        fs=6)
    a.plot([], [], '-.', color=C['strip'], label='strip edge (y 12.2 / 197.8)')
    a.plot([], [], 's', color='#ffd6d6', mec='#b00020', label='new cut: roller pocket opened')
    a.plot([], [], 'o', mfc='none', mec='k', ls='', label='M5 holes from the top (dotted)')
    a.legend(fontsize=6, loc='upper right', framealpha=0.95)
    # zoom on a roller corner
    a = fig.add_subplot(gs[0, 1])
    bottom(a, (-4, 15), (5, 56))
    a.set_title('B. Zoom: end of the pocket and the roller pocket at y 34.5', fontsize=9)
    dim(a, (0, 52), (BR_X[1], 52), '0.5', off=(0, 0), ext=False, fs=6, va='bottom')
    dim(a, (0, 54), (POCKET_XR, 54), '6.0', ext=False, fs=6)
    dim(a, (FELT_X[0], 8.0), (FELT_X[1], 8.0), f'felt {FELT_X[1] - FELT_X[0]:.1f}', ext=False, fs=6)
    dim(a, (BR_X[0], 7.0), (BR_X[1], 7.0), '2', ext=False, fs=6)
    note(a, (POCKET_XR, 11.6), f'pocket corner R{CUTTER_R:.0f}\nspacer corner R{SPACER_R}\nfelt cut along the spacer',
         (8.5, 7.0))
    note(a, (7.0, 34.5), 'one straight cut, flush with\nthe roller pocket side walls', (9.5, 44.0))
    note(a, (-1.0, 14.5), 'screw at y 14.5:\nin front of the\nroller pocket', (-3.8, 22.0))
    dim(a, (0, OPENING_Y[0][1]), (OPENING_X[1], OPENING_Y[0][1]), f'{OPENING_X[1]:.2f}', off=(0, 2.0), fs=6)
    note(a, (ROLLER_XR, 28), 'top roller', (12.0, 18))
    # zoom on the middle
    a = fig.add_subplot(gs[0, 2])
    bottom(a, (-4, 15), (75, 135))
    a.set_title('C. Zoom: middle, with the M5 hole at y 105', fontsize=9)
    note(a, (M5_XR, 105), 'M5 from the top\n(drill point 0.74 mm\nabove the pocket)', (8.0, 112))
    # front view of the brass
    a = fig.add_subplot(gs[1, 1:])
    y0, y1 = BR_Y
    a.add_patch(MPoly(np.array(brass_outline()), closed=True, fc=C['brass'], ec='k', lw=0.6))
    a.plot([y0 - 3, y1 + 3], [Z_STEP_TOP] * 2, color='#556b2f', lw=0.8, ls='--')
    a.text(y0, Z_STEP_TOP + 5.5, f'dashed green: step top z {Z_STEP_TOP:.0f}: {BR_TOP_PLAY} mm play above the brass', fontsize=6, color='#556b2f')
    for y in SCREW_Y:
        a.add_patch(Circle((y, SCREW_Z), HEAD_D / 2, fc=C['screw ISO 7380-1 M3x8'], ec='k', lw=0.4))
        a.add_patch(Circle((y, SCREW_Z), HOLE_D / 2, fc='none', ec='w', lw=0.4, ls='--'))
    a.axhline(Z_STRIP, color=C['strip'], lw=0.8)
    a.plot([FELT_Y[0], FELT_Y[1]], [felt_z()[0]] * 2, color='#b00020', ls='--', lw=0.6)
    a.plot([1, 209, 209, 1, 1], [Z_UNDER, Z_UNDER, Z_TOPFACE, Z_TOPFACE, Z_UNDER], color='k', lw=0.4, ls=':')
    for y in ROLLER_Y:
        a.add_patch(Rectangle((y - ROLLER_L / 2, ROLLER_Z - ROLLER_R), ROLLER_L, 2 * ROLLER_R, fc='none',
                              ec=C['top roller'], ls='--', lw=0.6))
    for yy in STRIP_Y:
        a.plot([yy, yy], [Z_STRIP - 0.15, Z_STRIP], color=C['strip'], lw=1.5)
    dim(a, (y0, Z_BR_UNDER), (y1, Z_BR_UNDER), f'{y1 - y0:.0f}', off=(0, -1.3), fs=6)
    dim(a, (y1, Z_BR_UNDER), (y1, Z_BR_TOP), f'{Z_BR_TOP - Z_BR_UNDER:.1f}', off=(2.5, 0), fs=6)
    dim(a, (y1, Z_BR_UNDER), (y1, SCREW_Z), f'{SCREW_Z - Z_BR_UNDER:.1f}\nscrew', off=(6.5, 0), fs=6)
    prev = y0
    for y in SCREW_Y:
        dim(a, (prev, Z_BR_TOP), (y, Z_BR_TOP), f'{y - prev:g}', off=(0, 4.0), fs=6)
        prev = y
    a.text(105, 36.0, 'strip top (z 40.0); dashed red: free felt bottom; dotted: carriage-top; '
           'blue dashed: top rollers behind', fontsize=6, ha='center')
    a.set_xlim(-2, 212); a.set_ylim(35, 62); a.set_aspect('equal'); a.grid(alpha=.2)
    a.set_title(f'D. Front view of the brass (from outside, looking at the end face). '
                f'{len(SCREW_Y)} x ISO 7380-1 M3x8, evenly spaced, in round Ø{HOLE_D} holes; top corners R{BR_R:.0f}',
                fontsize=9)
    a.set_xlabel('y [mm]', fontsize=FS); a.set_ylabel('z [mm]', fontsize=FS); a.tick_params(labelsize=FS)
    fig.suptitle('Brass scraper and felt wiper: bottom view of carriage-top (looking up) and front view of the brass '
                 '(sketch, 2026-12-08)\nSizes in mm. Pocket 6 mm deep from the end face, 5 mm above the strip top; '
                 'step for the brass 0.5 mm deep, up to z 51.', fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(out, dpi=130); plt.close(fig)


# ---------------------------------------------------------------- 3. end of travel
def fig_end(S, out):
    cases = list(CARRIAGE_END_X.items())
    fig, axs = plt.subplots(len(cases), 1, figsize=(13, 11))
    y = 70.0
    base = section_poly(BASE, (0, y, 0), (0, 1, 0), 0, 2)
    strip = section_poly(STRIP, (0, y, 0), (0, 1, 0), 0, 2)
    clamp = section_poly(CLAMP, (0, y, 0), (0, 1, 0), 0, 2)
    edge = clamp.intersection(sbox(-5, Z_STRIP - 0.3, 30, Z_STRIP)).bounds[2]
    z_top = clamp.bounds[3]
    z_low = clamp.intersection(sbox(edge - 0.05, 30, edge + 0.01, 45)).bounds[1]   # edge meets the strip
    clamp_now = clamp
    clamp = clamp.difference(Polygon([(edge + 0.1, z_top + 0.1), (edge - CLAMP_CHAMFER_L, z_top + 0.1),
                                      (edge - CLAMP_CHAMFER_L, z_top), (edge + 0.1, z_low)]))
    fz0, fz1 = felt_z()
    for a, (case, xe) in zip(axs, cases):
        draw(a, base, C['base']); draw(a, strip, C['strip']); draw(a, clamp, C['strip clamp (printed)'])
        draw(a, clamp_now.difference(clamp), 'none', lw=0.4, alpha=0.6, hatch='////')
        sh = xe - BR_X[0] * 0 - 0  # carriage end face at x = xe in base coordinates
        a.add_patch(Rectangle((xe + BR_X[0], Z_BR_UNDER), BR_T, 2.0, fc=C['brass'], ec='k', lw=0.5))
        a.add_patch(Rectangle((xe + FELT_X[0], fz0), FELT_X[1] - FELT_X[0], 1.5, fc=C['felt FELHA4'], ec='k', lw=0.5,
                              hatch='....'))
        a.plot([xe, xe], [Z_UNDER, 42.2], color='k', lw=0.8)
        a.plot([xe, xe + 14], [Z_UNDER, Z_UNDER], color='k', lw=0.8)
        a.set_xlim(-6, 16); a.set_ylim(36.0, 42.2); a.set_aspect('equal'); a.grid(alpha=.2)
        a.set_title(f'{case}: carriage end face {xe:+.0f} mm from the base end. Felt drawn free; its bottom is '
                    f'z {fz0:.1f}', fontsize=9)
        a.tick_params(labelsize=FS); a.set_ylabel('z [mm]', fontsize=FS)
        a.text(xe + 6.5, 41.4, 'carriage-top underside z 40.5', fontsize=6)
    note(axs[0], (edge - CLAMP_CHAMFER_L / 2, z_top - 0.2), f'45 degree chamfer on the clamp edge (x {edge:.1f}):\n'
         f'{z_top - z_low:.2f} high over {CLAMP_CHAMFER_L:.1f} mm, so the felt slides up', (10.0, 36.6))
    axs[-1].set_xlabel('x from the base end [mm] (y = 70 mm)', fontsize=FS)
    fig.suptitle('Felt over the strip ramp and the printed strip clamp at the end of travel (sketch, 2026-12-08)',
                 fontsize=11)
    fig.tight_layout(rect=(0, 0, 1, 0.96)); fig.savefig(out, dpi=130); plt.close(fig)
    return round(edge, 2), round(z_top - z_low, 2)
