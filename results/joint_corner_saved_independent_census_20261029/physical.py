"""Independent scatter-state reconstruction of the frozen 236 physical law."""
import hashlib,json,random

def seed(*items):
    data=json.dumps([236000000,*items],separators=(',',':'),ensure_ascii=False).encode()
    return int.from_bytes(hashlib.sha256(data).digest(),'big')

def gates(A,trial):
    def rank(i):
        data=json.dumps([236000000,'gate',trial,i],separators=(',',':')).encode()
        return hashlib.sha256(data).digest(),i
    return frozenset(sorted(range((A+1)**2),key=rank)[:(A+1)**2//2])

def action(n,read,F,N,trial,context,letter):
    rng=random.Random(seed('DP2',trial,list(context),letter))
    for _ in range(100000):
        fp=rng.sample(F,len(F)); np=rng.sample(N,len(N))
        u=[None]*n
        for i,j in zip(F,fp): u[i]=j
        for i,j in zip(N,np): u[i]=j
        f=rng.sample(F,len(F)); g=rng.sample(N,len(N))
        for i,j in zip(f,g):
            if rng.randrange(1000000000)<15673386: u[i],u[j]=u[j],u[i]
        if all(u[i]!=read[letter] for i in read): return u
    raise RuntimeError('legal action construction exhausted')

class Machine:
    def __init__(self,kind,key,trial,pi):
        self.kind=kind;self.key=key;self.trial=trial;self.pi=pi
        self.n=len(key['deck']);self.A=len(key['read']);self.cache={};self.gate=gates(self.A,trial)
        assert sorted(key['deck'])==list(range(self.n)) and len(set(key['read']))==self.A
        assert sorted(pi)==list(range(self.A))
        assert sorted(key['F']+key['N'])==list(range(self.n))
    def get(self,h,a):
        if self.kind=='TB3' or (self.kind=='GX' and h[0]*(self.A+1)+h[1] not in self.gate):
            u=self.key['actions'][a]
        else:
            tag=(h,a)
            if tag not in self.cache:
                self.cache[tag]=action(self.n,self.key['read'],self.key['F'],self.key['N'],self.trial,h,a)
            u=self.cache[tag]
        if sorted(u)!=list(range(self.n)) or self.key['read'][a] in (u[p] for p in self.key['read']):
            raise ValueError('illegal action')
        return u
    def run(self,seq,decode=False):
        # loc maps ciphertext label to its current physical site; reset for every body.
        loc=[0]*self.n
        for site,label in enumerate(self.key['deck']):loc[label]=site
        h=(self.A,self.A); result=[]
        for value in seq:
            if decode:
                matches=[i for i,p in enumerate(self.pi) if self.key['read'][p]==loc[value]]
                if len(matches)!=1: raise ValueError('label absent from bank')
                a=matches[0]
            else:a=value
            p=self.pi[a]; c=next(i for i,site in enumerate(loc) if site==self.key['read'][p])
            result.append(a if decode else c)
            u=self.get(h,p); inv=[0]*self.n
            for destination,old in enumerate(u): inv[old]=destination
            loc=[inv[site] for site in loc]
            h=(h[1],p)
        return result
