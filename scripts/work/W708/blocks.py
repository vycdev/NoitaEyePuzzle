"""Circular exchange of two adjacent packets with independent reversals."""
import subprocess
import sys
import time
from random import Random
import run as P
from verify import rebuild


def move(z,s,a,b,f):
    slots=[(s+j)%83 for j in range(a+b)]
    x=[z[i] for i in slots[:a]]
    y=[z[i] for i in slots[a:]]
    if f&1: x.reverse()
    if f&2: y.reverse()
    ans=z.copy()
    for i,c in zip(slots,y+x,strict=True): ans[i]=c
    return ans


def full_enum(deck,ys,d,h,op):
    states=[{h}]
    for row in ys:
        queue=[(deck,s) for s in states]
        for c in row:
            upcoming=[]
            for z,bank in queue:
                v=z.index(c)
                post=z[d:]+z[:d]
                upcoming.append((post,bank|{v}))
                if v==h: upcoming.append((move(post,*op),bank|{v}))
            queue=upcoming
        states=[s for _,s in queue]
    return int(any(all((v-d)%83 not in s for v in s if v!=h) for s in states)),len(states)


def program(mode,cmd,text):
    return subprocess.run([str(P.WORK/"blocks"),mode,cmd],text=True,input=text,
                          stdout=subprocess.PIPE,check=True).stdout.splitlines()


def check(mode):
    rng=Random(708)
    expected=[]
    buf=[]
    paths=cells=0
    for i in range(1100):
        known=i>=1000
        deck=rng.sample(range(83),83)
        d,h=rng.randrange(1,83),rng.randrange(83)
        size=83 if i%7==0 else rng.randrange(2,84)
        a=rng.randrange(1,size)
        op=(rng.randrange(83),a,size-a,i%4)
        rows=[]
        tests=[]
        sites=[h]+[(h+d*t)%83 for t in rng.sample(range(2,83,2),29)]
        for n in (P.L.LENGTHS if known else [5,4,6]):
            z=deck.copy()
            y=[]
            test=[]
            for j in range(n-1 if known else n):
                r=h if rng.random()<.30 else rng.choice(sites) if known else rng.randrange(83)
                b=int(h==r and rng.randrange(2))
                y.append(z[r])
                z=z[d:]+z[:d]
                if b: z=move(z,*op)
                if known:
                    test.extend([r,b])
                    cells+=1
            rows.append(y)
            tests.append(test)
        if known: expected.append(None)
        else:
            yes,num=full_enum(deck,rows,d,h,op)
            expected.append(yes)
            paths+=num
        if mode=="list": tests.reverse()
        buf.append(P.line(["test",i])+P.packet(deck,rows)+P.line([d,h,*op,int(known)])+
                   "".join(P.line(t) for t in tests))
    out=program(mode,"test","".join(buf))
    for rec,v in zip(out,expected,strict=True):
        if v is not None: assert int(rec.split()[8])==v and rec.split()[9]=="0"
    return dict(packets=1000,yes=sum(expected[:1000]),paths=paths,full_packets=100,cells=cells)


def affine_check(mode):
    rng=Random(708)
    buf=[]
    cells=0
    for i in range(600):
        x=rng.sample(range(83),83)
        a,b=rng.randrange(83),rng.randrange(1,83)
        chart=[(a+j*b)%83 for j in range(83)]
        y=[x[v] for v in chart]
        d,h=rng.randrange(1,83),rng.randrange(83)
        u,v=sorted(rng.sample(range(83),2))
        form=i%3
        step=b*d%83
        before=i%2
        start=(chart[u]-before*step)%83
        cards=[]
        test=[]
        for _ in range(120):
            r=h if rng.random()<.30 else rng.randrange(83)
            apply=int(r==h and rng.randrange(2))
            cards.append(y[r])
            test.extend([chart[r],apply])
            if not before: y=y[d:]+y[:d]
            if apply:
                if form==0: y[u:v+1]=y[u:v+1][::-1]
                elif form==1: y.insert(v,y.pop(u))
                else: y.insert(u,y.pop(v))
            if before: y=y[d:]+y[:d]
            cells+=1
        buf.append(P.line(["affine",i])+P.packet(x,[cards])+
                   P.line([step,chart[h],start,b,v-u+1,form,1])+P.line(test))
    out=program(mode,"atest","".join(buf))
    assert len(out)==len(buf)
    return dict(paths=len(buf),before=300,after=300,cells=cells)


def main(mode,affine=False):
    start=time.monotonic()
    report=dict(check=affine_check(mode) if affine else check(mode),multiplicity={},runs=[])
    print(report,flush=True)
    ops=P.run("scan","menu").splitlines()
    text=P.line([len(ops)])+"".join(P.line(r.split()[4:]) for r in ops)
    tables,rows=rebuild() if mode=="list" else (P.decks(),P.wires())
    text+="".join(P.line([name,f])+P.packet(deck,[r[f:] for r in rows]) for name,deck in tables.items() for f in (1,3))
    for rec in program(mode,"affine" if affine else "scan",text):
        k,*tail=rec.split()
        if k=="mult":
            report["multiplicity"][int(tail[0])]=int(tail[1])
        elif k=="packets":
            report["packet_overlap"]=int(tail[0])
        elif k=="menu":
            report["ops"],report["overlap"]=map(int,tail)
            assert sum(report["multiplicity"].values())==report["ops"]
            assert sum(x*y for x,y in report["multiplicity"].items())==(83*82*83*3 if affine else 1129796)
        else:
            row=dict(deck=k,seconds=float(tail.pop()))
            fields="frame prefix roots set_forks scalar_incidences branches killed complete cap depth"
            row.update(zip(fields.split(),map(int,tail),strict=True))
            if not row["cap"]: assert row["prefix"]+row["roots"]*report["ops"]==6806*report["ops"]
            report["runs"].append(row)
    report["total_seconds"]=time.monotonic()-start
    print(report)
    P.write(("affine_" if affine else "blocks_")+mode,report)


if __name__=="__main__": main(sys.argv[1],"affine" in sys.argv)
