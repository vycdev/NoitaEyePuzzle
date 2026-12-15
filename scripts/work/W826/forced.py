"""Follow-up 3. Necessary permanent bits with arbitrary shared digits."""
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
from free import pack, call, window


def exhaustive(c,w,m,u,join):
    H = 1<<m
    for ds in product(range(c.A),repeat=len(w[0])):
        for b in product((0,1),repeat=c.A):
            common = set(range(H))
            for p,s in enumerate(w):
                roots = set()
                for root in common if p<join else range(H):
                    h = root
                    for y,d in zip(s,ds):
                        j = c.D[(u*h+d)%c.A][y]
                        if j<0: break
                        h = (h*2+b[j])%H
                    else:
                        roots.add(root)
                if not roots: break
                if p<join: common &= roots
            else:
                return True
    return False


def checks(proc):
    r = rng('permanent')
    count = Counter()
    for i in range(300):
        A = r.choice((2,3,4))
        m,u = r.choice(DEPTHS),r.randrange(1,A)
        F = [r.sample(range(A+1),A) for _ in range(A)]
        D = [[row.index(y) if y in row else -1 for y in range(A+1)] for row in F]
        c = SimpleNamespace(A=A,F=F,D=D)
        n = r.randrange(2,5)
        k = r.randint(1,min(n,3))
        t = r.randint(2,4)
        w = [[r.randrange(A+1) for _ in range(t)] for _ in range(n)]
        ok = exhaustive(c,w,m,u,k)
        for side in (0,1):
            row = call(proc,c,w,m,u,k,side)
            assert row[0]>=int(ok)
            count['route'+str(side)+'_rejected'] += row[0]==0
            count['route'+str(side)+'_contradictions'] += row[4]
        count['tiny_yes' if ok else 'tiny_no'] += 1
    for cid in range(48):
        c,js,m,a,u,v,b = plant(cid)
        ys,wire = wires_for(c,js,m,a,u,v,b)
        assert split(c,wire)[1]['status']=='pass'
        w = window(c,ys)
        pin = [(x+v)%c.A for x in c.tape[25-c.frame:99-c.frame]]
        for side in (0,1):
            row = call(proc,c,w,m,u,3,side,pin=pin)
            assert row[0]==1
        count['practice'] += 1
    return dict(count)


def run(proc,which):
    tests = checks(proc)
    print(tests,flush=True)
    if which=='controls': return
    prev = json.loads((OUT/('free_'+which+'.json')).read_text())['records']
    start = process_time()
    records = {}
    cpu = [0.,0.]
    cap = 125 if which=='compare' else 400
    for tag,wires,decks in I.packets():
        if tag not in prev: continue
        packet = []
        for (c,ys),old in zip(projected(tag,wires,decks),prev[tag]):
            assert c.cid==old['id']
            if 'alias' in old: continue
            w = window(c,ys)
            data = pack(c,w)
            remaining = [2_000_000,2_000_000]
            checks_done = []
            for m,u,prior1,prior2 in old['cases']:
                if prior1[0]==prior2[0]==0: continue
                pair = []
                for side in (0,1):
                    sec = min(10,cap-cpu[side])
                    if remaining[side]<=0 or sec<=0: row = [-2,0,0,0,0,-1,0.]
                    else: row = call(proc,c,w,m,u,3,side,remaining[side],sec,data=data)
                    remaining[side] -= row[1]
                    cpu[side] += row[-1]
                    pair.append(row)
                checks_done.append([m,u,*pair])
            packet.append(dict(id=c.cid,cases=checks_done))
            if checks_done:
                print(tag,c.cid,Counter((a[0],b[0]) for m,u,a,b in checks_done),
                      'remaining',remaining,'CPU',cpu,flush=True)
        records[tag] = packet
    save('forced_'+which,dict(records=records,controls=tests,driver=process_time()-start,cpu=cpu))


if __name__=='__main__':
    prepare(sys.argv[1]!='controls')
    with subprocess.Popen([GEN/'force'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        run(proc,sys.argv[1])
        proc.stdin.close()
        assert proc.wait()==0
