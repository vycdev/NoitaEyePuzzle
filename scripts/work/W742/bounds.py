"""Find an overloaded interval of free entries. Verify every size by an
independent search for the smallest feasible physical interval capacity.
"""
from common import *
from capacity import prepare,cap_ok

libb=C.CDLL(str(TMP/'bounds.so'))
libb.lower.argtypes=[I,I,I,I,V,V]
libb.lower.restype=I


def certificate(p,s):
    fixed,req,free,ms,slack=prepare(p,s)
    active=[x for x in range(p.A) if fixed[x] and ms[x][0]>len(fixed[x])]
    L=len(free)
    at=[sum(i<v for i in free) for v in range(p.n+1)]
    raw=[];count=0
    for j,x in enumerate(active):
        for m in ms[x]:
            count+=1
            raw.extend([j,m-ms[x][0],len(req[x])+1,0,L,m-len(fixed[x])])
            for a,b,q in req[x]:
                d=sum(i<b for i in fixed[x])-sum(i<a for i in fixed[x])
                raw.extend([at[a],at[b],q[m]-d-m*(a>b)])
    pos=(I*3)()
    diff=libb.lower(L,slack,len(active),count,(I*len(raw))(*raw),pos)
    assert diff>=0
    if not diff:return
    i,j,need=pos
    dp={0:0}
    allnamed=set.union(*fixed)
    for x in active:
        D={}
        for m in ms[x]:
            left,right=-1,m-len(fixed[x])
            while right>left+1:
                h=(left+right)//2
                if cap_ok(p.n,req[x],fixed[x],allnamed-fixed[x],m,free[i],free[j],h):
                    right=h
                else:left=h
            for z,c in dp.items():
                nxt=z+m-ms[x][0]
                if nxt<=slack:D[nxt]=min(D.get(nxt,999),c+right)
        dp=D
    assert min(dp.values())==need and need>(j-i)%L
    return dict(slack=slack,start=free[i],stop=free[j],need=need,free=(j-i)%L)
