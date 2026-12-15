"""Follow-up 2. Compare reachable register sets for unrestricted common digits."""
from collections import Counter
import json
from itertools import product
import subprocess
from time import process_time
from types import SimpleNamespace
import sys
from model import I, OUT, GEN, save, prepare, rng, DEPTHS, split
from controls import plant, wires_for
from widths import projected


def pack(c,w):
    return ' '.join(map(str,[x for r in c.F[:c.A] for x in r]+
                         [x for r in c.D[:c.A] for x in list(r)+[-1]*(82-len(r))]+
                         [x for col in zip(*w) for x in col]))


def verify(c,w,m,u,join,d):
    # Upper bound only. Each panel can choose from the common start set.
    # strict.exact checks that a single member works for all three.
    H = 1<<m
    choices = [set(range(H)) for _ in w]
    for t,z in enumerate(d):
        avail = [{h for h in choices[p] if s[t] in c.F[(u*h+z)%c.A]} for p,s in enumerate(w)]
        if t==0: avail[:join] = [set.intersection(*avail[:join])]*join
        if not all(avail): return False
        choices = [{(2*h+b)%H for h in row for b in (0,1)} for row in avail]
    return True


def window(c,ys):
    t = 25-c.frame
    assert ys[0][:t]==ys[1][:t]==ys[2][:t]
    assert len({seq[t] for seq in ys[:3]})==3
    return [s[t:t+74] for s in ys]


def call(proc,c,w,m,u,join,side,limit=2000000,sec=8,pin=None,data=None):
    if data is None: data = pack(c,w)
    if pin is None: pin = [-1]*len(w[0])
    print(side,c.A,len(w),len(w[0]),m,u,join,limit,sec,data,*pin,file=proc.stdin,flush=True)
    a,n,vis,edges,hits,last,cpu,*digits = proc.stdout.readline().split()
    row = [int(x) for x in (a,n,vis,edges,hits,last)]+[float(cpu)]
    if row[0]==1:
        d = list(map(int,digits))
        assert len(d)==len(w[0]) and all(0<=q<c.A and x in (-1,q) for q,x in zip(d,pin))
        assert verify(c,w,m,u,join,d),(side,m,u,join,w,d,c.F,row)
        assert verify(c,w,m,c.A-u,join,[(q+u*((1<<m)-1))%c.A for q in d])
    else: assert not digits
    return row


def checks(proc):
    r = rng('tape')
    stats = Counter()
    for i in range(180):
        A = r.choice((2,3,4))
        m,u = r.choice(DEPTHS),r.randrange(1,A)
        F = [r.sample(range(A+2),A) for _ in range(A)]
        D = [[row.index(y) if y in row else -1 for y in range(A+2)] for row in F]
        c = SimpleNamespace(A=A,F=F,D=D)
        n = r.randrange(2,6)
        k = r.randint(1,min(n,3))
        t = r.randint(2,5)
        w = [[r.randrange(A+2) for _ in range(t)] for _ in range(n)]
        ok = any(verify(c,w,m,u,k,ds) for ds in product(range(A),repeat=t))
        for side in (0,1):
            row = call(proc,c,w,m,u,k,side)
            assert row[0]==int(ok)
            stats['cpu'+str(side)] += row[-1]
            assert call(proc,c,w,m,A-u,k,side)[0]==int(ok)
        stats['tiny_yes' if ok else 'tiny_no'] += 1
    for cid in range(48):
        c,js,m,a,u,v,b = plant(cid)
        ys,wire = wires_for(c,js,m,a,u,v,b)
        assert split(c,wire)[1]['status']=='pass'
        w = window(c,ys)
        assert all(len(s)==74 for s in w)
        pin = [(x+v)%c.A for x in c.tape[25-c.frame:99-c.frame]]
        for side in (0,1):
            row = call(proc,c,w,m,u,3,side,pin=pin)
            assert row[0]==1
            stats['cpu'+str(side)] += row[-1]
        stats['practice'] += 1
    return dict(stats)


def run(proc,which):
    tests = checks(proc)
    print(tests,flush=True)
    if which=='controls': return
    records = {}
    cpu = [0.,0.]
    cap = 150 if which=='compare' else 500
    start = process_time()
    for tag,wires,decks in I.packets():
        if (which=='compare')==(tag=='eyes'): continue
        seen = {}
        packet = []
        for c,ys in projected(tag,wires,decks):
            w = window(c,ys)
            data = pack(c,w)
            if data in seen:
                packet.append(dict(id=c.cid,alias=seen[data]))
                continue
            seen[data] = c.cid
            remaining = [2_000_000,2_000_000]
            checks_done = []
            for m in DEPTHS:
                for u in range(1,c.A//2+1):
                    pair = []
                    for side in (0,1):
                        sec = min(8,cap-cpu[side])
                        if remaining[side]<=0 or sec<=0: row = [-2,0,0,0,0,-1,0.]
                        else:
                            row = call(proc,c,w,m,u,3,side,remaining[side],sec,data=data)
                        remaining[side] -= row[1]
                        cpu[side] += row[-1]
                        pair.append(row)
                    a,b = pair
                    if min(a[0],b[0])>=0:
                        assert a[0]==b[0]
                        if a[0]==0: assert a[1:6]==b[1:6],(tag,c.cid,m,u,pair)
                    checks_done.append([m,u,*pair])
            packet.append(dict(id=c.cid,cases=checks_done))
            print(tag,c.cid,Counter(min(a[0],b[0]) for m,u,a,b in checks_done),
                  'remaining',remaining,'CPU',cpu,flush=True)
        records[tag] = packet
    save('free_'+which,dict(records=records,controls=tests,driver=process_time()-start,cpu=cpu))


if __name__=='__main__':
    prepare(sys.argv[1]!='controls')
    with subprocess.Popen([GEN/'clock'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        run(proc,sys.argv[1])
        proc.stdin.close()
        assert proc.wait()==0
