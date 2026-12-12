"""Enumerate overlaps of frequency profiles modulo renaming and score every order."""
import itertools as it
import time,json
from collections import Counter
from fractions import Fraction
import screen as s
import replay as r


def catalogs(x,y):
    # All partial matchings between the two supports. Signature (i,j)
    # denotes i occurrences on leg one paired with j occurrences on two.
    x=sorted(Counter(x).values(),reverse=True)
    y=sorted(Counter(y).values(),reverse=True)
    seen=set()
    for n in range(min(len(x),len(y))+1):
        for ix in it.combinations(range(len(x)),n):
            for iy in it.permutations(range(len(y)),n):
                sig=tuple(sorted([(x[i],y[j]) for i,j in zip(ix,iy)]+
                                 [(v,0) for i,v in enumerate(x) if i not in ix]+
                                 [(0,v) for i,v in enumerate(y) if i not in iy]))
                if sig not in seen:
                    seen.add(sig)
                    yield sig


def permutations(sig,t):
    return sorted(set(it.permutations([i for i,pair in enumerate(sig) for _ in range(pair[t])])))


def orders(sig):
    hist=Counter()
    excerpt=Counter()
    perfect=Counter()
    overlap=sum(min(i,j) for i,j in sig)
    for x,y in it.product(permutations(sig,0),permutations(sig,1)):
        a,b=s.score(x,y)
        assert r.dp(x,y)==(a,b)
        hist[a-b]+=1
        if a==min(len(x),len(y)): excerpt[a-b]+=1
        if a==overlap: perfect[a-b]+=1
    return dict(signature=sig,overlap=overlap,hist=hist,excerpt=excerpt,perfect=perfect)


def convolve(x,y,rep=False):
    d=Counter()
    for a,b in it.product(x,y):
        if not rep or min(a,b)>0:
            d[a+b]+=x[a]*y[b]
    return d


def compare(x,y):
    hist=convolve(x['hist'],y['hist'])
    peaks=convolve(x['hist'],y['hist'],True)
    p=Fraction(hist[max(hist)],sum(hist.values())) if peaks else Fraction(1)
    row=dict(shared=[x['overlap'],y['overlap']],peak=max(peaks,default=None),p=float(p),
             ratio=str(p),excerpt_total=sum(x['excerpt'].values())*sum(y['excerpt'].values()))
    for key in ['excerpt','perfect']:
        pos=convolve(x[key],y[key],True)
        total=sum(x[key].values())*sum(y[key].values())
        num=sum(v for i,v in pos.items() if 20*sum(w for j,w in hist.items() if j>=i)<=sum(hist.values()))
        row[key]=[num,total]
    return row


if __name__=='__main__':
    start=time.monotonic()
    b=s.inputs()
    free,sides,dup=s.design(b)
    groups=s.strata(b,sides)
    profiles={}
    for k in ('P04R','P08R'):
        seqs=s.filters(b,sides[k])
        palette=[]
        for (p,idx),seq,mp in zip(sides[k][0],seqs,sides[k][1:]):
            assert (p,sorted(i for i,v in seq)) in groups
            masks=[m for legs,f,h in sides.values() for (q,ix),m in zip(legs,[f,h])
                   if q==p and seq[0][0] in ix]
            palette.append({mp[v] for v in mp if all((v in m)==(b[p][seq[0][0]] in m) for m in masks)})
        assert len(set.intersection(*palette))>=sum(map(len,seqs))
        profiles[k]=[orders(sig) for sig in catalogs(*[[v for i,v in seq] for seq in seqs])]
    joint=[dict(indices=[i,j],**compare(x,y)) for i,x in enumerate(profiles['P04R'])
           for j,y in enumerate(profiles['P08R'])]
    print([(k,len(v),sum(sum(r['hist'].values()) for r in v)) for k,v in profiles.items()])
    for alpha in [.05,.025]:
        valid=[z for z in joint if z['p']<=alpha]
        print(alpha,len(valid),sorted(set(tuple(z['shared']) for z in valid)),
              min(valid,key=lambda z:(sum(z['shared']),z['p'])))
    print('excerpts',[z for z in joint if z['excerpt_total']])
    for a in range(2,6):
        for d in range(2,7):
            cells=[z for z in joint if z['shared']==[a,d]]
            print(a,d,len(cells),min(z['p'] for z in cells),max(z['p'] for z in cells))
    print(time.monotonic()-start)
    (s.OUT/'profiles.json').write_text(json.dumps(dict(profiles=profiles,joint=joint),indent=1)+'\n')
