"""Protected-block null with frozen proposals and no replacement after cap."""
from collections import Counter
from keys645 import tagged
from source645 import lcp

def make(S,H,trial,arm='R_6_3',proposal_cap=2048,residual_cap=100000):
    rng=tagged(475000000,'block-null',trial,arm)
    openings=[max(lcp(s,t) for j,t in enumerate(S) if i!=j) for i,s in enumerate(S)]
    fixed=[[t<=openings[i] for t in range(len(s))] for i,s in enumerate(S)]
    block=[[False]*len(s) for s in S]
    for h in H:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
            for t in range(start,start+h['length']):block[i][t]=True
    locked={S[i][t] for i in range(9) for t in range(len(S[i])) if fixed[i][t] and block[i][t]}
    counts=[Counter(s) for s in S]
    labels=list(range(83));accepted=0
    def initialize(P):
        out=[[v if fixed[i][j] else P[v] if block[i][j] else None for j,v in enumerate(row)] for i,row in enumerate(S)]
        for i,row in enumerate(out):
            c=Counter(v for v in row if v is not None)
            if any(c[v]>counts[i][v] for v in c):return None
            if any(a is not None and a==b for a,b in zip(row,row[1:])):return None
        return out
    for _ in range(proposal_cap):
        a=rng.below(83);b=rng.below(83)
        if a==b or a in locked or b in locked:continue
        candidate=labels[:];candidate[a],candidate[b]=candidate[b],candidate[a]
        if initialize(candidate) is not None:labels=candidate;accepted+=1
    result=initialize(labels);attempts=[]
    for i,row in enumerate(result):
        free=[j for j,v in enumerate(row) if v is None];remain=counts[i]-Counter(v for v in row if v is not None)
        pool=[v for v in range(83) for _ in range(remain[v])]
        for attempt in range(1,residual_cap+1):
            shuffled=rng.shuffle(pool);new=row[:]
            for j,v in zip(free,shuffled):new[j]=v
            if all(a!=b for a,b in zip(new,new[1:])):
                result[i]=new;attempts.append(attempt);break
        else:return {'status':'FAIL','failed_body':i,'proposals':proposal_cap,'attempts':attempts+[residual_cap]}
    assert all(Counter(a)==Counter(b) for a,b in zip(S,result))
    return {'status':'PASS','S':result,'permutation':labels,'accepted':accepted,'proposals':proposal_cap,'attempts':attempts}
