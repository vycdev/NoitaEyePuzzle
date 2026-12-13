"""Use the spare integer price budget to filter subsets before combining."""
from trial import ABC,OUT,rng
from audit import wire,cells
from rotor import feasible
import json,time,subprocess
from itertools import product

def options(y,p,c,scale=4096):
    hits=[(i,r%4) for i,r in enumerate(y) if r<80 and ABC[r//4]==c]
    # Enumerate independently selected sets. Price each gap by its cheapest
    # positions, allowing other letters to use those same places for now.
    cost={}
    for i,(k,v) in enumerate(hits):
        for j in range(-1,i):
            a,x=hits[j] if j>=0 else (-1,-1)
            need=(v-x-1)%4
            if k-a-1>=need:
                cost[j,i]=scale-p[k]-sum(sorted(p[a+1:k])[:need])
    out=[]
    def visit(prev,bits,profit):
        out.append((profit,bits))
        for i in range(prev+1,len(hits)):
            if (prev,i) in cost:
                visit(i,bits|(1<<hits[i][0]),profit+cost[prev,i])
    visit(-1,0,0)
    # Independent DP over all positions, including unretained fillers.
    a=[0,-10**9,-10**9,-10**9]
    for r,w in zip(y,p):
        a=[max(a[v],a[v-1]+scale*(cells['A'][r]==(c,(v-1)%4))-w) for v in range(4)]
    best=max(a)
    assert best==max(s for s,_ in out)
    return best,[(best-s,m) for s,m in out]

def choices(y,p,t):
    groups=[options(y,p,c) for c in ABC]
    for i,r in enumerate(y):
        if r>=80:groups.append((4096-p[i],[(0,1<<i),(4096-p[i],0)]))
    top=sum(p)+sum(z for z,g in groups)
    slack=top-t*4096
    return slack,[sorted((v,m) for v,m in g if v<=slack) for _,g in groups]

if __name__=='__main__':
    tic=time.perf_counter()
    y=wire()[1][2]
    d=json.loads((OUT/'rotor.json').read_text())['A'][2]
    p=d['prices']
    spare,groups=choices(y,p,73)
    print(spare,[len(v) for v in groups])
    a=[1]+[0]*spare
    for g in groups:
        z=[0]*(spare+1)
        for v,_ in g:
            for i in range(spare-v+1):z[i+v]+=a[i]
        a=z
    print(sum(a),time.perf_counter()-tic)

def request(y,p,t,b,groups,route):
    fields=[len(y),t,b,route,len(groups),*y,*p]
    for g in groups:
        fields.append(len(g))
        for d,m in g:fields.extend([d,bin(m)[2:]])
    return ' '.join(map(str,fields))+'\n'
def run(q):
    lines=subprocess.check_output(['generated/work_W607/discrete'],input=''.join(q),text=True).splitlines()
    assert len(lines)==len(q)
    return [l.split() for l in lines]
def controls():
    q=[];expected=[]
    for i in range(1,65):
        g=rng('enumerate',i)
        n=g.randint(4,9)
        y=g.choices(list(range(12))+[80],k=n)
        p=g.choices(range(4097),k=n)
        opt=max(sum(m) for m in product([0,1],repeat=n) if feasible(y,'A',m))
        for t in (opt,opt+1):
            b,G=choices(y,p,t)
            if b<0:
                assert t>opt
                continue
            q.append(request(y,p,t,b,G,i%2));expected.append(int(t==opt))
    assert [int(r[0]) for r in run(q)]==expected
if __name__=='__main__':
    assert spare==812
    controls()
    print('checks pass',flush=True)
    stats=run([request(y,p,73,spare,groups,0)])[0]
    print(stats,time.perf_counter()-tic,flush=True)
    if stats[0]=='1':
        mask=list(map(int,stats[2]))
        assert sum(mask)==73 and feasible(y,'A',mask)
    (OUT/'discrete.json').write_text(json.dumps(dict(total=sum(a),sizes=list(map(len,groups)),stats=stats)))
