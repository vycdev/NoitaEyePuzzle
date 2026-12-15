"""Exact interior agreement laws, relaxed minimum coincidences and probability ceilings."""
from collections import Counter, defaultdict
from functools import lru_cache
import itertools
from time import perf_counter
import sys
import numpy as np
from shared import B, book
from words import Lexicon, windows
from practice import Source

INTERIOR = [(p,t) for p,q,c,k in B.EDITS for t in range(c+1,c+k-1)]
assert len(INTERIOR)==7
RULES = ('word','freq','inside')


def scale(mode,lex,i,j):
    # N^(length) is common to all complete strings. A word and a space use >=2 cells.
    return int(lex.counts.sum())**(j-i-2) if mode=='freq' else 1


def modified(lang,mode):
    s = Source(lang,mode)
    for path in s.windows:
        no_space = {t for c,k in path.edits for t in range(c,c+k)}
        for i in range(path.end,path.lo-1,-1):
            weights = [path.suffix[j]*tab.mass*scale(mode,s.lex,i,j)
                       if mode!='inside' or j-1 not in no_space else 0 for j,tab in path.edges[i]]
            path.cum[i] = list(itertools.accumulate(weights))
            path.suffix[i] = sum(weights)
        assert path.suffix[17]>0
    return s


def tables(lex,path,p):
    loc = [(d,t) for d,(u,t) in enumerate(INTERIOR) if p==u]
    out = {}
    letters = np.array([list(w)+[-1]*(33-len(w)) for w in lex.words],np.int8)
    for i,edges in path.edges.items():
        for j,tab in edges:
            v = np.zeros(len(tab.a),np.int16)
            for d,t in loc:
                if i<=t<j:
                    v += (letters[tab.a,t-i]==letters[tab.b,t-i]).astype(np.int16)<<d
            mass = lex.counts[tab.a]*lex.counts[tab.b]
            out[i,j]={int(k):int(mass[v==k].sum()) for k in np.unique(v)}
            assert sum(out[i,j].values())==tab.mass
    return out


def accumulate(lex,path,rows,mode):
    edit = {t for c,w in path.edits for t in range(c,c+w)}
    prefix = defaultdict(Counter)
    prefix[17][0,0,0] = 1
    for (i,j),tbl in sorted(rows.items()):
        gap = int(j-1 in edit)
        if mode=='inside' and gap:
            continue
        z = scale(mode,lex,i,j)
        for (u,count,splits),mass in prefix[i].items():
            for v,w in tbl.items():
                prefix[j][u|v,count+1,splits+gap] += z*mass*w
    result = prefix[path.end+1]
    total = result.total()
    dist = Counter()
    for (m,k,g),r in result.items():
        dist[m]+=r
    return dist,dict(mass=total,mean_words=sum(k*r for (_,k,g),r in result.items())/total,
        mean_split=sum(g*r for (_,k,g),r in result.items())/total,
        no_space=sum(r for (m,k,g),r in result.items() if not g)/total,all_different=dist[0]/total)


def inclusion(lex,path,p):
    # Independent route using equalities on every subset. Never inspect a transition table.
    edit = {t for c,w in path.edits for t in range(c,c+w)}
    diff = {t for c,w in path.edits for t in (c,c+w-1)}
    loc = [(d,t) for d,(q,t) in enumerate(INTERIOR) if p==q]
    @lru_cache(None)
    def matched(n,positions):
        sums = Counter()
        for u in lex.lengths[n]:
            sums[tuple(lex.words[u][k] for k in positions)]+=int(lex.counts[u])
        return sum(k*k for k in sums.values())
    @lru_cache(None)
    def at(i,j,forced):
        req = [c for c in range(i,j-1) if c in diff]
        fixed = {c for c in range(i,j-1) if c not in edit or c in forced}
        val = 0
        for num in range(len(req)+1):
            for bad in itertools.combinations(req,num):
                val += (-1)**num*matched(j-i-1,tuple(c-i for c in sorted(fixed.union(bad))))
        return val
    all_masks = [sum(1<<d for d,t in a) for k in range(len(loc)+1)
                 for a in itertools.combinations(loc,k)]
    out = {mode:Counter() for mode in RULES}
    for mask in reversed(all_masks):
        chosen = [t for d,t in loc if mask>>d & 1]
        suff = {mode:Counter({path.end+1:1}) for mode in RULES}
        for i in range(path.end-1,16,-1):
            for n in lex.lengths:
                j=i+n+1
                if j-1 in diff or not suff['word'][j]:
                    continue
                a = at(i,j,tuple(t for t in chosen if i<=t<j-1))
                if not a:
                    continue
                suff['word'][i] += a*suff['word'][j]
                suff['freq'][i] += a*suff['freq'][j]*int(lex.counts.sum())**(n-1)
                if j-1 not in edit:
                    suff['inside'][i] += a*suff['inside'][j]
        for mode,d in out.items():
            n = suff[mode][17] - sum(v for u,v in d.items() if u&mask == mask)
            if n:
                assert n>0
                d[mask]=n
    return out


