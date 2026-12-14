import json
from collections import defaultdict
eye = json.load(open('eye_out.json'))
print('MAIN', len(eye), sum(r['status'] == 'EXCLUDED' for r in eye), 'nodes', sum(r['nodes'] for r in eye),
      'closed', sum(r['closed'] for r in eye), 'certs ok', all(r['cert']['kraft_complete'] for r in eye))
by = defaultdict(list)
for r in eye:
    by[r['arm']].append(r)
print('| Arm | runs | EXCLUDED | max nodes | max depth | certificates replayed |')
for a, v in by.items():
    print(f"| {a} | {len(v)} | {sum(x['status']=='EXCLUDED' for x in v)} | {max(x['nodes'] for x in v):,} | "
          f"{max(x['maxdepth'] for x in v)} | {sum(x['cert']['closed'] for x in v):,} |")
try:
    lo = json.load(open('eye_long_out.json'))
except Exception:
    lo = None
if lo:
    per = lo['periods'] if isinstance(lo, dict) else lo
    byp = defaultdict(list)
    for r in per:
        byp[r['arm']].append(r)
    print('| Period | clock cells run | EXCLUDED | other | max nodes | max depth | certificates replayed |')
    for a, v in byp.items():
        run = [x for x in v if 'nodes' in x]
        print(f"| {a[1:]} | {len(run)} | {sum(x['status']=='EXCLUDED' for x in v)} | "
              f"{', '.join(sorted(set(x['status'] for x in v if x['status']!='EXCLUDED'))) or '-'} | "
              f"{max([x['nodes'] for x in run] or [0]):,} | {max([x['maxdepth'] for x in run] or [0])} | "
              f"{sum(x.get('cert',{}).get('closed',0) for x in run):,} |")
    if isinstance(lo, dict):
        for r in lo['free']:
            print('FREE', r)
