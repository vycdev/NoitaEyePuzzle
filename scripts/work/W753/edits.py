"""One skipped, additional or changed word marker per panel."""
from collections import Counter
import itertools as it
import random
import subprocess
import time
import frames as F
from late import positions


def compatible(row,law,n=2):
    # For equal-length six-event panels k=2, marker lists have length
    # at most three. Add at most one skipped digit and pad arbitrary
    # unconstrained tails. Enumerate common lists of length four.
    size=len(row)//2+1
    allowed=set()
    for marks in positions(len(row),2):
        t=tuple(row[i] for i in marks)
        candidates={t}
        for j in range(len(t)+1):
            if law&1:
                candidates.update(t[:j]+(v,)+t[j:] for v in range(n))
            if j<len(t) and law&2:
                candidates.add(t[:j]+t[j+1:])
            if j<len(t) and law&4:
                candidates.update(t[:j]+(v,)+t[j+1:] for v in range(n))
        for x in candidates:
            allowed.update(x+tail for tail in it.product(range(n),repeat=size-len(x)))
    return allowed


def controls():
    for law in (0,1,2,4,7):
        good={row:compatible(row,law) for row in it.product(range(2),repeat=6)}
        for left,right in it.product(good,repeat=2):
            yield (2,2,law,(left,right)),int(bool(good[left]&good[right]))
    rng=random.Random(753)
    for law in (0,1,2,4,7):
        sample=[tuple([v]*8) for v in range(3)]+[tuple(rng.choices(range(3),k=8)) for _ in range(100)]
        good={row:compatible(row,law,3) for row in sample}
        for rep in range(200):
            rows=sample[:3] if rep==0 else rng.sample(sample,5)
            yield (3,2,law,rows),int(bool(set.intersection(*(good[r] for r in rows))))
    for i,book in enumerate(F.BOOKS):
        a=F.K.ALPHA[i]
        source=F.K.normalize_text(book.read_text(),a)
        for law in (1,2,4,7):
            x=dict(zip(a,rng.sample(range(82),len(a))))
            b=rng.sample(range(82),70)
            packet=[]
            for j in range(9):
                pos=source.index(" ",rng.randrange(len(source)-160))+1
                text=source[pos:pos+rng.randint(95,134)]
                assert max(map(len,text.split()))<=32
                change=rng.randint(2,min(text.count(" ")-1,7))
                kind=law if law!=7 else (1,2,4)[j%3]
                word=index=0
                row=[]
                for ch in text:
                    if word==change and kind==1:
                        index+=1
                        change=-1
                    alt=word==change and kind in (2,4)
                    row.append((x[ch]+(b[-1] if alt else b[index]))%82)
                    if ch==" ":
                        word+=1
                        index+=not (alt and kind==2)
                packet.append(bytes(row))
            yield (82,32,law,packet),1


def run(jobs):
    record=[]
    for n,k,law,rows in jobs:
        record.append(" ".join(map(str,[n,len(rows),k,law]+[v for r in rows for v in (len(r),*r)])))
    path=F.BULK/"edits.in"
    path.write_text("\n".join(record)+"\n")
    procs=[]
    logs=[F.BULK/f"edits_{i}.log" for i in range(2)]
    for i,log in enumerate(logs):
        with log.open("w") as dst,path.open() as src:
            procs.append(subprocess.Popen([F.BULK/"edits",str(i)],stdin=src,stdout=dst))
    assert [proc.wait() for proc in procs]==[0,0]
    answers=[]
    for log in logs:
        results=[]
        for line in log.read_text().splitlines():
            ok,cells,d,cpu=line.split()
            results.append([int(ok),int(cells),int(d),float(cpu)])
        assert len(results)==len(jobs)
        answers.append(results)
    out=[]
    for a,b in zip(*answers):
        if min(a[0],b[0])>=0:
            assert a[0]==b[0]
            if not a[0]:
                assert a[1:3]==b[1:3]
        out.append([min(a[0],b[0]),a,b])
    return out


if __name__=="__main__":
    start=time.process_time()
    tiny,truth=zip(*controls())
    audits=run(tiny)
    assert [a[0] for a in audits]==list(truth)
    print(Counter(truth),audits[-1],flush=True)
    wires=F.eyes()
    packets={frame[0]:F.unmask(frame,wires) for frame in F.frames(max(map(len,wires))-1)}
    specs=[(name,law) for law in (1,2,4,7) for name in packets]
    results=run([(82,32,law,packets[name]) for name,law in specs])
    for policy in (1,2,4,7):
        print(policy,Counter(x[0] for (_,law),x in zip(specs,results) if law==policy))
    F.save("edits.json",dict(controls=Counter(truth),prose=8,control_cpu=[x[-1] for x in audits[-1][1:]],
                            records=[[name,law,*x] for (name,law),x in zip(specs,results)],
                            python_cpu=time.process_time()-start))
