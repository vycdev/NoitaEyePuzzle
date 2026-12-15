"""One-list positives and explicit fixed-hold conflicts, in raw coordinates."""
from base import *
from practice import inverse_positions

def one_list(rows):
    out=[]
    for i,cell in enumerate(CELLS):
        lang=('EN','FI')[i%2]
        stop,frame,inv=cell
        r=rng('one-list',lang,*cell)
        B=w.DECKS[stop]
        texts,_=w.packet(lang,frame,list(map(len,rows)),r)
        z,num,key=w.internal(texts,lang,B,frame,r)
        key['odd']=key['slots']
        inverse_positions(texts,B,key,z)
        h=max(map(len,z))
        tr,_=c.uneven(h,r)
        g=w.print_cards(B,frame,z,83,[c.masks(stop,inv,h)[s] for s in tr])
        wire=[a[:frame]+b for a,b in zip(rows,g)]
        checks=[replay(wire,w.DECKS,cell,tr,p,z) for p in (1,2)]
        assert all(checks) and not any(x['odd_failures'] for x in checks)
        out.append(dict(lang=lang,cell=cell,redrawn=num-1,checked=[x['pairs'] for x in checks]))
    return out

@lru_cache(None)
def tables(cell):
    stop,frame,inv=cell
    h=136-(frame-1)
    Q=c.generic(stop,inv,h,83,82)
    assert Q==c.masks(stop,inv,h)
    return [[q.index(i) for i in range(83)] for q in Q]

@lru_cache(None)
def columns(frame):
    return sorted((max(a,b)+k,p,a+i,a+k,q,b+i,b+k)
                  for p,a,q,b,m in runs(frame,2) for i,k in it.combinations(range(m),2))

def fixed(wire,decks,cell,d):
    stop,frame,inv=cell
    q=tables(cell)
    z=[[q[t-t%d][x] for t,x in enumerate(r[frame:])] for r in wire]
    bad=c.failures(z,bar(wire,decks[stop],frame))
    bar0=None
    if bad:
        t,p=min((t,p) for p,t in bad)
        bar0=[p,t+frame,z[p][t]]
    first=None
    for _,p,a,b,r,u,v in columns(frame):
        if (z[p][a]==z[p][b])!=(z[r][u]==z[r][v]):
            first=[p,a+frame,b+frame,r,u+frame,v+frame,z[p][a],z[p][b],z[r][u],z[r][v]]
            break
    if not first and not bar0:
        tr=[t-t%d for t in range(max(map(len,z)))]
        assert replay(wire,decks,cell,tr,2,z)
    return [bar0,first]

if __name__=='__main__':
    tic=time.process_time()
    rows=inputs()
    pos=one_list(rows)
    records=[]
    for tag,wire,decks in list(controls(rows))+[('eyes',rows,w.DECKS)]:
        cases=[[fixed(wire,decks,cell,d) for d in range(2,17)] for cell in CELLS]
        allrows=list(it.chain.from_iterable(cases))
        records.append(dict(tag=tag,no_bar=sum(not a for a,b in allrows),
                             no_map_error=sum(not b for a,b in allrows),
                             pass_count=allrows.count([None,None])))
    print(records[-1],len(pos),time.process_time()-tic)
    save('examples',dict(packets=records,eyes=cases,one_list=pos,cpu=time.process_time()-tic))
