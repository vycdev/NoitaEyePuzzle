"""Signed-column check, byte-packed F83 vectors. Cover any five by one of three quartets."""
import hashlib
import itertools
import json
import time

from screen import OUT, load
from subsets import columns, modes

UNIT = sum(1<<(8*i) for i in range(6))
MARK = UNIT*128
SHIFT = UNIT*45
MASKS = [255*257<<(16*i) for i in range(3)]


def pack(values):
    return int.from_bytes(bytes(v%83 for v in values),"little")


def add(a,b):
    # Per byte 0 <= t <= 164. t+45 sets the high bit exactly for t >= 83.
    t = a+b
    return t-(((t+SHIFT)&MARK)>>7)*83


def sums(cols,initial,scale):
    table = [pack(initial)]
    for col in cols:
        plus,minus = pack(scale*v for v in col),pack(-scale*v for v in col)
        new = [add(t,plus) for t in table]
        new.extend(add(t,minus) for t in table)
        table.extend(new)
    return table


def digest(words):
    return hashlib.sha256(",".join(map(str,sorted(words))).encode()).hexdigest()


def search(cols,target):
    # Table of left sums. For each right assignment compute target - right.
    h = len(cols)//2
    left = sums(cols[:h],[0]*6,1)
    right = sums(cols[h:],[0]*6,-1)
    hits = [set(),set()]
    for omit in MASKS:
        keep = (255*UNIT)^omit
        low = omit & -omit
        high = low<<8
        lookup = {}
        for u,a in enumerate(left):
            key = a & keep
            prev = lookup.get(key)
            if prev is None:
                lookup[key] = u
            elif type(prev) is int:
                lookup[key] = [prev,u]
            else:
                prev.append(u)
        for out,goal in zip(hits,target):
            dest = pack(goal)
            for v,b in enumerate(right):
                need = add(b,dest)
                match = lookup.get(need & keep)
                if match is None:
                    continue
                for u in (match,) if type(match) is int else match:
                    diff = left[u]^need
                    if not (diff & (255*low)) or not (diff & (255*high)):
                        if u or v:
                            out.add(u+len(left)*v)
        del lookup
    return hits


def signs(word,k):
    return [(0,1,-1)[word//(3**r)%3] for r in range(k)]


def raw(word,k,x,c):
    s = signs(word,k)
    return sum(v*s[r] for v,r in zip(x,c) if r>=0)%83


def collect(k,xs,cc,goals):
    # First six only. Verify each found word directly against individual ranks.
    cols = [[sum(x[i] for i,r in enumerate(c) if r==j)%83
             for x,c in zip(xs[:6],cc[:6])] for j in range(k)]
    sets = search(cols,[g[:6] for g in goals])
    records = []
    for found,g in zip(sets,goals):
        hist = [0]*7
        six,eight,nine = [],[],[]
        for word in sorted(found):
            bad = [i for i in range(6) if raw(word,k,xs[i],cc[i])!=g[i]]
            assert len(bad)<=1
            if not bad:
                six.append(word)
            hist[bad[0] if bad else 6] += 1
            bad.extend(i for i in range(6,9) if raw(word,k,xs[i],cc[i])!=g[i])
            if len(bad)<=1:
                eight.append([word,bad])
            if not bad:
                nine.append(word)
        records.append(dict(hash=digest(found),hist=hist,six=six,eight=eight,nine=nine))
    return records


def plants():
    for a,b in itertools.product(range(83),repeat=2):
        assert add(a*UNIT,b*UNIT)==(a+b)%83*UNIT
    for k in range(1,9):
        mode = (k,"rows","right","all")
        ws = [[26,26,t] for t in (3,15,12,16,19,24,7,10,9)]
        cc = [columns(w,mode) for w in ws]
        xs = [[(i*i+17*i+31*p+2)%83 for i in range(len(c))] for p,c in enumerate(cc)]
        brute = [tuple(raw(w,k,x,c) for x,c in zip(xs,cc)) for w in range(3**k)]
        plant = (3**k-1)//2+int(k>1)
        for errors in ([],[0],[1],[2],[3],[4],[5],[8],[1,7],[0,2]):
            g = [(v+(i in errors))%83 for i,v in enumerate(brute[plant])]
            ref = [w for w,row in enumerate(brute) if w and sum(
                a==b for a,b in zip(row[:6],g[:6]))>=5]
            rec = collect(k,xs,cc,[g])[0]
            assert rec["hash"]==digest(ref)
            assert (plant in rec["nine"])==(not errors)
            assert (plant in [w for w,b in rec["eight"]])==(len(errors)<=1)
    # Force collisions on the indexed half, including duplicate zero sums.
    assert search([[0]*6]*6,[[0]*6])[0]==set(range(1,729))


def run():
    start = time.perf_counter()
    plants()
    mid = time.perf_counter()
    print("plants pass",mid-start,flush=True)
    _,_,xs,ws,heads = load()
    report = []
    for m in modes():
        cc = [columns(w,m) for w in ws]
        rec = collect(m[0],xs,cc,list(zip(*heads)))
        report.append([m,rec])
        if len(report)%8==0 or len(report)==210:
            print(m,len(report),round(time.perf_counter()-mid,2),flush=True)
            data = dict(records=report,validation_seconds=mid-start,seconds=time.perf_counter()-mid)
            (OUT/"signed.json").write_text(json.dumps(data)+"\n")


if __name__=="__main__":
    run()
