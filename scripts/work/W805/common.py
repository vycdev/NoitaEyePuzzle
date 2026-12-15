"""Load W785 with its two write destinations redirected into W805."""
import hashlib
from pathlib import Path
import random
import sys
import types
from collections import Counter, defaultdict
from itertools import combinations, groupby

ROOT = Path(__file__).resolve().parents[3]
OLD = ROOT / "scripts/work/W785"
TMP = ROOT / "generated/work_W805"
OUT = ROOT / "results/work/W805"
sys.path.insert(0, str(OLD))
src = OLD / "inputs.py"
code = src.read_text()
assert code.count("work_W785") == code.count("results/work/W785") == 1
code = code.replace("work_W785", "work_W805").replace("results/work/W785", "results/work/W805")
I = sys.modules["inputs"] = types.ModuleType("inputs")
I.__file__ = str(src)
exec(compile(code, str(src), "exec"), I.__dict__)
from inputs import W, V, L, save, digest, NAMES
import experiment as X
import replay
import selection
import endpoints

ARMS = ("interrupted", "uninterrupted", "none")
CELLS = [(lang,law) for lang in ("EN","FI") for law in ("NC50","NC100")]


def stream(*items):
    return random.Random(":".join(map(str,(805,)+items)))


def scan(rows, check=True):
    assert list(map(len,rows)) == L and not any(map(V.has_double,rows))
    hits = X.scan(rows)
    if check:
        replay.check_one(b"".join(map(bytes,rows)), [list(X.metrics(hits)),sorted(map(list,hits))])
    return hits


def sample(lang, law, i, batch="main", length=44):
    rng = stream(batch,lang,law,i)
    tx, ks, retries = W.plaintext(rng,lang,"N")
    eq,neq = X.prepared("N",ks)
    assert all(tx[p][a]==tx[q][b] for p,a,q,b in eq)
    assert all(tx[p][a]!=tx[q][b] for p,a,q,b in neq)
    size = len(W.TEXT[lang][1])
    key = V.make_key(law,size,rng)
    copy = [list(row) for row in tx]
    changed = [list(row) for row in tx]
    panels = rng.sample(range(9),8)
    plants = []
    draws = []
    for p,q in zip(panels[::2],panels[1::2]):
        while True:
            a = rng.randint(50,L[p]-length+1)
            b = rng.randint(50,L[q]-length+1)
            if a!=b:
                break
        seq = list(tx[p][a-1:a-1+length])
        assert len(seq)==length
        copy[q][b-1:b-1+length] = seq
        j = rng.randrange(10,length-10)
        seq[j] = (seq[j]+1+rng.randrange(size-1)) % size
        changed[q][b-1:b-1+length] = seq
        draws.append((p,a,q,b,j))
        if p>q:
            p,a,q,b = q,b,p,a
        plants.append((p,a,q,b,length,j))
    assert sum(x!=y for r,s in zip(copy,changed) for x,y in zip(r,s))==4
    for p,a,q,b,n,j in plants:
        for rows,expected in ((copy,[]),(changed,[j])):
            assert [k for k in range(n) if rows[p][a+k-1]!=rows[q][b+k-1]] == expected
    return (changed,copy,tx),key,plants,draws,retries


def encode(law, key, tx, physical=False):
    rows = [bytes(V.encode(law,key,t,list(W.D),W.D,None)[0]) for t in tx]
    assert I.breakpoints(rows)==W.SPRE
    if physical:
        X.replay(tx,key,rows)
    return rows


def hit_data(rows,hits):
    """For each hit, give the number of enclosing pair spans, and conflicting overlaps."""
    support, veto = {},set()
    by_diag = defaultdict(list)
    for p,a,q,b,n,r in hits:
        x = rows[p][a-1:a-1+n]
        y = rows[q][b-1:b-1+n]
        mapping = dict(zip(x,y))
        assert len(set(x))==len(set(y))==len(set(zip(x,y)))==n-r
        by_diag[p,q,b-a].append((a,a+n,mapping))
        first,last = {},{}
        for j,g in enumerate(x):
            first.setdefault(g,j)
            last[g] = j
        delta = [0]*(n+1)
        for g,start in first.items():
            if start+1<last[g]:
                delta[start+1]+=1
                delta[last[g]]-=1
        depth = 0
        for j in range(n):
            depth += delta[j]
            if 4<=j<n-4:
                edge = p,a+j,q,b+j
                support[edge] = max(support.get(edge,0),depth)
    for (p,q,d),windows in by_diag.items():
        for (u,v,f),(s,t,g) in combinations(windows,2):
            lo,hi = max(u,s),min(v,t)
            if lo>=hi:
                continue
            union = f | g
            inconsistent = any(f[z]!=g[z] for z in f.keys() & g.keys()) or len(set(union.values()))!=len(union)
            # Distinct overlapping maximal hits on one diagonal cannot agree in union.
            assert inconsistent
            if inconsistent:
                veto.update((p,k,q,k+d) for k in range(lo,hi))
    return support, veto


def long_edges(edges,n=8):
    return I.expand(run for run in I.runs(edges) if run[-1]>=n)


