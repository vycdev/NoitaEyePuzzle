"""Fresh distributed-graph calibration with a second random trail generator."""
from distributed import packet
from bounds import paths
from screen import *

def cycle(parent,root):
    finished={root}
    for v in parent:
        seen=set()
        while v not in finished:
            if v in seen:
                first=v
                loop=[first]
                while parent[v]!=first:
                    v=parent[v]
                    loop.append(v)
                return loop
            seen.add(v)
            v=parent[v]
        finished.update(seen)
    return []

def pop(w,R):
    # Random stacks of distinct outgoing arc IDs. Erase pointer cycles until
    # every terminal pointer path reaches root. Shuffle all unreserved exits.
    root=w[-1]
    stacks=defaultdict(list)
    for i,x in enumerate(w[:-1]):
        stacks[x].append(i)
    choices={x:R.choice(ids) for x,ids in stacks.items() if x!=root}
    while True:
        bad=cycle({x:w[i+1] for x,i in choices.items()},root)
        if not bad:
            break
        for x in bad:
            choices[x]=R.choice(stacks[x])
    for x,ids in stacks.items():
        if x!=root:
            ids.remove(choices[x])
        R.shuffle(ids)
        if x!=root:
            ids.append(choices[x])
    path=[w[0]]
    for _ in range(len(w)-1):
        path.append(w[stacks[path[-1]].pop(0)+1])
    assert path[-1]==root and edges(path)==edges(w)
    return tuple(path)

def check():
    rows=[]
    for i,(l,*_) in enumerate(json.load(open(OUT/'bounds.json'))['audit']):
        w=tuple(l)
        support=paths(w)
        R=rng('pop-audit',i)
        n=20000
        c=Counter(pop(w,R) for _ in range(n))
        assert set(c)==set(support)
        expected=n/len(support)
        z=max(abs(x-expected) for x in c.values())/math.sqrt(expected*(1-1/len(c)))
        assert z<6
        rows.append([len(support),min(c.values()),max(c.values()),z])
    return rows

def binom(n,k):
    return sum(math.comb(n,j)*19**(n-j) for j in range(k,n+1))/20**n

if __name__=='__main__':
    start=time.monotonic()
    chart,runs=inputs()
    checks=check()
    print(checks,flush=True)
    graphs=[packet(chart,runs,i)[0] for i in range(24)]
    rows=[]
    for i in range(240):
        R=rng('audit-blank',i)
        rr=[(j,a,pop(w,R)) for j,a,w in graphs[i%24]]
        s=screen(rr,i,'audit')
        rows.append([s['winner'],s['total'],min(s['gains'][s['winner']]),s['shuffle']['p'],s['trail']['p'],s['passed']])
        if i%24==23:
            print(i+1,sum(t[-1] for t in rows),time.monotonic()-start,flush=True)
    k=sum(t[-1] for t in rows)
    assert binom(240,19)<.05<binom(240,18)
    res=dict(checks=checks,rows=rows,passes=k,upper_tail=binom(240,k),seconds=time.monotonic()-start)
    (OUT/'calibration.json').write_text(json.dumps(res,indent=2)+'\n')
