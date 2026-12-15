"""Independent W800 period and menu algorithms on the new projections."""
from timing import *

def run():
    t=time.process_time()
    start=time.monotonic()
    rows=inputs()
    cases=[]
    cell=(83,1,1)
    g=c.body(rows,1)
    b=w.DECKS[83][0]
    h=max(map(len,g))
    pre,post,edgeset=seam(g,b,c.masks(83,1,h))
    for pos in (22,53,None):
        tic=time.process_time()
        d=project(rows,w.DECKS,cell,pos)
        seen=unpack(d)
        assert d['ways']==sum(pre[tr[0]]*sum(post[e] for e in edgeset[tr[-1]] if e>d['last']) for tr in seen)
        print(pos,'seen',len(seen),round(time.process_time()-tic,2),flush=True)
        a,tr=rhythm.minimum_period(d['first'],seen,edgeset,16)
        print(pos,a,round(time.process_time()-tic,2),flush=True)
        m,path=rhythm.minimum_menu(d['first'],seen,edgeset,16)
        print(pos,m,round(time.process_time()-tic,2),flush=True)
        for q in (tr,path):
            if q is None:continue
            if pos is None:assert replay(rows,w.DECKS,cell,q,2)
            else:verify(rows,w.DECKS,cell,q,pos)
        cases.append(dict(exception=pos,period=a,menu=m,cpu=time.process_time()-tic,**{'projection':d}))
        save('slow',dict(cases=cases,cpu=time.process_time()-t,elapsed=time.monotonic()-start))

if __name__=='__main__':run()
