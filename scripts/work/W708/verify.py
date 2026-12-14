"""Reconstruct the physical verifier inputs directly from trigrams and modular jumps."""
import csv
import json
from itertools import product
from random import Random
from pathlib import Path
import run as P


def rebuild():
    values={}
    with open("data/derived/trigrams.csv") as f:
        for x in csv.DictReader(f):
            v=int(x["digits_base5"],5)
            assert v==int(x["value"])
            values.setdefault(x["message"],[]).append(v)
    rows=[values[s+str(i)] for i in range(1,6) for s in ("east","west") if s!="west" or i!=5]
    decks={}
    p=2**31-1
    deck=list(range(83))
    for k in range(1,83):
        s=pow(16807,k,p)*234899046%p
        i=83-k
        j,r=divmod(i*s,p)
        j+=2*r>p
        deck[i],deck[j]=deck[j],deck[i]
        if k in (9,82):
            assert deck[74:]==[y[0] for y in rows]
            decks["D9" if k==9 else "D"]=deck[:]
    return decks,rows


def free_bank(deck,d,h,op,opt,rows,width):
    # Enumerate each history with no pruning, then emit all ordered reader pairs.
    def bfs():
        states=[{h}]
        for row in rows:
            frontier=[(deck,b) for b in states]
            for c in row:
                children=[]
                for z,bank in frontier:
                    x=z.index(c)
                    for b in ([False,True] if opt and x==h else [x==h]):
                        children.append((P.step(z,d,op,b),bank|{x}))
                frontier=children
            states=[b for z,b in frontier]
        return states
    states=bfs()
    if width:
        return min(map(len,states))<=37,len(states)
    for sites in states:
        if all(deck[x]!=P.step(deck,d,op,b)[y] for x,y in product(sites,repeat=2)
               for b in ([True,False] if opt and x==h else [x==h])):
            return True,len(states)
    return False,len(states)


def controls(width):
    rng=Random(708)
    expected=[]
    buf=[]
    paths=0
    for i in range(400 if width else 1200):
        deck=rng.sample(range(83),83)
        h,d=rng.randrange(83),rng.randrange(1,83)
        op=P.draw_op(rng,83,rng.choice(["swap","rev","ins"]))
        if i%7==0: op=("swap",(h-d)%83,h)
        readers=[[rng.choice([h,rng.randrange(83),rng.randrange(83)]) for _ in range(6)] for _ in range(3)]
        if width:
            pool=rng.sample([j for j in range(83) if j!=h],42)
            readers=[[h]+pool[7*k:7*k+7] for k in range(6)]
            for k in range(rng.randrange(11)):
                readers[k//7][k%7+1]=pool[-1]
        bits=[[v==h and rng.randrange(2) for v in row] for row in readers]
        ys=P.forward(deck,d,h,op,readers,bits)
        for opt in (0,1):
            good,k=free_bank(deck,d,h,op,opt,ys,width)
            paths+=k
            expected.append(good)
            buf.append(P.line([i,1,opt])+P.packet(deck,ys)+P.line([h,d,op[0][0].upper(),*op[1:]]))
    rows=P.run("physical","widthcontrol" if width else "control","".join(buf)).splitlines()
    for good,row in zip(expected,rows,strict=True):
        assert int(row.split()[8])==good and int(row.split()[9])==0
    return dict(packets=len(rows),pass_count=sum(expected),paths=paths)


def verify(width):
    receipt={"check":controls(width)}
    print(receipt,flush=True)
    decks,rows=rebuild()
    data="".join(P.line([k,f,o])+P.packet(deck,[r[f:] for r in rows])
                 for o in ((1,) if width else (0,1)) for k,deck in decks.items() for f in (1,3))
    assert data==P.input_text((1,) if width else (0,1))
    report={}
    for line in P.run("physical","width" if width else "verify",data).splitlines():
        k,f,o,kind,*a=line.split()
        row=report.setdefault(k+f+o,dict(deck=k,frame=int(f),optional=int(o),moves={}))
        if kind=="time":
            row["seconds"]=float(a[0])
            assert sum(v["total"] for v in row["moves"].values())==93208170
            row["forks"]=sum(v["forks"] for v in row["moves"].values())
            assert row["forks"]<=20000000
            print(k,f,o,row["forks"],sum(v["open"] for v in row["moves"].values()),
                  sum(v["unknown"] for v in row["moves"].values()))
        else:
            row["moves"][kind]=dict(zip("total prefix landing trace open unknown forks max_post_clock_1based".split(),
                                        map(int,a),strict=True))
    assert len(report)==(4 if width else 8)
    receipt["replay"]=list(report.values())
    P.write("width_physical" if width else "physical",receipt)


if __name__=="__main__":
    import sys
    verify("width" in sys.argv)
