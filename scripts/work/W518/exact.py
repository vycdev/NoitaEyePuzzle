"""Convolve joint-zero shifts and margin shifts relative to any legal reference."""
from projection import *
from itertools import combinations

def distribution(runs,P):
    refs=[]
    keys=set()
    for (_,_,w),(M,L) in zip(runs,P):
        ref=compress(signature(w,M))
        refs.append(ref)
        for key,v in L:
            for m,u,r in zip(M,key,ref):
                for d in range(3):
                    for z in range(2):
                        if u[d][z]!=r[d][z]: keys.add((m,d,z))
    keys=sorted(keys)
    zero=(0,)*(3+len(keys))
    c=Counter({zero:1})
    for (M,L),ref in zip(P,refs):
        changes=Counter()
        for key,v in L:
            delta=[0]*len(zero)
            for m,u,r in zip(M,key,ref):
                for d in range(3):
                    delta[d]+=u[d][2]-r[d][2]
                    for z in range(2):
                        if u[d][z]!=r[d][z]:
                            delta[3+keys.index((m,d,z))]+=u[d][z]-r[d][z]
            changes[tuple(delta)]+=v
        new=Counter()
        for a,p in c.items():
            for b,q in changes.items():
                new[tuple(x+y for x,y in zip(a,b))]+=p*q
        c=new
    assert sum(c.values())==math.prod(count(w) for j,a,w in runs)
    fixed=defaultdict(Counter)
    joint=[0]*3
    for j,a,w in runs:
        for x,m,y in zip(w,w[1:],w[2:]):
            fixed[m]['n']+=1
            for d in range(3):
                fixed[m][d,0]+=ZERO[x][d]
                fixed[m][d,1]+=ZERO[y][1]
                joint[d]+=ZERO[x][d]*ZERO[y][1]
    margins={}
    for state,weight in c.items():
        key=state[3:]
        if key not in margins:
            t={m:u.copy() for m,u in fixed.items()}
            for (m,d,z),v in zip(keys,key): t[m][d,z]+=v
            R=list(map(F,joint))
            V=[F(0)]*3
            for u in t.values():
                n=u['n']
                for d in range(3):
                    x,y=u[d,0],u[d,1]
                    R[d]-=F(x*y,n)
                    if n>1: V[d]+=F(x*y*(n-x)*(n-y),n*n*(n-1))
            margins[key]=R,V
        R,V=margins[key]
        yield [(r+k,v) for r,k,v in zip(R,state,V)],weight

def squared(row):
    return [r*r/v if v else F(0) for r,v in row]

def signed(r):
    return int(r>0)-int(r<0)

def main():
    runs=source()
    P=json.load(open(OUT/'projection.json'))['P']
    cuts=[]
    for i in range(9):
        idx=[k for k,q in enumerate(runs) if q[0]==i]
        dist=list(distribution([runs[k] for k in idx],[P[k] for k in idx]))
        cuts.append([[str(fn(row[d][0] for row,v in dist)) for fn in (min,max)] for d in range(3)])
    print(cuts,flush=True)
    split=[]
    for g in combinations(range(9),3):
        permits=[[sum(F(cuts[i][d][s])*sign>0 for i in g)>=2 for d in range(3)]
                 for s,sign in [(1,1),(0,-1)]]
        split.append([g,permits])
    winners=Counter()
    ties=0
    n=0
    for row,w in distribution(runs[:-7],P[:-7]):
        n+=1
        z=squared(row)
        d=z.index(max(z))
        ties+=w*(z.count(z[d])>1)
        winners[d,1 if row[d][0]>=0 else -1]+=w
    held=Counter()
    T=Counter()
    for row,w in distribution(runs[-7:],P[-7:]):
        z=[signed(r)*q for (r,v),q in zip(row,squared(row))]
        held[tuple(z)]+=w
        for (d,s),p in winners.items(): T[s*z[d]]+=p*w
    assert sum(held.values())==16
    ref=json.load(open(OUT/'support.json'))['stats']
    assert Counter(tuple(round(signed(x)*math.sqrt(abs(x)),10) for x in z) for z,v in held.items() for _ in range(v))==Counter(tuple(round(x[0],10) for x in t) for t in ref)
    tails=[[str(q),signed(q)*math.sqrt(abs(q)),v,sum(w for x,w in T.items() if x>=q)/sum(T.values())] for q,v in sorted(T.items())]
    print(n,winners,held,tails,flush=True)
    return dict(extrema=cuts,splits=split,states=n,ties=ties,winners=[[d,s,w] for (d,s),w in sorted(winners.items())],held=[[list(map(str,k)),v] for k,v in held.items()],tails=tails,orders=sum(T.values()))

if __name__=='__main__':
    start=time.monotonic()
    ans=main()
    ans['seconds']=time.monotonic()-start
    (OUT/'exact.json').write_text(json.dumps(ans)+'\n')
