from common import OUT,TMP,eyes
from free import check
from itertools import product
from math import comb
import subprocess,json

def solve(rows,n,k):
    packet=' '.join(map(str,[n,k]+[z for r in rows for z in (len(r),*r)]))
    lines=subprocess.check_output([TMP/'closing'],input=packet,text=True).splitlines()
    def parse(s):return list(map(int,s.rstrip(',').split(',')))
    got=sorted([parse(t) for t in l.split()] for l in lines[:-1])
    end,total,nodes,count,hits,t,cap,*sizes=lines[-1].split()
    if not int(cap):assert int(total)==sum(comb(n,i) for i in range(1,k+1))
    assert len(got)==int(hits)
    assert all(check(rows,p) for p in got)
    return dict(types=got,sets=int(total),nodes=int(nodes),matched=int(count),
                seconds=float(t),cap=int(cap),bySize=list(map(int,sizes)))

for center in ([0,1,4,2,3],[0,1,2,4,3],[0,1,4,2]):
    rows=[center]*7+[[0,4,3],[1,5,2]]
    expected=[]
    for roles in product(range(3),repeat=6):
        if 1 not in roles or not 1<=roles.count(2)<=3:continue
        p=[[x for x,t in enumerate(roles) if t==r] for r in (1,2)]
        if check(rows,p):expected.append(p)
    assert sorted(expected)==solve(rows,6,3)['types']
rows,_=eyes()
out=solve(rows,83,6)
print(out)
if not out['cap']:
    for i in range(2):
        data=json.loads((OUT/f'asym{i}.json').read_text())['1']
        assert out['types']==data['types']
        assert all(out[k]==data['stats'][k] for k in ('matched','bySize'))
(OUT/'closing.json').write_text(json.dumps(out)+'\n')
