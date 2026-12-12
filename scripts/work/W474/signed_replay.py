"""Odd/even split. Six five-panel projections, radix-83 digits, no packed-byte arithmetic."""
from hashlib import sha256
import json
import time

from screen import OUT, load, physical
from replay import layout


def expand(vectors, goal, flip):
    # Each coordinate is built separately, cycling mod 83 by ordinary integer arithmetic.
    packed = [0]*(3**len(vectors))
    for j in reversed(range(6)):
        row = [goal[j]]
        for col in vectors:
            v = col[j]*flip
            row = row + [(a+v)%83 for a in row] + [(a-v)%83 for a in row]
        packed = [83*x+y for x,y in zip(packed,row)]
    return packed


def unweave(i,j):
    total = 0
    place = 1
    while i or j:
        total += place*(i%3+3*(j%3))
        place *= 9
        i,j = i//3,j//3
    return total


def survivors(cols,goals):
    # An omitted coordinate leaves the other five base-83 digits intact.
    small = expand(cols[1::2],[0]*6,1)
    large = [expand(cols[0::2],g,-1) for g in goals]
    found = [set() for _ in goals]
    for j in range(6):
        base,step = 83**j,83**(j+1)
        lookup = {}
        for idx,key in enumerate(small):
            code = key%base+(key//step)*base
            if code in lookup:
                bucket = lookup[code]
                if isinstance(bucket,int):
                    lookup[code] = [bucket,idx]
                else:
                    bucket.append(idx)
            else:
                lookup[code] = idx
        for keys,out in zip(large,found):
            for i,key in enumerate(keys):
                match = lookup.get(key%base+(key//step)*base)
                if match is not None:
                    if isinstance(match,int):
                        out.add(unweave(i,match))
                    else:
                        out.update(unweave(i,z) for z in match)
        del lookup
    for hit in found:
        hit.discard(0)
    return found


def calculate(mode,xs,ws,heads):
    lines = [layout(x,w,mode) for x,w in zip(xs,ws)]
    cols = [[0]*9 for _ in range(mode[0])]
    for j,line in enumerate(lines):
        for r,v in line:
            cols[r][j] += v
    goals = list(zip(*heads))
    hits = survivors([c[:6] for c in cols],[g[:6] for g in goals])
    records = []
    for group,g in zip(hits,goals):
        hist = [0]*7
        six,eight,nine = [],[],[]
        for word in sorted(group):
            value = word
            predicted = [0]*9
            for col in cols:
                value,trit = divmod(value,3)
                for j,v in enumerate(col):
                    predicted[j] += (trit if trit<2 else -1)*v
            bad = [i for i in range(6) if predicted[i]%83!=g[i]]
            assert len(bad)<=1
            hist[bad[0] if bad else 6] += 1
            if not bad:
                six.append(word)
            bad += [i for i in range(6,9) if predicted[i]%83!=g[i]]
            if len(bad)<2:
                eight.append([word,bad])
            if not bad:
                nine.append(word)
        digest = sha256(",".join(str(w) for w in sorted(group)).encode("ascii")).hexdigest()
        records.append(dict(hash=digest,hist=hist,six=six,eight=eight,nine=nine))
    return records


def run():
    start = time.perf_counter()
    panels,chart,_,_,_ = load()
    xs,ws,heads = physical(panels,chart)
    report = []
    for k in range(1,27):
        for shape in (["rows","stream","native"] if k==26 else ["rows","stream"]):
            for side in (["left"] if shape=="native" else ["right","left"]):
                for option in ("full","all"):
                    m = (k,shape,side,option)
                    report.append([m,calculate(m,xs,ws,heads)])
        print(k,round(time.perf_counter()-start,2),flush=True)
        data = dict(records=report,seconds=time.perf_counter()-start)
        (OUT/"signed_replay.json").write_text(json.dumps(data)+"\n")


if __name__=="__main__":
    run()
