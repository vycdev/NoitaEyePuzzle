"""Exact previous-distance buckets and independent diagonal replay."""
import hashlib
import random
import subprocess
import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "results/work/W471"
TMP = ROOT / "generated/work_W471"
sys.path.insert(0, str(HERE.parent / "W346"))
from controls import load_corpus, PANELS


def rng(arm, case):
    return random.Random(int.from_bytes(hashlib.sha256(
        f"W471|{arm}|{case}".encode()).digest(), "big"))


def draw(rows, arm, case, fixed=24):
    r = rng(arm, case)
    packet = []
    for row in rows:
        while True:
            tail = list(row[fixed:])
            r.shuffle(tail)
            x = row[:fixed] + tuple(tail)
            if all(a != b for a,b in zip(x,x[1:])):
                break
        assert Counter(x)==Counter(row) and x[:fixed]==row[:fixed]
        packet.append(x)
    return tuple(packet)


def cuts(rows):
    return {(i,j):next((k for k,(a,b) in enumerate(zip(rows[i],rows[j])) if a!=b),
                       min(len(rows[i]),len(rows[j])))
            for i,j in combinations(range(len(rows)),2)}


def prev(row):
    seen = {}
    out = []
    for p,x in enumerate(row):
        out.append(p-seen.get(x,p))
        seen[x]=p
    return out


def matches(rows,w):
    # A matched seed can be extended left precisely when the two preceding
    # symbols make their next appearance at equal offsets (including absent).
    buckets = defaultdict(list)
    backward = [prev(row) for row in rows]
    forward = [prev(row[::-1])[::-1] for row in rows]
    limits = cuts(rows)
    raw,split = [],[]
    for j,b in enumerate(backward):
        for t in range(len(b)-w+1):
            code = bytes(v if v<=k else 0 for k,v in enumerate(b[t:t+w]))
            group = buckets[code]
            for i,s in group:
                a = backward[i]
                length = w
                while s+length<len(a) and t+length<len(b):
                    x,y = a[s+length],b[t+length]
                    if x!=y and (0<x<=length or 0<y<=length):
                        break
                    length+=1
                hit=(i,s,j,t,length)
                x = forward[i][s-1] if s else 0
                y = forward[j][t-1] if t else 0
                blocked = x!=y and (0<x<=length or 0<y<=length)
                if blocked or not min(s,t):
                    raw.append(hit)
                if i!=j:
                    c=limits[i,j]
                    if min(s,t)==c or (min(s,t)>c and blocked):
                        split.append(hit)
            group.append((j,t))
    return sorted(raw),sorted(split)


class Replay:
    def __init__(self):
        self.p=subprocess.Popen([TMP/"maps"],stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE,text=True)

    def check(self,rows,w=30):
        assert all(0<=x<128 for row in rows for x in row) and max(map(len,rows))<256
        print(w,len(rows),*(v for row in rows for v in (len(row),*row)),
              file=self.p.stdin,flush=True)
        ans=matches(rows,w)
        groups=self.p.stdout.readline().split("-1 ")
        assert len(groups)==3 and groups[-1]=="\n"
        for group,expected in zip(groups[:2],ans):
            vals=list(map(int,group.split()))
            got=sorted(zip(*[iter(vals)]*5))
            assert len(vals)==5*len(expected) and got==expected,(got,expected)
        return ans

    def close(self):
        self.p.stdin.close()
        assert self.p.wait()==0


def brute(rows,w):
    def ok(a,b):
        return all((a[p]==a[q])==(b[p]==b[q]) for p,q in combinations(range(len(a)),2))
    ans=[],[]
    for (i,s),(j,t) in combinations([(i,s) for i,a in enumerate(rows)
                                     for s in range(len(a))],2):
        a,b=rows[i],rows[j]
        for n in range(w,min(len(a)-s,len(b)-t)+1):
            if not ok(a[s:s+n],b[t:t+n]):
                break
            if s+n<len(a) and t+n<len(b) and ok(a[s:s+n+1],b[t:t+n+1]):
                continue
            for k,c in enumerate([0,cuts(rows).get((i,j),999)]):
                if min(s,t)>=c and (min(s,t)==c or not ok(a[s-1:s+n],b[t-1:t+n])):
                    ans[k].append((i,s,j,t,n))
    return ans


def qualify(rep):
    words=[bits for n in range(1,6) for bits in product(range(2),repeat=n)]
    for pair in product(words,repeat=2):
        assert rep.check(pair,1)==brute(pair,1)
    for k in range(100):
        r=rng("plant",k)
        x=tuple(r.randrange(15) for _ in range(30))
        y=tuple(t+50 for t in x)
        assert rep.check((x,y))==([(0,0,1,0,30)],)*2
        assert rep.check((x[:-1],y[:-1]))==([],[])
        assert (0,1,1,1,30) in rep.check(((x[2],)+x+(x[4],),(99,)+y+(98,)))[0]
    assert rep.check((tuple(range(31)),))[0]==[(0,0,0,1,30)]
    assert rep.check((tuple(range(29)),)*3)==([],[])
    assert rep.check((tuple(range(75))*2,tuple(range(75))*2),150)==([(0,0,1,0,150)],[])
    return dict(binary_pairs=len(words)**2,plants=100,overlap=True,boundary=True,width150=True)
