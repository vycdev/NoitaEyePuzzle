"""Future standalone empty reconstruction, independent of the live-run deadline."""
import os
for v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[v] = '1'
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path
sys.set_int_max_str_digits(0)
import engine as E
import oracle as O
import run
import specs as S


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--output', required=True)
    a = p.parse_args()
    root = Path(__file__).resolve().parent
    dst = Path(a.output).resolve()
    assert dst.is_relative_to(root/'generated'), 'output must be owned ignored storage'
    dst.mkdir(parents=True, exist_ok=False)
    run.checkfreeze()
    start = time.monotonic()
    primary = E.finite_study(S.finite(), dst/'primary')
    independent = E.finite_study(S.finite(), dst/'independent', True)
    assert E.canonical(primary) == E.canonical(independent)
    assert E.canonical(E.compact(primary)) == (root/'CENSUS.json').read_bytes()
    panel = E.panel_study(S.panel(), dst/'N83')
    body_checks = 0
    for c in panel['panels']:
        spec = next(s for s in S.panel() if s['name'] == c['name'])
        for placement in c['placements']:
            for source, row, stat in zip(spec['S'], placement['base'], placement['body_bounds']):
                other = O.independent_bound(tuple(source), tuple(row), spec['M'])
                assert {k: v for k, v in stat.items() if k != 'states'} == other
                body_checks += 1
    assert E.canonical(E.compact(panel)) == (root/'N83_PANEL.json').read_bytes()
    report = E.report(primary, panel)
    assert report.encode() == (root/'NUMERICAL_REPORT.md').read_bytes()
    assert E.canonical(run.controls()) == (root/'CONTROLS.json').read_bytes()
    E.write(dst/'CENSUS.json', primary)
    E.write(dst/'N83_PANEL.json', panel)
    (dst/'NUMERICAL_REPORT.md').write_text(report)
    receipt = dict(status='PASS', seconds=time.monotonic()-start,
        full_law_rational_equality=True, canonical_JSON_equal=True,
        independent_finite_solver=True, independent_N83_body_checks=body_checks,
        frozen_solver_pins_verified=True, no_saved_bulk_input_consumed=True,
        census_sha256=hashlib.sha256(E.canonical(primary)).hexdigest(),
        N83_panel_sha256=hashlib.sha256(E.canonical(panel)).hexdigest())
    E.write(dst/'RECEIPT.json', receipt)
    print(json.dumps(receipt, sort_keys=True))


if __name__ == '__main__':
    main()
