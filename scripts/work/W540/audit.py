"""Independent decision version of the interleaving test."""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from random import Random
import json
import time
from .replay import source,tokens,physical,pattern
from .screen import OUT


def sample(bodies,fixed,arm,i):
    r = Random(int(sha256(f'W540|{arm}|{i}'.encode()).hexdigest(),16))
    packet = {}
    for n,x in bodies.items():
        slots = [j for j in range(1,len(x)) if arm=='N1' or j not in fixed[n]]
        while True:
            order = slots.copy()
            r.shuffle(order)
            y = x.copy()
            for a,b in zip(slots,order):
                y[a]=x[b]
            if all(y[j-1]!=y[j] for j in range(1,len(x))):
                packet[n]=y
                break
    return packet


def layout(bodies):
    atlas = json.loads(Path('results/eye_passage_context_atlas_20261029/ATLAS.json').read_text())
    fixed = {}
    for name in bodies:
        short = name[0].upper()+name[-1]
        fixed[name] = set(range(24))
        for row in atlas['rows']:
            for side,c in enumerate(row['bodies']):
                if c==short:
                    fixed[name].update(range(*row['coordinates'][side]))
    return fixed


def summary(word):
    groups = defaultdict(list)
    for i,c in enumerate(word):
        groups[c].append(i)
    return sorted(map(tuple,groups.values()),key=lambda z:(-len(z),-z[-1]+z[0]))


def decision(groups,w,limit):
    # A position is i+slack[i], with nondecreasing slack of range <= limit-35.
    end = len(w)-35
    budget = limit-35
    occurrences = defaultdict(list)
    for i,c in enumerate(w):
        occurrences[c].append(i)
    pools = []
    for group in groups:
        if len(group)==1:
            break
        candidates = []
        for v,ix in occurrences.items():
            if len(ix)<len(group):
                continue
            for z in combinations(ix,len(group)):
                low,high = z[0]-group[0],z[-1]-group[-1]
                if low<0 or high>end or high<low or high-low>budget:
                    continue
                ds = tuple(y-x for y,x in zip(z,group))
                if ds==tuple(sorted(ds)):
                    candidates.append((v,ds))
        if not candidates:
            return False
        pools.append((group,candidates))
    pools.sort(key=lambda t:len(t[1]))
    singles = [g[0] for g in groups if len(g)==1]

    def assign(lo,hi,used,k,left):
        if k==len(pools)+len(singles):
            return True
        if k<len(pools):
            g,items = pools[k]
        else:
            p = min(left,key=lambda j:hi[j]-lo[j])
            left = [j for j in left if j!=p]
            g = (p,)
            items = ((w[p+a],(a,)) for a in range(lo[p],hi[p]+1))
        for c,ds in items:
            if c in used:
                continue
            for j,d in zip(g,ds):
                if not lo[j]<=d<=hi[j]:
                    break
            else:
                l,h = lo.copy(),hi.copy()
                for j,d in zip(g,ds):
                    for z in range(j,35):
                        if l[z]>=d:
                            break
                        l[z]=d
                    for z in range(j,-1,-1):
                        if h[z]<=d:
                            break
                        h[z]=d
                if budget<end:
                    floor,ceil = l[-1]-budget,h[0]+budget
                    for z in range(35):
                        if l[z]>=floor:
                            break
                        l[z]=floor
                    for z in range(34,-1,-1):
                        if h[z]<=ceil:
                            break
                        h[z]=ceil
                    if l[0]>h[0] or l[-1]>h[-1]:
                        continue
                if assign(l,h,used|{c},k+1,left):
                    return True
        return False
    return assign([0]*35,[end]*35,set(),0,singles)


def test(b,menu,limit,all_hits=False):
    hits = []
    for n,w in b.items():
        for step in (1,-1):
            for d,k,s,g in menu:
                if decision(g,w[::step],limit):
                    hits.append((n,step,d,k))
                    if not all_hits:
                        return hits
    return hits


def main():
    b,cuts = physical()
    fixed = layout(b)
    menu = [(d,k,s,summary(s)) for d in (1,-1) for k in 'LR'
            for s in [tokens(' '.join(source()[::d]),k)[0]]]
    hits = test(b,menu,136,True)
    assert hits==test(b,menu,129,True)==[('east3',-1,1,'L')]
    assert not test(b,menu,128)
    print(hits,flush=True)
    out = {'hits':hits}
    for arm in ['N1','N']:
        vals = []
        for i in range(999):
            packet = sample(b,fixed,arm,i)
            if arm=='N':
                for n,w in packet.items():
                    for a in cuts[n]+[1]:
                        p = pattern(w[a:a+35])
                        assert not any(pattern(s)==p for d,k,s,g in menu)
            short = bool(test(packet,menu,129))
            any_match = short or bool(test({'east3':packet['east3']},menu,136))
            vals.append(2 if short else int(any_match))
            if i in (9,99,499,998):
                print(arm,i+1,Counter(vals),time.perf_counter()-start,flush=True)
        out[arm] = vals
    (OUT/'audit.json').write_text(json.dumps(out)+'\n')


def verify():
    res = json.loads((OUT/'calibrate.json').read_text())
    checks = json.loads((OUT/'audit.json').read_text())
    b,_ = physical()
    for n,step,d,k,span,p in res['paths']:
        assert all((v-u)*step>0 for u,v in zip(p,p[1:]))
        assert max(p)-min(p)+1==span
        assert pattern([b[n][i] for i in p])==pattern(tokens(' '.join(source()[::d]),k)[0])
    for arm in ('N1','N'):
        assert checks[arm]==[int(x<999)+int(x<=129) for x in res[arm]]
        print(arm,Counter(checks[arm]))


if __name__=='__main__':
    start = time.perf_counter()
    main()
    print(time.perf_counter()-start)
    if (OUT/'calibrate.json').exists():
        verify()
