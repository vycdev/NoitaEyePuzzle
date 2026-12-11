"""Independent row-weave replay and orientation-specific menu."""
import csv
import json
import sys
from collections import Counter, defaultdict
from itertools import permutations, product, accumulate
from pathlib import Path
from time import perf_counter
sys.path.insert(0, str(Path("scripts").resolve()))
from corpus import triangles, NAMES

OUT = Path("results/work/W462")
P = list(permutations(range(5)))
V = list(permutations(range(3)))
G = list(product(P,V))
index = {x:i for i,x in enumerate(G)}


def act(g, x):
    p, v = g
    a, r = divmod(x,25)
    t = (a, r//5, r%5)
    i,j,k = v
    return (5*p[t[i]] + p[t[j]])*5 + p[t[k]]


A = [[act(g,x) for x in range(125)] for g in G]


def load():
    panels = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    result = {}
    for name in NAMES:
        m = panels[name]
        weave = triangles(m["rows"])
        assert weave == m["trigrams"]
        result[name] = [(int(t["type"]=="down"),t["value"]) for t in weave]
    return result


def code(i,j):
    def s(seq):
        return "".join(map(str,seq))
    return "/".join([s(G[i][0]),s(x+1 for x in G[i][1]),s(x+1 for x in G[j][1])])


def replay(data):
    with open(OUT/"prefix.csv") as f:
        pref = list(csv.DictReader(f))
    bins = [defaultdict(list) for _ in pref]
    common = [(i,j) for i in range(720) for j in range(720) if i//6==j//6]
    lookup = {code(i,j):(i,j) for i,j in common}
    for key, (i,j) in lookup.items():
        seq = [A[(i,j)[s]][x] for s,x in data["east1"]]
        for b,v in zip(bins,accumulate(seq,max)):
            b[v].append(key)
    for r,b in zip(pref,bins):
        a,c = sorted(b)[:2]
        assert [int(r[k]) for k in ("minimum","ties","second","at_most_82")] == [
            a,len(b[a]),c,sum(len(b[v]) for v in b if v<83)]
        if r["winners"] != "*":
            assert r["winners"].split() == b[a]
    for file, n in [("orders.csv",72),("rivals.csv",40)]:
        with open(OUT/file) as f:
            rows = list(csv.DictReader(f))
        assert len(rows)==n
        for r in rows:
            h = lookup[r["chart"]]
            start = int(r["frame"]=="body")
            counts = [Counter(),Counter()]
            equal = []
            for name, panel in data.items():
                if r["panel"] not in (name,"all"):
                    continue
                seq = []
                for side,x in panel[start:]:
                    v = A[h[side]][x]
                    counts[side][v] += 1
                    seq.append(v)
                equal += [f"{name}.{k}" for k,(x,y) in enumerate(zip(seq,seq[1:]),start) if x==y]
            assert equal == r["left_indices"].split()
            u,d = counts
            m,t = sum(u.values()),sum(d.values())
            vals = sorted(u+d)
            gaps = [x for x in range(vals[0],vals[-1]+1) if x not in vals]
            assert gaps == list(map(int,r["missing"].split()))
            for k,c in zip(("up_mask","down_mask"),counts):
                assert set(c)=={x for x in range(125) if (int(r[k],16)>>x)&1}
            expected = dict(n=m+t,up_n=m,down_n=t,up=len(u),down=len(d),
                overlap=len(u)+len(d)-len(vals),size=len(vals),low=vals[0],high=vals[-1],
                holes=len(gaps),doubles=len(equal),tv_den=2*m*t,
                tv_num=2*(m*t-sum(min(u[x]*t,d[x]*m) for x in vals)))
            assert all(int(r[k])==v for k,v in expected.items())


def inverse(p):
    return tuple(p.index(k) for k in range(len(p)))


def relative(i,j):
    # Transport outputs through the inverse up map.
    pi,vi = G[i]
    pj,vj = G[j]
    q = inverse(pi)
    return index[tuple(q[x] for x in pj),tuple(vj[x] for x in inverse(vi))]


def extend(data,start):
    S = [set(),set()]
    edges = Counter()
    for panel in data.values():
        for side,x in panel[start:]:
            S[side].add(x)
        for (s,x),(t,y) in zip(panel[start:],panel[start+1:]):
            if s==t:
                assert x!=y
            else:
                edges[(y,x) if s else (x,y)] += 1
    U,D = S
    masks = [[sum(1<<a[x] for x in support) for a in A] for support in S]
    # The matching of observed types across orientations completely specifies
    # the equality partition. Count doubles using the original edge weights.
    sig = [tuple((a[y],y) for y in sorted(D) if a[y] in U) for a in A]
    doubles = [sum(edges[e] for e in part) for part in sig]
    # Independent collision test by output label at each distinct edge.
    e = list(edges)
    left = [sum(1 << (k*125+a[x]) for k,(x,y) in enumerate(e)) for a in A]
    right = [sum(1 << (k*125+a[y]) for k,(x,y) in enumerate(e)) for a in A]
    out = {}
    for shared in (True,False):
        count,intervals,sizes = Counter(), Counter(), Counter()
        parts = defaultdict(set)
        for i,mu in enumerate(masks[0]):
            for j,md in enumerate(masks[1]):
                if shared and i//6!=j//6:
                    continue
                h = relative(i,j)
                mask = mu|md
                hi,lo = mask.bit_length()-1,(mask&-mask).bit_length()-1
                n = len(U)+len(D)-len(sig[h])
                assert bin(mask).count("1")==n
                clean = doubles[h]==0
                assert clean == (left[i]&right[j]==0)
                sizes[n] += 1
                flags = ["all"]
                if n==83:
                    flags.append("83")
                if hi-lo+1==n:
                    flags.append("interval")
                    intervals[f"{lo}-{hi}"] += 1
                    if lo==0 and hi in (82,84):
                        flags.append(f"0-{hi}")
                for key in flags:
                    count[key] += 1
                    parts[key].add(sig[h])
                    if clean:
                        count[key+" clean"] += 1
                        parts[key+" clean"].add(sig[h])
        assert count["all"] == (4320 if shared else 518400)
        out["shared" if shared else "independent"] = dict(
            charts=count, partitions={k:len(v) for k,v in parts.items()},
            intervals=intervals, sizes=sizes)
    i,j = index[(0,1,4,3,2),(2,1,0)], index[(0,3,2,1,4),(2,1,0)]
    if not start:
        assert masks[0][i]|masks[1][j]==(1<<125)-1 and len(sig[relative(i,j)])==41
    return out


if __name__=="__main__":
    start = perf_counter()
    data = load()
    replay(data)
    obj = {name:extend(data,k) for k,name in enumerate(("raw","body"))}
    (OUT/"extended.json").write_text(json.dumps(obj,indent=2,sort_keys=True)+"\n")
    for frame,menus in obj.items():
        for menu,r in menus.items():
            print(frame,menu,r["charts"],r["partitions"],r["intervals"])
    print("seconds",perf_counter()-start)
