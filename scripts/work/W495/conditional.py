"""Enumerate the conditional bridge null, respecting both tokenizations."""
from replay import *
from fractions import Fraction
from math import comb,prod

def score(s,g):
    def pairs(xs): return sum(comb(n,2) for n in Counter(xs).values())
    d=pairs(s)+pairs(g)-2*pairs(zip(s,g))
    assert d==sum((s[i]==s[j])!=(g[i]==g[j]) for i in range(37) for j in range(i))
    return d

def conditional(lang,groups,g):
    index={}
    for mode in range(2):
        d=[]
        recount(groups,mode,g,d)
        for entry in d:
            key=entry['runo'],entry['word']
            index.setdefault(key,{})[mode]=entry
    for (r,first),entries in index.items():
        row=groups[r-1]
        end=first+len(next(iter(entries.values()))['text'].split())-1
        bridge=tuple(w for w,n in row[first+1:end])
        assert row[first][0]==row[end][0]
        # One flanking letter per side suffices for detecting a merged endpoint.
        pre=row[first-1][0][-1:] if first else ''
        post=row[end+1][0][:1] if end+1<len(row) else ''
        hist=Counter()
        orders=sorted(set(itertools.permutations(bridge)))
        obs=None
        for perm in orders:
            words=[row[first][0],*perm,row[end][0]]
            sample=[(w,None) for w in ([pre] if pre else [])+words+([post] if post else [])]
            values={}
            for mode in range(2):
                tok,cuts,pos=tape(sample,mode)
                i=int(bool(pre))
                if cuts.get(i)==i and cuts.get(i+28)==i+len(words)-1:
                    s=tok[i:i+37]
                    assert s[:9]==s[-9:]
                    values[mode]=score(s,g)
            if perm==bridge:
                assert values=={m:e['errors'] for m,e in entries.items()}
                obs=min(values.values())
            if values.keys()==entries.keys(): hist[min(values.values())]+=1
        assert obs is not None
        yield dict(lang=lang,runo=r,word=first,views=sorted(entries),orders=len(orders),
                   accepted=sum(hist.values()),hist=hist,observed=obs)

if __name__=='__main__':
    start=time.monotonic()
    g=eye()
    rows=[row for lang in BOOKS for row in conditional(lang,independent(lang),g)]
    best=min(x['observed'] for x in rows)
    total=prod(x['accepted'] for x in rows)
    above=prod(sum(n for k,n in x['hist'].items() if k>best) for x in rows)
    out=dict(rows=rows,minimum=best,total=total,le=total-above,p=str(Fraction(total-above,total)),
             seconds=time.monotonic()-start)
    print(out)
    save('conditional.json',out)
