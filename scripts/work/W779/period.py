"""Variable short digit streams without restrictions on alphabet shape."""
from common import *

dll=ct.CDLL(str(GEN/'period.dylib'))
dll.periods.argtypes=[I,I,I,I,B8,B8,B8,I,I,I32,ct.c_double]
budget=np.full(2,450.)


def solve(rows,maps,period,cap):
    h,m=maps[0].shape
    lengths=arr(list(map(len,rows)))
    y=arr([list(row)+[0]*(h-len(row)) for row in rows])
    out=np.empty((2,m,m,m),'i4')
    for i,mp in enumerate(maps[::-1]):
        t0=time.process_time()
        status=dll.periods(i,m,h,len(rows),lengths,y,mp,period,cap,out[i],budget[i])
        budget[i]-=time.process_time()-t0
        if status:
            raise TimeoutError
    assert np.array_equal(*out)
    return out[0]


def digits(period,q,u,v,m,h):
    if period==3:
        return ([u,v,q]*h)[:h]
    return [([u,v][j%2]+j//2*q)%m for j in range(h)]


def tiny():
    counts=Counter()
    for m,h,n2 in ((3,4,2),(4,3,2)):
        rr=rng(f'tiny-cycle/{m}')
        f=arr([rr.sample(range(m),m) for _ in range(h)])
        pair=f,arr(f.argsort(axis=1))
        for p in (2,3):
            for a in range(2,m):
                allowed=defaultdict(set)
                for q,u,v in product(range(m),repeat=3):
                    stream=digits(p,q,u,v,m,h)
                    for sub in permutations(range(1,m),a-1):
                        x=list(sub)+[0]
                        def possible(length):
                            rows=[]
                            for plain in product(range(a),repeat=length):
                                b=0
                                out=[]
                                for t,c in enumerate(plain):
                                    out.append(int(f[b,(x[c]+stream[t-b])%m]))
                                    if x[c]==0: b=t+1
                                rows.append(tuple(out))
                            return rows
                        for r,s in product(possible(h),possible(n2)):
                            allowed[r+s].add((q,u,v))
                for seq in product(range(m),repeat=h+n2):
                    res=solve([seq[:h],seq[h:]],pair,p,a)
                    assert set(zip(*np.where(res==0)))==allowed[seq]
                    counts['yes']+=len(allowed[seq])
                    counts['no']+=m**3-len(allowed[seq])
    return dict(counts)


def plants(mask):
    rr=rng('short-stream')
    n=0
    for lang,book in enumerate(books()):
        alpha=K.ALPHA[lang]
        for p in (2,3):
            for maps in mask.values():
                q,u,v=[rr.randrange(82) for _ in range(3)]
                x=dict(zip(alpha,rr.sample(range(1,82),len(alpha)-1)+[0]))
                stream=digits(p,q,u,v,82,H)
                rows=[]
                for i in range(9):
                    a=rr.randrange(len(book)-120)
                    t='  TEST '+book[a:a+100+i]+(' A' if i%2 else 'A ')
                    rows.append(ranks(t,x,stream,maps[0]))
                res=solve(rows,maps,p,len(x))
                assert res[q,u,v]==0
                n+=1
    return n


def packet(wires,decks,mask,p):
    hist=np.zeros(1030,dtype=np.int64)
    tested=0
    maxes={}
    for name,deck,frame,rows,maps in packets(wires,decks,mask):
        if rows is None:
            continue
        tested+=1
        val=solve(rows,maps,p,37)
        hist+=np.bincount(val.ravel(),minlength=len(hist))
        maxes[name]=int(val.max())
    assert hist.sum()==tested*82**3
    return dict(count=int(hist.sum()),yes=int(hist[0]),latest=int(np.flatnonzero(hist)[-1])),hist.tolist(),maxes


if __name__=='__main__':
    w,d=init()
    mask=masks()
    t0=time.process_time()
    if sys.argv[1]=='controls':
        res=dict(tiny=tiny(),plants=plants(mask))
        res['cpu']=time.process_time()-t0
        save('period_controls.json',res)
        print(res)
        sys.exit()
    assert (OUT/'period_controls.json').exists()
    for p in (3,2):
        cases={}
        for tag,wires,decks in list(nulls(w,d))[:16]+[('eyes',w,d)]:
            try:
                cases[tag],hist,latest=packet(wires,decks,mask,p)
            except TimeoutError:
                print(tag,p,'UNKNOWN from this packet onward')
                sys.exit()
            print(tag,p,cases[tag],450-budget,flush=True)
            details=dict(hist=hist,latest=latest) if tag=='eyes' else {}
            save(f'period_{p}.json',dict(cases=cases,target=details,cpu=(450-budget).tolist(),
                                       total=time.process_time()-t0))
