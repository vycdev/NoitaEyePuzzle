"""Independent proof of all negative common-split decisions."""
from shared import core,eyes,save,perf_counter,splits,pack,line,build,run,CAP,scan
from groups import lower
from common import OUT,json,digest


def audit(lo,hi):
    start=perf_counter()
    parts=splits(9,lo,hi)
    front,wire=pack(*core.frame(eyes(),1))
    s=line([83]+front+[hi,CAP,len(parts)]+list(parts)+wire)
    output=run(s,'rejoin')
    limited,nodes=map(int,output[0].split())
    info=dict(limited=bool(limited),nodes=nodes,seconds=round(perf_counter()-start,6))
    print(info,flush=True)
    if not limited:
        z={}
        for row in output[1:]:
            k,*groups=map(int,row.split())
            z[k]=set(groups)
        assert set(z)==set(parts)
        stats,orig=scan(83,core.frame(eyes(),3),lo,hi,57)
        assert not stats['capped'] and orig==z
        info.update(total=len(z),entries=sum(map(len,z.values())))
        for t in range(lo,hi+1):
            file='groups' if t<=5 else 'shared_'+str(t)
            raw=json.loads((OUT/(file+'.json')).read_text())
            result=raw[str(t) if t<=5 else 'summary']
            # Replay prices deterministically on the independently
            # enumerated masks. A different set iteration order can
            # change a greedy bound, so compare decisions too.
            items=[(k,sorted(z[k])) for k in z if len(parts[k])==t]
            check=lower(items,37)
            counts={int(q):sum(b<=int(q) for b,v in check.values()) for q in result['passed']}
            assert all(counts[int(q)]==v for q,v in result['passed'].items())
            info[str(t)]=dict(total=len(check),passed=counts,minimum=min(b for b,v in check.values()))
    info['total_seconds']=round(perf_counter()-start,6)
    save('rejoin_'+str(hi),info)
    print(info,flush=True)


if __name__=='__main__':
    build('rejoin')
    audit(3,5)
    audit(6,6)
