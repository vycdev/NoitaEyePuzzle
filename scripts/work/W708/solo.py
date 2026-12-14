"""One panel at a time, checking prefix impossibility in the relaxed model."""
from collections import Counter
from random import Random
import sys
import time
import run as P
from verify import rebuild
from blocks import program,move,full_enum


def check(mode):
    rng=Random(708)
    expected=[]
    buf=[]
    paths=0
    for i in range(1200):
        deck=rng.sample(range(83),83)
        d,h=rng.randrange(1,83),rng.randrange(83)
        size=rng.randrange(2,84)
        a=rng.randrange(1,size)
        op=(rng.randrange(83),a,size-a,i%4)
        z=deck.copy()
        y=[]
        for _ in range(rng.randrange(5,20)):
            r=h if rng.random()<.25 else rng.randrange(83)
            y.append(z[r])
            z=z[d:]+z[:d]
            if r==h and rng.randrange(2): z=move(z,*op)
        first=0
        for t in range(1,len(y)+1):
            good,n=full_enum(deck,[y[:t]],d,h,op)
            paths+=n
            if not good:
                first=t
                break
        expected.append(first)
        buf.append(P.line(["test",i])+P.packet(deck,[y])+P.line([d,h,*op,0]))
    got=program(mode,"test","".join(buf))
    for k,line in zip(expected,got,strict=True):
        w=line.split()
        assert int(w[8])==int(k==0) and int(w[9])==0
        if k: assert int(w[12])==k
    return dict(cases=len(expected),paths=paths,failed=sum(bool(v) for v in expected))


def menu(mode):
    if mode=="clock":
        return [v.split()[4:] for v in P.run("scan","menu").splitlines()]
    z=list(range(83))
    raw=[]
    for i in z:
        for j in z:
            if i<j: raw.append(P.physical(z,"swap",i,j))
            if i<=j: raw.append(P.physical(z,"rev",i,j))
            if i!=j: raw.append(P.physical(z,"ins",i,j))
    return raw


def main(mode):
    start=time.monotonic()
    report=dict(check=check(mode),runs=[])
    print(report,flush=True)
    ops=menu(mode)
    report["ops"]=len(ops)
    decks,rows=rebuild() if mode=="list" else (P.decks(),P.wires())
    text=P.line([len(ops)])+"".join(P.line(x) for x in ops)
    text+="".join(P.line([name+"_"+label,f])+P.packet(deck,[row[f:]])
                  for name,deck in decks.items() for f in (1,3) for label,row in zip(P.L.NAMES,rows))
    total=Counter()
    for rec in program(mode,"solo",text):
        key,f,*tail=rec.split()
        name,label=key.split("_")
        row=dict(deck=name,panel=label,frame=int(f),furthest=int(tail.pop()),seconds=float(tail.pop()))
        row.update(zip("prefix roots set_forks scalar_incidences branches killed complete cap depth".split(),
                       map(int,tail),strict=True))
        total[name,f]+=row["set_forks"]
        if not row["cap"]: assert row["prefix"]+row["roots"]*len(ops)==6806*len(ops)
        report["runs"].append(row)
    assert len(report["runs"])==36 and max(total.values())<=20000000
    report["seconds"]=time.monotonic()-start
    print(report["seconds"],total)
    P.write("solo_"+mode,report)


if __name__=="__main__": main(sys.argv[1])
