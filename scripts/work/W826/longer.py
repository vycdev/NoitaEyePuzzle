"""Follow-up 7. Free common digits, five bits and no truncation."""
from collections import Counter
import json
from itertools import product
from math import gcd
import subprocess
from time import process_time
from types import SimpleNamespace
import sys
from model import I, OUT, GEN, save, prepare, rng, split
from controls import plant,wires_for
from widths import projected
from free import pack,window


def verify(c,w,m,u,join,d,b=None):
    # Necessary test. stress.same_root independently checks the small
    # controls and the supplied paths with one joint initial state.
    q = 1<<m if m else c.A//gcd(c.A,u)
    reach = [({0} if not m and p<join else set(range(q))) for p in range(len(w))]
    for t,z in enumerate(d):
        avail = [{h for h in reach[p] if s[t] in c.F[(u*h+z)%c.A]} for p,s in enumerate(w)]
        if t==0: avail[:join] = [set.intersection(*avail[:join])]*join
        if not all(avail): return False
        reach = []
        for p,row in enumerate(avail):
            if b is None: reach.append({(2*h+x)%q for h in row for x in (0,1)})
            else:
                reach.append({(2*h+b[c.D[(u*h+z)%c.A][w[p][t]]])%q for h in row})
    return True


def evaluate(proc,c,w,m,u,k,side,digits=None,limit=2000000,sec=2,data=None):
    if data is None: data = pack(c,w)
    if digits is None: digits = [-1]*len(w[0])
    print(side,c.A,len(w),len(w[0]),m,u,k,limit,sec,data,*digits,file=proc.stdin,flush=True)
    a,n,vis,edges,hits,last,cpu,*digits = proc.stdout.readline().split()
    row = [int(x) for x in (a,n,vis,edges,hits,last)]+[float(cpu)]
    if row[0]==1:
        d = list(map(int,digits))
        assert len(d)==len(w[0]) and all(0<=q<c.A for q in d)
        assert verify(c,w,m,u,k,d)
        flip = [(z+u*((1<<(m or t))-1))%c.A for t,z in enumerate(d)]
        assert verify(c,w,m,c.A-u,k,flip)
    return row


def checks(proc):
    r = rng('long-small')
    tally = Counter()
    for i in range(120):
        A = r.choice((2,3,4,5))
        u = r.randrange(1,A)
        m = 5 if i%2 else 0
        F = [r.sample(range(A+1),A) for _ in range(A)]
        D = [[row.index(y) if y in row else -1 for y in range(A+1)] for row in F]
        c = SimpleNamespace(A=A,F=F,D=D)
        n,t = r.randrange(2,5),r.randrange(2,4)
        k = r.randint(1,min(n,3))
        w = [[r.randrange(A+1) for _ in range(t)] for _ in range(n)]
        ok = any(verify(c,w,m,u,k,ds,b) for ds in product(range(A),repeat=t)
                 for b in product((0,1),repeat=A))
        for side in (0,1):
            q = evaluate(proc,c,w,m,u,k,side)
            assert q[0]>=int(ok)
            tally['reject'+str(side)] += q[0]==0
        tally['yes' if ok else 'no'] += 1
    for m in (0,5):
        for cid in range(48):
            c,js,depth,a,u,v,b = plant(cid,tag='long',depth=m or 160)
            ys,wire = wires_for(c,js,depth,a,u,v,b)
            assert split(c,wire)[1]['status']=='pass'
            w = window(c,ys)
            first = 25-c.frame
            h = 0
            if not m:
                for x in js[0][:first]: h = 2*h+b[x]
            ds = [(c.tape[t+first]+v+u*(h<<t))%c.A for t in range(74)]
            assert verify(c,w,m,u,3,ds,b)
            for side in (0,1):
                assert evaluate(proc,c,w,m,u,3,side,ds)[0]==1
            tally['full'] += 1
    print(dict(tally),flush=True)
    return dict(tally)


def measure(proc,which,tests):
    source = json.loads((OUT/('free_'+which+'.json')).read_text())['records']
    decisions = sum(1 for v in source.values() for cell in v
                    for m,u,_,_ in cell.get('cases',[]) if m!=2)
    start = process_time()
    cpu = [0.,0.]
    cap = 300 if which=='eyes' else 40
    records = {}
    for tag,wires,decks in I.packets():
        if tag not in source: continue
        rows = []
        for (c,ys),old in zip(projected(tag,wires,decks),source[tag]):
            assert c.cid==old['id']
            if 'alias' in old: continue
            w = window(c,ys)
            data = pack(c,w)
            limit = [2000000,2000000]
            tests_left = 2*(c.A//2)
            cells = []
            for m in (0,5):
                for u in range(1,c.A//2+1):
                    pair = []
                    for side in (0,1):
                        sec = max(0,(cap-cpu[side])/decisions)
                        row = evaluate(proc,c,w,m,u,3,side,limit=limit[side]//tests_left,
                                       sec=sec,data=data)
                        limit[side] -= row[1]
                        cpu[side] += row[-1]
                        pair.append(row)
                    decisions -= 1
                    tests_left -= 1
                    cells.append([m,u,*pair])
            print(tag,c.cid,Counter((m,x[0],y[0]) for m,u,x,y in cells),cpu,flush=True)
            rows.append(dict(id=c.cid,cases=cells))
        records[tag] = rows
    assert decisions==0
    save('long_'+which,dict(records=records,controls=tests,driver=process_time()-start,cpu=cpu))


if __name__=='__main__':
    prepare(True)
    with subprocess.Popen([GEN/'force'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        tests = checks(proc)
        for group in ('compare','eyes'): measure(proc,group,tests)
        proc.stdin.close()
        assert proc.wait()==0
