"""Fresh counters for supplied synthetic packets; no historical scorer imports."""
from collections import Counter
from fractions import Fraction
import math

OPEN=(24,24,24,5,9,5,20,20,20)
EDGES=(0,4,8,16,32,64)

def flat(seq, bins):
    c=Counter(seq); n=sum(c.values())
    return Fraction(bins*sum(v*v for v in c.values())-n*n,n) if n else None

def ranks(v):
    counts=Counter(v); pos=0; result={}
    for value,count in sorted(counts.items()):
        result[value]=Fraction(2*pos+count-1,2);pos+=count
    return [result[x] for x in v]

def correlation(x,y):
    a,b=ranks(x),ranks(y); n=len(a); am=sum(a)/n;bm=sum(b)/n
    numerator=sum((p-am)*(q-bm) for p,q in zip(a,b))
    va=sum((p-am)**2 for p in a);vb=sum((q-bm)**2 for q in b)
    return float(numerator)/math.sqrt(float(va*vb)) if va and vb else None

def card(S,H):
    masks=[set(range(min(OPEN[i],len(s)))) for i,s in enumerate(S)]
    repeated=[set() for _ in S]
    for p in H:
        repeated[p['i']].update(range(p['start'],p['end']))
        repeated[p['j']].update(range(p['other_start'],p['other_end']))
    masked=[a|b for a,b in zip(masks,repeated)]
    def kept(mask):return [x for i,s in enumerate(S) for t,x in enumerate(s) if t not in mask[i]]
    def pairs(mask):return [(s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in mask[i] and t+1 not in mask[i]]
    body=kept(masks);east=Counter(x for i,s in enumerate(S) if i%2==0 for t,x in enumerate(s) if t not in masks[i]);west=Counter(x for i,s in enumerate(S) if i%2 for t,x in enumerate(s) if t not in masks[i])
    individual=[Counter(s[t] for t in range(len(s)) if t not in masks[i]) for i,s in enumerate(S)]
    lengths=[sum(c.values()) for c in individual]; n=sum(lengths)
    cross=sum(2*(individual[i][a]-Fraction(lengths[i],83))*(individual[j][a]-Fraction(lengths[j],83)) for i in range(len(S)) for j in range(i+1,len(S)) for a in range(83))
    return {'flatness':flat([x for s in S for x in s],83),'b':flat(body,83),'bc':flat(kept(masked),83),'T_b':flat(pairs(masks),83*82),'T_bc':flat(pairs(masked),83*82),'EW_b':correlation([east[a] for a in range(83)],[west[a] for a in range(83)]),'C6':cross*83/n if n else None,'doubles':sum(x==y for s in S for x,y in zip(s,s[1:]))}

def returns(S):
    counts=[0]*64;opps=[0]*64; rows=[]
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            a,b=S[i],S[j];end=min(len(a),len(b)); d=0
            while d<end and a[d]==b[d]:d+=1
            if d==0 or d==end:continue
            hits=[]
            for lag in range(1,65):
                if d+lag>=end:break
                v=int(a[d+lag]==b[d+lag]);counts[lag-1]+=v;opps[lag-1]+=1;hits.append(v)
            rows.append({'i':i,'j':j,'divergence':d,'hits':hits})
    bins=[sum(counts[a:b]) for a,b in zip(EDGES,EDGES[1:])];op=[sum(opps[a:b]) for a,b in zip(EDGES,EDGES[1:])]; s2=sum(bins[:4]); e8=Fraction(sum(bins[:2]),s2) if s2 else None
    marginal={'early_share':None,'late_share':None,'slope':None,'ratio':None}
    if s2 and all(op[:4]):
        x=[2.5,6.5,12.5,24.5]; y=[math.log((c+.5)/n) for c,n in zip(bins[:4],op[:4])]
        xm=sum(a*n for a,n in zip(x,op[:4]))/sum(op[:4]);ym=sum(a*n for a,n in zip(y,op[:4]))/sum(op[:4])
        slope=sum(n*(a-xm)*(b-ym) for a,b,n in zip(x,y,op[:4]))/sum(n*(a-xm)**2 for a,n in zip(x,op[:4]))
        plateau=sum(bins[1:4])/sum(op[1:4]);near=sum(bins[1:3])/sum(op[1:3]);early=(bins[0]/op[0]/plateau) if plateau else None;late=(bins[3]/op[3]/near) if near else None
        ratio=early/late if early is not None and late else (math.inf if early and late==0 else None)
        marginal={'early_share':bins[0]/s2,'late_share':bins[3]/s2,'slope':slope,'ratio':ratio}
    return {'S2':s2,'E8':e8,'lag_counts':counts,'opportunities':opps,'bins':bins,'bin_opportunities':op,'rows':rows,'marginals':marginal}

def onset(b,s2,c6,e8):
    return b is not None and s2 is not None and c6 is not None and e8 is not None and b>=Fraction(110904,1000) and s2<=66 and c6>=Fraction(325091324,10000000) and e8<=Fraction(227,1000)

def provenance(packet):
    sizes=[len(s) for s in packet['pt']];marks=[set() for _ in sizes]; values=[{} for _ in sizes]
    for ev in packet['events']:
        body=ev['body'];assert 0<=body<len(sizes)
        for pos,value in enumerate(ev['tokens'],ev['at']):
            assert OPEN[body]<=pos<sizes[body];marks[body].add(pos);values[body][pos]=value
    before=sum(map(len,marks))
    for edit in packet['edits']:
        for body in edit['members']:
            for pos in range(edit['at'],edit['at']+edit['L']):
                marks[body].discard(pos); values[body].pop(pos,None)
    assert all(packet['pt'][i][pos]==v for i,m in enumerate(values) for pos,v in m.items())
    return before,sum(map(len,marks))
