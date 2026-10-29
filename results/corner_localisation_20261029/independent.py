"""Fresh direct arithmetic audit, no imports from production scorers."""
import math
def measure(S,p):
    counts=[]
    for i,s in enumerate(S):
        counts.append([sum(x==a for x in s[p['open'][i]:]) for a in range(83)])
    n=[sum(c) for c in counts];total=sum(n);pairs=[]
    for i in range(9):
        for j in range(i+1,9):
            end=min(len(S[i]),len(S[j]));d=next((t for t in range(end) if S[i][t]!=S[j][t]),end)
            positions=list(range(d+1,min(end,d+33))) if 0<d<end else []
            pairs.append(dict(i=i,j=j,S2=sum(S[i][t]==S[j][t] for t in positions),opportunities=len(positions),C6=(166/total)*math.fsum((counts[i][a]-n[i]/83)*(counts[j][a]-n[j]/83) for a in range(83))))
    cuts={}
    for cut in p['cuts']:
        keep=[i for i in range(9) if i not in cut['remove']];N=sum(n[i] for i in keep);expected=N/83
        pooled=[sum(counts[i][a] for i in keep) for a in range(83)]
        b=math.fsum((c-expected)**2/expected for c in pooled)
        within=(83/N)*math.fsum((counts[i][a]-n[i]/83)**2 for i in keep for a in range(83))
        qs=[q for q in pairs if q['i'] in keep and q['j'] in keep]
        cuts[cut['id']]=dict(b=b,C6=b-within,S2=sum(q['S2'] for q in qs),opportunities=sum(q['opportunities'] for q in qs),N=N)
    return dict(cuts=cuts,pairs=pairs)
