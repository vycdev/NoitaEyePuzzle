"""Index supplied pairs before the complete column and row search."""
import ctypes as ct
from collections import Counter
from common import GEN, physical

index=ct.CDLL(str(GEN/'columns.so')).indexed
index.restype=ct.c_int
I=ct.c_int
P=ct.POINTER(I)
S=ct.c_char_p
index.argtypes=[I,I,S,S,S,S,S,I,S,P,I,S,P,I,P,ct.POINTER(ct.c_int64)]


def joined(c, obs, view, limit):
    a,b=map(list,view)
    if not a or not b:
        return [], Counter(), Counter()
    assert c.A==30 and len(obs)==2 and len(view)==2
    assert all(0<len(y)<=64 and all(len(z)==len(y) for z in v) for y,v in zip(obs,view))
    assert 0<=limit<=2000000
    z=(ct.c_int64*8)()
    n=min(len(a)*len(b),limit)
    found=(I*(2*n))()
    count=index(len(obs[0]),len(obs[1]),bytes(obs[0]),bytes(obs[1]),
                bytes(j&255 for row in c.D for j in row),
                bytes(j for row in c.Q for j in row),bytes(c.C),
                len(a),b''.join(a),(I*len(a))(*view[0].values()),
                len(b),b''.join(b),(I*len(b))(*view[1].values()),n,found,z)
    if count<0:
        raise TimeoutError('UNKNOWN join cap')
    assert count==z[0]
    names=('reset_domain','reset_hall','shared_clocks')
    stats=[Counter({s:z[i+h] for i,s in enumerate(names,1) if z[i+h]}) for h in (0,4)]
    pairs=[(a[found[i*2]],b[found[i*2+1]]) for i in range(count)]
    assert sum(view[0][u]*view[1][v] for u,v in pairs)==z[4]
    return pairs,*stats


clocks=ct.CDLL(str(GEN/'columns.so')).clocks
clocks.restype=I
clocks.argtypes=[I,I,I,I,S,S,S,S,S,S,S,P,ct.POINTER(ct.c_int64),ct.c_double,I,I]


class Fast:
    def __init__(self,c,budget):
        self.c,self.budget=c,budget
        self.table=(bytes(j&255 for row in c.D for j in row),
                    bytes(j for row in c.Q for j in row),bytes(c.C))
        self.stats=Counter()
        self.on_columns=None

    def decide(self,xs,ys,wires=None,required=-1,value=-1):
        self.budget.check(True)
        n=self.c.A
        assert len(xs)==len(ys)==2 and list(map(len,xs))==list(map(len,ys))
        assert all(0<len(x)<=64 and max(x)<n and min(x)>=0 for x in xs)
        assert all(min(y)>=0 and max(y)<len(self.c.Q[0]) for y in ys)
        assert (required,value)==(-1,-1) or (0<=required<n and 0<=value<n)
        sol=(I*256)()
        stats=(ct.c_int64*4)()
        ok=clocks(n,len(self.c.Q[0]),*map(len,xs),*map(bytes,xs),*map(bytes,ys),
                  *self.table,sol,stats,self.budget.limit-self.budget.elapsed(),required,value)
        self.stats.update(dict(zip(('nodes','fixed','explicit_nodes','explicit_fixed'),stats)))
        if ok<0: raise TimeoutError('clock CPU')
        if not ok:
            return 'clock'
        for off in (0,128):
            sig=sol[off:off+n]
            assert required<0 or sig[required]==value
            pi=sol[off+n:off+2*n]
            z=sol[off+2*n:off+2*n+max(map(len,xs))]
            renamed=[pi[sig.index(j)] for j in range(n)]
            physical(self.c,xs,ys,wires,(sig,(z[0],renamed,[0]+z[1:])))
            if self.on_columns and not off:
                self.on_columns(xs,ys,wires,sig)
        return 'ok'
