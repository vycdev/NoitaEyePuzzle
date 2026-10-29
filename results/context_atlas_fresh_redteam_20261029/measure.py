"""Independent integer-count measurement of synthetic packet scalars."""
from collections import Counter
from itertools import combinations
OPEN=(24,24,24,5,9,5,20,20,20)
def direct(S):
    by=[Counter(row[n:]) for row,n in zip(S,OPEN)]
    ns=[len(row)-n for row,n in zip(S,OPEN)]; N=sum(ns)
    pooled=sum(by,Counter()); squares=sum(v*v for v in pooled.values())
    bnum=83*squares-N*N
    # C6 = (166 * sum_ij sum_a c_i(a)c_j(a) - 2*sum_ij n_i*n_j)/N.
    cross=sum(sum(by[i][x]*by[j][x] for x in by[i]) for i,j in combinations(range(9),2))
    cnum=166*cross-2*sum(ns[i]*ns[j] for i,j in combinations(range(9),2))
    early=total=0
    for a,b in combinations(S,2):
        end=min(len(a),len(b)); d=next((i for i in range(end) if a[i]!=b[i]),end)
        if not 0<d<end: continue
        for k in range(1,min(32,end-d-1)+1):
            if a[d+k]==b[d+k]:
                total+=1;early+=k<=8
    return {'b':bnum/N,'C6':cnum/N,'b_num':bnum,'C6_num':cnum,'den':N,'S2':total,'early':early,'E8':early/total if total else None}
def stream(S):
    counts=[[0]*83 for _ in S]
    for i,row in enumerate(S):
        for x in row[OPEN[i]:]: counts[i][x]+=1
    ns=[sum(c) for c in counts];N=sum(ns)
    bs=sum(sum(c[x] for c in counts)**2 for x in range(83))
    cross=sum(counts[i][x]*counts[j][x] for x in range(83) for i in range(9) for j in range(i+1,9))
    lag=[0]*32
    for i in range(9):
        for j in range(i+1,9):
            a,b=S[i],S[j];d=0
            while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
            if d==0 or d==min(len(a),len(b)):continue
            for pos in range(d+1,min(d+33,len(a),len(b))):lag[pos-d-1]+=a[pos]==b[pos]
    return {'b_num':83*bs-N*N,'C6_num':166*cross-2*sum(ns[i]*ns[j] for i in range(9) for j in range(i+1,9)),'den':N,'S2':sum(lag),'early':sum(lag[:8])}
