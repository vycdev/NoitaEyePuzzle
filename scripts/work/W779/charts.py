"""Finite sample of arbitrary chart supports with unrestricted digit streams."""
import free
from common import *

dll=ct.CDLL(str(GEN/'charts.dylib'))
dll.charts.argtypes=[I,I,B8,B8,B8,B8,I,I32]
dll.charts.restype=None
cost=np.zeros(2)


def compute(rows,maps,charts):
    y=arr([list(row)+[0]*(H-len(row)) for row in rows])
    lengths=arr(list(map(len,rows)))
    out=np.empty((2,len(charts),2),'i4')
    for i,mp in enumerate(maps[::-1]):
        t0=time.process_time()
        dll.charts(i,H,lengths,y,mp,charts,len(charts),out[i])
        cost[i]+=time.process_time()-t0
        if cost[i]>=300:
            raise TimeoutError
    a,b=out[:,:,0]
    assert ((a==b)|(a<0)|(b<0)).all()
    return out


def checks(mask):
    rr=rng('arbitrary-chart-plants')
    n=0
    for lang,book in enumerate(books()):
        for i in range(24):
            maps=list(mask.values())[i%6]
            shape=rr.sample(range(1,82),36)+[0]
            x=dict(zip(K.ALPHA[lang],shape[:len(K.ALPHA[lang])-1]+[0]))
            digits=rr.choices(range(82),k=H)
            rows=[]
            for p in range(9):
                a=rr.randrange(len(book)-120)
                rows.append(ranks('  '+book[a:a+100+p]+' A',x,digits,maps[0]))
            objs=arr([shape,rr.sample(range(1,82),36)+[0]])
            v=compute(rows,maps,objs)
            assert (v[:,0,0]==1).all()
            for j,obj in enumerate(objs):
                assert np.array_equal(free.solve(rows,maps,obj,0)[0],v[:,j])
            n+=1
    return n


if __name__=='__main__':
    t0=time.process_time()
    w,d=init()
    mask=masks()
    checks_done=checks(mask)
    rr=rng('random-charts')
    shapes=arr([sorted(rr.sample(range(1,82),36))+[0] for _ in range(4096)])
    distinct=len({bytes(row) for row in shapes})
    summary={}
    for tag,wires,decks in list(nulls(w,d))[:16]+[('eyes',w,d)]:
        passed=np.zeros(len(shapes),bool)
        unknown=np.zeros(len(shapes),bool)
        total=0
        nodes=np.zeros(2,dtype=np.int64)
        high=np.zeros(2,dtype=int)
        for label,deck,frame,rows,maps in packets(wires,decks,mask):
            if rows is None:
                continue
            try:
                result=compute(rows,maps,shapes)
            except TimeoutError:
                print(tag,'UNKNOWN from this packet onward')
                sys.exit()
            total+=len(shapes)
            decision=result[:,:,0].min(axis=0)
            passed|=decision==1
            unknown|=decision<0
            nodes+=result[:,:,1].sum(axis=1)
            high=np.maximum(high,result[:,:,1].max(axis=1))
        summary[tag]=dict(cells=total,pass_charts=int(passed.sum()),uncertain=int(unknown.sum()),
                          nodes=nodes.tolist(),maximum=high.tolist())
        print(tag,summary[tag],cost,flush=True)
        save('charts.json',dict(controls=checks_done,n=len(shapes),distinct=distinct,cases=summary,
             cpu=cost.tolist(),total=time.process_time()-t0))
