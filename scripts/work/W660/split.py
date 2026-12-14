"""One sign may never stand for two bare letters. Ignore all restrictions on variants."""
from source import *
from anchor import common
from functools import lru_cache

def inverse_ok(t,w):
    d={}
    return all(d.setdefault(c,v)==v for c,v in zip(w,t))

def edges(w):
    return [(i,j) for i in range(len(w)) for j in range(i) if w[i]==w[j]]

def check(a,b,u,v):
    result=inverse_ok(a+b,u+v)
    assert result==all((x==y) <= (a[i]==b[j]) for i,x in enumerate(u) for j,y in enumerate(v))
    return result

def run():
    t0=time.perf_counter()
    arms,lines,_,_=roster()
    seq=encode(lines)
    X=physical()[0]
    @lru_cache(None)
    def repeated(n):
        return [(p,s,w,edges(w)) for p,r in enumerate(X) for s in range(len(r)-n+1) for w in [r[s:s+n]]]
    @lru_cache(None)
    def local(t):
        result=[]
        for p,s,w,e in repeated(len(t)):
            ok=all(t[i]==t[j] for i,j in e)
            assert ok==inverse_ok(t,w)
            if ok:result.append((p,s,w))
        return result
    out={}
    for arm,ps in arms.items():
        for n in (2,1):
            h=Counter();examples=[]
            for idx,(i,j) in enumerate(ps):
                a,b=[''.join(seq[k][:n]).upper() for k in (i,j)]
                e=[(m,r) for m,r in common(lines[i][0],lines[j][0]) if seq[i][0][m]==seq[j][0][r]]
                if idx<24:
                    u=bytes(range(len(a)))
                    v=bytearray(range(len(a),len(a+b)))
                    for m,r in e:v[r]=u[m]
                    renumber={w:h for h,w in enumerate(sorted(set(u+v)))}
                    v=bytearray(map(renumber.get,v))
                    assert max(v)<83 and check(a,b,u,v)
                    k=next(k for k,c in enumerate(a) if c!=b[0])
                    v[0]=k
                    assert not check(a,b,u,v)
                if n==2:
                    for p,s,u in local(a):
                        for q,t,v in local(b):
                            if p==q:continue
                            h['product']+=1
                            ok=inverse_ok(a+b,u+v)
                            assert ok==all(a[u.index(c)]==b[v.index(c)] for c in set(u)&set(v))
                            if ok:h['joint']+=1
                # Index corresponding cells before testing cross-letter collisions.
                d=defaultdict(list)
                for p,s,u in local(a):
                    d[bytes(u[m] for m,_ in e)].append((p,s,u))
                for q,t,v in local(b):
                    for p,s,u in d[bytes(v[r] for _,r in e)]:
                        if p==q:continue
                        h['copies']+=1
                        if check(a,b,u,v):
                            h['both']+=1
                            h['late']+=min(s,t)>=23
                            if len(examples)<3:examples.append([i,j,p,s,q,t])
            sides=[sum(len(local(''.join(seq[i][:n]).upper())) for i in {v[k] for v in ps}) for k in range(2)]
            print(arm,n,h,sides,examples,flush=True)
            out[arm+str(n)]=dict(counts=h,local=sides,examples=examples)
    out['seconds']=time.perf_counter()-t0
    save('split',out)
if __name__=='__main__':run()