def choose(rows,hits):
    support,veto = hit_data(rows,hits)
    plain = long_edges(set(support))
    inside = long_edges({e for e,v in support.items() if v>=2}-veto)
    assert inside<=plain
    return plain,inside


def verify_filter(rows,hits,tx=None):
    """Separate direct sets on either side, all-cover consistency and eight-cell blocks."""
    cover = defaultdict(list)
    qualified = [set(),set()]
    for p,a,q,b,n,r in hits:
        pairs = [(rows[p][a+j-1],rows[q][b+j-1]) for j in range(n)]
        for j in range(n):
            k = p,a+j,q,b+j
            cover[k].append(pairs)
            if min(j,n-1-j)>=4:
                qualified[0].add(k)
                if len(set(pairs[:j]) & set(pairs[j+1:]))>=2:
                    qualified[1].add(k)
    for k,spans in cover.items():
        if len(spans)>1:
            both = set().union(*spans)
            if any(len(set(col))<len(both) for col in zip(*both)):
                qualified[1].discard(k)
    bag = Counter()
    endpoints.merge(hits,rows,tx,bag,4)
    assert bag["cells"]==len(qualified[0])
    if tx:
        assert bag["wrong"]==sum(tx[p][a-1]!=tx[q][b-1] for p,a,q,b in qualified[0])
    def blocks(edges):
        use = set()
        for p,a,q,b in edges:
            block = {(p,a+i,q,b+i) for i in range(8)}
            if block<=edges:
                use.update(block)
        return use
    return tuple(map(blocks,qualified))


def masks(plants,arm):
    if arm=="none":
        return {},set(),set()
    ranges = {(p,q,b-a):(a,a+n) for p,a,q,b,n,j in plants}
    edits = {(p,a+j,q,b+j) for p,a,q,b,n,j in plants} if arm=="interrupted" else set()
    return ranges,edits,I.expand(w[:5] for w in plants)


def score(edges,tx,mask):
    ranges,edits,body = mask
    wrong = {e for e in edges if tx[e[0]][e[1]-1]!=tx[e[2]][e[3]-1]}
    assert wrong & body == edges & edits
    correct = edges & body - edits
    keep = [r for r in I.runs(correct) if r[-1]>=8]
    keep_d = {(p,q,b-a) for p,a,q,b,n in keep}
    side = sum((p,q,b-a) in ranges for p,a,q,b in wrong-body)
    return dict(packets=1, nonempty=int(bool(edges)), pairs=len(edges), wrong=len(wrong),
                error=int(bool(wrong)), clean=int(bool(edges) and not wrong),
                useful=int(bool(keep)), safe_useful=int(bool(keep) and not wrong),
                useful_copies=len(keep_d), correct_in=len(correct),
                edits=len(wrong & edits), side=side, other=len(wrong-body)-side,
                edit_packets=int(bool(wrong & edits)), side_packets=int(bool(side)),
                other_packets=int(len(wrong-body)>side))


def check_score(edges,tx,plants,arm):
    # Compare every output run by slicing its two texts. Independently search
    # every planted start for an unbroken block of eight literal equalities.
    total = wrong = 0
    for p,a,q,b,n in I.runs(edges):
        assert n>=8
        total += n
        wrong += sum(x!=y for x,y in zip(tx[p][a-1:a+n-1],tx[q][b-1:b+n-1]))
    useful = 0
    if arm!="none":
        for p,a,q,b,n,j in plants:
            flags = bytes((p,a+i,q,b+i) in edges and tx[p][a+i-1]==tx[q][b+i-1] for i in range(n))
            useful += b'\1'*8 in flags
    return total,wrong,useful


def holes(rows,hits,sets,tx=None):
    sites = selection.lags(rows)
    assert sites==selection.alternate(rows)
    bag = Counter(packets=1,any=int(bool(sites)),events=len(sites))
    if not sites:
        return bag,[]
    groups = {"hit":I.expand(w[:5] for w in hits), **sets}
    detail = []
    for p,a,q,b in sorted(sites):
        rec = {"at":[p,a,q,b]}
        left = {(p,a+j,q,b+j) for j in range(-29,0)}
        right = {(p,a+j,q,b+j) for j in range(1,6)}
        if tx:
            good = all(tx[u][s-1]==tx[v][t-1] for u,s,v,t in left|right)
            rec["true_flanks"] = good
            if good:
                assert tx[p][a-1]!=tx[q][b-1]
                bag["true"]+=1
        for name,edges in groups.items():
            if any((u,v,t-s)==(p,q,b-a) for u,s,v,t in edges):
                bag[name+"_diag"]+=1
                if tx and good:
                    bag[name+"_true"]+=1
                if (p,a,q,b) in edges:
                    bag[name+"_center"]+=1
                if left|right<=edges:
                    bag[name+"_full"]+=1
                if left & edges and right & edges:
                    bag[name+"_both"]+=1
            rec[name] = [len(left & edges),int((p,a,q,b) in edges),len(right & edges)]
        detail.append(rec)
    for k in groups:
        bag[k+"_packets"]=int(bool(bag[k+"_diag"]))
    return bag,detail
