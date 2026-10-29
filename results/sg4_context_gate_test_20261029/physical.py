"""Independent SG4 scatter decoder; no gathered deck update is used."""
import itertools
class Machine:
    def __init__(self,k):
        self.k=k;self.n=len(k['deck']);self.A=len(k['read'])
        self.perms={i:list(itertools.permutations(range(i))) for i in range(4)}
    def action(self,h,a):
        k=self.k
        if k['id']=='TB3':return k['actions'][a]
        assert k['id']=='SG4'
        V=list(range(self.n));z=sum(a*w for a,w in zip(h,k['weights']))%6
        for b,off in [(k['blockF'],k['offsetF']),(k['blockN'],k['offsetN'])]:
            pp=self.perms[len(b)];p=pp[(z+off)%len(pp)]
            for i,site in enumerate(b):V[site]=b[p[i]]
        return [k['actions'][a][p] for p in V]
    def codec(self,seq,decode=True,trace=False):
        k=self.k;pos={label:site for site,label in enumerate(k['deck'])};h=[self.A]*k['H'];out=[];states=[]
        for v in seq:
            a=k['read'].index(pos[v]) if decode else v
            c=next(label for label,site in pos.items() if site==k['read'][a]);U=self.action(h,a)
            assert sorted(U)==list(range(self.n))
            assert all(U[p]!=k['read'][a] for p in k['read'])
            if trace:states.append(dict(deck=[next(label for label,site in pos.items() if site==p) for p in range(self.n)],h=h[:],a=a,physical=a,c=c,U=U))
            inv={origin:destination for destination,origin in enumerate(U)}
            pos={label:inv[site] for label,site in pos.items()};out.append(a if decode else c)
            if k['H']:h=h[1:]+[a]
        return out,states
