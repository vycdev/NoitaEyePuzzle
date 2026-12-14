"""All PM phases on c26..end. Verify local survivors by path intersection."""
from collections import Counter
import subprocess
from random import Random
import sys
import time
import difference as D
import phase as P
import traces as T
from cycles import trim

CUT = 26
MASKS = [[D.bits((z-x)%82 for x in col) for z in range(82)] for col in P.C]
REVERSE = [[{d for d in range(82) if (z-d)%82 in col} for z in range(82)] for col in P.C]


def execute(r, rows, first, n):
    packet = ''.join(' '.join(map(str,[t,len(a),*a,*b]))+'\n' for t,a,b in rows)
    run = subprocess.run([P.BIN / f'suffix{r}',str(first),str(n),'1475'],
                         text=True,input=packet,stdout=subprocess.PIPE)
    if run.returncode==3:
        raise D.Cap
    run.check_returncode()
    stages,hits = [],{}
    for line in run.stdout.splitlines():
        typ, *data = line.split()
        if typ == 'check':
            state,mask = map(int,data)
            assert state not in hits
            hits[state] = mask
        else:
            assert typ=='count' and len(data)==16
            stages.append(list(map(int,data)))
    assert len(stages)==4
    assert stages[-1]==[sum((v>>i)&1 for v in hits.values()) for i in range(16)]
    return stages,hits


def direct(rows,first,n):
    stages,hits = [[0]*16 for _ in range(4)],{}
    for a in range(9):
        for j in range(first,first+n):
            state = pow(P.G,a+81*j,P.P)
            rows_f = T.W.shuffles(state,87).tolist()
            for i in range(16):
                for idx,row in enumerate(rows):
                    f = rows_f[row[0]]
                    shifts = set(range(82))
                    for y in row[1+i//8]:
                        z = f[y] if i&4 else f.index(y)
                        shifts.intersection_update(REVERSE[i%4][z])
                    if not shifts:
                        break
                    if idx in (0,1,23,45):
                        stages[(0,1,23,45).index(idx)][i]+=1
                else:
                    hits[state] = hits.get(state,0)|(1<<i)
    return stages,hits


def controls():
    begin = P.cpu()
    P.period()
    rng = Random(746)
    for k in range(4):
        first = 0 if k%2 else P.ORBIT-12
        state = pow(P.G,81*first,P.P)
        f = T.W.shuffles(state,87)
        r = T.W.inv_rows(f)
        rows = []
        for j,t in enumerate([0,86]+rng.sample(range(1,86),44)):
            n = 3 if j<2 else 2
            d = rng.randrange(82)
            z = [(x+d)%82 for x in rng.sample(P.C[k],n)]
            rows.append((t,f[t,z].tolist(),r[t,z].tolist()))
        truth = direct(rows,first,12)
        assert truth[1][state] & (1<<k) and truth[1][state] & (1<<(12+k))
        assert execute(0,rows,first,12)==truth==execute(1,rows,first,12)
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
    T.save('suffix_controls',dict(windows=432,planted=8,cpu_4500000=elapsed,cpu=P.cpu()-begin))


def check(state,cell,reverse,wires,remaining):
    # Compute only the observable z and constraint sets. No candidate plaintext.
    b,inv,k = cell//8,(cell//4)%2,cell%4
    B = T.decks()[('D9','D')[b]]
    n = max(map(len,wires))-CUT
    f = T.W.shuffles(state,n)
    fi = T.W.inv_rows(f)
    # Independent jump-ahead draw for every swap. Build both preimage maps.
    q = []
    for t in range(n):
        row = list(range(82))
        for i in range(81,0,-1):
            s = (state*pow(P.G,t*81+82-i,P.P))%P.P
            j = (2*s*i+P.P)//(2*P.P)
            row[i],row[j] = row[j],row[i]
        q.append(row if inv==0 else sorted(range(82),key=row.__getitem__))
    assert q==(fi if inv else f).tolist()
    edges,rev = {},{}
    for w in wires:
        prev = w[CUT-1]
        y = T.W.sd_trace(B,w[CUT:],prev)
        z = T.W.unmask(y,f if inv else fi).tolist()
        assert T.W.sd_encode(B,[q[t][x] for t,x in enumerate(z)],prev)==w[CUT:]
        for t,x in enumerate(z):
            key = w[CUT+t-1],83+t
            edges[key] = edges.get(key,T.ALL) & MASKS[k][x]
    for t in reversed(range(n)):
        for w in reversed(wires):
            if CUT+t>=len(w):
                continue
            g = w[CUT+t-1]
            row = B.copy()
            row.remove(g)
            z = q[t].index(row.index(w[CUT+t]))
            rev.setdefault((g,t+83),set(range(82))).intersection_update(REVERSE[k][z])
    assert edges.keys()==rev.keys() and all(edges.values())
    assert all(D.bits(rev[e])==val for e,val in edges.items())
    # Reverse the actual propagation order too, allowing different proof sizes.
    if reverse:
        edges = {e:edges[e] for e in rev}
    solver = D.Solver(82,seconds=remaining/2)
    try:
        sol,proof = solver.solve(edges)
        size = 0
        if proof and proof[1]=='empty':
            steps,used = trim(proof[0])
            proof = steps,'empty',None
            rev = {e:r for e,r in rev.items() if e in used}
            size = len(rev)
        D.verify(82,rev,sol,proof,seconds=remaining/2)
        if sol is not None:
            for w in wires:
                for t,card in enumerate(w[CUT:]):
                    g = w[CUT+t-1]
                    row = [x for x in B if x!=g]
                    assert card in {row[q[t][(x+sol[g]-sol[t+83])%82]] for x in P.C[k]}
        return ('SAT' if sol is not None else 'UNSAT'),size,solver.splits
    except D.Cap:
        return 'UNKNOWN',0,solver.splits


def run(reverse):
    begin,wall = P.cpu(), time.monotonic()
    P.period()
    wires = T.inputs()
    rows = [(t+3-CUT,a,b) for t,a,b in P.data(wires,reverse) if t+3>=CUT]
    assert len(rows)==46 and [t+CUT for t,a,b in rows[:2]]==[36,50]
    first = Random(746).randrange(P.ORBIT-32)
    assert execute(0,rows,first,32)==direct(rows,first,32)==execute(1,rows,first,32)
    stages,hits = execute(reverse,rows,0,P.ORBIT)
    total = sum(stages[-1])
    print('local candidates',total,'seconds',P.cpu()-begin,flush=True)
    stats = {name:Counter() for name in P.NAMES}
    sizes = Counter()
    splits = 0
    for state,mask in hits.items():
        for cell in D.members(mask):
            remaining = 1497-(P.cpu()-begin)
            if remaining<=0:
                stats[P.NAMES[cell]]['UNKNOWN']+=1
                continue
            status,size,k = check(state,cell,reverse,wires,remaining)
            stats[P.NAMES[cell]][status]+=1
            splits+=k
            sizes[size]+=1
    assert sum(sum(v.values()) for v in stats.values())==total
    assert P.cpu()-begin<1500
    report = dict(cursors=9*P.ORBIT, stages=dict(zip(P.NAMES,zip(*stages))),
                  decisions=stats, core_sizes=sizes, splits=splits,
                  cpu=P.cpu()-begin, wall=time.monotonic()-wall)
    T.save(f'suffix{reverse}',report)
    print(stats,sizes,report['cpu'])


if __name__ == '__main__':
    if len(sys.argv)==1:
        controls()
    else:
        run(int(sys.argv[1]))
