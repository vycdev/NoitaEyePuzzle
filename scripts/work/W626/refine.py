from combine import *
from capacity import pack,independent
from functools import lru_cache

@lru_cache(None)
def fit(w,d):
    v=pack(w,d)
    assert v==independent(w,d)
    return v

def audit(words,y,a,b,lens):
    idx,ds=domain(words,y,a,b,lens)
    assert all(ds.values())
    counts=Counter(y)
    cells=defaultdict(list)
    for i,x in zip(idx,y):
        if counts[x]>1:cells[i].append(x)
    def check(i,g,x=None,t=None):
        d=tuple(sorted(((t,) if u==x else tuple(sorted(ds[u])) for u in g),key=lambda q:(len(q),q)))
        return fit(words[i],d)
    for i,g in cells.items():
        if not check(i,g):return ('local',i)
    again=True
    while again:
        again=False
        for i,g in cells.items():
            for x in sorted(set(g)):
                drop={t for t in ds[x] if not check(i,g,x,t)}
                if drop:
                    ds[x]-=drop
                    if not ds[x]:return ('support',i)
                    again=True
    return ('survive',-1)

def main():
    start=perf_counter()
    wire=eyes()[1][4]
    vv={l:verse(l) for l in BOOKS}
    plants_done=0
    for lang in BOOKS:
        for i,w in enumerate(vv[lang][:12]):
            g=rng('refine'+lang,i)
            z=[]
            lens=[]
            for word in w:
                p=fold(''.join(g.sample(word,len(word))),1,0)
                if len(word)%2 and g.randrange(2):p=p[:-1]
                z.extend(g.sample(p,len(p)))
                lens.append(len(p))
                if len(z)>=135:break
            assert audit(w,codes(z[:135]),0,0,lens)[0]=='survive'
            plants_done+=1
    hist=Counter()
    bad=Counter()
    remaining=[]
    path=TMP/'layouts.txt'
    assert sha256(path.read_bytes()).hexdigest()==json.loads((OUT/'combine.json').read_text())['sha256']
    for line in path.read_text().splitlines():
        key,*data=line.split()
        h,a,b,*lens=map(int,data)
        w=vv[key[:2]][h-1][::1-2*int(key[2])]
        t,i=audit(w,wire,a,b,lens)
        hist[key+t]+=1
        if t=='survive':remaining.append(line)
        else:bad[(key,i)]+=1
    print(hist,fit.cache_info(),flush=True)
    save('refine',dict(elapsed=perf_counter()-start,hist=hist,plants=plants_done,checks=fit.cache_info().misses,
                       conflicts=[[k,i,c] for (k,i),c in sorted(bad.items())],examples=remaining[:3]))
if __name__=='__main__':
    main()
