"""Upper bounds for every fixed split, even allowing rare bits to adapt per text."""
import sys
import json
import time
from itertools import product
from collections import Counter
import numpy as np
from scipy.stats import beta, binom
from base import A, C, L, CP, CQ, CC, LANG, NEXT, rng, dump, OUT
from fresh import samples
from partition import F, contract
from placement import PAIRS, histories, rule

BUDGET = 2**22
ALPHA = .01/(12*2**17)


def project(n,top,clauses,edges):
    """Contract required agreements. Pack projected variables in the low bits."""
    k,lab,rules = contract(n,edges,clauses)
    if sum(not clause for clause in rules)>1:
        return np.empty(0,np.int32)
    fixed = lab[top[0]]
    group = [lab[i] for i in top[1:]]
    low = sorted(set(group)-{fixed})
    high = sorted({a for term in rules for pair in term for a in pair}-set(low)-{fixed})
    d,p = len(high)+len(low),len(low)
    if d>24:
        return None
    ids = {v:i for i,v in enumerate(low+high)}
    ids[fixed] = -1
    pairs = [tuple((ids[u],ids[v]) for u,v in clause) for clause in rules]
    width = min(d,18)
    universe,vs = F['masks'](width)
    present = 0
    keep = (1<<(1<<p))-1
    for upper in range(1<<(d-width)):
        b = vs+[universe if (upper>>i)&1 else 0 for i in range(d-width)]+[0]
        zero,one = universe,0
        for term in pairs:
            hit = universe
            for u,v in term:
                hit &= ~(b[u]^b[v])
                if not hit:
                    break
            one = (one & ~hit) | (zero & hit)
            zero &= ~hit
            if (one|zero)==0:
                break
        # Existentially eliminate the non-projected components.
        mask = zero|one
        for j in reversed(range(p,width)):
            mask |= mask>>(1<<j)
        present |= mask&keep
        if present==keep:
            break
    if not present:
        return np.empty(0,np.int32)
    idx = np.flatnonzero(np.unpackbits(np.frombuffer(present.to_bytes(max(1,1<<max(0,p-3)),'little'),
                                                  np.uint8),bitorder='little')).astype(np.int32)
    # Expand the component bits into the full projected alphabet.
    ans = np.zeros(len(idx),np.int32)
    for i,comp in enumerate(group):
        if comp!=fixed:
            ans |= ((idx>>ids[comp])&1)<<i
    return ans


def admit(n,top,clauses,timed):
    """Dropping a clock matters only when an edge is exclusive to that clock."""
    edges = list(timed)
    forced = project(n,top,clauses,edges)
    if forced is None:
        return None,None
    singles = {next(iter(ts)) for ts in timed.values() if len(ts)==1}
    values = [forced]
    total = len(forced)
    for c in sorted(singles):
        reduced = [edge for edge,ts in timed.items() if ts!={c}]
        ok = project(n,top,clauses,reduced)
        if ok is None or total+len(ok)>BUDGET:
            return forced,None
        total += len(ok)
        if len(ok)>len(forced):
            values.append(ok)
    return forced,np.unique(np.concatenate(values)) if total else forced


def tiny():
    g = rng('project','tiny')
    tests=0
    for n in range(3,12):
        for _ in range(60):
            clauses = [[tuple(g.sample(range(n),2)) for _ in range(g.randrange(5))]
                       for j in range(g.randrange(15))]
            top = g.sample(range(n),g.randrange(2,n+1))
            timed = {tuple(g.sample(range(n),2)):set(g.sample(range(4),g.randrange(1,4)))
                     for _ in range(g.randrange(8))}
            z,one = admit(n,top,clauses,timed)
            truth = [set(),set()]
            for v in product((0,1),repeat=n):
                if v[top[0]] or F['hits_for'](clauses,v)>1:
                    continue
                u = len({c for (a,b),ts in timed.items() if v[a]!=v[b] for c in ts})
                code = sum(v[t]<<i for i,t in enumerate(top[1:]))
                for lim in range(u,2):
                    truth[lim].add(code)
            assert set(z)==truth[0] and set(one)==truth[1] and len(z)==len(truth[0])
            tests+=1
    return tests


