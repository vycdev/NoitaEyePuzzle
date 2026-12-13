"""Paired power at nested plant counts. Run from repository root with python3 -B."""
from test_flanks import inputs, rng, draw, plant, matrices, score, perm, OUT
from replay import digraphs, paths, replay_swaps, groupings, expected
import time, json, math
from statistics import mean

def mapped(L,R,h):
    return [sum(n*v[1].get((h[i],h[k]) if h[i]<h[k] else (h[k],h[i]),0)
                for (i,k),n in u[0].items()) for u,v in [(L,R),(R,L)]]

def count(obs,refs):
    return [[1+sum(sum(x)>=sum(obs) for x in ref) for ref in refs],
            [1+sum(x[0]>=obs[0] for x in ref) for ref in refs]]

def calls(nums,B=199):
    n,p,q=[u/(B+1) for u in nums]
    def joint(a,b): return max(a,b)<=.05 and min(a,b)<=.025
    return [joint(n,p),joint(n,q),n<=.05,p<=.05,q<=.05]

def wilson(k,n):
    z=1.959963984540054
    c=k/n+z*z/(2*n)
    d=z*math.sqrt(k/n*(1-k/n)/n+z*z/(4*n*n))
    return [round((c+t*d)/(1+z*z/n),4) for t in [-1,1]]

def grade(y,f,e,ns,hs):
    L,R=matrices(y,e)
    obs=score(L,R)
    graph=digraphs(y,f)
    assert paths(graph)==obs
    refs=[ns]
    for H in hs:
        ref=[mapped(L,R,h) for h in H]
        assert paths(graph,H[0])==ref[0]
        refs.append(ref)
    return dict(obs=obs,counts=count(obs,refs),means=[mean(map(sum,r)) for r in refs])

def references(x,f,e,groups,arm,i,B=199):
    ns=[]
    hs=[[],[]]
    for j in range(B):
        z=draw(x,f,rng(arm+'-N',B*i+j))
        v=score(*matrices(z,e))
        if not j: assert v==paths(digraphs(z,f))
        ns.append(v)
        for H,label,G in zip(hs,['P','Q'],groups):
            H.append(perm(G,rng(arm+'-'+label,B*i+j)))
    return ns,hs

def run(i,x,f,e,groups):
    base=draw(x,f,rng('dose-base',i))
    try:
        final,records,restart=plant(base,f,e,rng('dose-edit',i),32)
    except RuntimeError:
        return None
    ns,hs=references(base,f,e,groups,'dose',i)
    rows=[]
    for n in [0,8,16,24,32]:
        y=[m.copy() for m in base]
        replay_swaps(y,f,records[:n],n)
        if n==32: assert y==final
        rows.append(grade(y,f,e,ns,hs))
    return dict(restart=restart,rows=rows)

def summarize(rows):
    for d,packets in enumerate(zip(*(t['rows'] for t in rows if t))):
        print('dose',8*d,'mean',mean(sum(t['obs']) for t in packets))
        for k in [0,1]:
            flags=[calls(t['counts'][k]) for t in packets]
            nums=list(map(sum,zip(*flags)))
            print(k,nums,wilson(nums[0],len(flags)),[sum(a==u and b!=a for a,b,*_ in flags) for u in [False,True]])

if __name__=='__main__':
    start=time.monotonic()
    x,f,e,b=inputs()
    groups,_=groupings(x,f)
    rows=[]
    for i in range(192):
        rows.append(run(i,x,f,e,groups))
        if (i+1)%24==0:
            print(i+1,time.monotonic()-start,rows.count(None),flush=True)
    summarize(rows)
    out=dict(seconds=time.monotonic()-start,rows=rows)
    (OUT/'dose.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
