"""Follow-up 4. Exhaustive linear weights on the latest four class bits."""
import subprocess
from collections import Counter
from itertools import product
from time import process_time
from types import SimpleNamespace
import sys
from model import I, GEN, save, prepare, rng, split, sd, base
from controls import plant
from widths import projected


def call(proc,c,ys,v=-1,w=(0,0,0,0)):
    print(c.A,len(ys),*c.tape,*([0]*(160-len(c.tape))),file=proc.stdin)
    for row,D in zip(c.F[:c.A],c.D):
        print(*row,*D,*([-1]*(82-len(D))),file=proc.stdin)
    for y in ys: print(len(y),*y,file=proc.stdin)
    print(v,*w,file=proc.stdin,flush=True)
    data = proc.stdout.readline().split()
    tail = len(ys)+4
    count,total,*res = map(int,data[-tail:-2])
    if c.A<=5:
        return {int(t.split(':')[0]):int(t.split(':')[1]) for t in data[:-tail]}
    assert total==c.A**5 and count==(c.A**4+(2 if c.A%2==0 else 1)**4)//2
    return dict(id=c.cid,reps=count,total=total,remaining=res,cpu=list(map(float,data[-2:])))


def tiny(proc):
    r = rng('weightstiny')
    tally = Counter()
    for A in [2,3,4,5]*3:
        F = [r.sample(range(A+2),A) for _ in range(A)]
        D = [[row.index(y) if y in row else -1 for y in range(A+2)] for row in F]
        c = SimpleNamespace(A=A,F=F,D=D,tape=[r.randrange(A) for _ in range(6)])
        ys = [[r.randrange(A+2) for _ in c.tape] for _ in range(2)]
        masks = call(proc,c,ys)
        # Each candidate bit string determines a set of constants by literal forward reads.
        for w in product(range(A),repeat=4):
            code = sum(z*A**i for i,z in enumerate(w))
            ok = set(range(A))
            for seq in ys:
                possible = set()
                for bits in product((0,1),repeat=len(seq)+2):
                    keep = ok.copy()
                    for t in range(1,len(seq)):
                        add = c.tape[t]+sum(x*z for x,z in zip(w,bits[t-1:t+3][::-1]))
                        keep = {v for v in keep if seq[t] in F[(add+v)%A]}
                        if not keep: break
                    possible |= keep
                    if possible==ok: break
                ok &= possible
                if not ok: break
            if code not in masks:
                code = sum((-z%A)*A**i for i,z in enumerate(w))
                ok = {(v+sum(w))%A for v in ok}
            assert masks[code]==sum(1<<v for v in ok)
            tally['tuples'] += A
            tally['yes'] += len(ok)
    return dict(tally)


def practice(proc):
    rows = []
    for cid in range(48):
        c,js,m,a,u,v,b = plant(cid,tag='weights')
        r = rng('weights',cid)
        w = [r.randrange(c.A) for _ in range(4)]
        h0 = [r.randrange(2) for _ in w]
        ys = []
        for seq in js:
            h = h0[:]
            y = []
            for t,x in enumerate(seq):
                row = (c.tape[t]+v+sum(s*z for s,z in zip(w,h)))%c.A if t else a
                y.append(c.F[row][x])
                h = [b[x]]+h[:3]
            ys.append(y)
        wire = [sd.enc_sd(c.B,y,c.frame,[base.C0[p],66,5][:c.frame]) for p,y in enumerate(ys)]
        ranks,rec = split(c,wire)
        assert ranks==ys and rec['status']=='pass'
        out = call(proc,c,ys,v,w)
        assert out['remaining'][-1]>=1
        rows.append(out)
    return rows


def run(proc):
    start = process_time()
    counts = tiny(proc)
    print('tiny',counts,flush=True)
    checks = practice(proc)
    save('weight_controls',dict(tiny=counts,cells=checks,driver=process_time()-start))
    print('practice',len(checks),'cpu',[sum(x['cpu'][k] for x in checks) for k in (0,1)],flush=True)
    prepare(True)
    totals = [0.,0.]
    records = {}
    start = process_time()
    for tag,w,decks in I.packets():
        if tag=='eyes':
            save('weight_compare',dict(records=records,cpu=totals,driver=process_time()-start))
            records = {}
            totals = [0.,0.]
            start = process_time()
        out = []
        for c,ys in projected(tag,w,decks):
            assert max(totals)<150
            q = call(proc,c,ys)
            out.append(q)
            for i in (0,1): totals[i] += q['cpu'][i]
        records[tag] = out
        print(tag,len(out),[sum(x['remaining'][i] for x in out) for i in range(9)],totals,flush=True)
    save('weight_eyes',dict(records=records,cpu=totals,driver=process_time()-start))


if __name__=='__main__':
    prepare()
    with subprocess.Popen([GEN/'weights'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        run(proc)
        proc.stdin.close()
        assert proc.wait()==0
