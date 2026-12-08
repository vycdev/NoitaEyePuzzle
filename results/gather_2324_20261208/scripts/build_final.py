#!/usr/bin/env python3
"""Step 2324 stage 7: build docket_final.tsv (43 rows, 12 columns, status_after)."""
import csv, os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
AFTER = os.path.join(ROOT, 'results', 'gather_2322_20261208', 'docket_after.tsv')
APPLY = os.path.join(ROOT, 'results', 'gather_2324_20261208', 'apply.tsv')
OUT = os.path.join(ROOT, 'results', 'gather_2324_20261208', 'docket_final.tsv')
S = " (2320's receipt, applied at 2324)"

COST = {
    'I2237-9': '20\u201330 min plus a shuffled-label null' + S,
    'I2251-4': '~20 min' + S,
    'I2237-4': '20\u201330 min, bookkeeping' + S,
    'I2281-1': '45 min, published positions and counts only' + S,
    'I2290-10': '1 h' + S,
    'I2251-2': '~30 min' + S,
    'I2248-1': '~20\u201330 min, no key fitting, published text only' + S,
    'I2240-16': '30 min, linear' + S,
    'I2247-8': '30 min, no naming' + S,
    'I2274-19': '45 min, positions only, deferred' + S,
    'I2274-18': '45 min, positions only' + S,
    'I2294-2': '10 min (ledger only); cost unresolved: its own note prints no figure',
    'I2277-10': '30 min (docket only); cost unresolved: its own note prints no figure',
}
STATUS = {
    'I2237-10': ('struck at 2237: a pooling audit of our own record, not a test of the eyes; '
                 'kept for numbering, do not run'),
    'I2244-17': ('struck at 2244: an audit of how the record states fact 11, predicting a wording '
                 'correction rather than anything about the glyphs; kept for numbering, do not run'),
    'F2229-17': 'ledger fact, not an idea; pointer GATHER_2229.md:289',
    'F2288-26': 'ledger fact, not an idea; pointer GATHER_2288.md:271 (fact table)',
}

def main():
    rows = list(csv.DictReader(open(AFTER, encoding='utf-8'), delimiter='\t'))
    assert len(rows) == 43, len(rows)
    apply = {r['id']: r for r in csv.DictReader(open(APPLY, encoding='utf-8'), delimiter='\t')}
    cols = ['no', 'canonical_id', 'other_ids', 'question', 'statistic_and_null', 'inputs',
            'cost', 'cost_owner', 'settles', 'status', 'status_after', 'source']
    out = []
    for r in rows:
        rid = r['canonical_id']
        cost = COST.get(rid, r['cost'])
        if rid in COST:
            assert apply[rid]['target_cell'] == cost, rid
        st_after = STATUS.get(rid, r['status'])
        out.append([r['no'], rid, r['other_ids'], r['question'], r['statistic_and_null'],
                    r['inputs'], cost, r['cost_owner'], r['settles'], r['status'], st_after,
                    r['source']])
    with open(OUT, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        w.writerow(cols)
        w.writerows(out)
    print('wrote', len(out), 'rows', len(cols), 'cols')

if __name__ == '__main__':
    main()
