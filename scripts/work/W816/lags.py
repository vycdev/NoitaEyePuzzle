"""All ordered distance choices modulo swapping the two independent tables."""
from pairs import *
from itertools import combinations_with_replacement

class Lags:
    def __init__(self,c,wires,ys):
        self.c=c
        self.w=wires
        f=c.frame
        self.T=T=max(map(len,ys))
        self.raw=[]
        self.physical=[]
        self.old=[]
        self.R=set(range(31))
        for p,(w,seq) in enumerate(zip(wires,ys)):
            start=c.B[0] if f==1 else w[2]
            self.old.append([start]*T+w[f:])
            self.R&={a for a in range(31) if c.D[a][seq[0]]>=0}
            for t,y in enumerate(seq[1:],1):
                mask=bits((r-c.tape[t])%30 for r in range(30) if c.D[r][y]>=0)
                self.raw.append((t,p,mask))
        self.raw.sort()
        R=set(range(31))
        byrow=[{row[j] for j in c.C} for row in c.Q]
        for p,w in enumerate(wires):
            a=c.B[0] if f==1 else w[2]
            prev=[]
            for l in range(f,len(w)):
                g=w[l-1] if l>f else a
                deck=list(c.B)
                deck.remove(g)
                t=l-f
                y=deck.index(w[l])
                if t:
                    S={x for x in range(30) if y in byrow[(x+c.tape[t])%30]}
                    self.physical.append((prev[:],a,S,p))
                else:
                    R&={x for x in range(31) if y in byrow[x]}
                prev.append(w[l])
        assert self.R==R
    def trial(self,i,j):
        edges={}
        first=self.T
        for t,p,S in self.raw:
            history=self.old[p]
            key=history[self.T+t-i],history[self.T+t-j]
            new=edges.get(key,(1<<30)-1)&S
            if not new:
                first=t
                break
            edges[key]=new
        return first,edges
    def replay(self,i,j,first,edges):
        rev={}
        for history,initial,S,p in reversed(self.physical):
            if len(history)>first:continue
            u=history[-i] if len(history)>=i else initial
            v=history[-j] if len(history)>=j else initial
            rev.setdefault((u,v),set(range(30))).intersection_update(S)
        if first<self.T:
            assert not all(rev.values())
        else:
            assert edges=={k:bits(v) for k,v in rev.items()}
        return rev
    def cases(self):
        # The first prehistory-only contradiction covers all i,j above it.
        first,ed=self.trial(self.T,self.T)
        if first<self.T:
            self.replay(self.T,self.T,first,ed)
            yield (self.T,self.T),first,(self.T-first)*(self.T-first+1)//2,None,None
        for i in range(1,first+1):
            stop,ed=self.trial(i,self.T)
            if stop<self.T:
                assert stop>=i
                self.replay(i,self.T,stop,ed)
                yield (i,self.T),stop,self.T-stop,None,None
            for j in range(i,stop+1):
                end,ed=self.trial(i,j)
                rev=self.replay(i,j,end,ed)
                yield (i,j),end,1,ed,rev
    def decide(self,proc,cap):
        n=self.T*(self.T+1)//2
        meta=dict(cid=self.c.cid,total=n,reset=0,local=0,proof=0,yes=0,UNKNOWN=0,branches=0,nodes=0,
                  a=0.,b=0.,checked=0,passed=[],hist=Counter())
        if not self.R:
            meta['reset']=n
            return meta
        for (i,j),first,count,edges,rev in self.cases():
            if first<self.T:
                meta['hist'][first]+=count
                meta['local']+=count
                continue
            assert count==1
            pair=tuple(max(0,min(0.5,cap-meta[k])) for k in ('a','b'))
            z,uv=independent(proc,30,83,edges,rev,pair)
            for k in ('a','b','checked','nodes'):meta[k]+=z[k]
            meta[z['status']]+=1
            meta['branches']+=int(z['checked']>1)
            if z['status']!='proof':meta['passed'].append([i,j,z['status']])
            if uv:verify(self.c,self.w,i,j,min(self.R),*uv)
        assert sum(meta[k] for k in ('local','yes','proof','UNKNOWN'))==n
        return meta

def verify(c,wires,i,j,first,U,V,js=None):
    out=[]
    for p,w in enumerate(wires):
        a=c.B[0] if c.frame==1 else w[2]
        seq=[]
        for t in range(lengths[p]+1-c.frame):
            b=seq[-i] if t>=i else a
            d=seq[-j] if t>=j else a
            row=first if t==0 else (U[b]-V[d]+c.tape[t])%30
            deck=list(c.B)
            deck.remove(seq[-1] if t else a)
            if js is None:
                letter=c.D[row][deck.index(w[c.frame+t])]
                assert letter>=0
            else:letter=js[p][t]
            seq.append(deck[c.Q[row][c.C[letter]]])
        out.append(w[:c.frame]+seq)
    if js is None:assert out==wires
    return out

def controls():
    r=rng('lags')
    examples=[]
    for cid in IDS:
        c=I.cell(cid)
        i,j=sorted(r.sample(range(1,40),2))
        first=r.randrange(31)
        U,V=[[r.randrange(30) for _ in range(83)] for z in range(2)]
        heads=[[g,66,5][:c.frame] for g in B.C0]
        js=[[r.randrange(30) for t in range(n+1-c.frame)] for n in lengths]
        wires=verify(c,heads,i,j,first,U,V,js)
        p=Lags(c,wires,I.traces(c,wires)[0])
        survivors=[(a,b) for (a,b),t,n,ed,rev in p.cases() if t==p.T]
        assert (i,j) in survivors and first in p.R
        assert all((U[g]-V[h])%30 in S for (g,h),S in p.replay(i,j,*p.trial(i,j)).items())
        examples.append([cid,i,j,len(survivors)])
    for k in range(120):
        c=I.cell(r.choice(IDS))
        wires=[]
        for g in B.C0[:4]:
            w=[g,66,5][:c.frame]
            for t in range(r.randrange(2,12)):
                prev=c.B[0] if not t and c.frame==1 else w[-1]
                w.append(r.choice([x for x in range(83) if x!=prev]))
            wires.append(w)
        ys=[M.SD.y_sd(c.B,w,c.frame)[0] for w in wires]
        p=Lags(c,wires,ys)
        allcases=Counter(p.trial(i,j)[0] for i,j in combinations_with_replacement(range(1,p.T+1),2))
        computed=Counter()
        for pair,t,n,ed,rev in p.cases():computed[t]+=n
        assert allcases==computed
    return examples

if __name__=='__main__':
    I.prepare()
    report=dict(practice=controls(),tiny=120,packets={},cpu={})
    w,_=public()
    with process('plain') as proc:
        for name,wires,decks in packets(w):
            start=process_time()
            packet=report['packets'][name]=[]
            for cid in IDS:
                c=I.cell(cid,decks)
                ys,_=I.traces(c,wires)
                assert ys is not None
                packet.append(Lags(c,wires,ys).decide(proc,4 if name=='eyes' else .18))
            report['cpu'][name]=[process_time()-start]+[sum(z[k] for z in packet) for k in ('a','b')]
            print(name,report['cpu'][name],{k:sum(z[k] for z in packet) for k in
                ('total','local','reset','proof','yes','UNKNOWN','nodes')},flush=True)
    save('lags',report)
