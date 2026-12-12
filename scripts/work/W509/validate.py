"""Recompute planted grades from pair equalities and audit final receipts."""
from power import fixture
from exact import independent_pools, literal
from linked import A,B,T,PAIRS,OUT,rng,shuffled,load
from itertools import product,combinations
from collections import Counter,defaultdict
import time, json, ast, sys

def edges(a,t,reset):
    w=a+t
    n=len(a)
    out=set()
    for i,j in combinations(range(len(w)),2):
        if w[i]!=w[j]: continue
        if reset and i<n<=j: span=w[i:n]+w[n:j]  # remove the title's contribution
        else: span=w[i:j]
        distance=span.count(w[i])
        if reset and i<n<=j: distance-=a.count(w[i])
        if distance%2==0: out.add((i,j))
    return frozenset(out)

def lookup(menus):
    d=defaultdict(list)
    for i,pairs in enumerate(menus):
        for a,t in pairs:
            n=len(a)
            for reset in (False,True):
                e=edges(a,t,reset)
                j=len({k for h,k in e if h<n<=k})
                if j>=4: d[n,e].append((i,j))
    return d

def projection(b,table):
    per=defaultdict(Counter)
    for p,g in enumerate(b):
        for n in (12,14):
            for x,next_cut in ((1,25),(25,51)):
                for y in (x+n,next_cut):
                    key=n,literal(g[x:x+n]+g[y:y+15])
                    for r,m in table.get(key,()):
                        per[r][p]=max(per[r][p],m)
    return {i:(len(v),sum(v.values())) for i,v in per.items()}

def run():
    start=time.monotonic()
    pool=independent_pools()
    b,_,_=load()
    sizes=list(map(len,b))
    menus=[]
    for i in range(999):
        r=rng('K',i)
        s,w,t=[r.choice(pool[u]) for u in (A,B,T)]
        menus.append([(s,t),(w,t)])
    primary=lookup([PAIRS])
    null=lookup(menus)
    records=[]
    for h,(a,reset,x,gap) in enumerate(product((A,B),(False,True),(1,25),(False,True))):
        y=(25 if x==1 else 51) if gap else x+len(a)
        for j in range(24):
            case=h*24+j
            for arm,wire in enumerate(fixture(rng('power',case),sizes,a,reset,x,y)):
                assert all(v[0]==66 and len(v)==n and all(i!=j for i,j in zip(v,v[1:]))
                           for v,n in zip(wire,sizes))
                s=projection(wire,primary).get(0,(0,0))
                row=[case,arm,*s]
                if s[0]>=2:
                    k=sum(z>=s for z in projection(wire,null).values())
                    packet=shuffled(wire,rng(f'powerN-{case}',998))
                    q=projection(packet,primary).get(0,(0,0))
                    row.extend([int(q>=s),k])
                records.append(row)
    result={'observed':dict(Counter(str(row[1:]) for row in records)),
            'seconds':time.monotonic()-start}
    print(result)
    (OUT/'validate.json').write_text(json.dumps({**result,'rows':records})+'\n')

def verify():
    rows=json.loads((OUT/'power.json').read_text())['rows']
    checks=json.loads((OUT/'validate.json').read_text())['rows']
    assert len(rows)==len(checks)==1152
    calls=[[0,0,0] for i in range(16)]
    for row,test in zip(rows,checks):
        assert row[:4]==test[:4]
        if len(row)>4:
            assert row[5]==test[5] and row[4]>=test[4]
            p,q=sorted((row[4]+1,row[5]+1))
            if p<=25 and q<=50: calls[row[0]//24][row[1]]+=1
    print(calls)
    assert all(v>=18 and w<=2 and z<=2 for v,w,z in calls)
    chance=json.loads((OUT/'chance.json').read_text())
    for arm in ('N','K','permute'):
        h={ast.literal_eval(k):v for k,v in chance[arm]['hist'].items()}
        assert sum(h.values())==999
        assert [(1+sum(v for k,v in h.items() if k[j]>=1))/1000 for j in range(2)]==chance[arm]['p']
    sizes=[p.stat().st_size for p in OUT.iterdir()]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(len(sizes),max(sizes),sum(sizes))

if __name__=='__main__':
    if '--verify' in sys.argv: verify()
    else: run()
