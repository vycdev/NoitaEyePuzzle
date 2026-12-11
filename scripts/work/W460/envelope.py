"""Finite conditional endpoint experiment for W460."""
from power import SEAMS, ARMS, SCALE, FACT, weights, hits
from screen import load, Random, save, Counter, perf_counter
from math import comb, prod
from itertools import product

UNIT = 82**33
BASE = comb(len(SEAMS),2)*SCALE**2


def signature(x):
    first = {}
    return bytes(first.setdefault(v,k) for k,v in enumerate(reversed(x)))


def atoms(packet,e):
    i,j = e
    pats = {}
    for w,s in ARMS[e]:
        v = packet[j][s:s+w]
        code = signature(v)
        prob = FACT[len(set(v))]//83 * 82**(34-w)
        assert SCALE*UNIT%(prob*len(ARMS[e]))==0
        ratio = SCALE*UNIT//(prob*len(ARMS[e]))
        old = pats.get(code,(prob,0,False))
        pats[code] = (prob,old[1]+ratio,hits(v)>=4)
    remaining = {b'':UNIT}
    score = {b'':(0,False)}
    for code,(mass,weight,rich) in sorted(pats.items(),key=lambda z:len(z[0])):
        parent = max((u for u in remaining if code.startswith(u)),key=len)
        remaining[parent]-=mass
        remaining[code] = mass
        prev,h = score[parent]
        score[code] = (prev+weight,h or rich)
    table = Counter()
    for code,n in remaining.items():
        assert n>=0
        if n:
            table[score[code]]+=n
    assert sum(table.values())==UNIT
    assert sum(z*n for (z,h),n in table.items())==SCALE*UNIT
    return table


def low_tail(tables,cap):
    # All mass through cap. Above it use normalization, including E0[LR]=1.
    bins = Counter()
    rows = []
    for table in tables:
        agg = Counter()
        for (z,h),n in table.items():
            agg[z]+=n
        rows.append(sorted(agg.items()))

    def visit(k,s,total,mass):
        if k==len(rows):
            bins[total]+=mass
            return
        for z,n in rows[k]:
            value = total+s*z
            if value>cap:
                break
            visit(k+1,s+z,value,mass*n)
    visit(0,0,0,1)
    return bins


def rich_mass(tables,mass,base):
    # Track path mass and its first two elementary symmetric sums.
    d = {0:(1,0,0)}
    for t in tables:
        out = {}
        for (z,h),n in t.items():
            for k,(p,u,v) in d.items():
                a,b,c = out.get(k+h,(0,0,0))
                out[k+h] = (a+n*p,b+n*(u+p*z),c+n*(v+u*z))
        d = out
    assert sum(p for p,u,v in d.values())==mass and sum(v for p,u,v in d.values())==mass*base
    return [sum(r[i] for k,r in d.items() if k>=2)/(mass*scale) for i,scale in ((0,1),(2,base))]


def experiment(packet):
    tables = [atoms(packet,e) for e in SEAMS]
    w = weights(packet)
    obs = sum(w[e]*w[f] for e in SEAMS for f in SEAMS if e<f)
    return envelope(tables,obs,BASE)


def envelope(tables,obs,base):
    cap = max(20*base,obs)
    bins = low_tail(tables,cap)
    mass = prod(sum(t.values()) for t in tables)
    assert bins[obs]>0 and 20*sum(bins.values())>=19*mass
    tail = [(mass-sum(n for z,n in bins.items() if z<obs))/mass,
            (mass*base-sum(z*n for z,n in bins.items() if z<obs))/(mass*base)]
    # Retain exactly 95% null mass from the bottom as non-rejections.
    remain = 19*mass
    loss = 0
    for z,n in sorted(bins.items()):
        take = min(remain,20*n)
        loss+=z*take
        remain-=take
        if not remain:
            break
    assert not remain
    result = dict(supports=list(map(len,tables)),low_bins=len(bins),observed=obs/base,tail=tail,
                  cutoff=z/base,tie_rejection=(20*n-take)/(20*n),
                  optimal_power=(20*mass*base-loss)/(20*mass*base),rich=rich_mass(tables,mass,base))
    return result,obs,z


def validate(packet,result,obs,cut):
    rng = Random(46010)
    sims = []
    for alt in (0,1):
        outcomes = [0]*3
        for _ in range(10000):
            planted = rng.sample(SEAMS,2) if alt else []
            prev = val = rich = 0
            for e in SEAMS:
                i,j = e
                x = [packet[i][-1]]
                if e in planted:
                    w,s = rng.choice(ARMS[e])
                    y = packet[j][s:s+w]
                    f = {y[-1]:x[-1]}
                    pool = [z for z in range(83) if z!=x[-1]]
                    for a in reversed(y[:-1]):
                        if a not in f:
                            f[a] = pool.pop(rng.randrange(len(pool)))
                        x.append(f[a])
                while len(x)<34:
                    b = rng.randrange(82)
                    x.append(b+(b>=x[-1]))
                x.reverse()
                total = 0
                ok = False
                for w,s in ARMS[e]:
                    y = packet[j][s:s+w]
                    # Direct two-way map, independent of trie.
                    f,g = {},{}
                    for a,b in zip(x[-w:],y):
                        if f.setdefault(a,b)!=b or g.setdefault(b,a)!=a:
                            break
                    else:
                        total+=83*82**(w-1)*(SCALE//(FACT[len(f)]*len(ARMS[e])))
                        ok |= hits(y)>=4
                rich+=ok
                val+=total*prev
                prev+=total
            outcomes[0]+=val>=obs
            outcomes[1]+=rich>=2
            outcomes[2]+=val>cut or (val==cut and rng.random()<result['tie_rejection'])
        expected = [result['tail'][alt],result['rich'][alt],result['optimal_power'] if alt else .05]
        assert all(abs(n/10000-p)<.02 for n,p in zip(outcomes,expected))
        sims.append(outcomes)
    return sims


if __name__=='__main__':
    start = perf_counter()
    packet = load()
    result,obs,cut = experiment(packet)
    print(result,flush=True)
    result['sim'] = validate(packet,result,obs,cut)
    result['seconds'] = perf_counter()-start
    print(result)
    save('envelope.json',result)
