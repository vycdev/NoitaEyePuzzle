"""Complete frequency of the least necessary number of exceptional groups."""
from timing import *

def compute(wire,decks,cell,direct,budget):
    stop,frame,inv=cell
    i=C.c_int
    p=C.c_char_p
    out=(C.c_uint64*173)()
    o=lib('distribution')
    tic=time.process_time()
    if not direct:
        d=project(wire,decks,cell,budget=2,name='distribution')
        fn=o.priced
        fn.argtypes=[i,p,C.c_double,C.c_void_p]
        status=fn(frame,w.flat(ODD),budget,out)
    else:
        fn=o.enumerated
        fn.argtypes=[p,p,i,p,i,p,p,i,i,i,i,C.c_double,C.c_void_p]
        g=c.body(wire,frame)
        odd=[x for x in runs(frame,1) if (x[1]-x[3])%2]
        even=runs(frame,2)
        ix={i:j for j,G in enumerate(locations(frame)[0]) for i in G}
        group=bytes(ix[p*N+a+t] for p,a,q,b,m in odd for t in range(m))
        status=fn(bytes(map(len,g)),w.flat(g),len(odd),w.flat(odd),len(even),w.flat(even),group,
                  frame,stop,inv,bar(wire,decks[stop],frame),budget,out)
    if status<0:return None
    hist=[x+(y<<64) for x,y in zip(out[1::2],out[2::2])]
    total=sum(hist)
    if not direct:assert total==d['ways']
    median=next(x for x in range(len(hist)) if 2*sum(hist[:x+1])>=total)
    return dict(cpu=time.process_time()-tic,extended=out[0],median=median,ways=total,
                hist={str(k):x for k,x in enumerate(hist) if x})

def run():
    t=time.process_time()
    data=[]
    rows=inputs()
    aliases={}
    for d,(tag,wire,decks) in zip(json.loads((OUT/'count_split.json').read_text())['packets'],
                                  list(controls(rows))+[('eyes',rows,w.DECKS)]):
        assert tag==d['tag']
        tic=time.process_time()
        cases=[]
        for cell,ref in zip(CELLS,d['cases']):
            if not ref['ways']:continue
            key=('heads' if tag.startswith('heads') else tag,cell)
            if key not in aliases:
                if tag!='eyes' and time.process_time()-t>23:v=None
                else:v=compute(wire,decks,cell,False,30 if tag=='eyes' else 2.5)
                if v:
                    assert v['ways']==ref['ways'] and '0' not in v['hist']
                    assert v['hist'].get('1',0)==(0 if tag.startswith('labels') else 544441282842888)
                aliases[key]=v
                print(tag,cell,round(time.process_time()-t,3),v and (v['extended'],v['median']),flush=True)
            cases.append(dict(cell=cell,value=aliases[key]))
        data.append(dict(tag=tag,cases=cases,cpu=time.process_time()-tic))
        save('distribution_cached',dict(packets=data,cpu=time.process_time()-t))
    a=compute(rows,w.DECKS,(83,1,1),True,300)
    save('expanded',dict(result=a))
    if a:
        b=data[-1]['cases'][0]['value']
        assert a['hist']==b['hist'] and a['extended']==b['extended']
        print('independent',a,flush=True)
if __name__=='__main__':run()
