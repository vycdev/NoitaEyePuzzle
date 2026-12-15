"""Full 1..82 size domains. Price and integer proof over original short words."""
from domain import C,W,L,rng,old,packets,tape,trace,save,GEN,OUT,turns
from extend import Reader,checks
from decide import Route,normalized,valid
from practice809 import cases
from collections import Counter
import itertools,time,sys,json

class Full(Reader):
    def trial(self,ev,dr,s,l,groups,n=82,**kw):
        return super().trial(ev,dr,s,l,(1,groups[1]),n=n,**kw)

def large(p,route):
    r=rng('large')
    q=Route(route,'bigword')
    count=0
    for m in (57,63,64,65,66,79,80,81,82):
        for i,f,s in C.SETTINGS:
            B=old.P.D[L.NAMED[i][0]]
            w=[r.randrange(82) for _ in range(5)]
            book=[0]*m+list(range(1,83-m))
            r.shuffle(book)
            ws=[]
            for j,size in enumerate(old.P.LENS):
                ptext=[r.choice(book) for _ in range(size-f)]
                out=old.encode(B,f,s,book,turns(B,w),tape(i),ptext)
                ws.append([W.C0[j],66,5][:f]+out)
            ev=trace(ws,B,f)
            assert valid(ev,tape(i),s,w,book)
            w,book=normalized(w,book)
            assert q.run(ev,tape(i),s,5,len(set(book)),given=(w,book))['status']=='YES'
            assert p.trial(ev,tape(i),s,5,(1,len(set(book))),w=w)['status']=='OPEN'
            count+=1
    q.close()
    p.cpu.update(q.cpu)
    return count

def main(route):
    p=Full(route,'alphabet')
    start=time.monotonic()
    stats=checks(p)
    stats['large']=large(p,route)
    print(route,stats,p.cpu,flush=True)
    records=[]
    data=[]
    for name,ws,D in packets():
        events={(i,f):trace(ws,D[L.NAMED[i][0]],f) for i in range(3) for f in (1,3)}
        data.append((name,events))
    for A in (37,53,59):
        for name,events in data:
            tag='eye' if name=='eye' else 'control'
            rows=[];hist=Counter()
            for l in range(5,9):
                for i,f,s in C.SETTINGS:
                    ev=events[i,f]
                    if ev is None:continue
                    cap=min((2 if tag=='eye' else .035),(38.9 if tag=='eye' else 55.9)-p.cpu[tag])
                    if cap<.015:continue
                    z=p.trial(ev,tape(i),s,l,(1,A),cap=cap,tag=tag)
                    hist[z['status']]+=1
                    if tag!='eye':z.pop('levels')
                    rows.append([i,f,s,l,z])
            if name in ('eye','d7'):print(A,name,hist,p.cpu,flush=True)
            records.append([A,name,rows])
        save(f'alphabet{route}',dict(packets=records,practice=stats,elapsed=time.monotonic()-start,cpu=p.cpu))
    p.close()

if __name__=='__main__':main(int(sys.argv[1]))
