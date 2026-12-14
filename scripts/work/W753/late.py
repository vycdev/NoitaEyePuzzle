"""Follow-up 7 driver. Every admissible marker occurrence, including later hits."""
from collections import Counter
import itertools as it
import json
import random
import subprocess
import time

import frames as F
import gaps as G


def positions(n,k):
    if n<=k:
        yield ()
    for j in range(1,min(n,k+1)):
        for more in positions(n-j-1,k):
            yield (j,)+tuple(m+j+1 for m in more)


def brute(left,right):
    for x,y in it.product(positions(len(left),2),positions(len(right),2)):
        if all(left[i]==right[j] for i,j in zip(x,y)):
            return 1
    return 0


def controls():
    jobs,plans,expect=[],[],[]
    def add(rows,out,s=9,stride=81,typ=-1,law=0,k=32):
        plans.append((len(jobs),s,stride,typ,law,k))
        jobs.append((0,0,list(rows)+[b""]*(9-len(rows))))
        expect.append(out)

    for x,y in it.product(it.product(range(2),repeat=5),it.product(range(2),repeat=4)):
        add([bytes(x),bytes(y)],brute(x,y),k=2)
    # The only common first marker is 1. In row zero the match at t=32
    # works, while the match at t=1 strands both panels on disjoint supports.
    left=bytes([0,1]+[2]*30+[1]+[3]*32)
    right=bytes([4,1]+[5]*30+[6]+[7]*32)
    add([left,right],1)
    add([left[:32]+bytes([8])+left[33:],right],0)
    rng=random.Random(753)
    for i,book in enumerate(F.BOOKS):
        a=F.K.ALPHA[i]
        source=F.K.normalize_text(book.read_text(),a)
        for stride,typ,law,endpoint in it.product((81,82),range(4),range(3),(9,G.LAST)):
            mask=G.mask(endpoint,stride,typ)
            x=dict(zip(a,rng.sample(range(82),len(a))))
            keyword=rng.choice(F.K.KEYWORDS)
            rows=[]
            for j in range(9):
                t=source.index(" ",rng.randrange(len(source)-150))+1
                text=source[t:t+rng.randint(80,134)]
                assert max(map(len,text.split()))<=32
                word=run=0
                y=[]
                for pos,ch in enumerate(text):
                    clock=(pos,pos-word,run)[law]
                    word+=ch==" "
                    rank=(x[ch]+ord(keyword[word%len(keyword)]))%82
                    y.append(mask[clock][rank])
                    run=0 if ch==" " else run+1
                rows.append(bytes(y))
            add(rows,1,endpoint,stride,typ,law)
    return jobs,plans,expect


def execute(label,jobs,plans):
    inp=F.BULK/f"{label}.in"
    inp.write_text(G.block(jobs)+"".join(" ".join(map(str,p))+"\n" for p in plans))
    logs,procs=[],[]
    for i in range(2):
        log=F.BULK/f"{label}_{i}.log"
        logs.append(log)
        with log.open("w") as dst,inp.open() as src:
            procs.append(subprocess.Popen([F.BULK/"late",str(i),str(int(bool(plans)))],
                                          stdin=src,stdout=dst))
    assert [proc.wait() for proc in procs]==[0,0]
    x,y=map(G.parse,logs)
    assert x["cap"]==y["cap"]==None and x["cases"]==y["cases"]
    assert x["summary"]==y["summary"]
    x["cpuB"]=y["cpu"]
    return x


if __name__=="__main__":
    start=time.process_time()
    tests,spec,expect=controls()
    validation=execute("late_controls",tests,spec)
    assert [r[-1] for r in validation["cases"]]==expect
    print(Counter(expect),validation["cpu"],validation["cpuB"],flush=True)
    jobs,audit=G.all_traces()
    assert audit==json.loads((F.OUT/"gaps.json").read_bytes())["audit"]
    matched=[(i,s,81,typ,0,32)
             for i,(_,_,group) in enumerate(audit["groups"])
             for s,rule in group if s in [9,82,83] for typ in range(2)]
    assert len(matched)==36
    original=execute("late_matched",jobs,matched)
    print("original",Counter(r[-1] for r in original["cases"]),flush=True)
    full=execute("late_full",jobs,[])
    assert sum(r["total"] for r in full["summary"])==sum(hi-lo+1 for lo,hi,_ in jobs)*24+len(jobs)
    print("whole menu",len(full["cases"]),full["cpu"],full["cpuB"])
    F.save("late.json",dict(control=Counter(expect),cpu_check=[validation["cpu"],validation["cpuB"]],
                            matched=original["cases"],cpu_match=[original["cpu"],original["cpuB"]],
                            full=full,python_cpu=time.process_time()-start))
