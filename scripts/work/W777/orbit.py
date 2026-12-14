"""Powered effect-size threshold, no usable state recorded. Run controls, then paired sweeps."""
import json
import itertools
from fractions import Fraction
import math
import struct
import subprocess
import sys
import select
import time
import run
import model as m

SIZE=1<<20
CHUNK=1<<24
LIMIT=65*60
PERIOD=m.P-1
DEN=[50918,56134]*4


def period():
    n=PERIOD
    primes=[]
    d=2
    while d*d<=n:
        if n%d==0:
            primes.append(d)
            while n%d==0:
                n//=d
        d+=1
    if n>1:
        primes.append(n)
    assert pow(m.M,PERIOD,m.P)==1 and all(pow(m.M,PERIOD//f,m.P)!=1 for f in primes)
    return primes


def code(back,rows,B):
    p=subprocess.Popen([str(m.TMP/"orbit"),str(back)],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    p.stdin.write(run.rowbytes(rows,B))
    return p


def read(p):
    data=p.stdout.readline().decode().split()
    if not data:
        raise RuntimeError(f"no counters, exited {p.wait()}")
    vals=list(map(int,data[:-1]))
    start,n=vals[:2]
    stats=[vals[2+5*j:7+5*j] for j in range(8)]
    bins=[vals[42+32*j:74+32*j] for j in range(8)]
    assert len(vals)==298 and all(sum(v)==n for v in bins)
    for i,(_,_,_,large,top) in enumerate(stats):
        assert (top*50>=DEN[i])==bool(large)
    return dict(start=start,n=n,stats=stats,bins=bins,sec=float(data[-1]))


def paired(rows,B,offset,n):
    procs=[code(j,rows,B) for j in range(2)]
    for p in procs:
        p.stdin.write(struct.pack("<II",offset,n))
        p.stdin.close()
    r,s=map(read,procs)
    assert all(p.wait()==0 for p in procs)
    times=[r.pop("sec"),s.pop("sec")]
    assert r==s
    return dict(r,times=times)


def validate():
    t0=time.monotonic()
    report={}
    for tag,rows,B,_ in itertools.islice(run.batch(),16):
        start=m.rng("orbit",tag).randrange(PERIOD)
        x=paired(rows,B,start,SIZE)
        print(tag,x["times"],max(v[-1]/d for v,d in zip(x["stats"],DEN)),flush=True)
        report[tag]=x
    rate=max(sum(x["times"][j] for x in report.values())/(SIZE*16) for j in range(2))
    n=PERIOD
    while rate*n>LIMIT:
        n=1<<(n.bit_length()-1 if n&(n-1) else n.bit_length()-2)
    print("seconds per million",rate*1e6,"planned",n,"seconds",rate*n,flush=True)
    records=[]
    for lang,q in itertools.product(["EN","FI"],[50,100]):
        r=m.rng("orbit","plant",lang,q)
        h=0
        for i in range(64):
            b,f,inv=(i%2,(i//2)%2,(i//4)%2)
            A=len(m.W.TEXT[lang][1])
            while True:
                offset=r.randrange(PERIOD)
                S,end=m.H.shuffle(m.START*pow(m.M,offset,m.P)%m.P)
                if inv:
                    S=m.H.inv(S)
                bank=m.Banks(S,A)
                if bank.total:
                    break
            key,swaps=m.legal(r,A,S,q/100,bank)
            tx,_,_=m.W.plaintext(r,lang,"P")
            rows=m.encode(tx,m.BASE[b],S,key,swaps,2*f+1)
            packet=paired(rows,m.BASE,offset,1)
            idx=b*4+inv*2+f
            # Third check: project every terminal by walking its cycle from scratch.
            hist=[0]*83
            a=0
            move=m.H.inv(S)
            for t in range(48):
                current=[]
                for prefix in {bytes(row[2*f+1:2*f+t+2]) for row in rows}:
                    p=m.BASE[b].index(prefix[-1])
                    for _ in range(t):
                        p=move[p]
                    current.append(p)
                a+=sum(hist[p] for p in current)
                for p in current:
                    hist[p]+=1
            assert packet["stats"][idx][-1]==a
            h+=a*50>=DEN[idx]
        assert h>=60
        records.append([lang,q,h])
        print(records[-1],flush=True)
    m.dump("orbit_batch.json",dict(order_factors=period(),batch=report,plants=records,n=n,rate=rate,
                                   seconds=time.monotonic()-t0))


def main():
    if sys.argv[1]=="controls":
        validate()
        return
    b=json.loads((m.OUT/"orbit_batch.json").read_text())
    assert period()==b["order_factors"]
    times=[]
    n=b["n"]
    tic=time.monotonic()
    procs=[code(i,m.W.EYES,m.BASE) for i in range(2)]
    parts=[]
    total=[[0]*32 for _ in range(8)]
    for k in range(0,PERIOD,CHUNK):
        if k>=n:
            if k==1<<30 and n==1<<30 and time.monotonic()-tic<=1920:
                n=PERIOD
            else:
                break
        if time.monotonic()-tic>=LIMIT:
            break
        for p in procs:
            p.stdin.write(struct.pack("<II",k,min(CHUNK,n-k)))
            p.stdin.flush()
        both=[]
        for p in procs:
            if not select.select([p.stdout],[],[],max(0,LIMIT-time.monotonic()+tic))[0]:
                for child in procs:
                    child.terminate()
                    child.wait()
                print("Reached elapsed-time cap, retaining only complete matched chunks")
                return
            both.append(read(p))
        r,s=both
        times.append([r.pop("sec"),s.pop("sec")])
        assert r==s and r["start"]==k and r["n"]==min(CHUNK,n-k)
        for t,h in zip(total,r.pop("bins")):
            for i,v in enumerate(h):
                t[i]+=v
        parts.append(r)
        elapsed=time.monotonic()-tic
        m.dump("orbit.json",dict(parts=parts,times=times,hist=total,elapsed=elapsed,plan=n))
        print(k+r["n"],times[-1],round(elapsed,2),sum(z[3] for z in r["stats"]),flush=True)
    for p in procs:
        p.stdin.close()
        assert p.wait()==0


if __name__=="__main__":
    main()
