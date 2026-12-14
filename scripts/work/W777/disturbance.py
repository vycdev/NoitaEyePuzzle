"""Feed two-direction bounds only site multiplicities and first clocks. No text estimation."""
from collections import Counter
import itertools
import subprocess
import time
import sys
import run
import model as m


class Bounds:
    def __init__(self):
        self.p=subprocess.Popen([str(m.TMP/"bounds")],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)

    def cost(self,S,first,weight):
        print(len(S),*S,*first,*weight,file=self.p.stdin,flush=True)
        a=list(map(int,self.p.stdout.readline().split()))
        assert len(a)==2*(1+len(S)//2)
        return list(zip(a[::2],a[1::2]))

    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0


def toys(engine):
    rand=m.rng("disturbance","toys")
    ntest=0
    for n in range(1,7):
        for S in itertools.permutations(range(n)):
            for _ in range(3):
                t=[rand.choice([10000]+list(range(0,n+2))) for _ in S]
                w=[0 if x==10000 else rand.randrange(1,10) for x in t]
                engine.cost(S,t,w)
                ntest+=1
    # Exhaust shortest-clock profiles on cycles, including t=0, absent and long returns.
    for n in range(1,6):
        S=list(range(1,n))+[0]
        for t in itertools.product([10000]+list(range(n+1)),repeat=n):
            w=[0 if x==10000 else 1 for x in t]
            engine.cost(S,t,w)
            ntest+=1
    return ntest


def profile(rows,B,S,f,H):
    # Explicit prefixes and inverse projections.
    level=Counter()
    first=[10000]*83
    inv=m.H.inv(S)
    loc=m.H.inv(B)
    for t in range(H):
        for p in {tuple(row[f:f+t+1]) for row in rows if len(row)>f+t}:
            x=loc[p[-1]]
            level[x]+=1
            first[x]=min(first[x],t)
        loc=[inv[x] for x in loc]
    # Independent class refinement with a labelled deck.
    repeat=Counter()
    earliest=[10000]*83
    deck=B
    groups=[0]*9
    for t in range(H):
        nodes={}
        deck_gather=[deck[j] for j in S]
        for i,row in enumerate(rows):
            if len(row)>f+t:
                glyph=row[f+t]
                edge=groups[i],glyph
                if edge not in nodes:
                    r=deck.index(glyph)
                    earliest[r]=min(earliest[r],t)
                    repeat[r]+=1
                    nodes[edge]=len(nodes)
                groups[i]=nodes[edge]
        deck=deck_gather
    assert earliest==first and repeat==level
    return first,[level[i] for i in m.I]


def controls(engine):
    count=0
    for j,(name,b,S,f) in enumerate(m.CELLS):
        for lang,q in itertools.product(["EN","FI"],[0,.5,1.]):
            rand=m.rng("disturbance",name,lang,q)
            tx,_,_=m.W.plaintext(rand,lang,"P")
            A=len(m.W.TEXT[lang][1])
            key,swaps=m.legal(rand,A,S,q,m.banks(tuple(S),A))
            rows=m.encode(tx,m.BASE[b],S,key,swaps,f)
            support={x for p in swaps if p for x in p}
            for h in (48,max(m.W.LENS)):
                first,w=profile(rows,m.BASE[b],S,f,h)
                cost=engine.cost(S,first,w)
                a,e=cost[A]
                R=set(key["slots"])
                assert e<=len(support) and a<=sum(w[x] for x in m.I if x not in R)
                for x in m.I:
                    if x in R or first[x]==10000:
                        continue
                    u=x
                    for t in range(first[x]):
                        if u in support:
                            break
                        u=S[u]
                    else:
                        raise AssertionError("card path did not encounter an endpoint")
                count+=1
    return count


def observed(engine,tag,rows,B):
    result=[]
    for label,b,S,f in m.CELLS:
        for h in (48,max(m.W.LENS)):
            first,w=profile(rows,B[b],S,f,h)
            cost=engine.cost(S,first,w)
            for A in (27,30,37):
                a,e=cost[A]
                if a==1000000:
                    assert e==1000000
                    bounds=["infeasible"]*3
                else:
                    bounds=[a,e,(e+1)//2]
                result.append([tag,label,h if h==48 else "full",A,sum(w)]+bounds)
    return result


def main(step):
    tic=time.monotonic()
    e=Bounds()
    hdr="tag cell clocks A n min_struck min_endpoints min_active".split()
    if step=="controls":
        n=toys(e)
        print(n,"toys",round(time.monotonic()-tic,3),flush=True)
        count=controls(e)
        print(count,"plants x horizons",round(time.monotonic()-tic,3),flush=True)
        data=[]
        for tag,rows,B,_ in itertools.islice(run.batch(),16):
            data+=observed(e,tag,rows,B)
            print(tag,round(time.monotonic()-tic,3),flush=True)
        m.table("bounds_batch.tsv",hdr,data)
    elif step=="eyes":
        assert len((m.OUT/"bounds_batch.tsv").read_text().splitlines())==1921
        data=observed(e,"eyes",m.W.EYES,m.BASE)
        m.table("bounds.tsv",hdr,data)
    else:
        raise ValueError(step)
    e.close()
    print("seconds",time.monotonic()-tic)


if __name__=="__main__":
    main(sys.argv[1])
