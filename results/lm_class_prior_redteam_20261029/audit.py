import collections,itertools,math,random, time, json
import numpy as np
D=.75

def train(bodies,A,order):
    if not bodies or any(not b for b in bodies): raise ValueError('empty training')
    if any(not 0<=v<A for b in bodies for v in b): raise ValueError('alphabet')
    c2=np.zeros((A,A),dtype=np.int64); c3=np.zeros((A,A,A),dtype=np.int64)
    for b in bodies:
        for a,c in zip(b,b[1:]): c2[a,c]+=1
        for a,c,d in zip(b,b[1:],b[2:]): c3[a,c,d]+=1
    u=(c2>0).sum(axis=0).astype(float)
    if not u.sum(): raise ValueError('zero support')
    u/=u.sum()
    def smooth(counts, lower):
        total=counts.sum(axis=-1,keepdims=True); distinct=(counts>0).sum(axis=-1,keepdims=True)
        return np.divide(np.maximum(counts-D,0),total,out=np.zeros_like(counts,dtype=float),where=total>0)+np.where(total>0,D*distinct/np.maximum(total,1),1)*lower
    p2=smooth(c2,u)
    lower=smooth((c3>0).sum(axis=0),u)
    p3=smooth(c3,lower[None,:,:])
    return u,p2,p3,c2,c3

def score(model,bodies,order):
    u,p2,p3,*_=model; s=0.
    for b in bodies:
        for i,x in enumerate(b):
            p=u[x] if i==0 else p2[b[i-1],x] if i==1 or order==2 else p3[b[i-2],b[i-1],x]
            if p==0:return -math.inf
            s+=math.log(p)
    return s

def anonymous(model,bodies,order):
    A=len(model[0]); perms=np.array(list(itertools.permutations(range(A))),dtype=np.int8)
    u,p2,p3,*_=model; vals=np.zeros(len(perms))
    with np.errstate(divide='ignore'):
        for b in bodies:
            for i,x in enumerate(b):
                p=u[perms[:,x]] if i==0 else p2[perms[:,b[i-1]],perms[:,x]] if i==1 or order==2 else p3[perms[:,b[i-2]],perms[:,b[i-1]],perms[:,x]]
                vals+=np.log(p)
    m=max(vals)
    return float(m+math.log(np.exp(vals-m).sum())-math.log(len(vals))) if math.isfinite(m) else -math.inf

def checks():
    bodies=[[0,1,2],[0,1,3]]; model=train(bodies,4,3); u,p2,p3,c2,c3=model
    assert c2.tolist()==[[0,2,0,0],[0,0,1,1],[0,0,0,0],[0,0,0,0]]
    assert c3[0,1,2]==c3[0,1,3]==1 and c3.sum()==2
    assert np.allclose(u,[0,1/3,1/3,1/3]) and np.allclose(p2.sum(1),1) and np.allclose(p3.sum(2),1)
    assert np.allclose(p2[2],u) and np.allclose(p3[2,0],p2[0]) == False
    # scalar explicit naming sum checks vectorization and reset semantics.
    fixture=train([[0,1,2,3]*1000],4,3)
    b=[[0,1,2,3,0],[2,3,0,1]]
    for order in (2,3):
        terms=[score(fixture,[[p[x] for x in seq] for seq in b],order) for p in itertools.permutations(range(4))]
        m=max(terms); ref=m+math.log(sum(math.exp(x-m) for x in terms)/24)
        assert abs(anonymous(fixture,b,order)-ref)<1e-9
        assert abs(anonymous(fixture,[[3-x for x in seq] for seq in b],order)-ref)<1e-9
        assert abs(ref-m)>1e-6
        per=sum(anonymous(fixture,[seq],order) for seq in b)
        assert abs(per-ref)>1e-6
    wins=[0,0]
    for i in range(64):
        rng=random.Random(219001000+i); start=rng.randrange(4); x=[(start+j)%4 for j in range(137)]; y=x.copy(); rng.shuffle(y)
        for o in (2,3): wins[o-2]+=anonymous(fixture,[x],o)>anonymous(fixture,[y],o)
    assert min(wins)>=52
    return wins
if __name__=='__main__':
 t=time.monotonic(); print(json.dumps({'checks':'PASS','capability_wins':checks(),'seconds':time.monotonic()-t}))
