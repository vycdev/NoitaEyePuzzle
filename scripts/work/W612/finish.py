"""Find a small physical exception witness among low-slack pieces.
The parent enforces an independent wall cap on each numerical proposal.
"""
from exempt import *
import subprocess
from scipy.optimize import milp,LinearConstraint,Bounds
star=json.loads((OUT/'star.json').read_text())
target=star['lb']
def menu(limit):
    rows=[tuple(map(int,l.split())) for l in bulk.read_text().splitlines()]
    prices={(j,x,tuple(s)):p for (j,x,s),p in star['prices']}
    neighbors=[[] for _ in range(83)]
    for j,g in enumerate(groups):
        for x in set(ranks[i] for i in g):
            ns={y for i in inc[j] if x in pairs[i] for y in pairs[i] if y!=x}
            if ns:neighbors[x].append((j,ns))
    def slack(r):
        score=sum(star['y'][x] for x in r)
        for x in r:
            for j,adj in neighbors[x]:
                s=tuple(sorted(adj.intersection(r)))
                if s:score-=prices[j,x,s]
        return score
    ix=[i for z,i in star['support']]
    if limit:
        ix+=sorted(set(range(len(rows)))-set(ix),key=lambda i:(slack(rows[i]),i))[:limit]
    return [rows[i] for i in ix]

def fit(limit):
    rows=menu(limit)
    n=len(rows)
    data=[{i:1 for i,r in enumerate(rows) if x in r} for x in range(83)]
    for (a,b),(x,y) in zip(edges,pairs):
        if x==y:continue
        row={i:-1 for i,r in enumerate(rows) if x in r and y in r}
        row[n+a]=row[n+b]=-1
        data.append(row)
    mat=sparse(data,n+len(loc))
    c=np.r_[np.zeros(n),np.ones(len(loc))]
    high=np.r_[np.ones(83),-np.ones(len(data)-83)]
    res=milp(c,integrality=1,bounds=Bounds(0,1),constraints=LinearConstraint(mat,-np.inf,high),
             options={'threads':1,'time_limit':25,'mip_rel_gap':0})
    if res.x is None:return
    chosen=[r for r,z in zip(rows,res.x) if z>.5]
    print('proposal',limit,res.fun,flush=True)
    assert len(set(chain(*chosen)))==sum(map(len,chosen))
    sol=complete(chosen,True,'finish'+str(limit),tries=50)
    if not sol:return
    ex=exceptions(sol['cover'])
    assert len(ex)>=target
    save('finish',dict(limit=limit,exceptions=ex,**sol))

if __name__=='__main__':
    if len(sys.argv)>1:fit(int(sys.argv[1]))
    else:
        t=time.monotonic()
        for limit in [0,50,250,1000,3000]:
            try:
                subprocess.run([sys.executable,'-Bu',__file__,str(limit)],timeout=45,check=True)
            except subprocess.TimeoutExpired:
                print('timeout',limit);continue
            path=OUT/'finish.json'
            if path.exists() and len(json.loads(path.read_text())['exceptions'])==target:break
        print(time.monotonic()-t)
