import json, statistics
from collections import defaultdict
rows = json.load(open('out/opening_test.json'))['rows']
s2 = json.load(open('out/stage2.json'))
tab = defaultdict(lambda: [0, 0, []])
for r in rows:
    fam = r['entry'].split(':')[0]
    k = (fam, r['read']); tab[k][0] += 1
    if r['opening_pass']: tab[k][1] += 1
    else: tab[k][2].append(r['first_disagree'][0])
out = []
for (fam, read), (n, p, fd) in sorted(tab.items(), key=lambda z: (int(z[0][0][1:]), z[0][1])):
    line = dict(entry=fam, read=read, settings=n, pass_=p, fail_at_c1=sum(1 for x in fd if x == 1),
                median_first_disagree=(statistics.median(fd) if fd else None))
    out.append(line); print(line)
res = s2['results']
full = [r for r in res if r['full']]
summary = dict(family_table=out, settings=len(rows), survivors=len(res), decodable=len(full),
    reencrypt_ok=sum(1 for r in res if r['reencrypt']), distinct_stream_sets=len(s2['aliases']),
    min_distinct=min(min(r['distinct']) for r in full), max_ioc=max(max(r['ioc']) for r in full),
    flagged=s2['flagged'], extension_max=max(r['ext'] for r in res), null_ext_hist=s2['null_ext_hist'], null_q99=s2['null_q99'],
    survivors_list=sorted(r['setting'] for r in res))
json.dump(summary, open('out/summary.json', 'w'), indent=0)
print({k: v for k, v in summary.items() if k not in ('family_table', 'survivors_list')})
