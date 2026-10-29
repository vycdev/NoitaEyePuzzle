#!/usr/bin/env python3
"""Reconstruct sealed models and reaggregate without repeating timed searches."""
import datetime, hashlib, json, os
from pathlib import Path
from ortools.sat.python import cp_model
from model235 import HERE, SRC
from cp275 import build
from sat235 import Encoder
from aggregate275 import aggregate

g = HERE / 'generated'
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

seal = json.loads((HERE / 'SEAL275.json').read_text())
table = g / 'closed_case_table.json'
assert digest(table) == seal['closed_table_sha256']
rows = json.loads(table.read_text())
freeze = json.loads((HERE / 'FREEZE275.json').read_text())
assert len(rows) == 8
for name, sha in freeze['source_sha256'].items():
    assert digest(HERE / name) == sha, name
checks = []
for row in rows:
    case, backend = row['case'], row['backend']
    c = json.loads((SRC / f'generated/case_{case}.json').read_text())
    meta = row['receipt']['meta']
    if backend == 'cp':
        m, domains, idx, _ = build(c['key'], c['ciphertext'], [c['truth']])
        m.add_decision_strategy(idx, cp_model.CHOOSE_FIRST, cp_model.SELECT_MAX_VALUE)
        sha = hashlib.sha256(str(m.proto).encode()).hexdigest()
        path = g / f'{case}_cp.model'
    else:
        enc = Encoder(c['key'], c['ciphertext'], [c['truth']])
        domains = enc.dom
        sha = enc.export(g / f'{case}_sat.regenerated.cnf')['sha256']
        path = g / f'{case}_sat.cnf'
    assert sha == meta['sha256'] == digest(path), (case, backend)
    assert [len(d) for d in domains] == meta['domain_sizes'] == [225] * 6
    raw_path = g / f'{case}_{backend}.raw.json'
    if row['receipt']['status'] == 'COMPLETE':
        assert json.loads(raw_path.read_text()) == row['receipt']['raw']
    else:
        assert not raw_path.exists(), (case, backend, 'unexpected raw output')
    checks.append({'case': case, 'backend': backend, 'model_sha256': sha, 'domains': [225] * 6})

fresh = aggregate(rows, freeze['cases'])
recorded = json.loads((HERE / 'CENSUS275.json').read_text())['rows']
# Checker wall times need not be identical on repeated validation.
for a, b in zip(fresh, recorded):
    assert (a['case'], a['backend'], a['raw_status'], a['validation']['status']) == (
        b['case'], b['backend'], b['raw_status'], b['validation']['status'])
    assert a.get('discrepancy', False) == b.get('discrepancy', False)

out = {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
       'sealed_table_sha256': seal['closed_table_sha256'],
       'reconstructed_models': checks, 'independent_reaggregation': 'PASS'}
(HERE / 'FINAL_AUDIT275.json').write_text(json.dumps(out, indent=2, sort_keys=True) + '\n')
files = []
for root, dirs, names in os.walk(g):
    dirs.sort()
    for name in sorted(names):
        path = Path(root) / name
        if path.is_file():
            files.append({'path': str(path.relative_to(HERE)), 'bytes': path.stat().st_size, 'sha256': digest(path)})
(HERE / 'GENERATED_MANIFEST275.json').write_text(json.dumps({'utc': out['utc'], 'files': files}, indent=2, sort_keys=True) + '\n')
print('All eight sealed models reconstructed and statuses reaggregated.')
