"""Path probability envelope for arbitrary redistribution among eligible closes."""
from local576 import *

def count_next(t,j,w):
    # After the proposed step, all incident vertices must reach the terminal.
    e=Counter(zip(t[j:],t[j+1:]))
    v=t[j]
    assert e[v,w]
    e[v,w]-=1
    adj=defaultdict(list)
    rev=defaultdict(list)
    vertices={w,t[-1]}
    for (a,b),m in e.items():
        if m:
            adj[a].extend([b]*m)
            rev[b].append(a)
            vertices.update([a,b])
    todo=[t[-1]]
    seen=set(todo)
    while todo:
        for a in rev[todo.pop()]:
            if a not in seen:
                seen.add(a)
                todo.append(a)
    if vertices!=seen:return 0
    stack=[w]
    z=[]
    while stack:
        choices=adj[stack[-1]]
        if choices:stack.append(choices.pop())
        else:z.append(stack.pop())
    path=z[::-1]
    assert len(path)==len(t)-j-1 and path[0]==w and path[-1]==t[-1]
    assert Counter(zip(path,path[1:]))==+e
    return support.count(path)

def envelope():
    result=[]
    bound=Fraction(1)
    for i,(s,end) in enumerate(rows()):
        counts=Counter(s)
        for j in range(len(s)-1):
            b=s[j+1]
            latest={w:s.index(w) for w,m in counts.items() if m==2 and w!=end and s[:j+1].count(w)==1}
            if b not in latest:continue
            options={s[k+1] for k in range(j,len(s)-1) if s[k]==s[j] and s[k+1] in latest}
            weights={w:count_next(s,j,w) for w in sorted(options)}
            assert weights[b]==support.count(s[j+1:])
            bound*=Fraction(sum(weights.values()),weights[b])
            result.append(dict(run=i,offset=j,choice=b,weights=weights))
    assert str(bound)==json.loads((OUT/'local.json').read_text())['eye']['L']
    return result,str(bound)

def hubs():
    checks=[]
    for q in range(1,5):
        seq=[0]
        for j in range(q):seq.extend([j+1,0,j+1,0])
        model=Local(seq,None)
        size=support.count(seq)
        prob=Counter()
        for t in support.trails(seq):
            r,c=quadruples(t,None)
            p=model.trace(t)[1]/size
            assert not c or not p
            prob[r]+=p
        empty=Fraction(1,math.prod(range(1,2*q,2)))
        assert sum(prob.values())==1 and prob[0]==empty
        checks.append(dict(q=q,size=size,empty=str(empty)))
    return checks

if __name__=='__main__':
    start=time.monotonic()
    res,bound=envelope()
    z=dict(bound=bound,closures=len(res),branching=sum(len(t['weights'])>1 for t in res),
           contested=sum(sum(m>0 for m in t['weights'].values())>1 for t in res),
           hubs=hubs(),seconds=time.monotonic()-start)
    print(z)
    save('policy',dict(z,rows=res))
