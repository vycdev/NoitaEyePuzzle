"""Refine the relaxed minimum using checked clique decisions."""
from families import *


def main():
    start=cpu()
    pid,d,msgs=next(packets())
    jobs=all_bounds(d,msgs)
    lookup={label(s):s for s in MENU}
    @lru_cache(None)
    def data(key):
        i,rule,mode=lookup[key]
        base,stop=PAIRS[i]
        B=d[base]
        tr=trace(B,rule,msgs)
        return B,rule,mode,stop,tr,split_events(tr,stop)
    def case(A,key,t):
        B,rule,mode,stop,tr,ev=data(key)
        split=PARTS[t]
        return N,P,mode,16*COUNT[t],83-A,[(r,x%16+16*split[k],s) for r,x,s,k in ev]
    def verify_solution(key,t,tab):
        B,rule,mode,stop,tr,_=data(key)
        orders,where=tab
        st=w.start_of(*rule)
        for k,(msg,row) in enumerate(zip(msgs,tr)):
            off=16*PARTS[t][k]
            out,ranks=emit(B,rule,mode,stop,msg[:st],[where[r] for r,x in row],orders[off:off+16])
            assert out==msg and ranks==[r for r,x in row]
    out={}
    for A in reversed(c.WIDTHS):
        for count in range(3,6):
            cand=sorted((v,key,t) for key,vals in jobs.items() for t,v in enumerate(vals) if COUNT[t]==count and v<=A)
            if not cand:continue
            log={}
            found=False
            for z in range(0,len(cand),12):
                if cpu()-start>120:break
                batch=cand[z:z+12]
                cases=[case(A,key,t) for _,key,t in batch]
                for (_,key,t),(res,tab) in zip(batch,deferred(cases,18,8,100000,120)):
                    log[key+'/'+str(t)]=[['defer',res]]
                    if tab is not None:
                        verify_solution(key,t,tab)
                        found=True
                if found:break
            if not found and len(log)==len(cand):
                for method,params in [('joint',(20,13,1000000,150)),('whole',(4,300,8000000,50))]:
                    for _,key,t in cand:
                        if cpu()-start>125:break
                        prev=log[key+'/'+str(t)]
                        if prev[-1][1][4]!=-1:continue
                        res,tab=deferred([case(A,key,t)],*params,prog=method)[0]
                        prev.append([method,res])
                        if tab is not None:
                            verify_solution(key,t,tab)
                            found=True
                            break
                    if found:break
            rows=c.Counter(v[-1][1][4] for v in log.values())
            out[str(A)+'/'+str(count)]=dict(total=len(cand),checked=len(log),decisions=dict(rows),
                 stages=dict(c.Counter(v[-1][0] for v in log.values() if v[-1][1][4]==0)),
                 work=sum(z[1][5]+z[1][6] for row in log.values() for z in row))
            print(A,count,len(cand),rows,cpu()-start,flush=True)
            save('family_edge',dict(cpu=cpu()-start,results=out))
            if found:break


if __name__=='__main__':main()
