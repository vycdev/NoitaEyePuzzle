from threshold import *
from math import ceil
def starts(P,S,f):
    return [(j,t,tuple(p[t:t+3])) for j,p in enumerate(P)
            for a,b in (S[j] if f=='inner' else [(0,len(p))])
            for t in range(max(a,int(f=='inner')),b-2)]

def periodic(P,S,f,s):
    W=starts(P,S,f)
    # Group up to 10 consecutive phases and decide their common subset first.
    # A shared negative proof suffices for all supersets.
    saved=[]; tests=Counter(); sat=[]; unsat=[]
    def group(d,R):
        E=[e for j,t,e in W if (t+1)%d not in R and (t+2)%d not in R]
        tests['queries']+=1
        b,c=s(E,83)
        if b=='-':
            assert verify(E,83)[0]=='-'
            tests['independent']+=1
            unsat.append([d,R[0],R[-1]+1])
            return
        if len(R)>1:
            h=len(R)//2
            group(d,R[:h]); group(d,R[h:])
            return
        z,c=s(E,42)
        for x in [b,z]:
            if x=='-':
                assert verify(E,42)[0]=='-'
                continue
            for j,p in enumerate(P):
                cuts={0,len(p)}
                if f=='inner': cuts.update([1]+[a for a,_ in S[j]])
                cuts.update(range(R[0],len(p),d))
                a=sorted(cuts)
                check([[p[l:r] for l,r in zip(a,a[1:])]],x,83 if x==b else 42)
        sat.append([d,R[0],z!='-'])
    for d in range(3,max(map(len,P))+1):
        m=max(1,d//10)
        for i in range(0,d,m):group(d,list(range(i,min(i+m,d))))
    assert len(sat)+sum(b-a for d,a,b in unsat)==sum(range(3,max(map(len,P))+1))
    return dict(sat=sat,unsat=unsat,tests=tests)

def trim(P,S,f,s,cap):
    W=starts(P,S,f)
    lo,hi=0,max(map(len,P))
    while lo+1<hi:
        mid=(lo+hi)//2
        if s([e for j,t,e in W if t>=mid],cap)[0]=='-':lo=mid
        else:hi=mid
    counts=[]
    for a in [lo,hi]:
        E=[e for j,t,e in W if t>=a]
        b,c=verify(E,cap)
        assert (b=='-')==(a==lo)
        counts.append([a,len(E),c])
        if b!='-':
            check([[p[a:]] if f=='body' else [p[max(l,a):r] for l,r in S[j]] for j,p in enumerate(P)],b,cap)
    return counts

def main():
    t=time.monotonic(); s=Solver(); P,S=read(); out={}
    for f in ('inner','body'):
        for cap in (83,42):
            rec=trim(P,S,f,s,cap); print(f,cap,rec,flush=True)
            out[f+str(cap)]=rec
        out[f]=periodic(P,S,f,s)
        print(f,out[f]['sat'],out[f]['tests'],flush=True)
    out['seconds']=time.monotonic()-t
    (D/'breaks.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
