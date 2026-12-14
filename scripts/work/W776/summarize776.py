"""W776 receipts: parse run logs into compact JSON/CSV (no witnesses exist in any log)."""
import json, re, sys, glob
from pathlib import Path
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
runs = {}
for f in sorted(glob.glob('out/*.log')):
    name = Path(f).stem
    rows = open(f).read().splitlines()
    tot = next((r for r in rows if r.startswith('total ')), None)
    py = next((r for r in rows if r.startswith('python_replay')), None)
    blocks = [r.split() for r in rows if r.startswith('block ')]
    one = [r for r in rows if r.startswith('one ')]
    d = {'total': tot, 'python_replay': py, 'one': one}
    if blocks:
        d['blocks_with_survivors'] = sum(int(b[10]) > 0 for b in blocks)
        d['starts_surviving'] = sum(int(b[10]) for b in blocks)
        d['blocks_with_common_triple'] = sum(int(b[12]) > 0 for b in blocks)
    runs[name] = d
    if name.startswith('eye_') and blocks:
        with open(out / ('blocks_%s.csv' % name), 'w') as g:
            g.write('dir,step,lo,frame_id,lca_depth,shared_starts,surviving,max_common_triples,checker_mismatch\n')
            for b in blocks:
                g.write(','.join([b[1], b[2], b[3], b[4], b[6], b[8], b[10], b[12], b[14]]) + '\n')
(out / 'runs.json').write_text(json.dumps(runs, indent=1) + '\n')
print(json.dumps({k: (v['total'], v.get('blocks_with_common_triple')) for k, v in runs.items()}, indent=0))
