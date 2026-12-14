"""Cross-check repeated-card propagation and count closed interval lengths."""
import json
from itertools import permutations
from random import Random
from time import monotonic
import subprocess
import sys
import run as P
spaced="spaced" in sys.argv


def execute(mode,data):
    args=[str(P.WORK/"chain"),mode]+(["spaced"] if spaced else [])
    return subprocess.run(args,input=data,text=True,stdout=subprocess.PIPE,check=True).stdout


def exact(deck,rows,d,h,slots):
    # Deduplicate equal list and bank states after every emission.
    n=len(deck)
    banks={frozenset([h])}
    nodes=0
    for row in rows:
        layer={(tuple(deck),s,False) for s in banks}
        for c in row:
            out=set()
            for z,s,prev in layer:
                nodes+=1
                r=z.index(c)
                if prev and r==h: continue
                s=s|{r}
                if any((v-d)%n in s for v in s if v!=h): continue
                z=z[d:]+z[:d]
                if r!=h:
                    out.add((z,s,False))
                    continue
                for cards in permutations(z[v] for v in slots):
                    x=list(z)
                    for v,w in zip(slots,cards):
                        x[v]=w
                    out.add((tuple(x),s,spaced))
            layer=out
        banks={s for _,s,_ in layer}
    return bool(banks),nodes


def checks():
    rng=Random(708)
    if spaced: rng.random()
    expected=[]
    buf=[]
    steps=0
    for i in range(2400+96):
        n=83 if i>=2400 else rng.choice([5,7,11])
        h,d=rng.randrange(n),rng.randrange(1,n)
        size=rng.randrange(2,42 if n==83 else 4)
        start=rng.randrange(n)
        patch=[(start+j)%n for j in range(size)]
        deck=rng.sample(range(n),n)
        rows=[]
        readers=[]
        A=min(30,n//2)
        sites=[h]+[(h+d*t)%n for t in rng.sample(range(2,n,2),A-1)]
        for length in (P.L.LENGTHS if n==83 else [6,5]):
            z=deck.copy()
            y=[]
            rs=[]
            for _ in range(length-1):
                r=rng.choice(sites) if n==83 or i%3==0 else rng.choice([h,rng.randrange(n)])
                if spaced and rs and rs[-1]==h and r==h: r=rng.choice(sites[1:])
                y.append(z[r])
                rs.append(r)
                z=z[d:]+z[:d]
                if r==h:
                    cards=[z[v] for v in patch]
                    rng.shuffle(cards)
                    for v,w in zip(patch,cards): z[v]=w
            rows.append(y)
            readers.append(rs)
        if n!=83:
            yes,m=exact(deck,rows,d,h,patch)
            expected.append(yes)
            steps+=m
        buf.append(P.line(["test",i])+P.packet(deck,rows)+P.line([d,h]+[int(j in patch) for j in range(n)])+
                   ("".join(P.line(r) for r in readers) if n==83 else ""))
    out=[list(map(int,r.split())) for r in execute("test","".join(buf)).splitlines()]
    assert len(out)==len(buf)
    assert all(not yes or out[i][0]==0 for i,yes in enumerate(expected))
    return dict(tiny=len(expected),states=steps,exact_yes=sum(expected),reject=sum(x[0] for x in out),
                forks=[sum(x[j] for x in out) for j in (1,2)],supplied_paths=96)


def main():
    t0=monotonic()
    report=dict(check=checks(),runs=[])
    print(report,flush=True)
    ref=json.loads((P.OUT/"reach.json").read_text())
    hist={(r["deck"],r["frame"]):r["max_rejected_length"] for r in ref["runs"] if r["k"]==0}
    assert len(hist)==4
    decks,rows=P.decks(),P.wires()
    proved={}
    if spaced:
        for r in json.loads((P.OUT/"chain.json").read_text())["runs"]:
            proved[r["deck"],r["frame"]]=r["length"]-int(r["closed"]!=r["active"])
    data="".join(P.line([name,f])+P.packet(deck,[r[f:] for r in rows])+
                 (P.line([proved[name,f]]) if spaced else "") for name,deck in decks.items() for f in (1,3))
    for line in execute("search",data).splitlines():
        print(line,flush=True)
        name,*values=line.split()
        record=dict(deck=name,elapsed=float(values.pop()))
        record.update(zip("frame length active tested closed open caps disagree forward_forks edge_forks forward_passes edge_passes".split(),map(int,values),strict=True))
        H=hist[name,record["frame"]]
        assert sum(v for k,v in H.items() if int(k)<record["length"])==record["active"]
        assert not record["disagree"]
        report["runs"].append(record)
    report["seconds"]=monotonic()-t0
    P.write("spaced" if spaced else "chain",report)


if __name__=="__main__": main()
