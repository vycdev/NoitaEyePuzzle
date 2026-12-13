"""Conservative worst-case span inventory across all legal M edits."""
from threshold import *
from exact import compute

@lru_cache(None)
def compatible(n):
    # All placements of a sign with exactly 3 copies in one span.
    # Bit j flags placement j. Intersect compatibilities to count
    # ordered assignments of three distinct signs.
    sets=list(placements([(n,None,None)],3,()))
    A=[sum(1<<i for i in P) for P in sets]
    index=[sum(1<<j for j,b in enumerate(A) if not a&b) for a in A]
    two=three=0
    for i,a in enumerate(A):
        for j,b in enumerate(A):
            if a&b: continue
            two+=1
            three+=bin(index[i]&index[j]).count('1')
    return len(A),two,three

def envelope(n,q,right):
    if not q: return [Fraction(1),Fraction(0),Fraction(0),Fraction(0)],[],0
    best=[Fraction(1),Fraction(0),Fraction(0),Fraction(0)]
    witnesses=[None]*4
    cases=0
    _,pairs,triples=compatible(n)
    for t in range((n-3*q)//2+1):
        c=Counter(dict(enumerate([3]*q+[2]*t+[1]*(n-3*q-2*t))))
        remainder=c.copy()
        numerator=[0,0]
        for j in range(1,min(3,q)+1):
            del remainder[j-1]
            if j>=2:
                hi=completion_bounds(remainder,[(n,None,None)],3*j)[1]
                numerator.append(comb(q,j)*(pairs if j==2 else triples)*hi)
        vals=sorted(set(c.values())|{0})
        for l in vals:
            L=next((v for v,k in c.items() if k==l),-1)
            for r in vals if right else [0]:
                if r>l: continue # reversal
                R=next((v for v,k in c.items() if k==r and v!=L),-2)
                if r and R==-2: continue
                D,T=compute(c,[(n,L,R)])
                cases+=1
                numerator[1]=sum(T.values())
                for h in range(1,len(numerator)):
                    val=Fraction(numerator[h],D)
                    if val>best[h]:
                        best[h]=val
                        witnesses[h]=[q,t,l,r]
    return best,witnesses,cases

def main():
    start=time.perf_counter()
    x,runs=load()
    F=json.loads((OUT/'threshold.json').read_text())
    base=[(1,1),(0,0),(0,0),(0,0)]
    for key in ('W2.24','W3.24'):
        B=[[Fraction(i) for i in t] for t in F['S']['blocks'][key]]
        base=merge(base,B)
    result=dict(lower_two=str(base[2][0]-2*base[3][1]),spans={})
    panels=[]
    for p in (0,4):
        I=dict(blocks(runs,'M'))[p]
        hist=Counter(x[p][i] for i in I)
        limit=sum(k>=3 for k in hist.values())
        assert max(hist.values())==3
        spans=[]
        for j,a,b in runs:
            if j!=p: continue
            assert b==len(x[p]) or x[p][a-1]!=x[p][b]
            B=[]
            for q in range(limit+1):
                V,witness,cases=envelope(b-a,q,b!=len(x[p]))
                result['spans'][f'{names[p]}.{a}.{q}']=dict(upper=list(map(str,V)),witness=witness,cases=cases)
                B.append([(0,v) for v in V])
                print(names[p],a,q,[round(float(v),6) for v in V],cases,flush=True)
            spans.append(B)
        A,B=spans
        panels.append({(a,b):merge(A[a],B[b]) for a in range(limit+1) for b in range(limit+1-a)})
    worst=max((merge(base,merge(a,b))[3][1],i,j) for i,a in panels[0].items() for j,b in panels[1].items())
    result.update(upper_three=str(worst[0]),argmax=worst[1:],seconds=time.perf_counter()-start)
    print(float(worst[0]),worst[1:])
    (OUT/'envelope.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__': main()
