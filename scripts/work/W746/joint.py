"""Both variable phase and variable interval spacing. Counts and certificates only."""
import json
from itertools import product, combinations_with_replacement
from random import Random
import subprocess
import sys
import time
import phase as P
import traces as T
import difference as D

SPECS = [(82,30,u) for u in range(1,41,2)] + [(41,15,u) for u in range(1,21)]
COL = [[x for x in range(82) if x*u%m<n] for m,n,u in SPECS]
NAMES = [f'{b}/{o}/m{m}/u{u}' for b in ('D9','D') for o in ('W','I') for m,n,u in SPECS]
assert all(len(c)==30 for c in COL)


def execute(r, rows, first, n):
    packet = ''.join(' '.join(map(str,[t,len(a),*a,*b]))+'\n' for t,a,b in rows)
    run = subprocess.run([P.BIN / f'joint{r}',str(first),str(n),'1485'],
                         text=True,input=packet,stdout=subprocess.PIPE)
    if run.returncode==3:
        raise D.Cap
    run.check_returncode()
    stages, hits = [], set()
    for line in run.stdout.splitlines():
        typ, *data = line.split()
        if typ == 'check':
            hits.add(tuple(map(int,data)))
        else:
            assert typ=='count' and len(data)==160
            stages.append(list(map(int,data)))
    assert len(stages)==4
    assert stages[-1]==[sum(c==i for state,c in hits) for i in range(160)]
    return stages,hits


def direct(rows,first,n):
    # No arc criterion. Explicitly try all legal translations of each 30-set.
    choices = [[D.bits((z-x)%82 for x in col) for z in range(82)] for col in COL]
    stages,hits = [[0]*160 for _ in range(4)],set()
    for i,j in product(range(9),range(first,first+n)):
        state = pow(P.G,i+81*j,P.P)
        f = T.W.shuffles(state,110)
        for bo in range(4):
            observed = []
            for row in rows:
                a = f[row[0]].tolist()
                observed.append([a[y] if bo%2 else a.index(y) for y in row[1+bo//2]])
            for k,shifts in enumerate(choices):
                for idx,z in enumerate(observed):
                    legal = T.ALL
                    for y in z:
                        legal &= shifts[y]
                    if not legal:
                        break
                    if idx in (0,1,5,54):
                        stages[(0,1,5,54).index(idx)][bo*40+k] += 1
                else:
                    hits.add((state,bo*40+k))
    return stages,hits


def controls():
    begin = P.cpu()
    P.period()
    # Check anchored triples against all translations, including repeated points.
    tiny = 0
    for m in range(3,10):
        for L in range(1,m//2+1):
            for v in combinations_with_replacement(range(m),5):
                def legal(w):
                    return any(all((x-d)%m<L for x in w) for d in range(m))
                assert legal(v)==all(legal((v[0],x,y)) for x,y in product(v[1:], repeat=2))
                tiny += 1
    rng = Random(746)
    for k in (0,7,19,20,34,39):
        first = 0 if k%2 else P.ORBIT-7
        state = pow(P.G,81*first,P.P)
        f = T.W.shuffles(state,110)
        r = T.W.inv_rows(f)
        rows = []
        for j,t in enumerate([0,109]+rng.sample(range(1,109),53)):
            n = 5 if j<2 else 3 if j<6 else 2
            d = rng.randrange(82)
            z = [(x+d)%82 for x in rng.sample(COL[k],n)]
            rows.append((t,f[t,z].tolist(),r[t,z].tolist()))
        truth = direct(rows,first,7)
        assert (state,k) in truth[1] and (state,120+k) in truth[1]
        assert execute(0,rows,first,7)==truth==execute(1,rows,first,7)
    elapsed = []
    for r in range(2):
        then = P.cpu()
        result = execute(r,rows,0,500000)
        elapsed.append(P.cpu()-then)
        print('benchmark',r,elapsed[-1],'projected',elapsed[-1]*P.ORBIT/500000,flush=True)
        if r==0:
            previous = result
        else:
            assert previous==result
    T.save('joint_controls',dict(tiny=tiny,windows=378,planted=12,cpu_4500000=elapsed,
                                 cpu=P.cpu()-begin))


def run(reverse):
    begin,wall = P.cpu(), time.monotonic()
    P.period()
    wires = T.inputs()
    rows = P.data(wires,reverse)
    first = Random(746).randrange(P.ORBIT-16)
    assert execute(0,rows,first,16)==direct(rows,first,16)==execute(1,rows,first,16)
    stages,hits = execute(reverse,rows,0,P.ORBIT)
    control = json.loads((T.OUT/f'phase{reverse}.json').read_text())
    for bo in range(4):
        for k,r in ((0,2),(34,3)):  # FI30 id, spread
            idx = bo*40+k
            assert list(x[idx] for x in stages)==control['stages'][P.NAMES[4*bo+r]]
    decisions = []
    for state,cell in sorted(hits):
        seconds = (1499-(P.cpu()-begin))/2
        verdict = P.suffix(wires,state,4*(cell//40),seconds,COL[cell%40]) if seconds>0 else dict(status='UNKNOWN')
        decisions.append([NAMES[cell],verdict])
    assert P.cpu()-begin<1500
    report = dict(cursors=9*P.ORBIT, stages=dict(zip(NAMES,zip(*stages))),
                  decisions=decisions, cpu=P.cpu()-begin, wall=time.monotonic()-wall)
    T.save(f'joint{reverse}',report)
    print(decisions,report['cpu'])


if __name__ == '__main__':
    if len(sys.argv)==1:
        controls()
    else:
        run(int(sys.argv[1]))
