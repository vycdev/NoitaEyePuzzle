"""Variable key digit at every within-word position, translated chart shapes."""
from common import *

dll=ct.CDLL(str(GEN/'free.dylib'))
dll.free_keys.argtypes=[I,I,I,I,B8,B8,B8,I,B8,I,I,I32]
dll.free_keys.restype=None


def solve(rows,maps,shape,marker=-1,cap=2000000):
    lens=arr(list(map(len,rows)))
    h,m=maps[0].shape
    assert max(map(len,rows))<=h and (marker<0 or marker in shape)
    y=arr([list(row)+[0]*(h-len(row)) for row in rows])
    out=np.empty((2,2),'i4')
    elapsed=[]
    for i,mp in enumerate(maps[::-1]):
        t0=time.process_time()
        dll.free_keys(i,m,h,len(rows),lens,y,mp,len(shape),arr(shape),marker,cap,out[i])
        elapsed.append(time.process_time()-t0)
    assert min(out[:,0])<0 or out[0,0]==out[1,0]
    return out,elapsed


def tiny():
    counts=Counter()
    for m,h,n2 in ((3,3,2),(4,2,2),(5,2,1)):
        rr=rng(f'geometry/{m}')
        f=arr([rr.sample(range(m),m) for _ in range(h)])
        pair=f,arr(f.argsort(axis=1))
        for a in range(2,m+1):
            shape=rr.sample(range(m),a)
            for marker in (-1,shape[-1]):
                legal=set()
                slots=[(s,x) for s in range(m) for x in shape if marker<0 or marker==x]
                for schedule in product(slots,repeat=h):
                    def possible(n):
                        ys=[]
                        for txt in product(range(a),repeat=n):
                            b=0
                            out=[]
                            for t,c in enumerate(txt):
                                d,x=schedule[t-b]
                                v=[q for q in shape if q!=x]+[x]
                                out.append(int(f[b,(d+v[c])%m]))
                                if c==a-1:
                                    b=t+1
                            ys.append(tuple(out))
                        return ys
                    for u,v in product(possible(h),possible(n2)):
                        legal.add(u+v)
                for seq in product(range(m),repeat=h+n2):
                    result,_=solve([seq[:h],seq[h:]],pair,shape,marker)
                    assert (result[:,0]==int(seq in legal)).all()
                    counts[str(seq in legal)]+=1
    return dict(counts)


def shapes():
    base={f'd{d}':[(i*d)%82 for i in range(37)] for d in range(1,41)}
    alias={}
    for a in (27,30,37):
        for r in range(1,82,2):
            if r==41:
                continue
            key=f's{a}x{r}'
            chart=[(82*i//a*r)%82 for i in range(a)]
            # Test all translations, aligning first value of chart to each base value.
            for k,other in base.items():
                target=set(other)
                if any({(z+b)%82 for z in chart}<=target for b in other):
                    alias[key]=k
                    break
            else:
                base[key]=chart
    return base,alias


def plants(mask,base):
    count=0
    rr=rng('arbitrary')
    for lang,book in enumerate(books()):
        for i,shape in enumerate(base.values()):
            if len(shape)<len(K.ALPHA[lang]):
                continue
            maps=list(mask.values())[i%6]
            alpha=K.ALPHA[lang]
            digits=[rr.randrange(82) for _ in range(H)]
            for marker in (-1,shape[-1]):
                charts=[]
                for j in range(H):
                    space=marker if marker>=0 else rr.choice(shape)
                    x=rr.sample([v for v in shape if v!=space],len(alpha)-1)+[space]
                    charts.append(dict(zip(alpha,x)))
                rows=[]
                for p in range(9):
                    a=rr.randrange(len(book)-120)
                    t='  '+book[a:a+100+p]+' A'
                    b=0
                    row=[]
                    for u,c in enumerate(t):
                        v=(charts[u-b][c]+digits[u-b])%82
                        row.append(int(maps[0][b,v]))
                        if c==' ': b=u+1
                    rows.append(row)
                result,_=solve(rows,maps,shape,marker)
                assert (result[:,0]==1).all(),(i,lang,marker,result)
                count+=1
    return count


def campaign(wires,decks,mask,base,fixed=False):
    totals=Counter()
    times=np.zeros(2)
    high=np.zeros(2,dtype=int)
    nodes=np.zeros(2,dtype=np.int64)
    details={}
    for label,deck,frame,rows,maps in packets(wires,decks,mask):
        if rows is None:
            continue
        scores=[]
        for key,chart in base.items():
            val,cpu=solve(rows,maps,chart,chart[-1] if fixed else -1)
            times+=cpu
            high=np.maximum(high,val[:,1])
            nodes+=val[:,1]
            decision=int(val[:,0].min())
            totals[{-1:'cap',0:'no',1:'yes'}[decision]]+=1
            scores.append(val.tolist())
        details[label]=scores
    return dict(counts=dict(totals),cpu=times.tolist(),nodes=nodes.tolist(),maximum=high.tolist()),details


if __name__=='__main__':
    t0=time.process_time()
    w,d=init()
    mask=masks()
    base,alias=shapes()
    print(len(base),len(alias),flush=True)
    job=sys.argv[1]
    if job=='controls':
        res=dict(tiny=tiny(),plants=plants(mask,base),shapes=base,aliases=alias)
        res['cpu']=time.process_time()-t0
        print(res['tiny'],res['plants'],res['cpu'])
        save('free_controls.json',res)
        sys.exit()
    assert job in ('all','fixed') and (OUT/'free_controls.json').exists()
    if job=='fixed':
        base={f'{r}/{a}':[i if not r else 82*i//a for i in range(a)]
              for a in (27,30,37) for r in (0,1)}
    cases={}
    elapsed=np.zeros(2)
    for name,wires,decks in list(nulls(w,d))[:16]+[('eyes',w,d)]:
        v,detail=campaign(wires,decks,mask,base,job=='fixed')
        cases[name]=v
        elapsed+=v['cpu']
        print(name,v['counts'],elapsed,flush=True)
        assert max(elapsed)<900
    save('free_'+job+'.json',dict(cases=cases,target=detail,cpu=elapsed.tolist(),order=list(base)))
