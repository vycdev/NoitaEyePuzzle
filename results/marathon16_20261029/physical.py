"""Independent Python context-table construction and physical scatter replay."""
import hashlib,json
from itertools import combinations
MASK=2**32-1
class RNG:
    def __init__(self,*tags):self.s=int.from_bytes(hashlib.sha256(json.dumps([214000000,*tags],separators=(',',':')).encode()).digest()[:4],'little')
    def below(self,n):
        self.s=(self.s+0x6D2B79F5)&MASK;t=((self.s^(self.s>>15))*(1|self.s))&MASK
        t=(t+(((t^(t>>7))*(61|t))&MASK))&MASK ^ t
        return ((t^(t>>14))&MASK)*n//2**32
def shuffle(xs,r):
    a=list(xs)
    for i in range(len(a)-1,0,-1):j=r.below(i+1);a[i],a[j]=a[j],a[i]
    return a
class Machine:
    def __init__(self,k):self.k=k;self.n=len(k['deck']);self.A=len(k['read']);self.charts={};self.tables={}
    def action(self,h,a):
        k=self.k;n=self.n
        if 'actions'in k:return k['actions'][a]
        tag=(*h,a)
        if tag in self.tables:return self.tables[tag]
        r=RNG('action',k['id'],k['trial'],h,a)
        for attempt in range(1,100001):
            if k['id'] in ['AC3','DC3']:
                if tuple(h) not in self.charts:
                    p=shuffle(range(n),RNG('chart',k['id'],k['trial'],h));v=[0]*n
                    for i,x in enumerate(p):v[x]=i
                    self.charts[tuple(h)]=(p,v)
                p,v=self.charts[tuple(h)];alpha=1+r.below(n-1) if k['id']=='AC3' else (1 if r.below(2) else n-1);beta=r.below(n)
                U=[p[(alpha*v[x]+beta)%n] for x in range(n)]
            else:
                assert k['id']=='DP2';U=list(range(n));f=shuffle(k['F'],r);g=shuffle(k['N'],r)
                for x,y in zip(k['F'],f):U[x]=y
                for x,y in zip(k['N'],g):U[x]=y
                xf=shuffle(k['F'],r);xn=shuffle(k['N'],r)
                for x,y in zip(xf,xn):
                    if r.below(10**9)/1e9<k['c']:U[x],U[y]=U[y],U[x]
            if k['read'][a] in [U[p] for p in k['read']]:continue
            assert sorted(U)==list(range(n));self.tables[tag]=U;return U
        raise AssertionError('context key cap')
    def codec(self,seq,decode=True,trace=False):
        k=self.k;n=self.n;loc=[0]*n
        for p,c in enumerate(k['deck']):loc[c]=p
        h=[self.A]*k.get('H',0);out=[];states=[];pi=k.get('pi',list(range(self.A)))
        for t,x in enumerate(seq):
            if decode:a=next(a for a in range(self.A) if k['read'][pi[a]]==loc[x])
            else:a=x
            p=pi[a];c=loc.index(k['read'][p]);U=self.action(h,p)
            if trace:states.append(dict(t=t,a=a,c=c,h=h.copy(),deck=[loc.index(i) for i in range(n)],U=U))
            out.append(a if decode else c);inv=[0]*n
            for i,j in enumerate(U):inv[j]=i
            loc=[inv[q] for q in loc]
            if h:h=h[1:]+[p]
        return out,states
def block_witnesses(q):
    H=q['key'].get('H',0);count=chars=0
    for i,a in enumerate(q['pt']):
        for j in range(i+1,len(q['pt'])):
            b=q['pt'][j];starts={}
            for v in range(len(b)-7):starts.setdefault(tuple(b[v:v+8]),[]).append(v)
            for u in range(len(a)-7):
                for v in starts.get(tuple(a[u:u+8]),[]):
                    if u and v and a[u-1]==b[v-1]:continue
                    size=8
                    while u+size<len(a) and v+size<len(b) and a[u+size]==b[v+size]:size+=1
                    f={};g={}
                    for x,y in zip(q['S'][i][u+H:u+size],q['S'][j][v+H:v+size]):
                        assert x not in f or f[x]==y;assert y not in g or g[y]==x;f[x]=y;g[y]=x
                    count+=1;chars+=max(0,size-H)
    return dict(spans=count,post_synchronization_characters=chars,burn_in=H)
