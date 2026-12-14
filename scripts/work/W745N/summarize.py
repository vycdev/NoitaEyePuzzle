"""W745N: collect runs/*/result.json, apply the rule fixed in the note, write compact receipts.

Usage (inside WSL): python3 -B summarize.py <runs dir> <out dir>
"""
import csv, json, sys
from pathlib import Path

runs = Path(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
rows = []
for p in sorted(runs.glob('*/result.json')):
    r = json.loads(p.read_text())
    st = r['stage']
    h = st.get('history', {}); pr = st.get('pair', {}); pc = st.get('paircheck', {}); dc = st.get('decide', {})
    w = r.get('witness_summary', {})
    rows.append(dict(
        name=r['name'], kind=r['kind'], index=r['index'], seed=r.get('seed', 234899046 if r['kind'] != 'deal' else ''),
        turns=r['turns'], phases=r['ticks'], c0_equals_deal_tail=int(r['c0_equals_deal_tail']),
        outcome=r['outcome'], decided_at=r['decided_at'],
        independent_blocks=h.get('independent_blocks', ''), independent_starts=h.get('independent_starts', ''),
        shared_blocks=h.get('shared_blocks', ''), shared_starts=h.get('shared_starts', ''),
        pair_group_rejected=pr.get('group_rejected', ''), pair_single_rejected=pr.get('single_rejected', ''),
        pair_unresolved=pr.get('unresolved', ''), pair_intervals=pr.get('intervals', ''),
        confirmed=pc.get('confirmed', ''),
        decide_intervals_visited=dc.get('intervals_visited', ''), decide_starts_no=dc.get('starts_no', ''),
        decide_splits=dc.get('splits', ''),
        witness_block=' '.join(map(str, w.get('block', []))), witness_phase=w.get('phase', ''),
        witness_unique_pairs=w.get('unique', ''), witness_repeat_uses=w.get('repeat_count', ''),
        cpu_history=h.get('cpu', ''), cpu_pair=pr.get('cpu', ''), cpu_paircheck=pc.get('cpu', ''),
        cpu_decide=dc.get('cpu', ''), cpu_total=r['cpu_total']))
with (out / 'runs.csv').open('w', newline='') as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0]))
    wr.writeheader(); wr.writerows(rows)

eye = [r for r in rows if r['kind'] == 'eye'][0]
fam = {}
for kind in ('relabel', 'deal'):
    rs = [r for r in rows if r['kind'] == kind]
    res = [r for r in rs if r['outcome'] in ('FIT', 'NOFIT')]
    fits = sum(r['outcome'] == 'FIT' for r in res)
    d = dict(n=len(rs), resolved=len(res), fit=fits, nofit=len(res) - fits,
             unknown=len(rs) - len(res), unknown_names=[r['name'] for r in rs if r['outcome'] == 'UNKNOWN'],
             decided_at={k: sum(r['decided_at'] == k for r in rs) for k in sorted(set(r['decided_at'] for r in rs))},
             generic=bool(res) and 2 * fits >= len(res))
    # Descriptive: eye rank among nulls (number of nulls with value >= / <= eye), resolved or not where defined.
    for key in ('shared_starts', 'pair_unresolved'):
        vals = [r[key] for r in rs if r[key] != '']
        e = eye[key]
        d[key] = dict(eye=e, null_min=min(vals) if vals else None, null_max=max(vals) if vals else None,
                      null_sorted=sorted(vals), n_ge_eye=sum(v >= e for v in vals), n_le_eye=sum(v <= e for v in vals),
                      n_defined=len(vals))
    if kind == 'deal':
        for lab, cond in (('turns_ge_4484', lambda r: r['turns'] >= 4484), ('turns_lt_4484', lambda r: r['turns'] < 4484)):
            sub = [r for r in res if cond(r)]
            d[lab] = dict(resolved=len(sub), fit=sum(r['outcome'] == 'FIT' for r in sub))
    fam[kind] = d
if any(f['generic'] for f in fam.values()):
    verdict = 'NOTHING'
elif all(f['fit'] == 0 and f['resolved'] >= 19 for f in fam.values()):
    verdict = 'SIGNAL'
else:
    verdict = 'UNCLEAR'
summary = dict(eye=eye, families=fam, verdict=verdict,
               rank_p={k: (1 / (f['resolved'] + 1) if f['fit'] == 0 else None) for k, f in fam.items()},
               cpu_total_all=round(sum(r['cpu_total'] for r in rows), 1))
(out / 'summary.json').write_text(json.dumps(summary, indent=1) + '\n')
print(json.dumps({k: {kk: v for kk, v in f.items() if kk not in ('shared_starts', 'pair_unresolved')} for k, f in fam.items()}, indent=1))
print('verdict', verdict)
for k, f in fam.items():
    print(k, 'shared_starts', f['shared_starts']); print(k, 'pair_unresolved', f['pair_unresolved'])
