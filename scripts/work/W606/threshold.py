"""Rigorous intervals on binomial moments and the discrete test cut."""
from main import *
from bound import legal_total
from itertools import permutations, product
from math import factorial
from functools import lru_cache

def placements(frames,k,ban):
    # Concatenate free coordinates, retaining explicit frame boundaries.
    n=sum(f[0] for f in frames)
    possible=set(range(n))-set(ban)
    marks=Counter()
    offset=0
    for length,_,_ in frames:
        end=offset+length
        for d in range(2,(length+1)//2):
            for i in range(offset,end-2*d):
                j=i+2*d
                P=(i,i+d,j)
                if not possible.issuperset(P): continue
                if k==3: marks[P]+=1
                else:
                    for q in possible:
                        if i<=q<=j or (offset<=q<end and q in (i-1,j+1)): continue
                        marks[tuple(sorted(P+(q,)))]+=1
        offset=end
    return marks

def signatures(marks,h):
    subs=[Counter() for _ in range(5)]
    for P,t in marks.items():
        w=comb(t,h)
        if not w: continue
        for i in range(len(P)+1):
            for S in combinations(P,i):
                subs[i][S]+=w
    return subs

def disjoint(A,B):
    total=0
    for i,(a,b) in enumerate(zip(A,B)):
        if len(a)>len(b): a,b=b,a
        total+=(-1)**i*sum(w*b[s] for s,w in a.items())
    return total

def completion_bounds(c,frames,removed):
    # Independent of the actual placement. There are at most
    # removed + len(frames)-1 cuts in the concatenated residual.
    n=sum(c.values())
    if not n: return 1,1
    allwords=factorial(n)
    for k in c.values(): allwords//=factorial(k)
    W=legal_total(c,None)
    if len(frames)==1 and frames[0][2] is None:
        lo=legal_total(c,frames[0][1])
    else:
        lo=max(0,W-allwords*sum(c[v] for _,a,b in frames for v in (a,b))//n)
    cuts=min(n-1,removed+len(frames)-1)
    extra=0 if not cuts else cuts*allwords*sum(k*(k-1) for k in c.values())//(n*(n-1))
    return lo,min(allwords,W+extra)

def moments(c,frames,D,mu):
    eligible=[v for v,k in c.items() if k>=3]
    edges=[]
    start=0
    for n,L,R in frames:
        edges.extend([(start,L),(start+n-1,R)])
        start+=n
    key={v:(c[v],tuple(i for i,w in edges if v==w)) for v in eligible}
    sig={}
    for k,ban in sorted(set(key.values())):
        P=placements(frames,k,ban)
        for h in range(1,k-1):
            sig[(k,ban),h]=signatures(P,h)
    @lru_cache(None)
    def pairs(a,b):
        return disjoint(sig[a],sig[b])
    def size(a): return sig[a][0][()]
    sums=[[[0,0] for _ in range(4)] for _ in range(4)]
    for n in range(1,4):
        for group in combinations(eligible,n):
            rest=c.copy()
            for v in group: del rest[v]
            low,high=completion_bounds(rest,frames,sum(c[v] for v in group))
            for mult in product(*(range(1,c[v]-1) for v in group)):
                j=sum(mult)
                if j>3: continue
                ids=[(key[v],h) for v,h in zip(group,mult)]
                if n==1: a=b=size(ids[0])
                if n==2: a=b=pairs(*ids)
                if n==3:
                    a=0
                    b=min(pairs(u,v)*size(w) for u,v,w in permutations(ids))
                sums[j][n][0]+=a*low
                sums[j][n][1]+=b*high
    R=[(Fraction(1),Fraction(1))]
    for j in (1,2,3):
        R.append(tuple(Fraction(sum(t[i] for t in sums[j]),D) for i in (0,1)))
    assert R[1][0]<=mu<=R[1][1]
    R[1]=(mu,mu)
    return R

def merge(A,B):
    return [tuple(sum(A[k][j]*B[n-k][j] for k in range(n+1)) for j in (0,1)) for n in range(4)]

def check():
    total=0
    for s,cut in [('aaaabbc',0),('aaabbbcd',0),('aaaabbbb',0),('aaabbccd',5),('aaabbbcc',3),('aaabbbccc',0)]:
        for L,R in [('a','b'),('c','z'),('d','a'),('z','y')]:
            frames=[(cut,L,R),(len(s)-cut,R,None)] if cut else [(len(s),L,None)]
            H=Counter()
            for w in set(permutations(s)):
                X=[w[:cut],w[cut:]] if cut else [w]
                if all(legal((l,)+m+(r,)) for m,(_,l,r) in zip(X,frames)):
                    H[count(X,[(p,0,len(m)) for p,m in enumerate(X)])]+=1
            D=sum(H.values())
            if not D: continue
            truth=[Fraction(sum(comb(t,j)*f for t,f in H.items()),D) for j in range(4)]
            M=moments(Counter(s),frames,D,truth[1])
            assert all(a<=p<=b for p,(a,b) in zip(truth,M))
            total+=1
    return total

def fmt(R):
    return [[str(a),str(b)] for a,b in R]

def evaluate(x,runs,law,exact):
    R=[(1,1),(0,0),(0,0),(0,0)]
    byblock={}
    for p,I in blocks(runs,law):
        c=Counter(x[p][i] for i in I)
        if max(c.values())<3: continue
        F=[(b-a,x[p][a-1],next(iter(x[p][b:b+1]),None)) for j,a,b in runs if p==j and a in I]
        rows=[z for z in exact[law]['blocks'] if z['panel']==names[p] and z['start'] in I]
        assert len(rows)==len(F) and len({z['den'] for z in rows})==1
        B=moments(c,F,rows[0]['den'],sum(Fraction(z['mean']) for z in rows))
        byblock[names[p]+'.'+str(I[0])]=fmt(B)
        R=merge(R,B)
    mu=R[1][0]
    low,high=R[2]
    h3=R[3][1]
    intervals=[(mu-high,mu-low+h3),(low-2*h3,high),(0,h3)]
    print(law,[(float(a),float(b)) for a,b in intervals],flush=True)
    return dict(blocks=byblock,moments=fmt(R),tail_bounds=fmt(intervals))

if __name__=='__main__':
    start=time.perf_counter()
    x,runs=load()
    result=dict(checks=check())
    exact=json.loads((OUT/'exact.json').read_text())
    for law in 'MS':
        result[law]=evaluate(x,runs,law,exact)
    result['seconds']=time.perf_counter()-start
    (OUT/'threshold.json').write_text(json.dumps(result,indent=1)+'\n')
