"""Full W767 replay of the conditional controls, using moving-card positions."""
import json
from time import perf_counter
from operator import itemgetter
from collections import Counter

from inputs import OUT, TMP, V, W, rng_for, save

ALPHA=.01/(2*674*2*4*2)  # two tails of two procedures x every pattern x two events x cells


class Trace:
    def __init__(self,rng):
        self.rng=rng
        self.random=rng.random
        self.start=[]

    def sample(self,pop,k):
        sample=self.rng.sample(pop,k)
        if k>2:
            self.start.append(sample)
        return sample

    def shuffle(self,row):
        self.rng.shuffle(row)
        self.rest=row[:]

    def original(self):
        slots,images=self.start
        comp=sorted(set(range(83))-set(slots))
        s=[None]*83
        for i,j in zip(slots+comp,images+self.rest):
            s[i]=j
        return s


def interval(k,n):
    lower=1-V.cp_upper(n-k,n,ALPHA) if k else 0
    return (lower,V.cp_upper(k,n,ALPHA))


def check(A,act,table):
    law="NC"+str(act)
    rng=rng_for("conditional-replay",A,act)
    patterns={"00000","11111","23456"}
    patterns.update(max(table,key=lambda p: table[p][j]) for j in (0,1))
    seq={p:list(map(int,p)) for p in sorted(patterns)}
    any_event,ordered=Counter(),Counter()
    n=50000
    for _ in range(n):
        trace=Trace(rng)
        key=V.make_key(law,A,trace)
        s=trace.original()
        r=key["slots"]
        h=[s.index(i) for i in r[:2]]
        a=rng.randrange(2)
        b=1-a
        u,v=rng.sample(sorted(set(range(83))-set(h)),2)
        for letter,i,j in [(a,*h),(b,u,v)]:
            row=s[:]
            row[i],row[j]=row[j],row[i]
            assert row.index(r[letter])==h[b] and row.index(r[letter]) not in r
            key["Ulist"][letter]=row
            key["U"][letter]=itemgetter(*row)
        for pat,suffix in seq.items():
            pos,one,two=h[b],u,v
            left,right=[V.encode(law,key,[j]+suffix,W.D[:],W.D,None)[0] for j in [0,1]]
            found=extra=False
            for t,letter in enumerate(suffix,1):
                g=left[t]
                w=right[t]
                again=r[letter]==pos
                second=r[letter] in (one,two)
                assert again==((g,w)==(left[0],right[0]))
                assert second==(g!=w and g not in (left[0],right[0]))
                found|=again
                extra|=second
                if t==3:
                    third=second
                if t==4:
                    ordered[pat]+=again and third
                move=key["Ulist"][letter]
                pos,one,two=move.index(pos),move.index(one),move.index(two)
            any_event[pat]+=found and extra
    summary={}
    for p in seq:
        summary[p]=[]
        for obs,prev in zip((any_event[p],ordered[p]),table[p]):
            a,b=interval(obs,n)
            c,d=interval(prev,1000000)
            assert max(a,c)<=min(b,d)
            summary[p].append(dict(replay=obs,compiled=prev,ci_replay=[a,b],ci_compiled=[c,d]))
    return summary


if __name__=="__main__":
    start=perf_counter()
    meta=json.loads((OUT/"conditional.json").read_text())
    out={}
    for key,info in meta.items():
        if key=="seconds":
            continue
        table={a:(int(b),int(c)) for a,b,c in
               (line.split() for line in (TMP/info["name"]).read_text().splitlines())}
        out[key]=check(*map(int,key.split("-")),table)
        print(key,[(p,v[0]["replay"],v[1]["replay"]) for p,v in out[key].items()],flush=True)
    save("conditional_replay.json",dict(cells=out,n=50000,seconds=perf_counter()-start))
    print("seconds",perf_counter()-start)
