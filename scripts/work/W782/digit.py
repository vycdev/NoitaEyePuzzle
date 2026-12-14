"""One-clock perturbation sensitivity on the synthetic two-excerpt cohort only."""
from collections import Counter
import sys
import time
from types import SimpleNamespace
from shared import L, rng, save, sd, validate_deal
from constraints import masks, forward_table, join, forward
from controls import brute
from power import cohort
from screen import physical, CAP


def substitutions(c, order, k, x, t):
    row = (order[x[t-1]]+k[t]) % c.A
    return Counter(c.Q[(row+d)%c.A][c.C[x[t]]] for d in range(1,c.A))


def known_order(c, order, xs, ys, t, arm):
    # All other clocks still admit the planted key. Only the chosen clock
    # needs a new joint explanation to preserve this order.
    return any(all(c.Q[(order[x[t-1]]+d)%c.A][c.C[x[t]]]==y[t]
                   for x,y in zip(xs,ys))
               for d in ([c.tape[t]] if arm=='S' else range(c.A)))


def category(c,M,tab,arm,order,xs,ys,t,raw):
    hit,why = join(c,M,xs,ys,arm)
    alt = forward(c,tab,xs,ys,arm)
    assert (hit is None)==(alt is None)
    same = known_order(c,order,xs,ys,t,arm)
    if hit is not None:
        if raw is not None:
            e4 = sd.enc_sd(c.B,ys[1],c.frame,raw[1][:c.frame])
            raw = [raw[0], e4]
        for w in (hit,alt):
            physical(c,xs,ys,arm,w,raw)
        return 'same_order' if same else 'other_order'
    assert not same
    # In F every E4 mutation is singly feasible by the planted order with
    # that one changed digit. In S check whether another order works.
    if arm=='S':
        h,_ = join(c,M,xs[1:],ys[1:],arm)
        v = forward(c,tab,xs[1:],ys[1:],arm)
        assert (h is None)==(v is None)
        if h is None:
            return 'single_no'
        for w in (h,v):
            physical(c,xs[1:],ys[1:],arm,w)
    return 'joint_no'


def tiny():
    r = rng('digit','tiny')
    out = Counter()
    for _ in range(120):
        n = r.randrange(2,5)
        m = n+1
        q = [r.sample(range(m),m) for _ in range(n+1)]
        d = [[row.index(y) if row.index(y)<n else -1 for y in range(m)] for row in q]
        c = SimpleNamespace(A=n,Q=q,C=list(range(n)),D=d,tape=r.choices(range(n),k=3))
        M,tab = masks(c),forward_table(c)
        xs = [r.choices(range(n),k=3) for _ in range(2)]
        order = r.sample(range(n),n)
        first = r.randrange(n+1)
        for arm in 'SF':
            k = c.tape if arm=='S' else r.choices(range(n),k=3)
            ys = [L.emit_y(c,first,order,k,x) for x in xs]
            for t in (1,2):
                for v,mult in substitutions(c,order,k,xs[1],t).items():
                    if v==ys[1][t]:
                        out['collision'] += mult
                        continue
                    altered = [ys[0],ys[1].copy()]
                    altered[1][t]=v
                    why = category(c,M,tab,arm,order,xs,altered,t,None)
                    assert brute(c,xs,altered,arm)==why.endswith('order')
                    assert brute(c,xs[1:],altered[1:],arm)==(why!='single_no')
                    same = False
                    for new in ([k[t]] if arm=='S' else range(n)):
                        tape = k[:]
                        tape[t]=new
                        same |= all(L.emit_y(c,first,order,tape,x)==y for x,y in zip(xs,altered))
                    assert same==(why=='same_order')
                    out[why] += mult
    return out


def main(mode):
    assert mode in ('S','F')
    validate_deal()
    checks = tiny()
    print(checks,flush=True)
    t0 = time.process_time()
    counts = Counter()
    rows = []
    for c,arm,rep,texts,order,first,k,wires,target,_ in cohort():
        if mode!=arm:
            continue
        M,tab = masks(c),forward_table(c)
        stages = []
        for n,m in ((24,20),(40,40),(64,64)):
            xs = [texts[0][:n],texts[1][:m]]
            obs = [target[0][:n],target[1][:m]]
            stat = {'equal':Counter(),'different':Counter()}
            for t in range(1,m):
                g = stat['equal' if xs[0][t-1]==xs[1][t-1] else 'different']
                ways = substitutions(c,order,k,xs[1],t)
                assert sum(ways.values())==29
                for rank,num in ways.items():
                    if rank==target[1][t]:
                        g['collision'] += num
                    else:
                        counts[c.cid] += 1
                        assert counts[c.cid] <= CAP
                        obs[1][t] = rank
                        g[category(c,M,tab,arm,order,xs,obs,t,wires)] += num
                obs[1][t] = target[1][t]
                if time.process_time()-t0>=1500:
                    raise RuntimeError('UNKNOWN: CPU cap')
            assert sum(sum(v.values()) for v in stat.values())==(m-1)*29
            stages.append(stat)
        rows.append(dict(cid=c.cid,rep=rep,stages=stages))
        if rep==15:
            print(c.cid,counts[c.cid],time.process_time()-t0,flush=True)
    save('digit_'+mode,dict(tiny=checks,by_cell=counts,rows=rows,cpu=time.process_time()-t0))


if __name__=='__main__':
    main(sys.argv[1])
