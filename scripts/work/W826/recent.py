"""Follow-up 10. Simultaneous row test for all widths of six or more."""
import sys
import subprocess
from collections import Counter
import json
from itertools import product
from math import gcd
from time import process_time
from types import SimpleNamespace
from model import I, OUT, GEN, save, prepare, rng, cells, split
from controls import plant,wires_for


def call(proc,c,ys):
    print(c.A,len(ys),file=proc.stdin)
    for row,D in zip(c.F[:c.A],c.D):
        print(*row,*D,*([-1]*(82-len(D))),file=proc.stdin)
    for y in ys: print(len(y),*y,file=proc.stdin)
    proc.stdin.flush()
    a,b,*reply = proc.stdout.readline().split()
    assert len(reply)==2*(c.A-1)
    return [float(a),float(b)],list(zip(map(int,reply[::2]),map(int,reply[1::2])))


def literal(c,ys,u,recent):
    # Enumerate assignments to every distinct prefix edge on the last k reads.
    for t in range(1,max(map(len,ys))):
        k = min(t,6) if recent else 0
        g = gcd(u*(1<<k),c.A)
        bases = set(range(g))
        at = {tuple(seq[:t-k]) for seq in ys if len(seq)>t}
        for pref in at:
            paths = [s for s in ys if len(s)>t and tuple(s[:t-k])==pref]
            keys = {tuple(s[:i+1]) for s in paths for i in range(t-k,t)}
            allowed = set()
            for b in product((0,1),repeat=len(keys)):
                bits = dict(zip(keys,b))
                offsets = [sum(bits[tuple(s[:t-j])]<<j for j in range(k)) for s in paths]
                for x in range(c.A):
                    if all(s[t] in c.F[(x+u*h)%c.A] for s,h in zip(paths,offsets)):
                        allowed.add(x%g)
                if allowed>=bases: break
            bases &= allowed
            if not bases: return t
    return max(map(len,ys))


def controls(proc):
    r = rng('recent')
    cases = 0
    for i in range(100):
        a = r.choice((3,4,5,6))
        F = [r.sample(range(a+1),a) for _ in range(a)]
        D = [[row.index(y) if y in row else -1 for y in range(a+1)] for row in F]
        c = SimpleNamespace(A=a,F=F,D=D)
        ys = [[r.randrange(a+1) for _ in range(r.randint(7,10))] for j in (0,1)]
        t = r.randint(0,6)
        ys[1][:t] = ys[0][:t]
        cpu,obs = call(proc,c,ys)
        for u,pair in enumerate(obs,1):
            assert pair==tuple(literal(c,ys,u,x) for x in (False,True))
            cases += 1
    for cid in range(48):
        c,js,m,a,u,v,b = plant(cid,tag='recent',depth=6+cid%32)
        ys,w = wires_for(c,js,m,a,u,v,b)
        assert split(c,w)[1]['status']=='pass'
        assert call(proc,c,ys)[1][u-1]==(max(map(len,ys)),)*2
    return dict(tiny=cases,full=48)


def run(proc):
    tests = controls(proc)
    print(tests,flush=True)
    records = {}
    cpu = [0.,0.]
    start = process_time()
    for tag,w,decks in I.packets():
        if tag=='eyes':
            save('recent_compare',dict(controls=tests,records=records,driver=process_time()-start,cpu=cpu))
            start = process_time()
            cpu = [0.,0.]
            records = {}
        # Use the checked split receipt to select the original survivor list.
        old = json.loads((OUT/(tag+'.json')).read_text())
        ok = {q['id'] for q in old['decisions']}
        out = []
        for c in cells(decks):
            if c.cid not in ok: continue
            ys,rec = split(c,w,tag=='eyes')
            assert rec==old['splits'][c.cid] and rec['status']=='pass'
            cost,rows = call(proc,c,ys)
            cpu = [x+y for x,y in zip(cpu,cost)]
            end = max(map(len,ys))
            out.append(dict(id=c.cid,end=end,first=rows))
        records[tag] = out
        print(tag,Counter((x<q['end'],z<q['end']) for q in out for x,z in q['first']),cpu,flush=True)
    save('recent_eyes',dict(controls=tests,records=records,driver=process_time()-start,cpu=cpu))


if __name__=='__main__':
    prepare(True)
    with subprocess.Popen([GEN/'recent'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        run(proc)
        proc.stdin.close()
        assert proc.wait()==0
