"""Any marker, independent of the translated letter shape."""
from common import *

dll=ct.CDLL(str(GEN/'outer.dylib'))
dll.outer.argtypes=[I,I,I,I,B8,B8,B8,I,B8,I,I32]
dll.outer.restype=None


def solve(rows,maps,shape,cap=2000000):
    lens=arr(list(map(len,rows)))
    h,m=maps[0].shape
    assert max(map(len,rows))<=h and len(shape)<m
    y=arr([list(row)+[0]*(h-len(row)) for row in rows])
    out=np.empty((2,2),'i4')
    elapsed=[]
    for i,mp in enumerate(maps[::-1]):
        t0=time.process_time()
        dll.outer(i,m,h,len(rows),lens,y,mp,len(shape),arr(shape),cap,out[i])
        elapsed.append(time.process_time()-t0)
    assert min(out[:,0])<0 or out[0,0]==out[1,0]
    return out,elapsed


def tiny():
    counts=Counter()
    for m,h,n2 in ((3,3,2),(4,2,2),(5,2,2)):
        rr=rng(f'tiny-out/{m}')
        f=arr([rr.sample(range(m),m) for _ in range(h)])
        pair=f,arr(f.argsort(axis=1))
        for a in range(1,m):
            shape=rr.sample(range(m),a)
            legal=set()
            for schedule in product(list(product(range(m),repeat=2)),repeat=h):
                def possible(n):
                    def rec(b,t):
                        if t==n:
                            yield ()
                            return
                        d,s=schedule[t-b]
                        for v in {(d+c)%m for c in shape}|{s}:
                            for end in rec(t+1 if v==s else b,t+1):
                                yield (int(f[b,v]),)+end
                    return list(rec(0,0))
                for u,v in product(possible(h),possible(n2)):
                    legal.add(u+v)
            for seq in product(range(m),repeat=h+n2):
                result,_=solve([seq[:h],seq[h:]],pair,shape)
                assert (result[:,0]==int(seq in legal)).all()
                counts[str(seq in legal)]+=1
    return dict(counts)


def shapes(size):
    base={f'd{d}':[(i*d)%82 for i in range(size)] for d in range(1,41)}
    alias={}
    if size==36:
        for a in (26,30):
            for r in range(1,82,2):
                if r==41:
                    continue
                key=f's{a}x{r}'
                chart=[(82*i//a*r)%82 for i in range(a)]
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
    rr=rng('out-plants')
    for lang,book in enumerate(books()):
        alpha=K.ALPHA[lang]
        for i,shape in enumerate(base.values()):
            if len(shape)<len(alpha)-1:
                continue
            maps=list(mask.values())[i%6]
            charts=[]
            for j in range(H):
                d=rr.randrange(82)
                allowed={(d+v)%82 for v in shape}
                s=rr.choice(sorted(set(range(82))-allowed))
                x=rr.sample(sorted(allowed),len(alpha)-1)+[s]
                charts.append(dict(zip(alpha,x)))
            rows=[]
            for p in range(9):
                a=rr.randrange(len(book)-120)
                t='  '+book[a:a+100+p]+' A'
                b=0
                row=[]
                for u,c in enumerate(t):
                    row.append(int(maps[0][b,charts[u-b][c]]))
                    if c==' ': b=u+1
                rows.append(row)
            result,_=solve(rows,maps,shape)
            assert (result[:,0]==1).all(),(i,lang,result)
            count+=1
    return count


def campaign(wires,decks,mask,base):
    elapsed=np.zeros(2)
    high=np.zeros(2,dtype=int)
    nodes=np.zeros(2,dtype=np.int64)
    caps=[]
    yes=[]
    total=0
    for label,deck,frame,rows,maps in packets(wires,decks,mask):
        if rows is None:
            continue
        for key,chart in base.items():
            val,cpu=solve(rows,maps,chart)
            elapsed+=cpu
            high=np.maximum(high,val[:,1])
            nodes+=val[:,1]
            decision=int(val[:,0].min())
            if decision!=0:
                (caps if decision<0 else yes).append([label,key,val.tolist()])
            total+=1
    return dict(total=total,cpu=elapsed.tolist(),nodes=nodes.tolist(),maximum=high.tolist(),
                caps=caps,yes=yes)


if __name__=='__main__':
    t0=time.process_time()
    w,d=init()
    mask=masks()
    base,alias=shapes(36)
    print(len(base),len(alias),flush=True)
    job=sys.argv[1]
    if job=='controls':
        res=dict(tiny=tiny(),plants=plants(mask,base),larger=plants(mask,shapes(37)[0]),
                 shapes=base,aliases=alias)
        res['cpu']=time.process_time()-t0
        print(res['tiny'],res['plants'],res['cpu'])
        save('outer_controls.json',res)
        sys.exit()
    assert job in ('36','37') and (OUT/'outer_controls.json').exists()
    if job=='37':
        base=shapes(37)[0]
    cases={}
    elapsed=np.zeros(2)
    for name,wires,decks in list(nulls(w,d))[:16]+[('eyes',w,d)]:
        v=campaign(wires,decks,mask,base)
        cases[name]=v
        elapsed+=v['cpu']
        print(name,v['total'],len(v['caps']),len(v['yes']),elapsed,flush=True)
        assert max(elapsed)<600
    save('outer_'+job+'.json',dict(cases=cases,cpu=elapsed.tolist(),order=list(base)))
