"""Read-only final cross-check from the recorded totals. No search."""
from collections import Counter
import csv
import hashlib
from itertools import combinations
import json
from pathlib import Path


def load(path):
    return json.loads(Path(path).read_text())


out = Path('results/work/W824')
checks = load(out/'checks.json')
scan = load(out/'sweep.json')
old = load('results/work/W802/orbit.json')
for path, digest in checks['inputs'].items():
    assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest

# Recount by explicitly comparing lengths of every pair of distinct prefixes.
rows = {}
with open('data/derived/trigrams.csv') as source:
    for row in csv.DictReader(source):
        seq = rows.setdefault(row['message'],[])
        assert len(seq)==int(row['index'])
        seq.append(int(row['digits_base5'],5))
den = []
for k,f in enumerate((1,3)):
    nodes = {tuple(seq[f:f+n]) for seq in rows.values() for n in range(1,49)}
    pairs = sum(len(a)!=len(b) for a,b in combinations(nodes,2))
    widths = Counter(map(len,nodes))
    assert checks['shape'][k] == dict(nodes=len(nodes),pairs=pairs,widths=[widths[n] for n in range(1,49)])
    den.append(pairs)
assert den==[50918,56134]

# Independent interval audit. The final right edge is two short of 2^31.
full = scan['combined']
new = scan['remainder']
limit = 2**31-2
step = 2**22
assert 0<scan['seconds']<3600
assert checks['order']==full['states']==limit
assert new['blocks']==150 and full['blocks']==512
end = 0
for block in old['parts']:
    assert block['start']==end and block['n']==step
    end+=block['n']
assert end==old['covered']==1518338048 and checks['seam_matched']
assert new['states']==limit-end==149*step+(step-2)
assert new['physical_per_route']>=150*153
assert full['physical_per_route']==sum(p['physical'] for p in old['parts'])+new['physical_per_route']
assert new['scores']==8*new['states'] and full['scores']==8*limit
for j in range(8):
    n = total = squares = weighted = hits = 0
    peak = -1
    for part in old['parts']+[new]:
        size,s,q,w,x,h = part['stats'][j]
        assert size==part.get('n',new['states'])
        # Remove one occurrence of the stated maximum. Each residual
        # count is integral between 0 and x. Convexity bounds its moments.
        a,r = divmod(s-x,size-1)
        b,u = divmod(s-x,x)
        assert s%2==q%2 and (size-1-r)*a*a+r*(a+1)**2 <= q-x*x <= b*x*x+u*u
        assert (h>0)==(x>=(den[j%2]+49)//50)
        n+=size
        total+=s
        squares+=q
        weighted=(weighted+w)%(2**64)
        peak=max(peak,x)
        hits+=h
    assert [n,total,squares,weighted,peak,hits]==full['stats'][j]
assert full['crossings']==sum(row[5] for row in full['stats'])
assert len(checks['practice'])==4
for group in checks['practice'].values():
    assert sum(group['cells'])==sum(group['denominators'].values())==128
    assert group['denominators']=={str(d):sum(group['cells'][k::2]) for k,d in enumerate(den)}
for kind,comp in checks['comparisons'].items():
    barred = sum(len(v) for tag,v in checks['barred_at_zero'].items() if tag.startswith(kind))
    assert comp['scores']==(64-barred)*2**18
    assert comp['states']==8*2**18 and comp['crossings']==sum(row[5] for row in comp['stats'])
powered = min(g['true'] for g in checks['practice'].values())>=122
assert powered==scan['sensitive']
assert scan['verdict']==('NOTHING' if powered and not full['crossings'] else 'UNCLEAR')

warm = load(out/'warmup.json')
for group in warm['counts'].values():
    n = group['groups']
    assert group['draws']==32*n
    for kind in ('miss','menu_miss'):
        mixed, all_miss = group[kind+'_mixed'],group[kind+'_all']
        assert mixed+all_miss<=n and mixed<=group[kind]-32*all_miss<=31*mixed
    assert group['menu_miss']<=group['miss']
    if warm['complete']:
        assert n==2048
att = load(out/'attribution.json')
for lang,counts in att['counts'].items():
    expected = warm['counts'][lang]
    for key in ('groups','miss','miss_mixed','miss_all','redraws'):
        assert counts[key]==expected[key]
    assert sum(counts[k] for k in ('exact','same','accidental','miss'))==expected['draws']
    assert expected['groups']<=counts['python_checks']<=expected['groups']+counts['miss']
sizes = [(out/f).stat().st_size for f in ('checks.json','sweep.json','warmup.json','attribution.json')]
assert max(sizes)<2**20 and sum(sizes)<5*2**20
print('Verified',full['states'],'states,',full['scores'],'scores,',full['crossings'],
      'crossings.',scan['verdict'],'Result bytes',sizes)
