"""Follow-up 2 controller. Keep only the maxima, bounds and coverage, never keys."""
import itertools
import struct
import subprocess
import sys
import time
from fractions import Fraction
import run
import model as m


def sweep(tag,rows,B,n,full,aliases):
    key="delay-"+tag
    wire=struct.pack("<III",n,n+1 if full else 2,int(aliases))+run.rowbytes(rows,B)
    wire+=b"".join(run.labels(key,n))
    wire+=struct.pack(f"<{n}I",*run.roots(key,n))
    p=subprocess.run([str(m.TMP/"delay")],input=wire,stdout=subprocess.PIPE,check=True)
    records={"draws":n,"null":[],"maxima":[[],[]]}
    for line in p.stdout.decode().splitlines():
        kind,*fields=line.split()
        if kind=="main":
            records["real"]=list(map(int,fields[:-1]))
            assert records["real"][0]==1048580
            records["scan_sec"]=float(fields[-1])
        elif kind=="draw":
            j,i,x,y=map(int,fields)
            assert i==len(records["maxima"][j])
            records["maxima"][j].append([x,y])
        elif kind=="null":
            j,h,d,c,vis=map(int,fields[:-1])
            assert j==len(records["null"]) and (d==n or h==2)
            records["null"].append(dict(ge=h,drawn=d,completed=c,cells=vis))
            records["elapsed"]=float(fields[-1])
        else:
            raise ValueError(kind)
    assert len(records["null"])==2
    print(tag,records["real"][:4],records["null"],records["elapsed"],flush=True)
    return records


def synthetic():
    # Draw once from the specification-deduplicated menu using equal mass per (B,offset,sign,frame).
    tic=time.monotonic()
    out=[]
    for lang,q in itertools.product(["EN","FI"],[50,100]):
        A=len(m.W.TEXT[lang][1])
        r=m.rng("delay","synthetic",lang,q)
        scores=[]
        nfix=0
        for _ in range(999):
            while True:
                k=r.randrange(262145)
                if k<131072:
                    b=k//65536
                    d=k%65536-65617
                else:
                    b=int(k>=196608)
                    d=9+k-131072 if not b else 82+k-196608
                s=m.START*pow(m.M,d,m.P)%m.P
                S,end=m.H.shuffle(s)
                if r.randrange(2):
                    S=m.H.inv(S)
                f=r.choice([1,3])
                bank=m.Banks(S,A)
                if bank.total:
                    break
                nfix+=1
            B=m.BASE[b]
            tx,_,_=m.W.plaintext(r,lang,"P")
            key,swaps=m.legal(r,A,S,q/100,bank)
            rows=m.encode(tx,B,S,key,swaps,f)
            # Direct powers by repeated inverse composition on the observed slots.
            a=den=0
            hist=[0]*83
            inv=m.H.inv(S)
            pos=m.H.inv(B)
            for t in range(48):
                v=[pos[x[-1]] for x in {tuple(row[f:f+t+1]) for row in rows}]
                a+=sum(hist[i] for i in v)
                den+=len(v)*sum(hist)
                for i in v:
                    hist[i]+=1
                pos=[inv[i] for i in pos]
            # Physical gather; count all pairs less same-clock pairs.
            deck=B
            archive=set()
            counts=[0]*83
            n=tied=0
            for t in range(48):
                cur=[0]*83
                for row in rows:
                    node=bytes(row[f:f+t+1])
                    if node in archive:
                        continue
                    archive.add(node)
                    j=deck.index(node[-1])
                    cur[j]+=1
                    counts[j]+=1
                n+=sum(cur)*(sum(cur)-1)
                tied+=sum(c*(c-1) for c in cur)
                deck=[deck[i] for i in S]
            assert 2*a==sum(c*(c-1) for c in counts)-tied
            assert 2*den==len(archive)*(len(archive)-1)-n
            scores.append(Fraction(a,den))
        out.append([lang,q,nfix,[[u.numerator,u.denominator] for u in sorted(scores)]])
        print(lang,q,nfix,min(scores),sum(x*50>=1 for x in scores),time.monotonic()-tic,flush=True)
    m.dump("delay_plants.json",out)


def main():
    step=sys.argv[1]
    if step=="power":
        synthetic()
    elif step=="controls":
        results={}
        for tag,rows,B,_ in itertools.islice(run.batch(),16):
            results[tag]=sweep(tag,rows,B,199,False,tag=="body0")
            m.dump("delay_batch.json",results)
    elif step=="eyes":
        assert len(m.json.loads((m.OUT/"delay_batch.json").read_text()))==16
        assert len(m.json.loads((m.OUT/"delay_plants.json").read_text()))==4
        m.dump("delay_eyes.json",sweep("eyes",m.W.EYES,m.BASE,199,True,False))
    else:
        raise ValueError(step)


if __name__=="__main__":
    main()
