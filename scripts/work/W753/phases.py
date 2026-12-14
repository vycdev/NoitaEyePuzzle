"""Driver for staggered word phases, with a direct tiny forward oracle."""
from collections import Counter
import itertools as it
import random
import subprocess
import time

import frames as F


def tiny():
    n, a, k, d = 3, 2, 2, 2
    src = {1: [(1,)], 2: [(1,1),(1,0)], 3: [(1,0,1),(1,1,0)]}
    for lens in [(3,2),(2,1,2)]:
        counts = Counter()
        for delays in it.product(range(d+1), repeat=len(lens)):
            if min(delays):
                continue
            fresh, scatter = set(), set()
            for texts in it.product(*(src[h] for h in lens)):
                records = [[(delay+text[:t].count(0), ch) for t,ch in enumerate(text)]
                           for text,delay in zip(texts,delays)]
                num = max(w for events in records for w,ch in events)+1
                for charts in it.product(it.permutations(range(n),a),repeat=num):
                    obs = tuple(bytes(charts[w][ch] for w,ch in events) for events in records)
                    fresh.add(obs)
                    if len({(b-a0)%n for a0,b in charts}) == 1:
                        scatter.add(obs)
            for packet in fresh:
                counts[packet,max(delays),0] += 1
            for packet in scatter:
                counts[packet,max(delays),1] += 1
        for packet in it.product(*(map(bytes,it.product(range(n), repeat=h)) for h in lens)):
            ans = [[counts[packet,span,j] for j in (0,1)] for span in range(3)]
            yield (packet,n,a,k,d),ans


def plants():
    rng = random.Random(753)
    for i, path in enumerate(F.BOOKS):
        alphabet = F.K.ALPHA[i]
        book = F.K.normalize_text(path.read_text(),alphabet)
        for span in [1,2]:
            for _ in range(6):
                starts = [0,span]+rng.choices(range(span+1),k=7)
                rng.shuffle(starts)
                x = dict(zip(alphabet,rng.sample(range(82),len(alphabet))))
                shifts = rng.sample(range(82),75)
                rows = []
                for lag in starts:
                    pos = book.index(" ",rng.randrange(len(book)-180))+1
                    text = book[pos:pos+rng.randrange(90,135)]
                    assert max(map(len,text.split()))<=32
                    rows.append(bytes((x[ch]+shifts[lag+text[:t].count(" ")])%82 for t,ch in enumerate(text)))
                yield (rows,82,len(alphabet),32,span),span


def run(jobs,route):
    payload = []
    for rows,n,a,k,d in jobs:
        payload.append(f"{n} {a} {k} {len(rows)} {d}")
        for row in rows:
            payload.append(" ".join(map(str,[len(row),*row])))
    data = "\n".join(payload)+"\n"
    child = subprocess.run([F.BULK/"phases",str(route)],input=data,text=True,
                           stdout=subprocess.PIPE,check=True)
    parsed = []
    for line in child.stdout.splitlines():
        *entries, seconds = line.split()
        cells = list(map(int,entries))
        parsed.append(dict(spans=[cells[j:j+5] for j in range(0,len(cells)-4,5)],
                           nodes=cells[-4:-2], peak=cells[-2:]))
    assert len(parsed)==len(jobs)
    return parsed,float(seconds)


def compare(jobs):
    ans, t1 = run(jobs,0)
    alt, t2 = run(jobs,1)
    for left,right in zip(ans,alt):
        assert left["spans"] == right["spans"]
        assert all(cell[3]==0 for cell in left["spans"])
        left["nodesB"],left["peakB"]=right["nodes"],right["peak"]
    return ans,[t1,t2]


if __name__=="__main__":
    start = time.process_time()
    tinyjobs, expected = zip(*tiny())
    testjobs, spans = zip(*plants())
    checks, ct = compare(tinyjobs+testjobs)
    for item,expect in zip(checks,expected):
        assert [x[1:3] for x in item["spans"]]==expect
    for item,span in zip(checks[len(tinyjobs):],spans):
        assert item["spans"][span][2]>0
    print(len(expected),len(spans),ct,flush=True)
    wires = F.eyes()
    packets = {frame[0]:F.unmask(frame,wires) for frame in F.frames(max(map(len,wires))-1)}
    rows, times = compare([(packet,82,37,32,2) for packet in packets.values()])
    assert all([x[0] for x in item["spans"]]==[1,510,18660] for item in rows)
    print([[sum(item["spans"][span][j] for item in rows) for j in range(4)]
           for span in range(3)],times)
    F.save("phases.json", dict(tiny=len(expected),planted=len(spans),control_cpu=ct,
                              rows=dict(zip(packets,rows)),cpu=times,python_cpu=time.process_time()-start))
