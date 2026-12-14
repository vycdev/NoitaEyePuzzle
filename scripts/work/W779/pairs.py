"""Use joint frontier checks to cover all slope pairs and orientation switches."""
from common import *
import switch as sw
from itertools import combinations

dll=ct.CDLL(str(GEN/'pairs.dylib'))
dll.pairs.argtypes=[I,I,I,I,B8,B8,B8,I,I,B8,B8,I,I,I32,ct.c_double]
budget=np.full(2,900.)
tests=Counter()


def solve(rows,fs,keys,indices,base,limit,bound=37):
    h,m=fs[0].shape
    y=arr([list(row)+[0]*(h-len(row)) for row in rows])
    lengths=arr(list(map(len,rows)))
    v=len(keys)-base
    assert (limit==0 and v==0) or (limit==2 and v>=2)
    out=np.empty((2,m,max(1,v*(v-1)//2),2),'i4')
    cpu=[]
    for method in (0,1):
        maps=arr(fs) if method else arr(np.argsort(fs,axis=-1))
        t=time.process_time()
        status=dll.pairs(method,m,h,len(rows),lengths,y,maps,len(keys),base,keys,
                         arr(indices),bound,2000000,out[method],budget[method])
        if status==1:
            raise TimeoutError(f"traversal {method} reached its CPU budget")
        assert status==0
        cpu.append(time.process_time()-t)
        budget[method]-=cpu[-1]
    a,b=out[:,:,:,0]
    assert ((a==b)|(a<0)|(b<0)).all()
    return out,np.array(cpu)


def simplify(*args):
    out,cpu=solve(*args)
    assert (out[:,:,:,0]>=0).all()
    tests['pair_checks']+=out.shape[1]*out.shape[2]
    return out.max(axis=2),cpu


def controls():
    sw.solve=simplify
    # Forward enumeration in switch.tiny existentially quantifies the pair.
    result=dict(tiny=sw.tiny(),plants=sw.plants(masks()))
    rr=rng('pair-column')
    counts=Counter()
    for lang,book in enumerate(books()):
        for orient in 'WI':
            for stop in STOPS:
                opts=sw.options('D',masks(),stop,orient,keybank())
                fs,keys,idx,base,limit=opts
                x=dict(zip(K.ALPHA[lang],rr.sample(range(82),len(K.ALPHA[lang]))))
                i,j=sorted(rr.sample(range(82),2))
                col=list(combinations(range(82),2)).index((i,j))
                rows=[]
                for p in range(9):
                    a=rr.randrange(len(book)-120)
                    t=' A A '+book[a:a+100+p]+' END'
                    b=w=0
                    row=[]
                    for u,c in enumerate(t):
                        k=[0,8+i,8+j,3][w%4]
                        row.append(int(fs[0][b,(x[c]+int(keys[k,u-b]))%82]))
                        if c==' ': b=u+1;w+=1
                    rows.append(row)
                out,_=solve(rows,*opts,len(x))
                assert (out[:,x[' '],col,0]==1).all()
                counts['hit']+=1
                counts['other_caps']+=int((out[:,:,:,0].min(axis=0)<0).sum())
    result.update(explicit=counts,tests=tests)
    return result


def campaign(name,mask,bank,wires,decks):
    score=Counter()
    high=np.zeros(2,dtype=int)
    nodes=np.zeros(2,dtype=np.int64)
    history={}
    for label,deck,frame,rows,_ in packets(wires,decks,mask):
        stop,_,o=label.split('/')
        if rows is None or (name=='K' and o=='I'):
            continue
        x,_=solve(rows,*sw.options(name,mask,stop,o,bank))
        high=np.maximum(high,x[:,:,:,1].max(axis=(1,2)))
        nodes+=x[:,:,:,1].sum(axis=(1,2))
        decisions=x[:,:,:,0].min(axis=0)
        totals={'yes':int((decisions==1).sum()),'no':int((decisions==0).sum()),
                'caps':int((decisions<0).sum())}
        score.update(totals)
        history[label]=totals
    return dict(counts=dict(score),max_nodes=high.tolist(),nodes=nodes.tolist()),history


if __name__=='__main__':
    t0=time.process_time()
    w,d=init()
    mask=masks()
    bank=keybank()
    if sys.argv[1]=='controls':
        res=controls()
        res['cpu']=time.process_time()-t0
        save('pairs_controls.json',res)
        print(res)
        sys.exit()
    assert (OUT/'pairs_controls.json').exists()
    for name in sys.argv[1:]:
        assert name in ('K','D')
        cases={}
        for tag,wires,decks in list(nulls(w,d))[:16]+[('eyes',w,d)]:
            try:
                v,hist=campaign(name,mask,bank,wires,decks)
            except TimeoutError as e:
                print(name,tag,'UNKNOWN from this packet onward',e)
                sys.exit()
            cases[tag]=v
            print(tag,name,v['counts'],900-budget,flush=True)
            save('pairs_'+name+'.json',dict(cases=cases,target=hist if tag=='eyes' else {},
                                      cpu=(900-budget).tolist(),total=time.process_time()-t0))
