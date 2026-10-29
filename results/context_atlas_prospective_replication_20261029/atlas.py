"""Independent context atlas, permutation gathers and label-position scatters."""
import hashlib,json

class Stream:
    def __init__(self,namespace,*tags):
        payload=json.dumps([namespace,*tags],separators=(',',':')).encode()
        self.state=int.from_bytes(hashlib.sha256(payload).digest()[:4],'little')
    def pick(self,n):
        mask=0xffffffff
        self.state=(self.state+0x6d2b79f5)&mask
        t=((self.state^(self.state>>15))*(self.state|1))&mask
        t=((t+(((t^(t>>7))*(t|61))&mask))&mask)^t
        return ((t^(t>>14))&mask)*n//(1<<32)

def permute(n,stream):
    result=list(range(n))
    for i in range(n-1,0,-1):
        j=stream.pick(i+1); result[i],result[j]=result[j],result[i]
    return result

class Atlas:
    def __init__(self,key,namespace=225000000):
        self.k=key; self.n=len(key['deck']); self.A=len(key['read']); self.ns=namespace
        if sorted(key['deck'])!=list(range(self.n)) or len(set(key['read']))!=self.A or any(not 0<=x<self.n for x in key['read']): raise ValueError('invalid deck or readers')
        if key['id'] not in ('AC3','DC3'): raise ValueError('invalid model')
        self.charts={}; self.maps={}
    def action(self,h,a):
        k=self.k; n=self.n; tag=tuple(h)+(a,)
        if tag in self.maps: return self.maps[tag]
        hh=tuple(h)
        if hh not in self.charts:
            p=permute(n,Stream(self.ns,'chart',k['id'],k['trial'],list(h)))
            inverse=[0]*n
            for i,x in enumerate(p): inverse[x]=i
            self.charts[hh]=(p,inverse)
        p,inverse=self.charts[hh]; rng=Stream(self.ns,'action',k['id'],k['trial'],list(h),a)
        for _ in range(100000):
            alpha=1+rng.pick(n-1) if k['id']=='AC3' else (1 if rng.pick(2) else n-1)
            beta=rng.pick(n)
            u=[p[(alpha*inverse[x]+beta)%n] for x in range(n)]
            if k['read'][a] not in (u[x] for x in k['read']):
                self.maps[tag]=u; return u
        raise RuntimeError('legal context-action cap exhausted')
    def gather(self,sequence,decode=False,trace=False,deck=None,h=None):
        deck=list(self.k['deck'] if deck is None else deck); h=list([self.A]*3 if h is None else h)
        pi=self.k.get('pi',list(range(self.A))); out=[]; states=[]
        for t,x in enumerate(sequence):
            if decode:
                found=[i for i in range(self.A) if deck[self.k['read'][pi[i]]]==x]
                if len(found)!=1: raise ValueError('invalid ciphertext')
                a=found[0]
            else:
                a=x
                if not isinstance(a,int) or not 0<=a<self.A: raise ValueError('invalid plaintext')
            phys=pi[a]; c=deck[self.k['read'][phys]]; u=self.action(h,phys)
            if trace: states.append(dict(t=t,a=a,c=c,h=h.copy(),deck=deck.copy(),U=u.copy()))
            out.append(a if decode else c); deck=[deck[i] for i in u]; h=h[1:]+[phys]
        return out,states,(deck,h)
    def scatter(self,sequence,decode=False):
        loc=[0]*self.n
        for site,label in enumerate(self.k['deck']): loc[label]=site
        h=[self.A]*3; out=[]; pi=self.k.get('pi',list(range(self.A)))
        for x in sequence:
            if decode:
                choices=[a for a in range(self.A) if self.k['read'][pi[a]]==loc[x]] if isinstance(x,int) and 0<=x<self.n else []
                if len(choices)!=1: raise ValueError('invalid ciphertext')
                a=choices[0]
            else:
                a=x
                if not isinstance(a,int) or not 0<=a<self.A: raise ValueError('invalid plaintext')
            physical=pi[a]; label=loc.index(self.k['read'][physical]); u=self.action(h,physical)
            inverse=[0]*self.n
            for i,j in enumerate(u): inverse[j]=i
            loc=[inverse[x] for x in loc]; h=h[1:]+[physical]; out.append(a if decode else label)
        return out
