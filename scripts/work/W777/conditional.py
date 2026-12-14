"""Follow-up 1. Conditional model check; reference/validation streams independent of W777 main."""
import bisect
import csv
import itertools
import math
from fractions import Fraction
from functools import lru_cache
import subprocess
import time
from operator import itemgetter
import model as m


def forced(S,A,wanted):
    """Independence polynomials, with the first bit fixed separately on each cycle."""
    total = [1]+[0]*A
    for cyc in m.cycles(S):
        poly = [0]*(A+1)
        for init in (0,1):
            if (not init and cyc[0] in wanted) or (init and len(cyc)==1):
                continue
            choices = {(init,init):1}
            for x in cyc[1:]:
                nxt = {}
                for (n,last), ways in choices.items():
                    if x not in wanted:
                        nxt[n,0]=nxt.get((n,0),0)+ways
                    if not last and n<A:
                        nxt[n+1,1]=nxt.get((n+1,1),0)+ways
                choices=nxt
            for (n,last),v in choices.items():
                if not (last and init):
                    poly[n]+=v
        total=[sum(total[j]*poly[k-j] for j in range(k+1)) for k in range(A+1)]
    return total[A]


def small():
    # Compare exact integrated weights (activity 1/2 or 1) to direct enumeration.
    cases=pairs=0
    for S in ([1,2,3,4,0],[1,2,3,0,5,4],[1,2,3,4,5,6,0],[1,2,3,4,0,6,7,5]):
        n=len(S)
        for A in range(2,n//2+1):
            C=n*(n-1)//2
            for x,y in itertools.permutations(range(n),2):
                if len({x,y,S[x],S[y]})!=4:
                    continue
                banklist=[r for r in itertools.combinations(range(n),A) if
                          x in r and set(r).isdisjoint(S[v] for v in r)]
                z=forced(S,A,{x})
                zy=forced(S,A,{x,y})
                assert z==len(banklist) and zy==sum(y in r for r in banklist)
                if z==0:
                    continue
                count=[0,0]
                for r in banklist:
                    for b in r:
                        for i,j in itertools.combinations(range(n),2):
                            action=list(S)
                            action[i],action[j]=action[j],action[i]
                            pairs+=1
                            if x in {action[v] for v in r}:
                                continue
                            if action[b]==S[y]:
                                count[b!=x]+=1
                assert count[0]==z and count[1]==z*(A-1)+zy*(C-A-(n-2)-1)
                # With no action the unnormalised distinct-letter count is exactly zy.
                cases+=1
    return cases,pairs


class Header:
    def __init__(self,j,A,q):
        _,b,self.S,self.f=m.CELLS[j]
        self.B=m.BASE[b]
        self.A=A
        self.q=q
        self.bank=m.banks(tuple(self.S),A)
        self.x=self.B.index(66)
        self.y=self.S.index(self.B.index(5))
        x,y,S=self.x,self.y,self.S
        assert len({x,y,S[x],S[y]})==4
        self.z=forced(S,A,{x})
        self.zy=forced(S,A,{x,y})
        assert self.bank.total==forced(S,A,set())
        assert 0<self.zy<=self.z
        # F,E share denominator 100*(3403-A)
        self.fix=100*(3403-A)-81*q
        self.base=q*(A-1)*self.z
        self.extra=(self.fix-q)*self.zy
        self.denom=self.base+self.extra

    def draw(self,rand,lang,version):
        tries=0
        while True:
            tries+=1
            text,_,_=m.W.plaintext(rand,lang,version)
            a,b=text[0][:2]
            if self.f==3 or a!=b or rand.randrange(self.denom)<self.base:
                break
        if self.f==1:
            force=a!=b and rand.randrange(self.denom)<self.extra
            while True:
                R=self.bank.unrank(rand.randrange(self.bank.total))
                if self.x in R and (not force or self.y in R):
                    break
            R.remove(self.x)
            if force:
                R.remove(self.y)
            rand.shuffle(R)
            R.insert(a,self.x)
            if force:
                # Restore both letter coordinates without shifting the first out of place.
                R.remove(self.x)
                R=[self.x if i==a else self.y if i==b else R.pop() for i in range(self.A)]
        else:
            starters={r[2] for r in text}
            assert len(starters)==2
            while True:
                R=self.bank.draw(rand)
                if all(self.B[R[i]]!=5 for i in starters):
                    break
        assert len(set(R))==self.A and set(R).isdisjoint(self.S[r] for r in R)
        actions=[]
        swaps=[]
        for i,r in enumerate(R):
            pair=None
            U=self.S.copy()
            if self.f==1 and i==a:
                if R[b]!=self.y:
                    pair=R[b],self.y
                    U[pair[0]],U[pair[1]]=U[pair[1]],U[pair[0]]
                    on=False
                else:
                    on=rand.randrange(self.fix)<self.q*(3403-self.A-81)
            else:
                on=rand.randrange(100)<self.q
            if on:
                while True:
                    k,l=rand.sample(m.I,2)
                    if self.f==1 and i==a and self.y in (k,l):
                        continue
                    U[k],U[l]=U[l],U[k]
                    if all(U[v]!=r for v in R):
                        break
                    U[k],U[l]=U[l],U[k]
                pair=k,l
            assert not any(U[v]==r for v in R)
            actions.append(itemgetter(*U))
            swaps.append(pair)
        key=dict(slots=R,U=actions)
        return text,key,swaps,tries,(self.f==1 and R[b]!=self.y)

    def packet(self,rand,lang,version,verify):
        text,key,swaps,tries,moved=self.draw(rand,lang,version)
        if verify:
            rows=m.encode(text,self.B,self.S,key,swaps,self.f)
            assert m.W.shared_prefix(rows)==m.W.SPRE
        else:
            rows=[]
            for i,t in enumerate(text):
                g,_=m.V.encode("NC50",key,t[self.f-1:50],self.B,self.B,{})
                rows.append([m.TAIL[i],66,5][:self.f]+g)
        assert all(r[1:3]==[66,5] and not m.V.has_double(r[1:]) for r in rows)
        return b"".join(bytes(r[:51]) for r in rows),tries,moved


class Engine:
    def __init__(self):
        self.p=subprocess.Popen([str(m.TMP/"known")],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
        self.p.stdin.write(bytes(m.BASE[0]+m.BASE[1]))

    def score(self,block):
        assert len(block)==459
        self.p.stdin.write(block)
        self.p.stdin.flush()
        return Fraction(*map(int,self.p.stdout.readline().split()))

    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0


def main():
    tic=time.monotonic()
    toy=small()
    print("Toy cases/pair checks",toy,flush=True)
    ref=m.json.loads((m.OUT/"eyes.json").read_text())
    target=max(Fraction(*r[:2]) for r in ref["cells"])
    with (m.OUT/"batch.tsv").open() as f:
        controls={r["tag"]:Fraction(int(r["num"]),int(r["den"])) for r in csv.DictReader(f,delimiter="\t")}
    worst={key:0 for key in controls}
    rows=[]
    engine=Engine()
    for lang,q in itertools.product(["EN","FI"],[50,100]):
        for version in ("P","N"):
            for j,(label,_,_,_) in enumerate(m.CELLS):
                h=Header(j,len(m.W.TEXT[lang][1]),q)
                tries=moved=0
                scores=[]
                for phase,n in [("ref",999),("check",99)]:
                    rand=m.rng("condition",lang,q,version,j,phase)
                    vv=[]
                    for i in range(n):
                        packet,nt,swap=h.packet(rand,lang,version,i%100==0)
                        vv.append(engine.score(packet))
                        tries+=nt
                        moved+=int(swap)
                    scores.append(sorted(vv))
                null,valid=scores
                def rank(v):
                    return 1+bisect.bisect_right(null,v)
                for k,v in controls.items():
                    worst[k]=max(worst[k],rank(v))
                rows.append([lang,q,version,label,tries,moved,rank(target),
                             sum(rank(v)<=10 for v in valid),*[f"{float(v):.9f}" for v in
                             [null[0],null[9],null[49],null[499],null[-1]]]])
            print(lang,q,version,len(rows),round(time.monotonic()-tic,2),flush=True)
    engine.close()
    m.table("conditional.tsv","lang q version cell attempts c2_moved eye_rank own_reject min p01 p05 median max".split(),rows)
    m.dump("conditional.json",dict(worst=worst,toy=toy))
    print("max rank",max(r[6] for r in rows),"own rejections",sum(r[7] for r in rows),
          "batch rejections",sum(x<=10 for x in worst.values()),"seconds",time.monotonic()-tic)


if __name__=="__main__":
    main()
