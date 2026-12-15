"""Which equality constraints on turns and draws are necessary? Check each local projection twice."""
from model import *
from collections import defaultdict
from itertools import product
from math import lcm
import time

def constraints(ev):
    groups=defaultdict(set)
    for g,y,t in ev:groups[g,t].add(y)
    return sorted((g,t,tuple(sorted(v))) for (g,t),v in groups.items())

class Local:
    def __init__(self,b,s):
        n=len(b)
        freq=Counter(b)
        bins={(m,o):C.bins(m,o,s) for m in set(freq.values()) for o in range(m)}
        pts=sorted({x for limits in bins.values() for x in limits})
        scale=lcm(*(x.denominator if isinstance(x,Fraction) else 1 for x in pts))
        cut=[int(scale*x) for x in pts[:-1]]
        bounds={key:(pts.index(l),pts.index(h)) for key,(l,h) in bins.items()}
        self.n=n
        self.fwd=[]
        self.backward=[]
        self.cache={}
        for a in range(n):
            seq=b[a:]+b[:a]
            mask=[0]*n
            for c,m in freq.items():
                legal=[i for i in range(n) if seq[i]==c]
                for j,u in enumerate(cut):
                    o=u*m//scale if s=='F' else (2*u*(m-1)+scale)//(2*scale)
                    mask[legal[o]]|=1<<j
            self.fwd.append(mask)
            q=[]
            for y in range(n):
                e=(a+y)%n
                pool=[j for j in range(n) if b[e]==b[j]]
                o=sum(0<(e-j)%n<=y for j in pool)
                q.append(bounds[len(pool),o])
            self.backward.append(q)
    def choices(self,ys):
        if ys not in self.cache:
            turns=draws=0
            for a in range(self.n):
                low,high=0,1000
                bits=-1
                for y in ys:
                    l,h=self.backward[a][y]
                    if l>low:low=l
                    if h<high:high=h
                    bits&=self.fwd[a][y]
                assert bits==max(0,(1<<high)-(1<<low))
                if bits:
                    turns|=1<<a
                    draws|=bits
            self.cache[ys]=(turns,draws)
        return self.cache[ys]
    def solve(self,groups):
        row=defaultdict(lambda:-1)
        clock=defaultdict(lambda:-1)
        impossible=[]
        for g,t,ys in groups:
            a,u=self.choices(ys)
            row[g]&=a
            clock[t]&=u
            if not a:impossible.append((g,t))
        rg=[g for g in row if not row[g]]
        tc=sorted(t for t in clock if not clock[t])
        return [len(rg),len(tc),len(impossible),min(rg,default=-1),min(tc,default=-1),*min(impossible,default=(-1,-1))]

def tiny():
    cases=Counter()
    r=rng('sharing')
    for s,n in product('RF',range(2,6)):
        for b in old.partitions(n):
            ev=[(r.randrange(3),r.randrange(n),r.randrange(3)) for _ in range(12)]
            groups=constraints(ev)
            res=Local(b,s).solve(groups)
            def legal(ys,a,x):
                seq=b[a:]+b[:a]
                for y in ys:
                    m=seq.count(seq[y])
                    o=m*x//120 if s=='F' else ((m-1)*x+60)//120
                    if seq[:y].count(seq[y])!=o:return False
                return True
            q1=any(all(old.direct([e for e in ev if e[0]==g],v,b,s,None) for g in range(3)) for v in product(range(n),repeat=3))
            q2=all(any(all(any(legal(ys,a,x) for a in range(n)) for g,t,ys in groups if t==j) for x in range(120)) for j in range(3))
            q3=all(any(legal(ys,a,x) for a in range(n) for x in range(120)) for g,t,ys in groups)
            assert [q1,q2,q3]==[q==0 for q in res[:3]]
            cases[str([q1,q2,q3])]+=1
    return cases

def main():
    before=time.monotonic()
    stats=tiny()
    from practice import material
    ok=0
    for arm,lang in product(('fixed','free'),range(2)):
        r=rng('practice/'+arm+'/'+str(lang))
        txt=old.P.kal(lang)
        for i in range(12):
            idx,B,f,s,b,a,dr=material(arm,lang,i,r)
            ws=[]; roots={}
            for j,length in enumerate(old.P.LENS):
                z=r.randrange(len(txt)-200)
                letters=txt[z:z+length-f]
                if j//3!=1:
                    share=(24 if j<3 else 20)-f+1
                    letters=roots.setdefault(j//3,letters[:share])+letters[share:]
                ws.append([W.C0[j],66,5][:f]+old.encode(B,f,s,b,a,dr,letters))
            ev,full=ranks(ws,B,f)
            assert Local(b,s).solve(constraints(ev))[:3]==[0,0,0]
            ok+=1
    groups={}
    for name,ws,D in packets():
        for d,f in product(D,(1,3)):
            ev,full=ranks(ws,D[d],f)
            if ev is not None:groups[name,d,f]=constraints(ev)
    mainrows=json.loads((OUT/'decisions.json').read_text())['rows']
    rows=[]
    for s in 'RF':
        tables={}
        for label,b in books().items():
            if form(b) not in tables:tables[form(b)]=Local(b,s)
            solver=tables[form(b)]
            j=54*'RF'.index(s)+list(books()).index(label)
            data=[]
            for name,d,f,n,mainrow in mainrows:
                if n==0:continue
                q=solver.solve(groups[name,d,f])
                assert (q[0]>0)==(mainrow[j][0][0]=='row')
                if q[0]:assert q[3]==mainrow[j][0][1]
                data.append(q)
            rows.append([s,label,data])
    for name in ('group','layers','cycle'):
        print(name,Counter(tuple(q>0 for q in r[:3]) for s,label,data in rows if name in label for r in data[:4]))
    save('sharing.json',dict(tiny=stats,practice=ok,fields='sampler book arrays in packet order',entry='deadRows deadClocks deadPairs firstRow firstClock firstPairG firstPairT',packets=list(groups),rows=rows,elapsed=time.monotonic()-before))

if __name__=='__main__':main()
