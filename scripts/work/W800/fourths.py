"""Smallest certificates, with a suffix-first check for isolated early ties."""
from lattice import *

def main():
    rows=w.inputs()
    for r in ('reverse','events'):lib(r)
    start=time.process_time()
    trio=sum(1<<(j-1) for j in (9,11,14))
    out=[]
    for j in [0]+[k for k in range(1,16) if k not in (9,11,14)]:
        mask=trio|(1<<(j-1) if j else 0)
        t0=time.process_time()
        states={}
        for idx in [9,5,1,0,2,3,4,6,7,8,10,11]:
            st,fr,inv=CELLS[idx]
            spans=[(p,a-fr,q,b-fr,n) for p,a,q,b,n in runs(mask)]
            g=body(rows,fr)
            b=bar(w.DECKS[st],fr)
            remaining=120-(time.process_time()-start)
            if remaining<.15:break
            d,tr=solve('reverse',g,spans,st,inv,b,budget=min(remaining,1.8))
            if tr:
                alt,_=solve('events',g,spans,st,inv,b,fixed=tr)
                r=replay(rows,w.DECKS,CELLS[idx],tr,ranges=spans)
                assert alt['status']==1 and r['failed']==r['bars']==0
                states[idx]=1
                break
            late=[x for x in spans if min(x[1],x[3])+fr>=61]
            u,_=solve('events',g,late,st,inv,b,budget=.3)
            if u['status']!=0 and len(late)<len(spans):
                u,_=solve('events',g,spans,st,inv,b,budget=1.5)
            if u['status']>=0 and d['status']>=0:assert d['status']==u['status']
            states[idx]=0 if d['status']==u['status']==0 else -1
        status=1 if 1 in states.values() else (0 if len(states)==12 and not any(states.values()) else -1)
        out.append(dict(extra=j,cells=states,status=status,cpu=time.process_time()-t0))
        print(j,status,round(time.process_time()-t0,3),flush=True)
    dump('fourths.json',out)

if __name__=='__main__':main()
