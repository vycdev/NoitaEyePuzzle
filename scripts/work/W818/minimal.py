"""Combine the two measures of timing simplicity, keeping only summary counts."""
from rotate import *

def size_grid(wire,decks,cell):
    stop,frame,inv=cell
    g=c.body(wire,frame)
    top=max(map(len,g))//2
    spans=runs(frame,2)
    fn=lib('rotate').sizes
    p=C.c_char_p
    i=C.c_int
    fn.argtypes=[p,p,i,p,i,i,i,i,C.c_double,C.c_void_p]
    out=(C.c_uint64*(16*(top+1)))()
    assert fn(bytes(map(len,g)),w.flat(g),len(spans),w.flat(spans),stop,inv,bar(wire,decks[stop],frame),top,1.,out)==0
    return Counter({(p,k):out[16*p+k] for p in range(top+1) for k in range(1,16) if out[16*p+k]})

def controls_check():
    data=[]
    records=json.loads((OUT/'trade.json').read_text())['packets']
    rows=inputs()
    aliases={}
    for packet,(tag,wire,decks) in zip(records,list(controls(rows))+[('eyes',rows,w.DECKS)]):
        assert tag==packet['tag']
        cases=[]
        for r in packet['cases']:
            key=(r['source'],tuple(r['cell']))
            if key not in aliases:aliases[key]=size_grid(wire,decks,key[1])
            grid=aliases[key]
            assert {str(p):sum(v for (q,k),v in grid.items() if q==p) for p,k in grid}=={
                    p:x[0] for p,x in r['value']['periods'].items()}
            summaries=Counter()
            for (p,k),v in grid.items():summaries[k]+=v
            cases.append(dict(cell=key[1],length_counts=summaries))
        data.append(dict(tag=tag,cases=cases))
    return data,grid

def eye_cycles(rows,grid):
    cell=(83,1,1)
    a,paths=direct(rows,w.DECKS,cell,68,True)
    count=Counter()
    for p,tr in paths:
        cuts=[i for i in range(p+1) if i==tr[i]]
        used=set(t-s for s,t in zip(cuts,cuts[1:]))
        groups=cover(undo(rows,cell,tr),1)
        count[p,len(used),len(groups)]+=1
    grouped=Counter()
    for (p,k,d),v in count.items():grouped[p,k]+=v
    assert grid==grouped
    best=min(k for p,k,d in count)
    least=min(d for p,k,d in count if k==best)
    return dict(counts=[[*q,n] for q,n in sorted(count.items())],minimum=best,exceptions=least)

def support(rows,record):
    cell=(83,1,1)
    g=c.body(rows,1)
    h=max(map(len,g))
    b=w.DECKS[83][0]
    _,_,edgeset=seam(g,b,c.masks(83,1,h))
    pos=record['pos']
    d=project(rows,w.DECKS,cell,pos)
    seen=unpack(d)
    cases=[]
    for menu,ways in record['all_minimal']:
        m=set(menu)
        steps=[[e for e in choices if e-s in m or (e==h and e-s<=max(m))] for s,choices in enumerate(edgeset)]
        pre=[1]+[0]*h
        for s,ls in enumerate(steps):
            for e in ls:pre[e]+=pre[s]
        post=[0]*h+[1]
        for s in reversed(range(h)):post[s]=sum(post[e] for e in steps[s])
        subs=set()
        weight=0
        for tr in seen:
            if not pre[tr[0]]:continue
            tail=sum(post[e] for e in steps[tr[-1]] if e>d['last'])
            if not tail:continue
            cuts=sorted(set(tr))
            if all(e-s in m for s,e in zip(cuts,cuts[1:])):
                weight+=pre[tr[0]]*tail
                subs.add(tr)
        assert weight==ways
        # The cycle DP in C++ uses the unfiltered traces but forbids every
        # out-of-menu edge on each occurrence of a step, even outside them.
        project(rows,w.DECKS,cell,pos)
        fn=lib().with_lengths
        fn.argtypes=[C.c_int,C.c_double,C.c_void_p,C.c_void_p]
        out=(C.c_uint64*4)()
        buf=C.create_string_buffer(2*h)
        assert fn(sum(1<<(x-2) for x in menu),30,buf,out)==0
        fast=None if not out[0] else dict(period=out[0],ways=out[1]+(out[2]<<64),projections=out[3])
        slow,path=rhythm.minimum_period(d['first'],subs,steps,16)
        assert fast==slow,(fast,slow)
        if path:
            for tr in [path,list(buf.raw[:h])]:
                assert set(list(Counter(tr).values())[:-1])<=m
                assert rhythm.valid(rhythm.bits(tr),steps)
                if pos is None:assert replay(rows,w.DECKS,cell,tr,2)
                else:verify(rows,w.DECKS,cell,tr,pos)
        cases.append(dict(pos=pos,menu=menu,weight=weight,projected=len(subs),period=fast))
        print(cases[-1],flush=True)
    return cases

if __name__=='__main__':
    t=time.process_time()
    packets,grid=controls_check()
    comparisons=time.process_time()-t
    rows=inputs()
    short=eye_cycles(rows,grid)
    print(short,flush=True)
    out=[]
    for rec in json.loads((OUT/'lengths.json').read_text())['packets'][-1]['cases']:
        out.extend(support(rows,rec['result']))
    save('minimal',dict(packets=packets,short=short,support=out,comparisons=comparisons,cpu=time.process_time()-t))
