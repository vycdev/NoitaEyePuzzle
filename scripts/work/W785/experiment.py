"""Fixed W785 reference + independent checks, then score the eyes."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from ctypes import CDLL, POINTER, c_char_p, c_int
from functools import lru_cache
import itertools as it
import json
import sys
import time

from inputs import (A, CELLS, E, L, NAMES, OUT, ROOT, SOURCES, TMP, V, W, audit, breakpoints,
                    check_inputs, constraints, digest, preflight, rng_for, save)

native = CDLL(str(TMP / "scan.dylib")).scan
native.argtypes = [c_char_p, POINTER(c_int), c_int, c_int, POINTER(c_int), c_int]
native.restype = c_int
CAP = 500000  # upper bound checked from the number of eligible start pairs
buf = (c_int * (6*CAP))()


def scan(rows, exhaustive=False):
    sizes = list(map(len,rows))
    # No more than one maximal hit per eligible pair of starts.
    assert sum(max(0,n-24)*max(0,m-24) for n,m in it.combinations(sizes,2)) < 500000
    data = b"".join(map(bytes,rows))
    n = native(data, (c_int * len(rows))(*sizes),len(rows),int(exhaustive),buf,CAP)
    return [tuple(buf[i:i+6]) for i in range(0,n*6,6)]


def metrics(hits):
    groups = defaultdict(list)
    for p,a,q,b,n,reps in hits:
        groups[p,q,b-a].append((a,a+n))
    overlap = peak = 0
    for intervals in groups.values():
        overlap += any(min(v,y)-max(u,x)>=12 for (u,v),(x,y) in it.combinations(intervals,2))
        peak = max(peak, max(sum(s<=x<t for s,t in intervals) for x,_ in intervals))
    return len(groups),overlap,peak


def direct(hits):
    # Literal sets of aligned cell pairs, independent of interval arithmetic.
    bycell = defaultdict(set)
    diags = set()
    for i,(p,a,q,b,n,_) in enumerate(hits):
        diags.add((p,q,b-a))
        for t in range(n):
            bycell[p,a+t,q,b+t].add(i)
    shared = Counter(pair for ids in bycell.values() for pair in it.combinations(sorted(ids),2))
    collisions = set()
    for (i,j),n in shared.items():
        if n>=12:
            p,a,q,b,_,_ = hits[i]
            collisions.add((p,q,b-a))
    return len(diags), len(collisions), max(map(len,bycell.values()), default=0)


def controls():
    seq = list(range(22)) + [0,1,2]
    pair = [x+30 for x in seq]
    examples = [
        ([seq, [82]+pair], [(0,1,1,2,25,3)]),
        ([seq, [82]+seq], []),
        ([seq, pair], []),
        ([seq[:-1], [82]+pair[:-1]], []),
        ([seq, [82]+pair[:-1]+[53]], []),
        ([seq[:-1]+[25], [82]+pair[:-1]+[55]], []),
        ([seq+[25], [82]+pair+[55]], [(0,1,1,2,26,3)]),
        ([[82]+seq, pair], [(0,2,1,1,25,3)])]
    for rows,hits in examples:
        assert scan(rows) == scan(rows, True) == hits
    for k in (11,12,13):
        hits = [(0,a,1,a+1,25,3) for a in (1,26-k)]
        assert metrics(hits) == direct(hits) == (1,int(k>=12),2)
    assert metrics([]) == direct([]) == (0,0,0)
    rng = rng_for("small")
    for _ in range(500):
        rows = [[rng.randrange(83) for _ in range(rng.randint(25,70))] for j in range(3)]
        src = rows[0]
        rows[1] = [3,6] + [(x+7)%83 for x in src]
        for j in range(3):
            rows[1][rng.randrange(2,len(src)+2)] = rng.randrange(83)
        hits = scan(rows)
        assert hits == scan(rows,True) and metrics(hits) == direct(hits)
    return dict(examples=len(examples), overlap_checks=4, random_small=500)


def replay(texts, key, rows):
    # Locate the card at the read position by tracking each card's slot.
    # Invert W767's gather permutation to update the positions of cards.
    moves = []
    for x,u in enumerate(key["Ulist"]):
        inv = [None]*83
        for to,old in enumerate(u):
            inv[old] = to
        assert sorted(inv) == list(range(83))
        assert key["slots"][x] not in {u[r] for r in key["slots"]}
        moves.append(inv)
    for tx,row in zip(texts,rows):
        pos = [W.D.index(g) for g in range(83)]
        for x,y in zip(tx,row):
            assert pos.index(key["slots"][x]) == y
            pos = [moves[x][s] for s in pos]


@lru_cache(maxsize=None)
def prepared(source, ks):
    eq,neq = constraints(source,ks)
    return tuple([(p,a-1,q,b-1) for p,a,q,b in edges] for edges in (eq,neq))


def sample(cell,rng,verify=False):
    if cell=="N3":
        packet = W.n3_packet(rng)
        rows = [r[1:] for r in packet]
        for p,q,hi in ((0,1,49),(6,8,31)):
            assert all((packet[p][c]==packet[q][c])==(E[p][c]==E[q][c]) for c in range(1,hi+1))
        tx,ks,fails = [],(),0
    else:
        source,law,lang = cell.split("-")
        W.ATLAS = SOURCES[source]
        tx,ks,fails = W.plaintext(rng,lang,"P" if source!="N" else "N")
        eq,neq = prepared(source,ks)
        assert all(tx[p][a]==tx[q][b] for p,a,q,b in eq)
        assert all(tx[p][a]!=tx[q][b] for p,a,q,b in neq)
        key = V.make_key(law,len(W.TEXT[lang][1]),rng)
        rows = [V.encode(law,key,t,list(W.D),W.D,None)[0] for t in tx]
        if verify:
            replay(tx,key,rows)
    assert list(map(len,rows)) == L and not any(map(V.has_double,rows))
    assert breakpoints(rows) == W.SPRE
    return rows,tx,ks,fails


def generate(cell, part, n, checks, dest):
    rng = rng_for(cell,part)
    redraw = 0
    records = []
    dist = Counter()
    for i in range(n):
        verify = i < checks
        rows,tx,ks,fails = sample(cell,rng,verify)
        hits = scan(rows)
        s = metrics(hits)
        if verify:
            assert hits == scan(rows,True)
            assert s == direct(hits)
        dest.write(b"".join(map(bytes,rows)))
        dest.write(b"".join(map(bytes,tx)))
        redraw += fails
        dist[ks] += 1
        records.append([s,hits,ks])
    return records,redraw,dist


def savebulk(cell, parts):
    path = TMP / (cell+".bin")
    record = TMP / (cell+".json")
    t0 = time.perf_counter()
    meta = {}
    data = {}
    with path.open("wb") as f:
        for part,n,checks in parts:
            records, redraws, dist = generate(cell,part,n,checks,f)
            meta[part] = dict(n=n, exhaustive=checks, panel_retries=redraws, edit_settings=len(dist))
            data[part] = records
    record.write_text(json.dumps(data,separators=(",",":"))+"\n")
    meta["files"] = {p.name: [p.stat().st_size,digest(p)] for p in (path,record)}
    meta["seconds"] = round(time.perf_counter()-t0,3)
    print(cell,meta["seconds"],flush=True)
    return meta


def groups(cells=CELLS):
    return {cell:json.loads((TMP / (cell+".json")).read_text()) for cell in cells}


def score(ref,obs):
    counts = [[bisect_right(r,x),len(r)-bisect_left(r,x)] for r,x in zip(ref,obs)]
    ps = [min(1, 2*(1+min(c))/(len(r)+1)) for c,r in zip(counts,ref)]
    adj = min(1,len(ref)*min(ps))
    return dict(tails=counts,p=ps,adjusted=adj,reject=adj<=.01)


def summary(dataset):
    refs,summary = {},{}
    for cell,g in dataset.items():
        assert len(g["ref"]) == 2000 and len(g["check"]) == 300
        ref = [sorted(col) for col in zip(*(row[0] for row in g["ref"]))]
        refs[cell] = ref
        counts = {other:sum(score(ref,r[0])["reject"] for r in group["check"])
                  for other,group in dataset.items()}
        summary[cell] = dict(hist=[dict(Counter(col)) for col in ref], reject_checks=counts,
                             valid=counts[cell]<=6)
    return refs,summary


def eye():
    rows = [r[1:] for r in E]
    hits = scan(rows)
    assert hits == scan(rows,True)
    obs = metrics(hits)
    assert obs == direct(hits)
    rng = rng_for("invariance")
    baseline = audit(E)
    for k in range(16):
        if k<8:
            packet = W.relabelled(rng)
        else:
            deck = rng.sample(W.D[:74],74)+W.D[74:]
            assert deck[74:] == [r[0] for r in E] and sorted(deck) == list(range(83))
            # The fixed observations use no deck. Also apply the new head to every read card.
            perm = {g:h for g,h in zip(W.D,deck)}
            packet = [[r[0]]+[perm[x] for x in r[1:]] for r in E]
            assert scan([r[1:] for r in E]) == hits
        assert scan([r[1:] for r in packet]) == hits
        check = audit(packet)
        for tag in baseline:
            for a,b in zip(baseline[tag]["runs"],check[tag]["runs"]):
                positions = lambda d: [[x[:2],y[:2]] for x,y in d["conflicts"]]
                assert positions(a) == positions(b)
    return dict(counts=obs,hits=hits,relabels=8,heads=8)


def compare():
    refs,summary_table = summary(groups())
    save("controls.json",summary_table)
    eye_data = eye()
    tests = {cell:score(ref,eye_data["counts"]) for cell,ref in refs.items()}
    failed = {s:all(summary_table[c]["valid"] and tests[c]["reject"] for c in CELLS if c.startswith(s+"-"))
              for s in ("P","R","N")}
    power = {c:summary_table[c]["reject_checks"]["N"+c[1:]] for c in CELLS if c.startswith("R-")}
    verdict = "NOTHING" if failed["R"] and min(power.values())>=240 else "UNCLEAR"
    save("decision.json",dict(eye=eye_data,tests=tests,checked_rejection=failed,
                              R_rejects_N=power,verdict=verdict))
    print(eye_data)
    for c in CELLS:
        print(c,tests[c]["tails"],tests[c]["adjusted"],summary_table[c]["reject_checks"][c])
    print(failed,power,verdict)


if __name__=="__main__":
    start = time.perf_counter()
    check_inputs()
    preflight()
    if sys.argv[1]=="generate":
        meta = {"small":controls()}
        meta["cells"] = {c:savebulk(c,[("ref",2000,50),("check",300,0)]) for c in CELLS}
        meta["seconds"] = round(time.perf_counter()-start,3)
        save("manifest.json",meta)
    elif sys.argv[1]=="compare":
        compare()
    else:
        raise ValueError(sys.argv)
    print("seconds",time.perf_counter()-start)
