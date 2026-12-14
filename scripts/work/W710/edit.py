"""Lower bound for an edit anywhere. Split the target, never the source in advance."""
from collections import Counter
import itertools
from common import C,GEN,OUT,P,S,I,H,bind,BOOKS,book,panels,random,time,write,indep,decks,digest
from masks import patterns,Set

lib=C.CDLL(str(GEN/'edit.dylib'))
cheap=bind(lib,'cheap_all',[P,I,S,I,I,P],I)
opposite=bind(lib,'opposite',[P,I,S,I,I,I,P,P,P])
slow=bind(lib,'recursive_test',[P,I,S,I,I,P])

def half(d,w,p,reverse):
    v=patterns(d,w,p)
    if reverse:
        v=[int(format(x,'032b')[::-1],2) for x in v]
    return (Set*len(v))(*v)

def gaps(u,k,left,t=0,i=0,steps=()):
    if i+max(0,k-t-left)>len(u): return
    if t==k:
        if i+left<=len(u): yield steps
        return
    if i<len(u):
        yield from gaps(u,k,left,t+1,i+1,steps+((u[i],t),))
    if left:
        yield from gaps(u,k,left-1,t+1,i,steps)
        if i<len(u): yield from gaps(u,k,left-1,t,i+1,steps)

def brute(u,v,k,limit):
    cache={0:0}
    best=limit+1
    cnt=0
    for g in range(limit+1):
        for path in gaps(u,k,g):
            cnt+=1
            by={}
            for c,t in path: by[c]=by.get(c,0)|(1<<t)
            for x in by.values():
                if x not in cache:
                    cache[x]=min(bin(x&~z).count('1') for z in v)
            best=min(best,g+sum(cache[x] for x in by.values()))
    return best,cnt

def checks():
    rng=random.Random(710)
    count=Counter()
    for lang in BOOKS:
        text,_=book(lang)
        for deck in decks().values():
            i=rng.randrange(len(text)-165)
            s=text[i:i+165]
            word=s[35:99]
            heads=rng.sample(range(83),30)
            steps=rng.choices(range(1,83),k=30)
            tapes=[[deck[(b+i*d)%83] for i in range(83)] for b,d in zip(heads,steps)]
            p=tapes[word[0]][0]
            w=bytes(indep.encode(tapes,word,p))
            for j in (0,1):
                m=half(deck,w[32*j:32*j+32],p if not j else w[31],not j)
                q=word[32*j:32*j+32]
                if not j: q=q[::-1]
                for h,seq in enumerate((q,q[:8]+q[9:],q[:1]+bytes([10])+q[1:21]+q[22:])):
                    x=seq+s
                    a=(C.c_ubyte*(len(x)+1))()
                    b=(C.c_ubyte*(len(x)+1))()
                    cheap(m,len(m),x,len(x),2,a)
                    slow(m,len(m),x,len(x),2,b)
                    assert bytes(a)==bytes(b) and a[0]<=h
                    val,n=brute(x[:34],list(m),32,2)
                    assert val==a[0]
                    count['explicit_alignments']+=n
                    count['compared_boundaries']+=len(a)
                    count['plants']+=1
    # Exhaustive tiny path count versus lattice path multinomials.
    import math
    for k in range(1,8):
        for g in range(4):
            expected=0
            for added in range(min(g,k)+1):
                lost=g-added
                expected+=math.comb(k+lost,lost)*math.comb(k,added)
            assert sum(1 for _ in gaps(bytes(k+g),k,g))==expected
            count['tiny_paths']+=expected
    return count

def evaluate(text,left,right,cut=2):
    n=len(text)
    rev=text[::-1]
    a,b=((C.c_ubyte*(n+1))() for _ in range(2))
    t=time.monotonic()
    size=cheap(left,len(left),rev,n,cut,a)
    cheap(right,len(right),text,n,cut,b)
    lo=[bytes(a)[::-1],bytes(b)]
    count=[Counter(row) for row in lo]
    at=time.monotonic()
    stats=(H*(cut+1))()
    opposite(left,len(left),rev,n,cut,2*cut+1,a,b,stats)
    opposite(right,len(right),text,n,cut,2*cut+1,b,a,stats)
    accepted=Counter(x+y for x,y in zip(bytes(a)[::-1],bytes(b)) if x+y<=2*cut+1)
    return dict(boundaries=n+1,two_gap_paths=size,cheap=count,sha=list(map(digest,lo)),
                opposite=stats[:],admitted=accepted,seconds=[at-t,time.monotonic()-at])

def main():
    start=time.monotonic()
    tests=checks()
    print(tests,flush=True)
    data={lang:book(lang)[0] for lang in BOOKS}
    rows={}
    ws,_=panels()
    for name,d in decks().items():
        for f,both in ws.items():
            for side,w in zip(('E1','E4'),both):
                tag=f'{name}-c{f}-{side}'
                left=half(d,w[:32],-1 if f==1 else 5,True)
                right=half(d,w[32:],w[31],False)
                for lang,text in data.items():
                    r=evaluate(text,left,right)
                    rows[lang+'-'+tag]=r
                    print(lang,tag,r['cheap'],r['opposite'],r['admitted'],r['seconds'],flush=True)
    write('edit.json',dict(controls=tests,eye=rows,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
