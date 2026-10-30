"""Independent dense and sparse 83-symbol coordinate reducers."""
from collections import Counter
import math
OPEN=(24,24,24,5,9,5,20,20,20)

def rank2(counts):
    # Twice midrank: exact integers including all absent labels.
    return [sum(c<v for c in counts)*2+sum(c==v for c in counts)-1 for v in counts]

def rho(x,y):
    a=rank2(x);b=rank2(y)
    # ranks run 0..82 and have mean 41, hence doubled mean 82
    ax=[v-82 for v in a];by=[v-82 for v in b]
    uv=sum(i*j for i,j in zip(ax,by));uu=sum(i*i for i in ax);vv=sum(i*i for i in by)
    return None if not uu or not vv else uv/math.sqrt(uu*vv)

def dense(S,H,cuts=OPEN):
    masked=[set(range(n)) for n in cuts]
    for h in H:
        masked[h['i']].update(range(h['start'],h['end']))
        masked[h['j']].update(range(h['other_start'],h['other_end']))
    bodies=[[0]*83 for _ in S]; ew=[[0]*83 for _ in range(2)]
    for i,s in enumerate(S):
        for p,v in enumerate(s):
            if p>=cuts[i]:bodies[i][v]+=1
            if p not in masked[i]:ew[i%2][v]+=1
    n=[sum(x) for x in bodies];N=sum(n)
    # C6 = (166 sum_ij,a c_ia c_ja - 2 sum_ij n_i n_j)/N
    numerator=166*sum(sum(a*b for a,b in zip(bodies[i],bodies[j])) for i in range(len(S)) for j in range(i+1,len(S)))-2*sum(n[i]*n[j] for i in range(len(S)) for j in range(i+1,len(S)))
    return {'C6_num':numerator,'C6_den':N,'EW_bc':rho(*ew),'ew':ew}

def sparse(S,H,cuts=OPEN):
    masks=[set(range(k)) for k in cuts]
    for edge in H:
        for i,start,end in ((edge['i'],edge['start'],edge['end']),(edge['j'],edge['other_start'],edge['other_end'])):
            masks[i]|=set(range(start,end))
    body=[Counter(s[k:]) for s,k in zip(S,cuts)]
    lengths=[sum(c.values()) for c in body]
    numerator=-sum(lengths)**2+sum(n*n for n in lengths)
    labels=set().union(*(set(c) for c in body))
    numerator+=83*sum(sum(c[a] for c in body)**2-sum(c[a]**2 for c in body) for a in labels)
    counts=[Counter(),Counter()]
    for i,s in enumerate(S):counts[i%2].update(v for p,v in enumerate(s) if p not in masks[i])
    e=[[c.get(a,0) for a in range(83)] for c in counts]
    def other_ranks(a):
        order=sorted(range(83),key=a.__getitem__);out=[0]*83;lo=0
        while lo<83:
            hi=lo+1
            while hi<83 and a[order[hi]]==a[order[lo]]:hi+=1
            for j in order[lo:hi]:out[j]=lo+hi-1
            lo=hi
        return out
    a,b=map(other_ranks,e);cross=sum((a[i]-82)*(b[i]-82) for i in range(83));norm1=sum((v-82)**2 for v in a);norm2=sum((v-82)**2 for v in b)
    corr=cross/math.sqrt(norm1*norm2) if norm1 and norm2 else None
    return {'C6_num':numerator,'C6_den':sum(lengths),'EW_bc':corr,'ew':e}
