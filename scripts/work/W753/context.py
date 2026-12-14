"""Follow-up 3b. Label-permuted full menu context for q=2."""
from collections import Counter
import json
import random
import time

import frames as F
import separators as S


def main():
    start=time.process_time()
    wires=F.eyes()
    frames=list(F.frames(max(map(len,wires))-1))
    mainlog=json.loads((F.OUT/"separators.json").read_bytes())["log"]
    hit=[f for f in frames if mainlog[f[0]]["2/fresh"][0]==1]
    assert len(hit)==1 and all(v["2/fresh"][0]>=0 for v in mainlog.values())
    packet=F.unmask(hit[0],wires)
    pair=S.open_pair()
    low,high=0,37
    probes={}
    while high>low+1:
        a=(low+high)//2
        ok,detail=S.check(pair,(packet,82,a,2,32,0))
        assert ok>=0
        probes[a]=detail
        if ok:
            high=a
        else:
            low=a
    assert high<=36
    print("minimum",high,probes,flush=True)
    keep=set([66,5]+[w[0] for w in wires])
    labels=sorted(set(range(83))-keep)
    rng=random.Random(753)
    report=[]
    for rep in range(199):
        perm=labels[:]
        rng.shuffle(perm)
        table=bytes(dict(zip(labels,perm)).get(x,x) for x in range(83))
        assert len(set(table))==83 and all(table[x]==x for x in keep)
        sample=[[table[x] for x in w] for w in wires]
        successes=[]
        unknown=[]
        workload=[0,0]
        for frame in frames:
            rows=F.unmask(frame,sample)
            result,recs=S.check(pair,(rows,82,high,2,32,0))
            if result==1:
                successes.append(frame[0])
            elif result<0:
                unknown.append(frame[0])
            for i,rec in enumerate(recs):
                workload[i]+=rec[1]
        report.append(dict(yes=successes,unknown=unknown,states=workload))
        clock=[r[-1] for r in recs]
        if rep%10==0 or rep==198:
            print(rep+1,Counter(len(r["yes"]) for r in report),clock,flush=True)
            F.save("context.json",dict(minimum=high,probes=probes,rows=report,
                                      native_cpu=clock,python_cpu=time.process_time()-start))
        if max(clock)+time.process_time()-start>1450:
            break
    S.close(pair)


if __name__=="__main__":
    main()