def laws(lang):
    cnt,_,alpha = book(lang)
    lex = Lexicon(cnt,alpha)
    result = {k:[] for k in RULES}
    for path,p in zip(windows(lex),(0,6)):
        rows = tables(lex,path,p)
        expected = inclusion(lex,path,p)
        for mode in RULES:
            dist,meta = accumulate(lex,path,rows,mode)
            assert dist==expected[mode]
            result[mode].append((dist,meta))
    out = {}
    for mode,(a,b) in result.items():
        v = [0]*128
        for i,x in a[0].items():
            for j,y in b[0].items():
                v[i|j] += x*y
        assert sum(v)==a[1]['mass']*b[1]['mass']
        out[mode]=dict(sides=[a[1],b[1]],weights=v)
    return out


PAIRS = ((0,1,25,49),(6,8,21,42))
EDITED = [{t for a,b,c,k in B.EDITS if p==a for t in range(c,c+k)} for p,q,i,j in PAIRS]


def targets():
    masks = {}
    for dn,spec in B.SPEC.items():
        y = B.C['ref_trace'](B.E,spec)
        mismatches = tuple(frozenset(t for t in range(i,j+1) if y[p,t]!=y[q,t]) for p,q,i,j in PAIRS)
        assert all(req<=obs for req,obs in zip(EDITED,mismatches))
        masks.setdefault(mismatches,[]).append(dn)
    return masks


@lru_cache(None)
def enumerate_costs(h,m,same,obs):
    p,q,l,r = PAIRS[h]
    choices = sorted(EDITED[h]-same)
    possible = set()
    for bits in range(1<<len(choices)):
        # Different histories are the next m positions after any differing letter bit.
        active = 0
        for i,c in enumerate(choices):
            if bits>>i & 1:
                active |= ((1<<m)-1)<<(c+1)
        if any(not (active>>t & 1) for t in same.union(obs-EDITED[h])):
            continue
        possible.add(active & sum(1<<t for t in range(l,r+1) if t not in obs))
    return sorted(possible,key=int.bit_count)


def cost(mask,m,obs):
    options = []
    for h,(p,q,l,r) in enumerate(PAIRS):
        same = frozenset(t for d,(u,t) in enumerate(INTERIOR) if p==u and mask>>d & 1)
        options.append(enumerate_costs(h,m,same,obs[h]))
    return min(((a|b).bit_count() for a in options[0] for b in options[1]),default=99)


def recursive(mask,m,obs):
    # Joint state: ages since last bit difference, clipped at m.
    same = {pair for d,pair in enumerate(INTERIOR) if mask>>d & 1}
    states = {(m,m):0}
    for c in range(21,50):
        new = {}
        for prev,v in states.items():
            opts = []
            coin = False
            for h,(p,q,l,r) in enumerate(PAIRS):
                change = c in EDITED[h] and (p,c) not in same
                if prev[h]==m and change!=(c in obs[h]):
                    break
                if l<=c<=r and prev[h]!=m and c not in obs[h]:
                    coin=True
                hold = min(m,prev[h]+1)
                opts.append([hold,0] if change else [hold])
            else:
                for key in itertools.product(*opts):
                    new[key]=min(new.get(key,99),v+coin)
        states = new
    return min(states.values(),default=99)


def run(lang):
    start = perf_counter()
    dists = laws(lang)
    expenses = {}
    for obs,names in targets().items():
        for m in B.DEPTH:
            costs = [cost(mask,m,obs) for mask in range(128)]
            assert costs==[recursive(mask,m,obs) for mask in range(128)]
            rows = {}
            for mode,data in dists.items():
                totals = Counter()
                for k,v in zip(costs,data['weights']):
                    totals[k]+=v
                rows[mode] = dict(by_cost={k:v/totals.total() for k,v in sorted(totals.items())},
                    bound=sum((v/totals.total())/82**k for k,v in totals.items() if k!=99))
            print(lang,names[0],m,[format(row['bound'],'.4g') for row in rows.values()],rows['word']['by_cost'],flush=True)
            expenses[names[0]+str(m)]=dict(names=names,costs=costs,bounds=rows)
    B.dump('interior_'+lang,dict(interior=INTERIOR,laws=dists,rows=expenses,seconds=perf_counter()-start))


if __name__=='__main__':
    run(sys.argv[1])
