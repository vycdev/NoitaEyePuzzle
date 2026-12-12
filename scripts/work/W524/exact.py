"""Count legal panel words exactly, tracking an excluded sign and seam labels."""
from replay import *
from itertools import permutations

def counter(b,d,cut):
    c=Counter(b[j] for j in d)
    forbidden=[{b[k] for k in (j-1,j+1) if 0<=k<len(b) and k not in d and b[k] in c} for j in d]
    # The first seam can be treated as a previous label. Only later seams
    # require persistent label identities.
    special=sorted(set().union(*forbidden[1:]))
    later=[set(special.index(v) for v in group if v in special) for group in forbidden]
    width=max(c.values())
    def change(h,k,delta):
        if not k: return h
        return h[:k-1]+(h[k-1]+delta,)+h[k:]
    # prev>0 is remaining multiplicity of one ordinary previous sign.
    # prev<0 identifies a special sign. 0 indicates no restriction.
    @lru_cache(None)
    def rec(j,h,prev,s,hidden):
        if j==len(d): return 1
        if d[j]>=cut and hidden:
            if hidden>0: h=change(h,hidden,1)
            hidden=0
        if j and d[j]!=d[j-1]+1: prev=0
        total=0
        for k,n in enumerate(h,1):
            m=n-(prev==k)
            if m:
                hh=change(change(h,k,-1),k-1,1)
                total+=m*rec(j+1,hh,k-1,s,hidden)
        for t,n in enumerate(s):
            if n and -t-1 not in (prev,hidden) and t not in later[j]:
                total+=rec(j+1,h,-t-1,s[:t]+(n-1,)+s[t+1:],hidden)
        return total
    def count(target=None):
        h=(0,)*width
        for v,n in c.items():
            if v!=target and v not in special:
                h=change(h,n,1)
        s=tuple(c[v] for v in special)
        hidden=-1-special.index(target) if target in special else c[target]
        prev=next((c[v] for v in forbidden[0] if v!=target and v not in special),0)
        assert len(forbidden[0]-set(special))<=1 and d[0]<cut
        return rec(0,h,prev,s,hidden)
    return count,rec

def tiny():
    tests=0
    for d in [[1,2,3,4,5,6,7],[1,2,3,5,6,8,9],[1,3,4,5,7,8,9]]:
        for frame in [[1,2,3,4],[4,2,1,1],[1,1,1,1]]:
            b=[0]*(max(d)+2)
            for i,v in zip([j for j in range(len(b)) if j not in d],frame): b[i]=v
            for i,v in zip(d,[1,1,2,2,3,4,5]): b[i]=v
            words=[]
            for w in set(permutations(b[j] for j in d)):
                for j,v in zip(d,w): b[j]=v
                if all(a!=c for a,c in zip(b,b[1:])):
                    words.append(b.copy())
            for cut in (2,4,6):
                calc,rec=counter(b,d,cut)
                for v in [None,1,2,3,4,5,6]:
                    assert calc(v)==sum(all(w[j]!=v for j in d if j<cut) for w in words)
                    tests+=1
                rec.cache_clear()
    return tests
if __name__=='__main__':
    start=time.monotonic()
    report={'tests':tiny()}
    print(report,flush=True)
    bounds=json.load(open(out/'bounds.json'))['bounds']
    joint={v:Fraction(1) for v in candidates+[66]}
    poly=[Fraction(1)]
    for i in reversed(G[1]):
        calc,rec=counter(bodies[i],D[i],cuts[i])
        total=calc()
        assert sum(bodies[i][j]==66 for j in D[i])==1
        zeros={v:calc(v) for v in joint}
        report[names[i]]=dict(total=total,zeros=zeros,states=rec.cache_info().currsize)
        for v,n in zeros.items():
            q=Fraction(n,total)
            if v!=66: assert q>=Fraction(bounds[str(v)][0][i-5])
            joint[v]*=q
        q=Fraction(zeros[66],total)
        poly=[u*q+v*(1-q) for u,v in zip(poly+[0],[0]+poly)]
        print(i,rec.cache_info(),float(q),time.monotonic()-start,flush=True)
        rec.cache_clear()
    report.update(zero_prob={v:float(n) for v,n in joint.items()},hits66=list(map(float,poly)))
    print(min((q,v) for v,q in report['zero_prob'].items()),report['zero_prob'][64],
          report['zero_prob'][60],report['hits66'])
    (out/'exact.json').write_text(json.dumps(report))
