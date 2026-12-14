"""One optional sign between words. Enumerate ordered anchors by projection."""
from source import *
from anchor import common
from itertools import product
from functools import lru_cache

def offsets(words):
    for mask in range(1<<(len(words)-1)):
        positions=[]
        for i,w in enumerate(words):
            s=len(positions)+bin(mask&((1<<i)-1)).count('1')
            positions.extend(range(s,s+len(w)))
        yield mask,positions

def locals_for(words,row,start=0):
    text=''.join(words)
    for m,ix in offsets(words):
        for s in range(start,len(row)-ix[-1]):
            u=bytes(row[s+i] for i in ix)
            if len(set(zip(u,text)))==len(set(u)):
                yield s,s+ix[-1]+1,m,u

def execute(lines,ps,X,planted=None,anchors=None):
    h=Counter();examples={};acount=0;free=0;leftRight=0
    @lru_cache(120)
    def local(words,p):
        return list(locals_for(words,X[p]))
    @lru_cache(256)
    def tails(words,p,s,u,a):
        d=dict(zip(u,a))
        result=[]
        for l,r,k,w in locals_for(words,X[p],s):
            if all(d.get(c,v)==v for c,v in zip(w,''.join(words))):
                result.append((l,k,w,dict(zip(w,''.join(words)))))
        return result
    for i,j in ps:
        (A,C),(B,D)=lines[i],lines[j]
        a,b=flags(A),flags(B)
        e=[(m,r) for m,r in common(A,B) if a[m]==b[r]]
        aa=(a+b).upper()
        lookup=defaultdict(list)
        for p in range(len(X)):
            for s,e1,m,u in local(tuple(A),p):
                lookup[bytes(u[g] for g,_ in e)].append((p,s,e1,m,u))
        for q in range(len(X)):
            for t,e2,n,v in local(tuple(B),q):
                for p,s,e1,m,u in lookup.get(bytes(v[g] for _,g in e),()):
                    if p==q:continue
                    seen=dict(zip(u+v,aa))
                    if any(seen[r]!=c for r,c in zip(u+v,aa)):continue
                    acount+=1;free+=m==n==0
                    if anchors is not None:anchors.append([i,j,p,s,m,q,t,n])
                    L=tails(tuple(C),p,e1,u+v,aa)
                    R=tails(tuple(D),q,e2,u+v,aa)
                    leftRight+=len(L)*len(R)
                    for (g,k,x,F),(f,l,y,G) in product(L,R):
                        overlap=F.keys()&G.keys()
                        if any(F[r]!=G[r] for r in overlap):continue
                        load=max(Counter((seen|F|G).values()).values())
                        key=(int(max(g-e1,f-e2)<=1),int(bool(overlap-seen.keys())),int(min(s,t)>=23),int(m+n+k+l==0),load)
                        h[key]+=1
                        coord=[i,j,p,s,m,g,k,q,t,n,f,l]
                        if planted is not None:planted.add(tuple(coord))
                        examples.setdefault(key,coord)
    return dict(anchors=acount,unspaced=free,localProduct=leftRight,
                hist=[[list(k),v,examples[k]] for k,v in sorted(h.items())])

def tests():
    for k in range(1,25):
        r=rng('optional',k)
        A=['ABCDE','FGHI','JKLM']
        B=['ABCDE','NO','JKLM']
        C=['PQ','RS'];D=['TU','RV']
        lines={1:[A,C],2:[B,D]}
        labels=r.sample(range(82),26)
        x=[]
        for a,b in lines.values():
            w=[labels[ord(c)-65] for c in ' '.join(a+b).replace(' ','Z')]
            x.append(bytes(w))
        expect=(1,2,0,0,3,len(x[0])-5,1,1,0,3,len(x[1])-5,1)
        planted=set()
        good=execute(lines,[(1,2)],x,planted)
        assert expect in planted
        assert any(z[1] and z[-1]==1 for z,v,w in good['hist'])
        x[1]=bytes([82])+x[1][1:]
        planted.clear()
        execute(lines,[(1,2)],x,planted)
        assert expect not in planted

def run():
    t0=time.perf_counter()
    tests()
    arms,lines,_,_=roster()
    X=physical()[0]
    out={}
    for arm,ps in arms.items():
        data=execute(lines,ps,X)
        print(arm,data,flush=True)
        out[arm]=data
    out['seconds']=time.perf_counter()-t0
    save('separators',out)
if __name__=='__main__':run()
