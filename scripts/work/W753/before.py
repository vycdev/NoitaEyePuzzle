"""Follow-up 7a. Replay every relaxed segmentation hit with letter limits."""
from collections import Counter
import itertools as it
import json
import subprocess
import time
import frames as F
import gaps as G
import late as L


def oracle():
    n=3
    for a in (1,2):
        def texts(h):
            for row in it.product(range(a+1),repeat=h):
                if row[0]==a or (h>2 and a not in row):
                    continue
                if any(x==y==a for x,y in zip(row,row[1:])):
                    continue
                yield [(int(a in row[:t]),ch) for t,ch in enumerate(row)]
        fresh=set()
        common=set()
        pairs=list(it.product(texts(3),texts(2)))
        def emit(out,charts):
            for packet in pairs:
                data=tuple(bytes(charts[w][i] for w,i in row) for row in packet)
                out.add(data)
        # Each ordinary chart has a free, possibly coincident marker.
        choices=[u+(v,) for u in it.permutations(range(n),a) for v in range(n)]
        for charts in it.product(choices,repeat=2):
            emit(fresh,charts)
        # The marker uses the following shift.
        for codes in it.permutations(range(1,n),a):
            for b in it.product(range(n),repeat=3):
                charts=[tuple((v+b[w])%n for v in codes)+(b[w+1],) for w in range(2)]
                emit(common,charts)
        assert common<=fresh
        for packet in it.product(map(bytes,it.product(range(n),repeat=3)),
                                 map(bytes,it.product(range(n),repeat=2))):
            yield packet,a,(int(packet in fresh),int(packet in common))


def execute(label,jobs,spec):
    src=F.BULK/f"{label}.in"
    src.write_text(G.block(jobs)+"".join(" ".join(map(str,p))+"\n" for p in spec))
    logs=[]
    processes=[]
    for i in range(2):
        dst=F.BULK/f"{label}_{i}.log"
        logs.append(dst)
        with dst.open("w") as out,src.open() as inp:
            processes.append(subprocess.Popen([F.BULK/"before",str(i)],stdin=inp,stdout=out))
    assert [proc.wait() for proc in processes]==[0,0]
    pair=[]
    times=[]
    for log in logs:
        rows=[]
        for line in log.read_text().splitlines():
            *values,seconds=line.split()
            rows.append(list(map(int,values)))
        assert len(rows)==len(spec)
        pair.append(rows)
        times.append(float(seconds))
    records=[]
    for x,y in zip(*pair):
        for j in (0,3):
            assert min(x[j],y[j])==-1 or x[j]==y[j]
        records.append([min(x[0],y[0]),min(x[3],y[3]),*x[1:3],*y[1:3],*x[4:],*y[4:]])
    return records,times


if __name__=="__main__":
    start=time.process_time()
    tiny,args,truth=L.controls()
    tests=tiny[512:]
    spec=[(i,s,stride,typ,law,k,82,36) for i,(_,s,stride,typ,law,k) in enumerate(args[512:])]
    expect=[(v,v) for v in truth[512:]]
    for packet,a,want in oracle():
        spec.append((len(tests),9,81,-1,0,2,3,a))
        tests.append((0,0,list(packet)+[b""]*7))
        expect.append(want)
    results,ct=execute("before_controls",tests,spec)
    assert [tuple(x[:2]) for x in results]==expect
    print(Counter(expect),ct,flush=True)
    jobs,audit=G.all_traces()
    assert audit==json.loads((F.OUT/"gaps.json").read_bytes())["audit"]
    hits=json.loads((F.OUT/"late.json").read_bytes())["full"]["cases"]
    assert all(c[-1]==1 for c in hits)
    plans=[(*row[:-1],32,82,36) for row in hits]
    results,times=execute("before_full",jobs,plans)
    print(Counter(tuple(x[:2]) for x in results),times)
    F.save("before.json",dict(control=Counter(str(x) for x in expect),test_cpu=ct,
                              cpu=times,python_cpu=time.process_time()-start,
                              records=results))
