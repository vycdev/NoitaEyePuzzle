"""Follow-up 6. Look for necessary bit conflicts without recovering names or keys."""
import subprocess
from collections import Counter
import json
from itertools import product
from time import process_time
from types import SimpleNamespace
import sys
from model import I, OUT, GEN, save, prepare, rng
from wide import simulated
from widths import projected
from lookup import build,valid


def input_rows(c,ys,side):
    nodes = build(c,ys,side)
    words = dict.fromkeys(tuple(s[:t]) for s in ys for t in range(1,len(s)+1))
    keep = {tuple(s[:t]) for s in ys for t in range(1,len(s))}
    prefs = sorted(keep,key=lambda x:(len(x),x)) if side else [key for key in words if key in keep]
    idx = {key:i for i,key in enumerate(prefs)}
    groups = {}
    for y in ys:
        for i,z in enumerate(y):
            groups.setdefault(tuple(y[:i]),set()).add(z)
    starts = sum(1<<a for a in range(c.A+1) if groups[()].issubset(c.F[a]))
    assert starts and len(nodes)==len(prefs)
    columns = []
    for (parent,mask),key in zip(nodes,prefs):
        t = len(key)-1
        assert parent==idx.get(key[:-1],-1)
        support = nodes[parent][1] if parent>=0 else starts
        row = []
        for v in range(c.A+1):
            if support&(1<<v):
                r = (c.tape[t]+v)%c.A if t else v
                x = c.F[r].index(key[-1]) if side else c.D[r][key[-1]]
                assert 0<=x<c.A
                row.append(x)
            else: row.append(-1)
        columns.extend(row)
    return len(nodes),' '.join(map(str,[z for pair in nodes for z in pair]+[starts]+columns))


def request(proc,c,ys,k,side,seconds=5,splits=2_000_000,f=None):
    n,data = input_rows(c,ys,side)
    preset = [(1<<c.A)-1]*k if f is None else [1<<x for x in f]
    print(c.A,n,k,side,splits,seconds,*preset,data,file=proc.stdin,flush=True)
    ans,n,vis,passes,depth,cpu,*vals = proc.stdout.readline().split()
    if int(ans)==1:
        assert len(vals)==k and valid(c,ys,list(map(int,vals)))
    else: assert not vals
    return [int(ans),int(n),int(vis),int(passes),int(depth),float(cpu)]


def oracle(c,ys,k):
    total = 0
    for f in product(range(c.A),repeat=k):
        for a in range(c.A+1):
            for b in product((0,1),repeat=c.A):
                legal = True
                for seq in ys:
                    h = 0
                    for t,z in enumerate(seq):
                        r = (c.d[t]+f[h])%c.A if t else a
                        x = c.D[r][z]
                        if x<0:
                            legal=False
                            break
                        h=(2*h+b[x])%k
                    if not legal: break
                total += legal
    return total


def tests(proc):
    r = rng('fixed-small')
    tally = Counter()
    for i in range(450):
        a = 2 if i%2 else 3
        k = r.choice((2,4,8) if a==2 else (2,4))
        F = [r.sample(range(a+1),a) for _ in range(a+1)]
        D = [[row.index(y) if y in row else -1 for y in range(a+1)] for row in F]
        d = [r.randrange(a) for _ in range(14)]
        c = SimpleNamespace(A=a,F=F,D=D,d=d,tape=d)
        y0 = r.choice(F)
        ys = [[r.choice(y0)]+[r.randrange(a+1) for _ in range(r.randrange(1,14))]
              for j in range(r.randrange(1,5))]
        if i%7==0: ys.append(ys[0][:r.randint(1,len(ys[0]))])
        count = oracle(c,ys,k)
        tally['yes' if count else 'no'] += 1
        tally['complete'] += a**k*(a+1)*2**a
        for side in (0,1):
            row = request(proc,c,ys,k,side)
            assert row[0]>=int(count>0),(i,count,row)
            tally['splits'+str(side)] += row[1]
            tally['reject'+str(side)] += row[0]==0
    print(dict(tally),flush=True)
    for cid in range(48):
        c,ys,f = simulated(cid,'positive')
        for side in (0,1):
            assert request(proc,c,ys,16,side,f=f)[0]==1
        tally['pinned'] += 1
    print('positive',dict(tally),flush=True)
    return dict(tally)


def dev(proc):
    counts = tests(proc)
    rows = []
    for cid in (4,13,22,31,36,47):
        c,ys,_ = simulated(cid,'random')
        pair = [request(proc,c,[s[:41-c.frame] for s in ys],16,side,seconds=10)
                for side in (0,1)]
        print(cid,pair,flush=True)
        rows.append([cid,*pair])
    save('binding_dev',dict(controls=counts,random=rows))


if __name__=='__main__':
    prepare()
    with subprocess.Popen([GEN/'binding'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        dev(proc)
        proc.stdin.close()
        assert proc.wait()==0
