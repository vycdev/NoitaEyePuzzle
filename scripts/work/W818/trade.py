"""Small independent covers and the timing / read-list tradeoff."""
from timing import *

def tiny():
    fn=lib('switch').graph
    fn.argtypes=[C.c_int,C.c_void_p,C.c_void_p]
    counts=Counter()
    r=rng('cover-tiny')
    for n in range(1,11):
        vals=list(it.product(range(3),repeat=n)) if n<=4 else []
        samples=it.product(vals,repeat=2) if vals else (
            ([r.randrange(5) for _ in range(n)],[r.randrange(4) for _ in range(n)]) for _ in range(100))
        for a,b in samples:
            v=fn(n,(C.c_int*n)(*a),(C.c_int*n)(*b))
            want=0
            for mask in range(1<<n):
                xy={(x,y) for i,(x,y) in enumerate(zip(a,b)) if (1<<i)&mask}
                if len({x for x,y in xy})==len({y for x,y in xy})==len(xy):
                    want=max(want,bin(mask).count('1'))
            assert v==n-want
            counts['cases']+=1
            counts['subsets']+=1<<n
    return counts

def validate(wire,decks,cell,tr,groups):
    frame=cell[1]
    choices,reduced=locations(frame)
    holes={i for j in groups for i in choices[j]}
    assert replay(wire,decks,cell,tr,2)
    z=undo(wire,cell,tr)
    assert ok(z,runs(frame,1),holes) and ok(z,reduced,holes)
    # Check that every exception in the selected minimum has a conflict.
    for j in groups:
        assert not ok(z,runs(frame,1),holes-set(choices[j]))
    return check_slots(z,edges(frame),1,holes=holes)

def evaluate_cycles(wire,decks,cell,rec,maxperiod=None,budget=3,original=False):
    stop,frame,inv=cell
    g=c.body(wire,frame)
    h=max(map(len,g))
    top=h//2 if maxperiod is None else maxperiod
    d=project(wire,decks,cell,budget=5,name='switch')
    assert d['ways']==rec['projection']['ways'] and d['projections']==rec['projection']['projections']
    _,_,legal=seam(g,bar(wire,decks[stop],frame),c.masks(stop,inv,h))
    matrix=bytes(int(j in legal[i]) for i in range(h+1) for j in range(h+1))
    fn=lib('switch').switch_cost
    fn.argtypes=[C.c_int,C.c_int,C.c_char_p,C.c_char_p,C.c_double,C.c_void_p,C.c_void_p,C.c_void_p]
    tr=C.create_string_buffer((top+1)*h)
    flags=C.create_string_buffer((top+1)*85)
    out=(C.c_uint64*(3*(top+1)+86))()
    status=fn(frame,top,matrix,w.flat(ODD),budget,tr,flags,out)
    if status==-1:return None
    periods={}
    choices,_=locations(frame)
    ix={i:j for j,G in enumerate(choices) for i in G}
    order=[ix[p*N+a-frame+t] for p,a,q,b,m in ODD for t in range(m)]
    assert sorted(order)==list(range(85))
    for p in range(2,top+1):
        ways,cost,count=out[3*p:3*p+3]
        if ways:periods[p]=[ways,cost,count]
    hist={k:v for k,v in enumerate(out[-86:]) if v}
    assert sum(hist.values())==sum(x[0] for x in periods.values())
    measured=rec['period']
    if not periods:
        assert measured is None or measured['period']>top
        return dict(periods={},hist={})
    assert min(periods)==measured['period'] and periods[min(periods)][0]==measured['ways']
    assert min(hist)==min(x[1] for x in periods.values())
    best=min(p for p,x in periods.items() if x[1]==min(hist))
    result=dict(periods=periods,hist=hist,best=best)
    # Positive witnesses for the two reported extrema. Additional eye
    # period counts are verified on one complete representative each.
    checked=[]
    for p in (list(periods) if original else sorted({min(periods),best})):
        path=list(tr.raw[p*h:(p+1)*h])
        groups=[i for i,f in zip(order,flags.raw[p*85:(p+1)*85]) if f]
        assert len(groups)==periods[p][1]
        assert rhythm.bits(path)[:-p]==rhythm.bits(path)[p:]
        assert validate(wire,decks,cell,path,groups)
        checked.append(p)
    result['checked']=checked
    return result

def run():
    t=time.process_time()
    test=tiny()
    prep=time.process_time()-t
    print(test,prep,flush=True)
    ref=json.loads((OUT/'fast.json').read_text())['packets']
    rows=inputs()
    aliases={}
    data=[]
    for packet,(tag,wire,decks) in zip(ref,list(controls(rows))+[('eyes',rows,w.DECKS)]):
        assert tag==packet['tag']
        tic=time.process_time()
        cases=[]
        for rec in packet['cases']:
            if rec['exception'] is not None:continue
            cell=tuple(rec['cell'])
            key=(rec['source'],cell)
            if key not in aliases:
                if tag!='eyes' and time.process_time()-t>38:
                    v=None
                else:
                    v=evaluate_cycles(wire,decks,cell,rec,budget=45 if tag=='eyes' else 1.5,original=tag=='eyes')
                aliases[key]=v
                print(tag,cell,round(time.process_time()-t,3),v and (v.get('best'),min(v['hist'],default=None)),flush=True)
            cases.append(dict(cell=cell,source=key[0],value=aliases[key]))
        data.append(dict(tag=tag,cases=cases,cpu=time.process_time()-tic))
        save('trade',dict(tiny=test,prep=prep,packets=data,cpu=time.process_time()-t))
if __name__=='__main__':run()
