"""Finite conditional first and second moments of the five-bin profile."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import groupby, product, permutations
from math import comb, prod, sqrt
from statistics import mean
import time
from packets import LANG, ARMS, design, parameters, rng, save
from profiles import PAIRS
from law import histogram, ratios


def outer(x):
    return [x[i]*x[j] for i,j in PAIRS]


def vector(x):
    return [1]+list(x)+outer(x)


def blank():
    return [0]*21


def add(a,b,m=1):
    for i,x in enumerate(b):
        a[i] += x*m


@lru_cache(None)
def component(k,runs):
    states = {((k,0,0,0,0,0),0):1}
    for size in runs:
        for t in range(size):
            layer = Counter()
            for (bins,last),w in states.items():
                for j,count in enumerate(bins):
                    mult = count-int(t>0 and j==last)
                    if mult:
                        h = list(bins)
                        h[j] -= 1
                        new = min(j+1,5)
                        h[new] += 1
                        layer[tuple(h),new] += w*mult
            states = layer
    result = defaultdict(blank)
    for (bins,last),w in states.items():
        add(result[k-bins[0]],vector(bins[1:]),w)
    assert sum(v[0] for v in result.values())==k**len(runs)*(k-1)**(sum(runs)-len(runs))
    return dict(result)


def convolve(left,right):
    out = defaultdict(blank)
    for a,x in left.items():
        for b,y in right.items():
            z = out[a+b]
            z[0] += x[0]*y[0]
            for i in range(1,6):
                z[i] += x[0]*y[i]+x[i]*y[0]
            for k,(i,j) in enumerate(PAIRS,6):
                z[k] += x[0]*y[k]+x[k]*y[0]+x[1+i]*y[1+j]+x[1+j]*y[1+i]
    return out


def panel(word,b):
    runs = defaultdict(list)
    for c,group in groupby(word):
        runs[c].append(len(list(group)))
    h = {0:[1]+[0]*20}
    chunks = [component(b[c],tuple(sorted(r))) for c,r in runs.items()]
    for chunk in sorted(chunks,key=len):
        h = convolve(h,chunk)
    assert {d:[row[0],row[1],row[6]] for d,row in h.items()}==histogram(word,b)
    for d,row in h.items():
        assert sum(row[1:6])==row[0]*d
        assert sum(row[6:11])+2*sum(row[11:])==row[0]*d*d
    return h


def avoid(h,n,m):
    total = sum(v[0] for v in h.values())
    rows = [[0.]*21 for _ in range(m-min(h)+1)]
    for d,v in h.items():
        norm = [x/total/n**(0 if i==0 else 1 if i<=5 else 2) for i,x in enumerate(v)]
        for row,p in zip(rows,ratios(m,d)):
            add(row,norm,p)
    return rows


def joint(hists,lengths,m=83):
    # Sum unnormalized moments of the average and each individual panel.
    r = len(lengths)
    result = [0.]*(21+20*r)
    for j,terms in enumerate(zip(*(avoid(h,n,m) for h,n in zip(hists,lengths)))):
        w = (-1)**j*comb(m-1,j)*prod(t[0] for t in terms)
        individual = [[x/t[0] for x in t[1:]] for t in terms]
        sums = [sum(col)/r for col in zip(*individual)]
        raw = vector(sums[:5])
        squares = list(zip(*(outer(x) for x in individual)))
        for k,col in enumerate(squares):
            raw[k+6] += (sums[5+k]-sum(col)/r)/r
        raw += sum(individual,[])
        if j==0:
            uncond = raw
        add(result,raw,w)
    assert 0<result[0]<=1+1e-10
    return result,uncond


def summarize(v,r=9):
    p = v[0]
    v = [x/p for x in v]
    mu = v[1:6]
    square = v[6:21]
    panels = [v[i:i+20] for i in range(21,len(v),20)]
    assert len(panels)==r
    mean_square = [sum(x)/r for x in zip(*(y[5:] for y in panels))]
    average_var = [sum(x)/r for x in zip(*[[a-b for a,b in zip(y[5:],outer(y))] for y in panels])]
    var = [x-y for x,y in zip(square,outer(mu))]
    mixed = [x/r for x in average_var]
    spread = [r/(r-1)*(x-y) for x,y in zip(mean_square,square)]
    independent = [r/(r-1)*(x-y-z) for x,y,z in zip(mean_square,outer(mu),mixed)]
    assert all(x>=-1e-10 for a in (var,mixed,spread,independent) for x in a[:5])
    return dict(weight=p,mu=mu,variance=var,mixed_variance=mixed,spread=spread,mixed_spread=independent)


def norm(x):
    return sqrt(sum(z*z*(1 if i<5 else 2) for i,z in enumerate(x)))


def contrast(a,b):
    diff = {k:[x-y for x,y in zip(a[k],b[k])] for k in a if k!='weight'}
    out = {'differences':diff,'norms':{k:norm(v) for k,v in diff.items()}}
    for k in ('spread','variance'):
        for label,row in [('scaled',a),('packet',b),('gap',diff)]:
            out[label+'_'+k+'_shift'] = norm([x-y for x,y in zip(row[k],row['mixed_'+k])])
    return out


def tiny():
    cases = 0
    for n in range(1,7):
        for mask in product([0,1],repeat=n-1):
            runs = [1]
            for cut in mask:
                if cut:
                    runs.append(1)
                else:
                    runs[-1] += 1
            for k in range(1,5):
                h = defaultdict(blank)
                for seq in product(range(k),repeat=n):
                    if all(cut or a!=b for cut,a,b in zip(mask,seq,seq[1:])):
                        counts = Counter(min(5,x) for x in Counter(seq).values())
                        add(h[len(set(seq))],vector([counts[i] for i in range(1,6)]))
                assert h==component(k,tuple(runs))
                cases += 1
    words = ['ABA','AAAA','ABABA']
    b = dict(A=2,B=1)
    groups = []
    for word in words:
        group = []
        for seq in product(*[range(2) if c=='A' else [2] for c in word]):
            if any(x==y for x,y in zip(seq,seq[1:])):
                continue
            for perm in permutations(range(4)):
                if perm[seq[0]]==0:
                    group.append(tuple(perm[x] for x in seq))
        groups.append(group)
    total = prod(map(len,groups))
    accepted = 0
    ref = [0.]*81
    for wires in product(*groups):
        if len(set(sum(wires,())))!=4:
            continue
        accepted += 1
        rows = [[sum(w.count(i)==k for i in range(4))/len(w) for k in range(1,6)] for w in wires]
        add(ref,vector([sum(x)/3 for x in zip(*rows)])+sum([vector(x)[1:] for x in rows],[]))
    pred,_ = joint([panel(w,b) for w in words],list(map(len,words)),4)
    err = max(abs(x/total-y) for x,y in zip(ref,pred))
    assert 0<accepted<total and err<1e-10
    return dict(cases=cases,toy=total,accepted=accepted,error=err)


def main():
    start = time.perf_counter()
    audit = tiny()
    print(audit,flush=True)
    results = {}
    for lang in LANG:
        texts,par = parameters(lang)
        sums = {a:[[0.]*201 for _ in range(2)] for a in ARMS}
        for i in range(256):
            for arm in ARMS:
                words,banks = design(rng(lang+'-exact',i),texts[14:],arm,par)
                if arm=='scaled':
                    first = words
                assert words==first
                histories = [panel(w,b) for w,b in zip(words,banks)]
                for row,v in zip(sums[arm],joint(histories,list(map(len,words)))):
                    add(row,v,1/256)
            if (i+1)%64==0:
                print(lang,i+1,time.perf_counter()-start,flush=True)
        for k,name in enumerate(('covered','all')):
            result = {a:summarize(sums[a][k]) for a in ARMS}
            result['contrast'] = contrast(*(result[a] for a in ARMS))
            results[lang+'-'+name] = result
    save('exact',dict(results=results,audit=audit,seconds=time.perf_counter()-start))


if __name__=='__main__':
    main()
