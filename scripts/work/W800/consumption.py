"""Fresh draws by block number versus clock, with or without the singleton."""
from widths import *

VARIANTS=[(True,82),(False,83),(True,83)]

def alternate_print(z,seq,stop,inv,alpha,blocks,stride):
    # Sequential draws, no lookup by absolute start.
    state=234899046*pow(16807,stop,2147483647)%2147483647
    out=[[] for row in z]
    for t,s in enumerate(seq):
        if not blocks or t==s:
            q=list(range(alpha))
            for i in range(alpha-1,alpha-stride-1,-1):
                state=state*16807%2147483647
                j=round(i*state/2147483647)
                q[i],q[j]=q[j],q[i]
            if t==s:live=q
        for p,row in enumerate(z):
            if t<len(row):out[p].append(live.index(row[t]) if inv else live[row[t]])
    return out

def tiny_check():
    counts=Counter()
    for blocks,stride in [(False,82)]+VARIANTS:
        for h in range(1,13):
            for alpha,inv,k in it.product([3,5],[0,1],range(2)):
                r=rng('consume',h,alpha,inv,k)
                stop=9
                calls=stride-83+alpha
                seq,_=uneven(h,r,2,5)
                z=[[(j+p)%alpha for j in range(h)] for p in (1,2)]
                g=alternate_print(z,seq,stop,inv,alpha,blocks,calls)
                if k:g[1][-1]=r.randrange(alpha)
                spans=[(0,0,1,0,h)]
                want=0
                for c in range(1<<(h-1)):
                    boundaries=[0]+[j for j in range(1,h) if c>>(j-1)&1]+[h]
                    if any(not (1 if e==h else 2)<=e-s<=5 for s,e in zip(boundaries,boundaries[1:])):continue
                    path=[s for s,e in zip(boundaries,boundaries[1:]) for _ in range(e-s)]
                    a,b=alternate_print(g,path,stop,1-inv,alpha,blocks,calls)
                    ok=not failures([a,b],0) and len(set(a))==len(set(b))==len(set(zip(a,b)))
                    want+=ok
                    counts['paths']+=1
                for route in FAST:
                    d,tr=solve(route,g,spans,stop,inv,0,5,2,alpha,calls,count=True,blocks=blocks)
                    assert d['ways']==want
                    if tr:
                        a,b=alternate_print(g,tr,stop,1-inv,alpha,blocks,calls)
                        assert not failures([a,b],0) and len(set(a))==len(set(b))==len(set(zip(a,b)))
                counts['cases']+=1;counts['compatible']+=want
    return counts

def practice():
    rows=w.inputs()
    out=[]
    for (blocks,stride),lang,cell,k in it.product(VARIANTS,['EN','FI'],CELLS,range(2)):
        stop,frame,inv=cell
        r=rng('extra',blocks,stride,lang,stop,frame,inv,k)
        B=w.DECKS[stop]
        texts,_=w.packet(lang,frame,list(map(len,rows)),r)
        z,num,_=w.internal(texts,lang,B,frame,r)
        h=max(map(len,z))
        while True:
            tr,over=uneven(h,r)
            if over and len(set(list(Counter(tr).values())[:-1]))>=2 and all(
                    tr[a-frame]!=tr[b-frame] for a,b in [(36,52),(79,98)]):break
        g=alternate_print(z,tr,stop,inv,83,blocks,stride)
        wire=[a[:frame]+b for a,b in zip(rows,g)]
        spans=all_runs(frame)
        for t in (inv,1-inv):
            d=replay(wire,w.DECKS,(stop,frame,t),tr,expect=z if t==inv else None,
                     stride=stride,blocks=blocks,ranges=spans)
            passed=not(d['bars'] or d['failed'])
            if t==inv:assert passed
            for route in FAST:
                m,_=solve(route,g,spans,stop,t,bar(B,frame),stride=stride,blocks=blocks,fixed=tr)
                assert m['status']==int(passed)
        out.append([blocks,stride,lang,*cell,k,num-1,d['bars'],d['failed']])
    return out

def main(route):
    assert route in FAST
    lib(route)
    assert (OUT/'consumption_controls.json').exists()
    data=packets()
    cache={}
    out=[]
    for subset,cap in [(data[-1:],200),(data[:-1],65)]:
        tic=time.process_time()
        for tag,rows,decks in subset:
            start=time.process_time()
            cases=[]
            for (blocks,stride),cell in it.product(VARIANTS,CELLS):
                stop,frame,inv=cell
                b=bar(decks[stop],frame)
                g=body(rows,frame)
                bad=any(masks(stop,inv,max(map(len,g)),stride)[0].index(r[0])==b for r in g)
                key=('eyes' if tag.startswith('heads') else tag,blocks,stride,cell,bad)
                if key not in cache:
                    checks=[]
                    for ranges in [links(frame),all_runs(frame)]:
                        if checks and checks[0]==0:
                            checks.append(0)
                            break
                        left=cap-(time.process_time()-tic)
                        if left<.05:checks.append(None);continue
                        m,tr=solve(route,g,ranges,stop,inv,b,stride=stride,blocks=blocks,
                                   count=True,budget=min(left,1.5 if tag!='eyes' else 8))
                        if tr:
                            d=replay(rows,decks,cell,tr,ranges=ranges,stride=stride,blocks=blocks)
                            assert d['failed']==d['bars']==0
                            z=alternate_print(g,tr,stop,1-inv,83,blocks,stride)
                            assert not failures(z,b) and not any(w.conflicts(z,0,ranges))
                            assert g==alternate_print(z,tr,stop,inv,83,blocks,stride)
                        checks.append(m['ways'])
                    cache[key]=checks
                cases.append(cache[key])
            out.append(dict(tag=tag,cases=cases,cpu=time.process_time()-start))
            if not tag.startswith('heads'):print(route,tag,[(j,k) for j,k in enumerate(cases) if k!=[0,0]],round(time.process_time()-tic,2),flush=True)
    dump('consumption_'+route+'.json',dict(variants=VARIANTS,cells=CELLS,packets=out))

if __name__=='__main__':
    if sys.argv[1]=='controls':
        t=time.process_time()
        checked=tiny_check()
        print(checked,flush=True)
        z=practice()
        dump('consumption_controls.json',dict(tiny=checked,practice=z,cpu=time.process_time()-t))
    else:main(sys.argv[1])
