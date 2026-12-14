"""Cross-check compact W787 receipts, size limits and CPU totals. No raw inputs."""
from pathlib import Path
import hashlib
import json

root=Path('results/work/W787')
size={}
receipts={}
def load(name):
    if name not in receipts:
        raw=(root/(name+'.json')).read_bytes()
        assert len(raw)<2**20
        size[name]=len(raw)
        receipts[name]=json.loads(raw)
    return receipts[name]


def check_pair(a,b):
    x,y=load(a),load(b)
    if x.get('terminal'):
        assert a=='disjoint'
        earlier=x['terminal']
        assert set(earlier).isdisjoint(x['packets'])
        assert set(earlier)|set(x['packets'])==set(y['packets'])
        for tag,(seconds,hits) in earlier.items():
            assert seconds<=500 and hits==sum(map(sum,y['packets'][tag]['counts'].values()))==0
        for tag,v in x['packets'].items():
            assert v==y['packets'][tag]
    else:
        assert x['packets']==y['packets']
    assert x.get('tests')==y.get('tests')
    assert set(y['packets'])=={'eye',*(f'{p}{i}' for p in ['label','head'] for i in range(8))}
    print(a,b,'CPU seconds',round(x['cpu_s'],3),round(y['cpu_s'],3))
    return y['packets']


def zero_mask(n):
    digest=hashlib.sha256()
    block=bytes(1<<20)
    for _ in range(n//len(block)):
        digest.update(block)
    digest.update(block[:n%len(block)])
    return digest.hexdigest()


assert __debug__
controls=load('controls')['counts']
assert sum(controls[l+'_'+s] for l in ['EN','FI'] for s in ['fixed','free'])==48
assert controls['impossible_column']==controls['impossible_last']==48
main=check_pair('clauses','domains')
books=load('clauses')['books']
N=sum(v[1] for v in books.values())
for tag,p in main.items():
    assert not p['deletion_fail'] and len(p['cells'])==216
    for v in p['cells'].values():
        assert all(r[2:]==[0,0] for r in v[:4]) and v[4]==[0]*5
    for i in range(4):
        h=p['first_failure'][i//2][i%2]
        assert sum(h)==N*108
        assert max(j for j,c in enumerate(h) if c)==max(v[i][0] for v in p['cells'].values())
        assert sum(h[[24,20][i//2]:])==sum(v[i][1] for v in p['cells'].values())
print('side decisions',N*216*17,'pair menu',108*sum(v[1]**2 for v in books.values()))
m=check_pair('masks','tally')
for tag,p in m.items():
    assert len(p['cells'])==48 and min(v[0] for v in p['cells'].values())>0
for l in books:
    c=m['eye']['cells']
    print(l,'common setting bounds',
          [min(v[j]+c[k[:-1]+'4'][j] for k,v in c.items() if k.startswith(l) and k.endswith('1'))
           for j in [0,2]])
q=check_pair('forward','backward')
for tag,p in q.items():
    assert len(p['cells'])==48
    for k,v in p['cells'].items():
        assert sum(v)==books[k[:2]][1] and v[2]==0
print('edit filter passes',sum(v[1] for p in q.values() for v in p['cells'].values()))
w=check_pair('triples','interiors')
for tag,p in w.items():
    assert len(p)==24 and all(v==[0]*9 for v in p.values())
    for method in ('triples','interiors'):
        assert load(method)['full_rechecks'][tag]==0
print('placements',sum(load('triples')['windows'])*sum(load('triples')['starts'].values())*6)
digest=zero_mask(8*N*216)
for a,b in [('depths','repeats'),('disjoint','condition')]:
    for tag,p in check_pair(a,b).items():
        assert p['sha']==digest
        assert len(p['counts'])==4 and all(v==[0]*64 for v in p['counts'].values())
orig=load('forks')['cells']
assert len(orig)==1728
for prefix in ['returns_','returns_two_']:
    for lang in books:
        cells=load(prefix+lang)['cells']
        assert len(cells)==864
        for key,(med,hits) in cells.items():
            assert len(med)==len(hits)==64 and all(0<=v<=2000 for v in hits)
            assert all(2<=v<=80 for v in med)
            if prefix=='returns_':
                assert [med[3],hits[3]]==[2*orig[key][0],orig[key][1]]
        print(prefix,lang,'pooled within four, by edit length, m=3',
              [round(sum(v[1][3] for k,v in cells.items() if k.endswith(str(i)))/4320,3)
               for i in range(1,5)])
common=sum(load(f)['cpu_s'] for f in ['controls','forks'])
common+=sum(load(f)['cpu_s_cumulative'] for f in ['returns_FI','returns_two_FI'])
for path in ['clauses masks forward triples depths disjoint',
             'domains tally backward interiors repeats condition']:
    total=common+sum(load(f)['cpu_s'] for f in path.split())
    print(path,'CPU seconds including shared controls',round(total,3))
    assert total<1500
assert sum(size.values())<5*2**20
print('PASS',len(size),'result files, total',sum(size.values()),'largest',max(size.values()))
