"""Full structural calibration, 24 legal packets plus 24 paired collisions."""
from common import *
from time import perf_counter
from collections import Counter


def plant(src,case,head):
    rng=Random(seed('plant',case))
    good,bad,info=[],[],[]
    for w in WIDTHS:
        start=rng.randrange(src.n-len(src.ends)*(w-1))
        for r,end in enumerate(src.ends):
            if start+w<=end: break
            start+=w-1
        mask=src.mask[start:start+w]
        sp=rng.sample([i for i in range(83) if i!=head],2)
        assert sum(mask)>=2
        y=[]
        k=0
        for bit in mask:
            if bit:
                y.append(sp[k%2])
                k+=1
            else:
                x=rng.randrange(83)
                while x in sp or x==(y[-1] if y else head): x=rng.randrange(83)
                y.append(x)
        z=y.copy()
        i=rng.choice([a for a in range(w) if mask[a]])
        z[i]=rng.choice([x for x in y if x not in sp and x!=(y[i-1] if i else head)
                         and (i+1==w or x!=y[i+1])])
        for a,b in ((y,True),(z,False)):
            assert legal(a,head)
            assert explicit(a,mask)==(b,b)
            one=Source([''.join(' ' if v else 'X' for v in mask)])
            # Source constructs mask from the string verbatim, even at the edges.
            assert one.scan([bytes(a)])[0]==[(int(b),int(b))]
        good.append(bytes(y))
        bad.append(bytes(z))
        info.append([r+1,start-(src.ends[r-1] if r else 0),i])
    return good,bad,info


def totals(src,y,mask=None):
    counts,_=src.scan(y,mask)
    return [sum(x>0 for x in row) for row in zip(*counts)]


def check_words(src,mask):
    start=0
    for end,run in zip(src.ends,src.runos):
        assert sorted(map(len,mask[start:end].split(b'\1')))==sorted(map(len,run.split()))
        start=end


def trial(src,head,y,label):
    t=perf_counter()
    obs=totals(src,y)
    hist=[]
    for arm in ['N1','words']:
        dist=Counter()
        for rep in range(199):
            key=seed(f'{arm}-{label}',rep)
            if arm=='N1':
                draw=n1(head,y,key)
                result=totals(src,draw)
            else:
                mask=src.shuffle(key)
                if rep==0: check_words(src,mask)
                result=totals(src,y,mask)
            dist[tuple(result)]+=1
        hist.append(sorted([*k,v] for k,v in dist.items()))
    numerators=[[1+sum(line[2] for line in h if line[i]>=obs[i]) for h in hist] for i in range(2)]
    calls=[x==9 and max(p)<=2 for x,p in zip(obs,numerators)]
    return dict(observed=obs,hist=hist,p200=numerators,calls=calls,seconds=round(perf_counter()-t,4))


def main():
    t=perf_counter()
    head,_,_=eyes()
    sources={l:Source(verse(l)) for l in BOOKS}
    rows=[]
    for case in range(24):
        l=list(BOOKS)[case%2]
        src=sources[l]
        good,bad,info=plant(src,case,head)
        rows.append(dict(case=case,edition=l,windows=info,
                         positive=trial(src,head,good,f'pos-{case}'),
                         negative=trial(src,head,bad,f'neg-{case}')))
        print(case,l,rows[-1]['positive']['calls'],rows[-1]['negative']['calls'],round(perf_counter()-t,2),flush=True)
    summary={k:list(map(sum,zip(*(r[k]['calls'] for r in rows)))) for k in ('positive','negative')}
    print(summary)
    dump('calibration.json',dict(rows=rows,summary=summary,seconds=perf_counter()-t))


if __name__=='__main__': main()
