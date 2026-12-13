"""Full W587 decision and shuffled coverage."""
from collections import Counter
from itertools import product
from time import perf_counter
from common import *


def tiny():
    words=[''.join(w) for k in range(1,5) for w in product('AB',repeat=k)]
    count=comps=0
    for pair in product(words,repeat=2):
        for rule in RULES:
            x=b''.join(wordcode(w,rule,{'A':0,'B':2}) for w in pair)
            assert x==b''.join(independent(w,rule,{'A':0,'B':2}) for w in pair)
            for k in range(1,len(x)+1):
                for a in range(len(x)-k+1):
                    y=bytes(255-v for v in x[a:a+k])
                    got=match(x,y)
                    for b,d in enumerate(got):
                        for i in range(k):
                            if any((x[b+i]==x[b+j])!=(y[i]==y[j]) for j in range(i)):
                                assert d==i
                                break
                        else:
                            assert d==k
                    count+=1
                    comps+=len(got)
    return dict(pairs=len(words)**2,crops=count,comparisons=comps)


def controls(sources):
    rows=[]
    for i in range(24):
        lang,rule=list(product(LANGS,RULES))[i%8]
        runos,abc,codes=sources[lang]
        r=rng('crop',i)
        idx=r.randrange(50)
        x=b''.join(codes[rule][w] for w in runos[idx])
        m=WIDTHS[i%9]
        start=[0,len(x)-m,r.randrange(1,len(x)-m)][i//8]
        crop=x[start:start+m]
        chart=dict(zip(sorted(set(crop)),r.sample(range(83),len(set(crop)))))
        y=bytes(chart[v] for v in crop)
        j=r.choice([k for k,v in enumerate(y) if y.count(v)>1])
        bad=bytearray(y)
        bad[j]=r.choice(sorted(set(range(83))-set(y)))
        positive=match(x,y)
        negative=match(x,bytes(bad))
        assert positive[start]==m and negative[start]<m
        rows.append([lang,rule,idx+1,start,m,j,positive.count(m),negative.count(m),negative[start]])
    return rows


def prepare():
    sources={}
    meta={}
    for lang in LANGS:
        runos=book(lang)
        abc=alphabet(runos)
        words=set(w for run in runos for w in run)
        codes={rule:{w:wordcode(w,rule,abc) for w in words} for rule in RULES}
        assert all(v==independent(w,rule,abc) for rule,d in codes.items() for w,v in d.items())
        sources[lang]=(runos,abc,codes)
        meta[lang]=dict(sha256=sha256(BOOKS[lang].read_bytes()).hexdigest(),
                        runos=len(runos),words=sum(map(len,runos)),letters=''.join(abc),
                        maxlen=max(map(len,words)),unique=len(words),
                        sizes=[sum(len(w)+1 for w in run) for run in runos])
    return sources,meta


def scan(runs,codes,packet,detail):
    streams=[b''.join(codes[w] for w in run) for run in runs]
    summary=[]
    for y in packet:
        hist=Counter()
        hits=[]
        best=0
        total=0
        for ri,x in enumerate(streams,1):
            values=match(x,y)
            best=max(best,max(values))
            if detail:
                hist.update(values)
            total+=len(values)
            start=values.find(bytes([len(y)]))
            while start>=0:
                hits.append([ri,start])
                start=values.find(bytes([len(y)]),start+1)
        if detail:
            assert sum(hist.values())==total and hist[len(y)]==len(hits)
            summary.append(dict(starts=total,hits=hits,maxprefix=best,hist=dict(sorted(hist.items()))))
        else:
            summary.append([len(hits),best])
    return summary


if __name__=='__main__':
    t=perf_counter()
    small=tiny()
    sources,meta=prepare()
    plants=controls(sources)
    print(small,plants,flush=True)
    check=perf_counter()-t
    dump('checks.json',dict(tiny=small,plants=plants,books=meta,seconds=check))
    packet,hashes=eyes()
    for case in range(-1,39):
        data={}
        for lang,(original,abc,codes) in sources.items():
            runs=[list(run) for run in original]
            if case>=0:
                r=rng('words-'+lang,case)
                for run in runs:
                    r.shuffle(run)
            for rule in RULES:
                data[lang+'-'+rule]=scan(runs,codes[rule],packet,case<0)
        if case<0:
            main=perf_counter()-t-check
            dump('exact.json',dict(hashes=hashes,panels=PANELS,counts=data,seconds=main))
            print({k:[(len(a['hits']),a['maxprefix']) for a in v] for k,v in data.items()},flush=True)
            shuffles=[]
        else:
            shuffles.append(data)
            if case%10==0: print(case,perf_counter()-t,flush=True)
    dump('shuffles.json',dict(draws=shuffles,seconds=perf_counter()-t-check-main))
    print('total seconds',perf_counter()-t)
