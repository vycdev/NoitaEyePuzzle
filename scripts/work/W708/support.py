"""Variable permutations on a common small patch. Counts only."""
import math
import sys
from random import Random
from time import monotonic
import run as P


def tests(engine="support"):
    rng=Random(708)
    decks=P.decks()
    text=[]
    total=full=0
    t0=monotonic()
    for i in range(5000):
        n=rng.choice([5,7,11])
        deck=rng.sample(range(n),n)
        k=rng.randrange(1,6)
        total+=sum(math.comb(n,r) for r in range(k+1))
        full+=2**n
        d,h=rng.randrange(1,n),rng.randrange(n)
        y=[[rng.randrange(n) for _ in range(rng.randrange(1,2*n+1))] for _ in range(rng.randrange(1,5))]
        text.append(P.line(["tiny",0,k])+P.packet(deck,y)+P.line([d,h]))
    # Different physical shuffles at successive spaces. The support may include
    # h-d. Even a move that could double after h is in the relaxed model.
    for i in range(240):
        k=2+i%11
        deck=decks["D9" if i%2 else "D"]
        d,h=rng.randrange(1,83),rng.randrange(83)
        sites=[h]+[(h+j*d)%83 for j in rng.sample(range(2,83,2),29)]
        patch=rng.sample(range(83),k)
        rows=[]
        for length in P.L.LENGTHS:
            z=deck.copy()
            y=[]
            for t in range(length-1):
                r=rng.choice(sites) if t and rng.random()>.19 else h
                y.append(z[r])
                z=z[d:]+z[:d]
                if r==h:
                    source=[z[a] for a in patch]
                    rng.shuffle(source)
                    for a,v in zip(patch,source): z[a]=v
            rows.append(y)
        text.append(P.line(["plant"+str(i),0,k])+P.packet(deck,rows)+P.line([d,h,*patch]))
    if "diagnose" in sys.argv:
        P.run("support","diagnose","".join(text))
        raise SystemExit
    out=[list(map(int,r.split())) for r in P.run(engine,"test","".join(text)).splitlines()]
    assert len(out)==len(text) and all(row[0]==0 for row in out[5000:])
    result=dict(tiny=5000,zero=sum(row[0] for row in out),supports=total,plants=240,
                nodes=sum(row[1] for row in out),verified=sum(row[2] for row in out),seconds=monotonic()-t0)
    if engine in ("reach","opening"):
        result.update(all_supports=full,strict=sum(row[3] for row in out))
    return result


def search():
    result=dict(check=tests(),levels=[])
    print(result,flush=True)
    t0=monotonic()
    decks,values=P.decks(),P.wires()
    active=[(d,f) for d in decks for f in (1,3)]
    for k in range(2,13):
        if not active or monotonic()-t0>1200: break
        data="".join(P.line([d,f,k])+P.packet(decks[d],[v[f:] for v in values]) for d,f in active)
        out=P.run("support","eye",data).splitlines()
        for rec,(name,f) in zip(out,active.copy(),strict=True):
            print(rec,flush=True)
            a,b,c,state,*tail=rec.split()
            assert a==name and int(b)==f and int(c)==k
            r=dict(deck=a,frame=f,k=k,state=state,seconds=float(tail.pop()))
            r.update(zip("closed root nodes terminal pruned split verified".split(),map(int,tail),strict=True))
            assert r["terminal"]+r["pruned"]+r["split"]==r["verified"]<=r["nodes"]<=20000000
            if state=="zero":
                assert r["closed"]==6806 and r["nodes"]==r["verified"]
            else:
                active.remove((name,f))
            result["levels"].append(r)
        P.write("support",result)


if __name__=="__main__": search()
