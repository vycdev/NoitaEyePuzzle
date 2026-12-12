"""Between-panel composition and margin-only resolution, fixed held support."""
from replay import *
from itertools import combinations

def decomposition(rr,d):
    t=defaultdict(list)
    for j,a,w in rr:
        for i in range(len(w)-2):
            t[w[i+1]].append((j-6,int(w[i]//(25,5,1)[d]%5==0),int(w[i+2]//5%5==0)))
    pooled=[F(0)]*3
    one=[F(0)]*3
    local=[F(0)]*3
    placements=Counter({0:1})
    limits=[F(1)]*2
    strata=[]
    for m,rows in t.items():
        n=len(rows)
        x=sum(a for j,a,b in rows)
        y=sum(b for j,a,b in rows)
        if x in (0,n) or y in (0,n): continue
        strata.append([m,n,x,y])
        A=F(x,n)
        B=F(y,n)
        for j,a,b in rows:
            pooled[j]+=(a-A)*(b-B)
            one[j]+=a*(b-B)
            others=[u for k,u,v in rows if k==j]
            local[j]+=(a-F(sum(others),len(others)))*b
        for l,h in enumerate((max(0,x+y-n),min(x,y))):
            limits[l]*=F(math.comb(y,h)*math.comb(n-y,x-h),math.comb(n,x))
        new=Counter()
        for choice in combinations(range(n),x):
            jnt=sum(rows[i][2] for i in choice)
            for k,v in placements.items(): new[k+jnt]+=v
        placements=new
    assert sum(one)==sum(pooled)
    assert limits==[F(placements[h],sum(placements.values())) for h in (min(placements),max(placements))]
    assert abs(float(sum(pooled))-tables(rr,d)[0]['r'])<EPS
    for i,v in enumerate(local):
        assert abs(float(v)-tables([r for r in rr if r[0]==6+i],d)[0]['r'])<EPS
    return dict(strata=sorted(strata),local=list(map(str,local)),pooled=list(map(str,pooled)),
                one=list(map(str,one)),between=str(sum(pooled)-sum(local)),limits=list(map(str,limits)))

if __name__=='__main__':
    start=time.monotonic()
    held=source()[-7:]
    choices=[[(j,a,u) for u in each(w)] for j,a,w in held]
    rows=[]
    for d in range(3):
        states=Counter(json.dumps(decomposition(rr,d)) for rr in product(*choices))
        rows.append([[json.loads(s),v] for s,v in states.items()])
    ans=dict(rows=rows,seconds=time.monotonic()-start)
    print(rows)
    (OUT/'pooling.json').write_text(json.dumps(ans)+'\n')
