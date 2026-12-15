"""Minimum upper bound on a block, with exact monotone bracketing."""
from certificate import *
FAST=('events','forward')

def practice_long(rows):
    out=[]
    sizes=list(map(len,rows))
    for lang,cell,k in it.product(['EN','FI'],CELLS,range(2)):
        stop,frame,inv=cell
        r=rng('long',lang,stop,frame,inv,k)
        B=w.DECKS[stop]
        texts,_=w.packet(lang,frame,sizes,r)
        z,num,_=w.internal(texts,lang,B,frame,r)
        h=max(map(len,z))
        lo=1 if k else 2
        while True:
            tr,over=uneven(h,r,lo,36)
            ls=list(Counter(tr).values())
            if max(ls[:-1])>16 and (not k or 1 in ls[:-1]) and over:break
        qs=masks(stop,inv,h)
        g=w.print_cards(B,frame,z,83,[qs[i] for i in tr])
        wire=[row[:frame]+y for row,y in zip(rows,g)]
        spans=all_runs(frame)
        d=replay(wire,w.DECKS,cell,tr,z,36,lo,ranges=spans)
        assert not d['failed'] and not d['bars']
        for route in FAST:
            m,_=solve(route,g,spans,stop,inv,bar(B,frame),36,lo,fixed=tr)
            assert m['status']==1
        out.append([lang,*cell,lo,max(ls),num-1])
    return out

def check():
    tic=time.process_time()
    tiny=practice_module.tiny(True)
    long=practice_long(w.inputs())
    print(tiny,len(long))
    dump('more_controls.json',dict(tiny=tiny,long=long,cpu=time.process_time()-tic))

def main(route):
    assert route in FAST
    lib(route)
    assert (OUT/'more_controls.json').exists()
    out=[]
    tic=time.process_time()
    cache={}
    for tag,rows,decks in packets():
        tagtime=time.process_time()
        rec=[]
        for cell in CELLS:
            stop,frame,inv=cell
            g=body(rows,frame)
            startbar=bar(decks[stop],frame)
            first=any(masks(stop,inv,max(map(len,g)))[0].index(r[0])==startbar for r in g)
            alias=('eyes' if tag.startswith('heads') else tag,cell,first)
            if alias in cache:
                rec.append(dict(cache[alias],alias=True))
                continue
            def decide(limit,full=True,lo=2):
                spans=all_runs(frame) if full else links(frame)
                budget=(25 if tag=='eyes' else 1.0) if lo==1 else (3 if tag=='eyes' else .17)
                d=run_one(route,rows,decks,cell,budget,limit=limit,lo=lo,ranges=spans)
                return d['status']
            def threshold(full):
                l,h=1,max(map(len,g))+1
                trials={}
                # Opposite bracketing strategies. Test endpoint and predecessor.
                while h-l>1:
                    if route=='events' and h>max(map(len,g)):
                        u=min(h-1,max(l+1,2*(l+1),16))
                    else:u=(h+l)//2
                    d=decide(u,full)
                    trials[u]=d
                    if d<0:return None
                    if d:h=u
                    else:l=u
                assert (h>max(map(len,g)) or trials[h]==1) and (l==1 or trials[l]==0)
                return h if h<=max(map(len,g)) else 0
            simple=threshold(False)
            stronger=threshold(True)
            unit=decide(16,lo=1)
            rec.append(dict(simple=simple,expanded=stronger,unit=unit,first_bad=first))
            cache[alias]=rec[-1]
        print(route,tag,[(d['simple'],d['expanded'],d['unit']) for d in rec],round(time.process_time()-tagtime,3),flush=True)
        out.append(dict(tag=tag,cases=rec,cpu=time.process_time()-tagtime))
    dump('widths_'+route+'.json',dict(cells=CELLS,packets=out,cpu=time.process_time()-tic))

if __name__=='__main__':
    if sys.argv[1]=='controls':check()
    else:main(sys.argv[1])