def rotating():
    masks = json.loads((OUT/'placement.json').read_text())['masks'][2]
    result = {}
    for m in (2,3,4):
        supports = []
        for j,mask in enumerate(masks):
            possible = {h&~mask for h,no,yes in histories(j,m)
                        if not ((no&mask)|(yes&~mask))}
            supports.append([z<<PAIRS[j][2] for z in possible])
        best = min(((a|b).bit_count() for a,b in product(*supports)),default=None)
        # Second check from the edited sites, without bitmask shifts.
        local = []
        for j,(p,q,l,r) in enumerate(PAIRS):
            _,edit,ends = rule(j,m)
            choices = []
            for delta in product((0,1),repeat=len(edit)):
                active = {l+i for i,v in zip(edit,delta) if v}
                need = set()
                for c in range(l,r):
                    different = bool(masks[j]>>(c-l)&1)
                    if any(c-m<=v<c for v in active):
                        if not different:
                            need.add(c)
                    elif (different and c-l not in edit) or (
                            not different and (c-l in ends or c in active)):
                        break
                else:
                    choices.append(need)
            local.append(choices)
        assert best==min((len(a|b) for a,b in product(*local)),default=None)
        result[m]=best
    return result


def graph(row,m):
    timed = {}
    for p,q,c in zip(CP,CQ,CC):
        if p==6 and c in (25,38,39):
            continue
        for d in range(c-m,c):
            a,b = row[p][d],row[q][d]
            if a!=b:
                timed.setdefault((min(a,b),max(a,b)),set()).add(int(c))
    return timed


def upper(k,n):
    if k==n:
        return 1.
    p = float(beta.isf(ALPHA,k+1,n-k))
    assert abs(binom.cdf(k,n,p)/ALPHA-1)<1e-5
    return p


def run(lang,n,pilot):
    g = rng('designer',lang,'pilot' if pilot else 'study')
    t = time.perf_counter()
    alphabet = L.TEXT[lang][1]
    freq = Counter(L.TEXT[lang][0])
    top = sorted(range(A[lang]),key=lambda v:(-freq[v],v))[:18]
    counts = np.zeros((3,2,2**17),np.int32)
    caps = np.zeros((3,2),np.int32)
    feasible = np.zeros_like(caps)
    stats = [0,0]
    for lo in range(0,n,100):
        x = samples(g,lang,min(n-lo,100),stats)
        e = C['equal'](x)
        hits = e[:,NEXT]&e[:,NEXT+1]
        for j,row in enumerate(x.tolist()):
            for h,m in enumerate((2,3,4)):
                clauses = F['make_clauses'](row,NEXT[hits[j]],1,m)
                timed = graph(row,m)
                ans = admit(A[lang],top,clauses,timed)
                for k,idx in enumerate(ans):
                    if idx is None:
                        caps[h,k]+=1
                    elif len(idx):
                        counts[h,k,idx]+=1
                        feasible[h,k]+=1
        if (lo+len(x))%1000==0:
            print(lang,lo+len(x),round(time.perf_counter()-t,2),flush=True)
    success = counts.max(2)+caps
    prob = np.array([[upper(int(y),n) for y in row] for row in success])
    ceiling = (1-1/82)*prob[:,0]+(1/82-1/82**2)*prob[:,1]+1/82**2
    hist = [[np.bincount(v) for v in row] for row in counts]
    print(lang,n,'seconds',time.perf_counter()-t,success,ceiling,flush=True)
    return dict(n=n,seconds=time.perf_counter()-t,stats=stats,symbols=''.join(alphabet[i] for i in top),
                caps=caps,possible=feasible,hist=hist,maxima=success,upper=prob,ceiling=ceiling)


if __name__ == '__main__':
    if sys.argv[1]=='pilot':
        dump('designer_pilot',dict(tiny=tiny(),rotating=rotating(),pilot=[run(l,200,True) for l in LANG]))
    else:
        lang = sys.argv[1]
        dump('designer_'+lang,run(lang,int(sys.argv[2]),False))
