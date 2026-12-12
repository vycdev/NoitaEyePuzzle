"""Small independent receipt audit. Run after the W502 experiments."""
from pathlib import Path
import csv
import json
from collections import Counter,defaultdict
from itertools import combinations

root=Path(__file__).resolve().parents[3]
out=root/'results/work/W502'
def read(name):
    return json.loads((out/(name+'.json')).read_text())

# Do not rely on preprocessing or run boundaries from the scoring programs.
names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
rows=[[] for _ in names]
with (root/'data/derived/trigrams.csv').open() as f:
    for row in csv.DictReader(f):
        if int(row['index']):
            rows[names.index(row['message'])].append(int(row['digits_base5'],5))
free=[set(range(24,len(r))) for r in rows]
atlas=json.loads((root/'results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
for a in atlas['rows']:
    for p,(i,j) in zip(a['bodies'],a['coordinates']):
        idx=(int(p[1])-1)*2+int(p[0]=='W')
        free[idx].difference_update(range(i,j))
p=read('primary')
assert len(atlas['rows'])==18
assert free==[{k for a,b in spans for k in range(a,b)} for spans in p['runs']]
for name,mask in [('main',free),('suffix',[set(range(24,len(r))) for r in rows]),
                  ('full',[set(range(len(r))) for r in rows])]:
    inventory=defaultdict(set)
    positions=defaultdict(list)
    for j,r in enumerate(rows):
        for i in sorted(mask[j]):
            if i+1 in mask[j]:
                w=tuple(r[i:i+2])
                inventory[w].add(j)
                positions[w].append((j,i))
    splits=read('splits')[name]
    assert dict(splits['support'])==Counter(map(len,inventory.values()))
    assert {tuple(w):[tuple(t) for t in loc] for w,loc in splits['edges']}=={
        w:positions[w] for w,s in inventory.items() if len(s)>1}
    assert sorted(tuple(r[0]) for r in splits['splits'])==list(combinations(range(9),3))
    for hold,s,u,d,bound,eligible in splits['splits']:
        assert bound==sum(j in hold for w,loc in positions.items()
                          if len(inventory[w]-set(hold))>1 for j,i in loc)
        assert s<=bound and d<=eligible and d<=u<=s
    if name=='full': continue
    for side in [0,1]:
        info=read('coverage')[name+str(side)]
        for t,(j,i) in info['forced'].items():
            assert i in mask[j] and rows[j][i]==int(t)
            for k in (i-1,i):
                if {k,k+1}<=mask[j]:
                    panels=inventory[tuple(rows[j][k:k+2])]
                    assert len({j>=6 if side else j for j in panels})==1
        assert set(map(int,info['forced']))=={rows[j][i] for j,f in enumerate(mask) for i in f}
        for score,opt in enumerate(info['opt']):
            occupied=set()
            count=0
            for w,occ in opt['witness']:
                assert len({j>=6 if side else j for j,i in occ})>=2
                for j,i in occ:
                    assert rows[j][i:i+len(w)]==w
                    for k in range(i,i+len(w)):
                        assert k in mask[j] and (j,k) not in occupied
                        occupied.add((j,k))
                    count+=[len(w),len(w)-1,len(w)*(j>=6)][score]
            assert count==opt['value']

def verify(rec):
    a,b=sorted(rec['p'])
    assert sorted(rec['holm'])==[min(1,2*a),min(1,max(b,2*a))]
    uses=[v[8:] for v in rec['trace']]
    for k,v in enumerate(rec['trace']):
        assert len(v)==11 and sum(t>0 for t in v[2:8])>=2 and max(v[:2])<83+k
    assert rec['obs']==[sum(map(sum,uses)),sum(any(v) for v in uses),
                        sum(sum(bool(t) for t in v)>=2 for v in uses)]
    assert rec['call']==(a<=.025 and b<=.05 and rec['obs'][2]>=3)
    if 'hist' in rec:
        for i,law in enumerate(['N','R']):
            h=rec['hist'][law]
            assert all(sum(dict(x).values())==999 for x in h)
            assert rec['p'][i]==(1000-sum(n for t,n in h[0] if t<rec['obs'][0]))/1000

verify(p['eye'])
for arm in ['pos','neg','pre1','pre2','pre3','pre4','local4','margin3','margin4','margin0']:
    if arm.startswith('margin'): group=read('margins')[arm]
    elif arm in ('pos','neg'): group=[v for v in read('controls') if v['name'].startswith(arm)]
    else: group=read(arm)['records']
    assert len(group)==24
    for rec in group: verify(rec)
    print(arm,'significant',sum(max(v['holm'])<=.05 for v in group),
          'D>=3',sum(v['obs'][2]>=3 for v in group),
          'calls',sum(v['call'] for v in group),
          'mean S',sum(v['obs'][0] for v in group)/24,
          'learned',sum(v.get('learned',v.get('true_learned',0)) for v in group),
          'transfer',sum(v.get('transferred',v.get('true_d',0)) for v in group))
rare=read('rare')
assert len(rare['controls'])==48
for arm in ['pos','neg']:
    assert rare[arm]==sum(max(rec['p'])<=.05/24 for rec in rare['controls'] if rec['name'].startswith(arm))
# Make candidate pairs directly from the CSV with no lookup bins.
found={}
for j,k in combinations(range(9),2):
    hits=[]
    for a in sorted(free[j]):
        if a+1 not in free[j]: continue
        for b in sorted(free[k]):
            if b+1 not in free[k]: continue
            x,y=rows[j][a:a+2],rows[k][b:b+2]
            if sorted(x)==sorted(y): hits.append((a,b,x==y))
    if hits: found[j,k]=hits
assert found=={tuple(p):sorted(map(tuple,t)) for p,t in rare['matches']}
def packing(hits):
    for n in range(len(hits),-1,-1):
        for subset in combinations(hits,n):
            if all(len({t[k]+offset for t in subset for offset in range(2)})==2*n for k in (0,1)):
                return n
scores=[]
for rev in [False,True]:
    for diff in [False,True]:
        vals={(j,k):packing([t for t in hits if (rev or t[2]) and (not diff or t[0]!=t[1])])
              for (j,k),hits in found.items()}
        scores.extend([sum(vals.values()),sum(v for (j,k),v in vals.items() if j<6<=k)])
assert scores==rare['obs']
tails=[]
for law in 'NRF':
    assert sum(n for v,n in rare[law])==999
    tails.extend((1000-sum(n for v,n in rare[law] if v[j]<t))/1000 for j,t in enumerate(scores))
assert tails==rare['p']
for i,pv in enumerate(tails):
    assert rare['holm'][i]==min(1,max(x*sum(y>=x for y in tails) for x in tails if x<=pv))

files=list(out.glob('*.json'))
assert all(f.stat().st_size<2**20 for f in files)
total=sum(f.stat().st_size for f in files)
assert total<5*2**20
print('OK',len(files),'receipts',total,'bytes')
