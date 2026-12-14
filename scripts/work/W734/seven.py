"""Check the next depth constructively. Verify positives on both frames."""
from shared import core,eyes,save,perf_counter,splits,scan,CAP
from groups import verify


def main():
    start=perf_counter()
    parts=splits(9,7,7)
    f=core.frame(eyes(),3)
    r,counts=scan(83,f,7,7,4,detail=False)
    assert not r['capped'] and set(counts)==set(parts)
    d=dict(survey=r)
    nodes=r['nodes']
    calls={q:0 for q in (27,30)}
    for k in sorted(counts,key=lambda k:-sum(counts[k][5:])):
        info,z=scan(83,f,7,7,4,key=k,limit=CAP-nodes)
        nodes+=info['nodes']
        if info['capped']:
            break
        assert len(z[k])==sum(counts[k][2:])
        for q in calls:
            if str(q) in d or calls[q]>=1_900_000:
                continue
            a=verify(f,parts,z,q,[k])
            calls[q]+=a['calls']
            print(q,a,flush=True)
            if a['witness_stats']:
                d[str(q)]=a
        if all(str(q) in d for q in calls):
            break
    d.update(nodes=nodes,attempts=calls,seconds=round(perf_counter()-start,6))
    save('shared_7',d)


if __name__=='__main__':
    main()
