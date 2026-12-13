from subsets import *

def trade(cost):
    # All unlabeled partitions, including refinements into extra tables.
    opts={}
    count=0
    for p in partitions(list(range(9))):
        count+=1
        masks=[sum(1<<j for j in c) for c in p]
        k=len(p)
        peak=max(cost[m] for m in masks)
        if k not in opts or peak<opts[k][0]:opts[k]=[peak,masks,1]
        elif peak==opts[k][0]:opts[k][2]+=1
    assert count==21147
    # Inverse via covers, overlap allowed by monotonicity.
    for cap in set(v[0]+delta for v in opts.values() for delta in (0,-1)):
        usable=[m for m in cost if cost[m]<=cap]
        reach={0}
        for i in range(1,10):
            reach|={a|b for a in reach for b in usable}
            assert (511 in reach)==(opts[i][0]<=cap)
    return opts

