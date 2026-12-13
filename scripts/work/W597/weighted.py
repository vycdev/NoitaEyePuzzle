from pinned import *
from fractions import Fraction
from itertools import accumulate
from sensitivity import tail

def model(p):
    data=json.loads((out/'weights.json').read_text())
    rows=data['rows']
    adj=defaultdict(list)
    for i,r in enumerate(rows):
        j,l,h=(r[k] for k in ['j','l','h'])
        v=p[j]
        for t,(x,y) in enumerate(zip(v[l:h-1],v[l+1:h])):
            adj[x,y].append((i,t,0))
            adj[y,x].append((i,t,1))
    cond={}
    for e,ls in adj.items():
        i,t,b=ls[0]
        if len(ls)>1:
            assert all(not any(m>>k&1 for m in rows[a]['masks']) for a,k,s in ls)
            cond[e]=(sum(1<<j for j in {rows[u]['j'] for u,k,s in ls if s==0}),None)
        elif any(m>>t&1 for m in rows[i]['masks']):
            cond[e]=(1<<rows[i]['j'],(i,t,b))
        else:
            cond[e]=(0 if b else 1<<rows[i]['j'],None)
    events={}
    for x,y in cond:
        if y<=x:continue
        for z in range(x+1,83):
            if (y,z) not in cond or (z,x) not in cond:continue
            bits,terms=zip(cond[x,y],cond[y,z],cond[z,x])
            if not hall(*bits):continue
            event=tuple(sorted(t for t in terms if t is not None))
            assert len({rows[i]['j'] for i,k,s in event})==len(event)
            events[x,y,z]=event
    return rows,events

def witness(p,rows,masks,rng):
    q=[v.copy() for v in p]
    for r,m in zip(rows,masks):
        j,l,h=(r[k] for k in ['j','l','h'])
        v=p[j]
        e=orient(list(zip(v[l:h-1],v[l+1:h])),m)
        # Hierholzer, one legal trail suffices.
        adj=defaultdict(list)
        for x,y in e:adj[x].append(y)
        for a in adj.values():rng.shuffle(a)
        stack=[v[l]]
        trail=[]
        while stack:
            if adj[stack[-1]]:stack.append(adj[stack[-1]].pop())
            else:trail.append(stack.pop())
        trail.reverse()
        assert len(trail)==h-l and (trail[0],trail[-1])==(v[l],v[h-1])
        assert Counter(zip(trail,trail[1:]))==Counter(e)
        q[j][l:h]=trail
    assert hist(p)==hist(q) and all(map(clean,q))
    return q

def run():
    st=time.perf_counter()
    p=load()
    rows,events=model(p)
    thresholds=[list(accumulate(r['ways'])) for r in rows]
    terms={t for ev in events.values() for t in ev}
    prob={(i,k,s):Fraction(sum(w for m,w in zip(rows[i]['masks'],rows[i]['ways']) if m>>k&1==s),thresholds[i][-1]) for i,k,s in terms}
    mean=sum(prod(prob[t] for t in ev) for ev in events.values())
    def which(masks):
        return {k for k,ev in events.items() if all((masks[i]>>t)&1==s for i,t,s in ev)}
    observed=which([0]*len(rows))
    assert observed==cycles(p).keys()
    z=dict(fixed=[t for t,ev in events.items() if not ev],possible=len(events),exactMean=str(mean),mean=float(mean),
           fixedOrVariable=[(t,ev) for t,ev in events.items()],observed=sorted(observed))
    print(len(z['fixed']),z['possible'],float(mean),flush=True)
    tests=[[(i,1<<t,s<<t) for i,t,s in ev] for ev in events.values()]
    scores=[]
    for rep in range(49999):
        r=rng('pinned',rep)
        masks=[row['masks'][bisect_right(c,r.randrange(c[-1]))] for row,c in zip(rows,thresholds)]
        score=sum(all(masks[i]&b==a for i,b,a in check) for check in tests)
        scores.append(score)
        if rep<128:
            q=witness(p,rows,masks,r)
            assert measure(q)[0]==score and cycles(q).keys()==which(masks)
    z['tail']=tail(len(observed),scores)
    z['seconds']=time.perf_counter()-st
    (out/'weighted.json').write_text(json.dumps(z)+'\n')
    print(z['tail'],z['seconds'])
if __name__=='__main__':run()
