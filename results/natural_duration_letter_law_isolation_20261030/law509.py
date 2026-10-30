"""Deterministic tagged randomness and exact subset-DP weighted injection law."""
import hashlib, math

def tagged(seed,tick,tag,index):
    b=f'509|{seed}|{tick}|{tag}|{index}'.encode('ascii')
    return int.from_bytes(hashlib.sha256(b).digest()[:8],'big') / 2**64

def inject(p,g,seed,tick):
    n=len(p)
    if not (1<=g<=n and all(x>=0 and math.isfinite(x) for x in p) and abs(sum(p)-1)<1e-10):raise ValueError('invalid law or class count')
    d=[[0.]*(g+1) for _ in range(n+1)];d[n][0]=1.
    for i in range(n-1,-1,-1):
        d[i][0]=1.
        for k in range(1,g+1):d[i][k]=d[i+1][k]+p[i]*d[i+1][k-1]
    if not d[0][g]>0:raise ValueError('insufficient support')
    chosen=[];k=g
    for i in range(n):
        if k==0:break
        prob=p[i]*d[i+1][k-1]/d[i][k]
        if tagged(seed,tick,'subset',i)<prob:chosen.append(i);k-=1
    assert not k and len(set(chosen))==g
    for j in range(g-1,0,-1):
        k=int(tagged(seed,tick,'shuffle',j)*(j+1));chosen[j],chosen[k]=chosen[k],chosen[j]
    return chosen

def shared(p,seed,tick):
    u=tagged(seed,tick,'shared',0);s=0.
    for i,x in enumerate(p):
        s+=x
        if u<s:return i
    return len(p)-1

def validate_tuple(tup,g,n):
    if len(tup)!=g or len(set(tup))!=g or any(x<0 or x>=n for x in tup):raise ValueError('illegal class assignment')
