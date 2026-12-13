from fold import *
from trim import arr,c_int,CDLL
from itertools import combinations

def compute(words,y):
    letters=''.join(words)
    assert len(set(letters))<=32 and max(Counter(y).values())<=6
    n=sum((len(w)+1)//2 for w in words)
    out=(c_int*(n-len(y)+1))()
    lib.pairscan(len(y),arr(y),len(words),arr(list(map(len,words))),arr(codes(letters)),out)
    return list(out)

def slow(words,y):
    allsets=[]
    for w in words:
        bag={tuple(sorted(p)) for p in combinations(w,2)}
        if len(w)%2:
            bag.update((a,) for a in w)
        allsets.extend([bag]*((len(w)+1)//2))
    ans=[]
    for i in range(len(allsets)-len(y)+1):
        keep=0
        for sign,n in Counter(y).items():
            sets=[allsets[i+j] for j,x in enumerate(y) if x==sign]
            keep+=next(q for q in range(n,0,-1) if any(set.intersection(*c) for c in combinations(sets,q)))
        ans.append(len(y)-keep)
    return ans

def main():
    start=perf_counter()
    global lib
    lib=CDLL(str(TMP/'pair.dylib'))
    tiny=0
    vocab=[''.join(w) for n in range(1,4) for w in product('AB',repeat=n)]
    for words in product(vocab,repeat=3):
        for y in product(range(2),repeat=3):
            assert compute(words,y)==slow(words,y)
            tiny+=1
    _,yy,_=eyes()
    rows={}
    plants=0
    for lang in BOOKS:
        vv=verse(lang)
        for k in range(12):
            g=rng('pair'+lang,k)
            for h in g.sample(range(50),50):
                words=[''.join(g.sample(w,len(w))) for w in vv[h]]
                z=stream(words,0,0)[0]
                i=g.randrange(len(z)-W[0]+1)
                y=codes(z[i:i+W[0]])
                if max(Counter(y).values())<=6 and max(y)<83:
                    assert compute(words,y)[i]==0
                    plants+=1
                    break
            else:
                raise AssertionError
        for rev in range(2):
            block=[]
            for k,wire in enumerate(yy):
                y=wire[::-1] if rev else wire
                hist=Counter()
                best=(999,)
                for h,words in enumerate(vv,1):
                    a=compute(words,y)
                    hist.update(a)
                    v=min(a)
                    best=min(best,(v,h,a.index(v)))
                block.append(dict(hist=hist,best=best))
                print(lang,rev,k,best,flush=True)
            rows[lang+str(rev)]=block
    save('pair',dict(rows=rows,elapsed=perf_counter()-start,tiny=tiny,plants=plants))
if __name__=='__main__':
    main()
