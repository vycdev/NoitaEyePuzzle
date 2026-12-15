"""Follow-up 9. Two history bits, freely assigned offsets and free digits."""
from collections import Counter
import json
from itertools import product
import subprocess
from time import process_time
from types import SimpleNamespace
from model import I, OUT, GEN, save, prepare, rng, split, sd, base
from controls import plant
from widths import projected
from free import pack,window


def call(proc,c,w,k,side,seconds=4,pin=None):
    f,ds = pin or ([-1]*4,[-1]*len(w[0]))
    print(c.A,len(w),len(w[0]),k,side,seconds,2000000,*f,*ds,pack(c,w),
          file=proc.stdin,flush=True)
    words = proc.stdout.readline().split()
    if c.A<=4: return int(words[0])
    count,good,splits,visits,deep,cpu = words
    return [int(count),int(good),int(splits),int(visits),int(deep),float(cpu)]


def witness(c,w,k,f,d):
    for h in range(4):
        for i,s in enumerate(w):
            states = {h} if i<k else set(range(4))
            for z,y in zip(d,s):
                states = {(2*x+b)%4 for x in states if y in c.F[(z+f[x])%c.A] for b in (0,1)}
                if not states: break
            if not states: break
        else: return True
    return False


def controls(proc):
    r = rng('joint-tiny')
    tally = Counter()
    for i in range(72):
        A = r.choice((2,3,4))
        F = [r.sample(range(A+2),A) for _ in range(A)]
        D = [[row.index(y) if y in row else -1 for y in range(A+2)] for row in F]
        c = SimpleNamespace(A=A,F=F,D=D)
        n,t = r.randrange(2,5),r.randrange(2,4)
        k = r.randint(1,min(n,3))
        w = [[r.randrange(A+2) for _ in range(t)] for _ in range(n)]
        mask = 0
        for z,y,x in product(range(A),repeat=3):
            f = [0,x,y,z]
            if any(witness(c,w,k,f,d) for d in product(range(A),repeat=t)):
                mask |= 1<<(x+A*y+A*A*z)
                tally['positive'] += 1
            tally['tables'] += 1
        for side in (0,1):
            assert call(proc,c,w,k,side)==mask
    for cid in range(48):
        c,js,m,a,u,v,b = plant(cid,tag='joint',depth=2)
        r = rng('joint',cid)
        F = [r.randrange(c.A) for _ in range(4)]
        if cid%2: F[0]=F[2]
        digits = [r.randrange(c.A) for _ in c.tape]
        ys = []
        for s in js:
            h = 0
            y = []
            for t,x in enumerate(s):
                row = (digits[t]+F[h])%c.A if t else a
                y.append(c.F[row][x])
                h = (2*h+b[x])%4
            ys.append(y)
        wire = [sd.enc_sd(c.B,y,c.frame,[base.C0[p],66,5][:c.frame]) for p,y in enumerate(ys)]
        ranks,rec = split(c,wire)
        assert ranks==ys and rec['status']=='pass'
        w = window(c,ys)
        f = [(x-F[0])%c.A for x in F]
        ds = [(z+F[0])%c.A for z in digits[25-c.frame:99-c.frame]]
        assert witness(c,w,3,f,ds)
        for side in (0,1):
            assert call(proc,c,w,3,side,pin=(f,ds))[:2]==[1,1]
        tally['practice'] += 1
    return dict(tally)


def measure(proc,which,tests):
    source = json.loads((OUT/('free_'+which+'.json')).read_text())['records']
    remain = sum('cases' in q for v in source.values() for q in v)
    start = process_time()
    cpu = [0.,0.]
    cap = 11 if which=='compare' else 115
    records = {}
    for tag,wires,decks in I.packets():
        if tag not in source: continue
        rows = []
        for (c,ys),old in zip(projected(tag,wires,decks),source[tag]):
            assert c.cid==old['id']
            if 'alias' in old: continue
            w = window(c,ys)
            pair = []
            for side in (0,1):
                sec = max(0,(cap-cpu[side])/remain)
                row = call(proc,c,w,3,side,seconds=sec)
                cpu[side] += row[-1]
                pair.append(row)
            remain -= 1
            if min(x[0] for x in pair)==c.A**3: assert pair[0][1]==pair[1][1]
            rows.append(dict(id=c.cid,total=c.A**3,checks=pair))
        print(tag,sum(min(y[0] for y in x['checks']) for x in rows),sum(x['total'] for x in rows),
              sum(x['checks'][0][1] for x in rows),cpu,flush=True)
        records[tag] = rows
    assert not remain
    save('joint_'+which,dict(records=records,controls=tests,driver=process_time()-start,cpu=cpu))


if __name__=='__main__':
    prepare(True)
    with subprocess.Popen([GEN/'joint'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        tests = controls(proc)
        print(tests,flush=True)
        for which in ('compare','eyes'): measure(proc,which,tests)
        proc.stdin.close()
        assert proc.wait()==0
