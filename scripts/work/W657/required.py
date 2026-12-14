"""Labeled compulsory inventories, marginalized without picking Eye labels."""
import itertools as it
import json
from collections import Counter, defaultdict
from math import comb, prod, isqrt
from time import monotonic
from screen657 import OUT, Test
from exact import parts, multinomial, legal, convolve


def composition(pool,widths,seams):
    ends = set(it.chain.from_iterable(seams))
    groups = defaultdict(list)
    singles = []
    for v,m in sorted(pool.items()):
        if m==1 and v not in ends:
            singles.append(v)
        else:
            groups[m,v if v in ends else None].append(v)
    types = [g for g in groups if g[0]>1]
    sizes = tuple(len(groups[g]) for g in types)
    k = len(widths)
    # Separate allocation profiles for each exchangeability class.
    options = []
    for (m,v),labels in groups.items():
        allocs = parts(m,k)
        choices = []
        for freq in parts(len(labels),len(allocs)):
            h = sum(z for a,z in zip(allocs,freq) if a[0] and a[-1])
            row = []
            for j,(l,r) in enumerate(seams):
                c = [sum(z for a,z in zip(allocs,freq) if a[j]==i) for i in (1,2,3)]
                t = c[0]+2*c[1]+3*c[2]
                row.append((*c,t*int(l==v and v is not None),t*int(r==v and v is not None)))
            choices.append((multinomial(freq), (h,) if m>1 else (),row))
        options.append(choices)
    mass = Counter()
    for profile in it.product(*options):
        fill = []
        spans = []
        for j,w in enumerate(widths):
            a,b,c,l,r = map(sum,zip(*(t[2][j] for t in profile)))
            u = w-a-2*b-3*c
            if u<0:
                break
            fill.append(u)
            spans.append(((a+u,b,c),l,r))
        else:
            n = prod(t[0] for t in profile)*multinomial(fill)
            n *= prod(legal(*s) for s in spans)
            if n:
                mass[sum((t[1] for t in profile),())] += n
    return [groups[g] for g in types],sizes,mass


def subsets(sizes,mass):
    # For a fixed required subset by class, exchangeability divides the
    # incidence count by the number of possible choices in each class.
    by_type = defaultdict(Counter)
    for seen,n in mass.items():
        for need in it.product(*(range(v+1) for v in seen)):
            by_type[need][sum(seen)] += n*prod(comb(v,k) for v,k in zip(seen,need))
    mixtures = defaultdict(Counter)
    counts = Counter()
    totals = defaultdict(Counter)
    for need,hist in by_type.items():
        k = sum(need)
        choices = prod(comb(n,i) for n,i in zip(sizes,need))
        counts[k] += choices
        den = sum(hist.values())
        for h,n in hist.items():
            assert n%choices==0
            totals[k][h] += n
            mixtures[k][h*h] += choices*(n/den)
    for k,hist in mixtures.items():
        for h in hist:
            hist[h] /= counts[k]
        assert abs(sum(hist.values())-1)<1e-12
        for h,n in totals[0].items():
            assert totals[k][h]==comb(h,k)*n
    return by_type,counts,mixtures,totals[0]


def verify():
    tested = []
    for x,seams in [('00011223',[(0,1),(3,2),(4,1)]),('00112233',[(4,5),(5,4),(1,4)])]:
        pool = Counter(map(int,x))
        groups,sizes,mass = composition(pool,[3,2,3],seams)
        by_type,counts,mix,base = subsets(sizes,mass)
        direct = Counter()
        for perm in set(it.permutations(map(int,x))):
            a,b,c = perm[:3],perm[3:5],perm[5:]
            if any(seg[0]==l or seg[-1]==r or any(i==j for i,j in zip(seg,seg[1:]))
                   for seg,(l,r) in zip([a,b,c],seams)):
                continue
            h = set(a)&set(c)
            direct[tuple(len(h&set(g)) for g in groups)] += 1
        assert direct==mass
        tested.append(sum(direct.values()))
    return tested


def main():
    start = monotonic()
    out = dict(tiny=verify(),panels={})
    test = Test()
    exact = json.loads((OUT/'exact.json').read_text())
    cutoff = json.loads((OUT/'power.json').read_text())['cutoff']
    models = {}
    for p in test.active:
        x = test.body[p]
        runs = test.runs[p]
        widths = [b-a for a,b in runs]
        seams = [(x[a-1],x[b] if b<len(x) else None) for a,b in runs]
        pool = Counter(x[i] for i in test.free[p])
        groups,sizes,mass = composition(pool,widths,seams)
        by_type,counts,mix,base = subsets(sizes,mass)
        assert {str(h*h):n for h,n in base.items()}==exact[p]['hist']
        m = sum(sizes)
        assert all(counts[k]==comb(m,k) for k in range(m+1))
        assert mix[m][m*m]==1
        models[p] = mix
        common = set.intersection(*(set(x[a:b]) for a,b in runs if b-a>=5))
        obs = tuple(len(common&set(g)) for g in groups)
        assert obs in mass
        out['panels'][p] = dict(groups=groups,seen=obs,feasible=counts,
                                compatible=[comb(len(common),k) for k in range(m+1)],
                                compositions=len(mass),classes=len(by_type),laws=mix)
        print(p,m,len(common),len(mass),len(by_type),flush=True)

    def evaluate(k,affected):
        law = convolve(mix[k if p in affected else 0] for p,mix in models.items())
        return dict(lower=sum(v for i,v in law.items() if i<=exact['total']['full']['observed']),
                    power=sum(v for i,v in law.items() if i>=cutoff),
                    mean=sum(i*v for i,v in law.items()),minimum=min(law))
    out['all'] = [evaluate(k,models) for k in range(3)]
    out['E3'] = [evaluate(k,{'E3'}) for k in range(27)]
    out['seconds'] = monotonic()-start
    print(out['all'],out['E3'][9],out['E3'][10])
    (OUT/'required.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
