"""Smallest wildcard certificate among projections keeping all O and E."""
from collections import Counter
from itertools import product,combinations
from time import perf_counter
import json
from screen import OUT,load,formats


def gaps(indices,n):
    return tuple(b-a-1 for a,b in zip((-1,)+indices,indices+(n,)))


def tuples(y,a,b):
    if a==b:
        yield from combinations([i for i,v in enumerate(y) if v==a],9)
        return
    for os in combinations([i for i,v in enumerate(y) if v==a],5):
        for es in combinations([i for i,v in enumerate(y) if v==b],4):
            seq = tuple(sorted(os+es))
            if ''.join('O' if y[t]==a else 'E' for t in seq)==PATTERN:
                yield seq


def accepts(y,a,b,g):
    i = g[0]
    for k,s in enumerate(PATTERN):
        v = a if s=='O' else b
        while i<len(y) and y[i]!=v:
            i += 1
        if i==len(y):
            return False
        i += 1+g[k+1]
    return i<=len(y)


def main():
    t = perf_counter()
    candidates = []
    summary = {}
    for name,(c,d,_,_) in load().items():
        hist = Counter(c)
        pairs = [(a,b) for a in hist for b in hist if hist[a]>=5 and hist[b]>=4]
        summary[name] = dict(pairs=len(pairs),directions=[])
        for rev in (False,True):
            y = d[::-1] if rev else d
            count = 0
            for a,b in pairs:
                seqs = list(tuples(y,a,b))
                count += len(seqs)
                candidates.append((name,rev,c[::-1] if rev else c,a,b,
                                   [(seq,gaps(seq,len(y))) for seq in seqs]))
            summary[name]['directions'].append(count)
    vecs = []
    for p,ss in formats():
        for s in ss:
            x = p+s
            loc = tuple(i for i,a in enumerate(x) if a in 'OE')
            assert ''.join(x[i] for i in loc)==PATTERN
            g = gaps(loc,len(x))
            vecs.append(g)
            for y in (x,'*'.join(x)):
                assert accepts(y,'O','E',g)
                assert any(all(i<=j for i,j in zip(g,gaps(q,len(y)))) for q in tuples(y,'O','E'))
    base = vecs[0]
    assert all(all(i<=j for i,j in zip(base,v)) for v in vecs)
    weaker,zero = [],[]
    for g in sorted(product(*(range(n+1) for n in base)),key=lambda g:(sum(g),g)):
        if zero and sum(g)>sum(zero[0]):
            break
        witness = None
        for name,rev,y,a,b,seqs in candidates:
            valid = [q for q,available in seqs if all(i<=j for i,j in zip(g,available))]
            assert bool(valid)==accepts(y,a,b,g)
            if valid:
                witness = (name,rev,valid[0])
        if witness:
            weaker.append([g,witness])
        else:
            zero.append(g)
    assert zero
    result = dict(pattern=PATTERN,summary=summary,vectors=vecs,minimum=zero[0],ties=len(zero),
                  checked=len(weaker)+len(zero),witnesses=weaker)
    print(summary,PATTERN,vecs,len(weaker),len(zero),zero[0],perf_counter()-t)
    (OUT/'certificate.json').write_text(json.dumps(result,indent=1)+'\n')


PATTERN = 'OOEEEOOOE'
if __name__=='__main__':
    main()
