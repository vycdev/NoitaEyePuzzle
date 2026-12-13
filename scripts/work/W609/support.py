"""Simultaneous missing-rank certificate for any repeated full-block routing."""
from collections import Counter
import itertools
import json
import subprocess
import time
from audit609 import read
import screen as sc


def language(columns,n):
    # Seven bits per column, low six bits = set of viable starts.
    # Adding 63 makes the high bit one exactly for a nonempty set.
    low=sum(1<<(7*t) for t in range(len(columns)))
    tests=[sum(1<<(7*t+q) for t,col in enumerate(columns)
               for q,used in enumerate(col) if v not in used) for v in range(n)]
    return tests,low*63,low*64


def count(columns,n):
    tests,full,guard=language(columns,n)
    out=[0]*(n+2)
    def visit(cur,x,j):
        out[j]+=1
        for v in range(x,n):
            nxt=cur&tests[v]
            if ((nxt+full)&guard)==guard:
                visit(nxt,v+1,j+1)
    visit(full,0,0)
    return out[:out.index(0)+1]


def options(p,schedule,sign):
    columns=[[] for _ in range(26)]
    for i in range(6):
        for t in range(26):
            columns[t].append({(row[t+26*b]-sign*sc.CUT[schedule[(i+2*b)%6] if schedule else i])%83
                               for row in p for b in range(len(row)//26)})
    return columns


def successor(schedule):
    if not schedule:
        return '012345'
    return ''.join(str(schedule[(schedule.index(i)+2)%6]) for i in range(6))


def controls():
    r=sc.rng('support',1)
    for i in range(80):
        n=5+i%5
        cols=[[set(r.sample(range(n),r.randint(1,n))) for _ in range(6)] for j in range(3)]
        supports=[a|b|c for a,b,c in itertools.product(*cols)]
        check=[]
        for m in range(n+1):
            check.append(sum(any(not s.intersection(q) for s in supports)
                             for q in itertools.combinations(range(n),m)))
            if check[-1]==0:
                break
        assert check==count(cols,n)


def planted(order,sign,r):
    route=r.sample(range(26),26)
    p=[]
    for n in sc.LENGTHS:
        x=r.choices(range(30),k=n-1)
        p.append([(x[a+s]+sign*sc.CUT[(order[(a+s)%6] if order else s%6)])%83
                  for a in range(0,n-1,26) for s in route if a+s<n-1])
    cols=options(p,order,sign)
    assert all(any(max(c)<30 for c in col) for col in cols)
    tests,mask,guard=language(cols,83)
    full=mask
    for v in range(30,83):
        mask&=tests[v]
    assert (mask+full)&guard==guard


if __name__=='__main__':
    start=time.perf_counter()
    controls()
    orders={successor(o):o for o in itertools.permutations(range(6))}
    assert len(orders)==40
    orders[successor(None)]=None
    r=sc.rng('support',2)
    for order in orders.values():
        for sign in (1,-1):
            planted(order,sign,r)
    print('controls',time.perf_counter()-start,flush=True)
    raw=read()
    inp=''.join(' '.join(map(str,[len(row)-2]+row[2:]))+'\n' for row in raw)
    lines=subprocess.check_output(['generated/work_W609/support'],input=inp.encode()).splitlines()
    print('native plus controls',time.perf_counter()-start,flush=True)
    p=sc.eyes()[2]
    stats=[]
    for line in lines:
        label,s,*v=line.decode().split()
        counts=list(map(int,v))
        assert counts==count(options(p,orders[label],int(s)),83)
        stats.append([label,int(s),counts])
    assert len(stats)==len(set((a,b) for a,b,c in stats))==82
    print(Counter(83-(len(c)-2) for _,_,c in stats))
    print([x for x in stats if x[0] in ('012345','234501')])
    (sc.OUT/'support.json').write_text(json.dumps(stats)+'\n')
    print('total',time.perf_counter()-start)
