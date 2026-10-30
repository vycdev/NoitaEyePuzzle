"""Standalone future reconstruction; all writes in a fresh owned generated folder.

Does not overwrite original clocks, freeze, pilot, main or reconstruction receipts.
No retained bulk traces/packets are needed: reauthenticate393 and reexport, then
recompute every canonical scientific product from frozen task-owned code.
"""
import argparse
import json
import time

import audit as A
from inputs import blob, dump, export
from reporting import report
from tiny_oracle import analyze
from construction import menu


def pilot_products(out):
    A.fresh(out)
    pairs = export(out)
    selected = []
    for language in ('en', 'fi'):
        selected.extend([p for p in pairs if p['original']['language'] == language][:2])
    stats, _ = A.audit_pairs(out, selected)
    s, g, laws = analyze(menu()[1])
    for name, value in [('pilot_oracle_summary.json', s), ('pilot_oracle_graph.json', g), ('pilot_oracle_laws.json', laws)]:
        dump(out/name, value)
    summary = {'pairs': stats, 'oracles': [s]}
    dump(out/'summary.json', summary)
    (out/'report.md').write_text(report(summary))
    A.manifest(out, ['pairs.jsonl', 'input.json', 'jobs.json', 'traces.jsonl', 'pair_receipts.json', 'measurement_seal.json',
                     'summary.json', 'report.md', 'pilot_oracle_summary.json', 'pilot_oracle_graph.json', 'pilot_oracle_laws.json'])


def run(tag, artificial_only=False, reference=None):
    assert tag and all(c.isalnum() or c == '_' for c in tag)
    A.verify_freeze()
    started = time.monotonic()
    out = A.GENERATED/('reconstruct_'+tag)
    A.fresh(out)
    phases = ['artificial'] if artificial_only else ['main', 'artificial', 'pilot']
    expected = None if reference else json.loads((A.ROOT/'PRODUCT_PINS.json').read_text())
    receipts = {}
    for phase in phases:
        dest = out/phase
        if phase == 'main':
            A.build_historical(dest)
        elif phase == 'artificial':
            A.build_artificial(dest)
        else:
            pilot_products(dest)
        if reference:
            assert artificial_only, 'reference option is a pre-pilot artificial-only rehearsal'
            receipts[phase] = A.compare_outputs(dest, A.GENERATED/reference)
        else:
            actual = A.check_manifest(dest)
            A.equal(expected[phase], actual, 'committed scientific product pins: '+phase)
            receipts[phase] = {'files': len(actual), 'byte_differences': 0}
    dump(out/'RECONSTRUCTION.json', {'checks': receipts, 'seconds': time.monotonic()-started,
                                     'frozen_code_verified': True, 'retained_generated_inputs_required': False,
                                     'original_receipts_unchanged': True})
    print(json.dumps({'output': str(out), 'checks': receipts, 'seconds': time.monotonic()-started}), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('tag')
    p.add_argument('--artificial-only', action='store_true')
    p.add_argument('--reference')
    a = p.parse_args()
    run(a.tag, a.artificial_only, a.reference)
