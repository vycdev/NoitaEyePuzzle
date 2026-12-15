"""Independent controls and the common-prefix regression fixture."""
from collections import Counter
import itertools
from math import gcd
from time import process_time
import subprocess
from types import SimpleNamespace
import free
import forced
import longer
import strict
from model import GEN,save,prepare,rng
from binding import request


def instance(f,d):
    a = len(f[0])
    D = [[row.index(y) if y in row else -1 for y in range(max(a,max(max(x) for x in f))+1)]
         for row in f]
    return SimpleNamespace(A=a,F=f,D=D,tape=d,d=d)


def triple():
    f = [[0,1,2],[0,2,3],[1,2,4]]
    c = instance(f,[0,0])
    w = [[0,3],[1,4],[2,2]]
    assert free.verify(c,w,2,1,3,[0,0])
    assert not strict.exact(c,w,2,1,3,[0,0])
    outputs = {}
    for prog in ('clock','strict'):
        with subprocess.Popen([GEN/prog],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
            results = [free.call(proc,c,w,2,1,3,side,pin=[0,0])[0] for side in (0,1)]
            assert results==[int(prog=='clock')]*2
            outputs[prog] = results
            proc.stdin.close()
            assert proc.wait()==0
    return outputs


weak = longer.verify


def same_root(c,w,m,u,join,d,b=None):
    if b is None:
        # The two necessary-condition programs are allowed extra paths.
        return weak(c,w,m,u,join,d)
    q = 2**m if m else c.A//gcd(u,c.A)
    all_h = set(range(q))
    common = set(range(q)) if m else {0}
    for i,seq in enumerate(w):
        roots = set()
        for start in common if i<join else all_h:
            h = start
            for y,z in zip(seq,d):
                row = (u*h+z)%c.A
                if y not in c.F[row]: break
                x = c.F[row].index(y)
                h = (2*h+b[x])%q
            else:
                roots.add(start)
        if not roots: return False
        if i<join: common &= roots
    return True


def truth(c,ys):
    # Bits 0..65535 of the Python integers range over all F tables.
    # Bit i of group[h][1] is 1 iff table i has F[h]=1.
    total = 0
    for a in range(3):
        for bits in [(0,0),(0,1),(1,0),(1,1)]:
            tables = ALL
            for y in ys:
                if y[0] not in c.F[a]:
                    tables=0
                    break
                h = bits[c.F[a].index(y[0])]
                active = {h:tables}
                for t,z in enumerate(y[1:],1):
                    nxt = {}
                    for history,mask in active.items():
                        for value in (0,1):
                            row = (value+c.d[t])%2
                            if z not in c.F[row]: continue
                            avail = mask & GROUP[history][value]
                            if avail:
                                x = c.F[row].index(z)
                                key = (2*history+bits[x])%16
                                nxt[key] = nxt.get(key,0)|avail
                    active = nxt
                    if not active: break
                tables = 0
                for mask in active.values():
                    assert not tables&mask
                    tables |= mask
                if not tables: break
            total += bin(tables).count('1')
    return total


ALL = (1<<65536)-1
GROUP = []
for h in range(16):
    low = ALL//((1<<(1<<h))+1)
    GROUP.append((low,ALL^low))


def stress(proc):
    r = rng('sixteen')
    tally = Counter()
    for i in range(256):
        c = instance([r.sample(range(3),2) for _ in range(3)],[r.randrange(2) for _ in range(36)])
        a = r.randrange(3)
        f = [r.randrange(2) for _ in range(16)]
        b = r.choice(((0,1),(1,0),(1,1)))
        seen = set()
        ys = []
        for p in range(r.randint(1,4)):
            h=0
            seq=[]
            for t in range(r.randint(9,35)):
                seen.add(h)
                x = r.randrange(2)
                row = (c.tape[t]+f[h])%2 if t else a
                seq.append(c.F[row][x])
                h = (h*2+b[x])%16
            ys.append(seq)
        if i%2:
            seq = r.choice(ys)
            t = r.randrange(1,len(seq))
            seq[t] = (seq[t]+r.choice((1,2)))%3
        else:
            tally['high'] += any(h>7 for h in seen)
        count = truth(c,ys)
        assert count or i%2
        tally['yes' if count else 'no'] += 1
        tally['tuples'] += 3*4*65536
        for side in (0,1):
            q = request(proc,c,ys,16,side)
            assert q[0]>=int(count!=0),(i,count,q)
            tally['reject'+str(side)] += not q[0]
            tally['forks'+str(side)] += q[1]
    return dict(tally)


if __name__=='__main__':
    prepare()
    tic = process_time()
    results = dict(c25=triple())
    with subprocess.Popen([GEN/'force'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        results['short'] = forced.checks(proc)
        longer.verify = same_root
        results['long'] = longer.checks(proc)
        proc.stdin.close()
        assert proc.wait()==0
    with subprocess.Popen([GEN/'pairs'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        results['full'] = stress(proc)
        proc.stdin.close()
        assert proc.wait()==0
    results['driver'] = process_time()-tic
    print(results)
    save('stress',results)
