"""Count all clipped paths in both directions, independently of first hits."""
from tracks import *
import ctypes as C

@lru_cache(None)
def splitlib():
    fn=C.CDLL(str(TMP/'split.dylib')).countsplit
    i=C.c_int
    p=C.c_char_p
    fn.argtypes=[i,p,p,i,p,i,i,i,i,i,i,C.c_double,C.c_void_p,C.c_void_p]
    return fn

def split(g,ranges,stop,inv,blocked,maximum=16,minimum=2,n=83,budget=3):
    h=max(map(len,g))
    assert h<160 and c.paths(h,maximum,minimum)<2**128
    tr=C.create_string_buffer(h)
    out=(C.c_uint64*11)()
    tic=time.process_time()
    status=splitlib()(len(g),bytes(map(len,g)),w.flat(g),len(ranges),w.flat(ranges),n,stop,inv,
                      maximum,blocked,minimum,budget,tr,out)
    return dict(status=status,ways=out[0]+(out[1]<<64) if status>=0 else None,
                legal=out[2]+(out[3]<<64),cpu=time.process_time()-tic,nodes=out[4],
                bad=out[5],lookups=out[6],misses=out[7],heads=out[8],groups=out[9],
                leaves=out[10]),list(tr.raw) if status==1 else None

def tiny():
    r=rng('split-small')
    hist=Counter()
    for h in range(6,15):
        for limit in (3,6,16):
            for n,inv in it.product((3,7),(0,1)):
                stop=r.randrange(100)
                q=c.generic(stop,inv,h,n,n-1)
                a=h//3
                spans=[(0,0,1,h-a,a),(0,a,1,a+1,h-a-1)]
                for live in (True,False):
                    for lo in (1,2):
                        bar=r.randrange(n)
                        if live:
                            tr,_=c.uneven(h,r,lo,limit)
                            g=[[q[s][(bar+t+1)%n] for t,s in enumerate(tr)] for p in range(2)]
                        else:
                            g=[[r.randrange(n) for _ in range(h)] for p in range(2)]
                            g[0].pop()
                        m,tr=split(g,spans,stop,inv,bar,limit,lo,n)
                        b,_=c.solve('forward',g,[],stop,inv,bar,limit,lo,n,count=True)
                        z,_=c.solve('reverse',g,spans,stop,inv,bar,limit,lo,n,count=True)
                        assert m['ways']==z['ways'] and m['legal']==b['ways']
                        if tr:
                            d=c.review([[q[s].index(x) for x,s in zip(row,tr)] for row in g],spans,tr,bar)
                            assert not d['failed'] and not d['bars']
                        hist['cases']+=1
                        hist['paths']+=c.paths(h,limit,lo)
                        hist['passes']+=m['ways']
                        hist['legal']+=m['legal']
    return hist

def one(route,wire,cell,b,maximum=16,minimum=2,budget=4):
    stop,frame,inv=cell
    g=c.body(wire,frame)
    if route=='split':
        a=basis(frame)
        spans=a[2:3]+a[:2]+a[3:]
        return split(g,spans,stop,inv,b,maximum,minimum,budget=budget)
    m,tr=c.solve('reverse',g,runs(frame,2),stop,inv,b,maximum,minimum,count=True,budget=budget)
    f,_=c.solve('reverse',g,[],stop,inv,b,maximum,minimum,count=True)
    m['legal']=f['ways']
    return m,tr

def run(route):
    start=time.monotonic()
    t=time.process_time()
    c.lib('reverse')
    test=tiny() if route=='split' else {}
    print(route,test,flush=True)
    prep=time.process_time()-t
    rows=inputs()
    aliases={}
    data=[]
    for tag,wire,decks in list(controls(rows))+[('eyes',rows,w.DECKS)]:
        tic=time.process_time()
        cases=[]
        for cell in CELLS:
            stop,frame,inv=cell
            b=bar(wire,decks[stop],frame)
            banned=any(c.masks(stop,inv,1)[0][b]==row[frame] for row in wire)
            key=('heads' if tag.startswith('heads') else tag,cell,banned)
            if key in aliases:
                alias,m,tr=aliases[key]
                m=dict(alias=alias,ways=m['ways'],legal=m['legal'],status=m['status'])
            else:
                m,tr=one(route,wire,cell,b,budget=40 if tag=='eyes' else (1 if route=='reverse' else 0.6))
                aliases[key]=(tag,m,tr)
            record=dict(cell=cell,**m)
            if tr:
                rec=replay(wire,decks,cell,tr,2)
                assert rec and extend(undo(wire,cell,tr),frame)
                record.update(witness=rec)
            cases.append(record)
        dt=time.process_time()-tic
        data.append(dict(tag=tag,cases=cases,cpu=dt))
        print(route,tag,''.join({-1:'?',0:'-',1:'+'}[x['status']] for x in cases),round(dt,3),flush=True)
        save('count_'+route,dict(prep=prep,tiny=test,packets=data,elapsed=time.monotonic()-start))

if __name__=='__main__':run(sys.argv[1])
