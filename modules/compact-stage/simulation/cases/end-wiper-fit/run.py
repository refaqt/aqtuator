"""Builds the brass scraper and the felt wiper in memory, runs the fit checks and draws the sketches.
Run from the repository root:
    python modules/compact-stage/simulation/cases/end-wiper-fit/run.py
"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.abspath(os.path.join(HERE, '..', '..', 'results', 'end-wiper-fit'))
os.makedirs(OUT, exist_ok=True)

import checks  # noqa: E402
import figs    # noqa: E402

S = figs.build()
values, failures = checks.run(S['top2'])
edge, step = figs.fig_end(S, os.path.join(OUT, 'end_of_travel.png'))
values['clamp edge facing the middle at y = 70 mm: x from the base end [mm]'] = edge
values['clamp edge height above the strip, taken away by the chamfer [mm]'] = step
with open(os.path.join(OUT, 'fit_checks.json'), 'w', encoding='utf-8') as f:
    json.dump(values, f, indent=1, ensure_ascii=False)
for k, v in values.items():
    print(f'{k}: {v}')

figs.fig_sections(S, os.path.join(OUT, 'side_sections.png'))
figs.fig_bottom(os.path.join(OUT, 'bottom_view.png'))
print('figures written to', OUT)

if failures:
    print('FAILED:', *failures, sep='\n  ')
    sys.exit(1)
print('all fit checks pass')
