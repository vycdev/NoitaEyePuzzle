"""Public inputs, W773 source adapters and deterministic checks. Run with python3 -B."""
import csv
import hashlib
import itertools as it
import json
import os
from pathlib import Path
import random
import re
import sys
import unicodedata
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[3]
TMP = ROOT / "generated/work_W785"
OUT = ROOT / "results/work/W785"
SRC = TMP / "src"
SRC.mkdir(exist_ok=True, parents=True)
OUT.mkdir(exist_ok=True, parents=True)
FILES = dict(zip(("messages.json", "trigrams.csv", "deck.json", "ATLAS.json", "TIES.json",
                  "kal_en.txt", "kal_fi.txt"), (
    "data/derived/messages.json", "data/derived/trigrams.csv", "results/work/W671/deck.json",
    "results/eye_passage_context_atlas_20261029/ATLAS.json",
    "results/schedprice_2027_20261128/TIES.json",
    "data/reference_texts/kalevala_english_pg5186.txt",
    "data/reference_texts/kalevala_finnish_pg7000.txt")))
for n in ("679", "721", "758F", "766", "767", "773"):
    filename = "w679.py" if n == "679" else f"w{n.lower()}lib.py"
    FILES[filename] = f"scripts/work/W{n}/{filename}"
# Isolate historical modules expecting flat files. W758F makes an output directory on import.
# W767 needs only decks() from W721. Its unused matrix routines require NumPy.
for name, path in FILES.items():
    dest = SRC / name
    if name.endswith(".py"):
        data = (ROOT / path).read_bytes()
        if name == "w721lib.py":
            data = data.split(b"# --------", 2)[0] + b"\n" + data[data.index(b"def shuffle("):data.index(b"def random_head_decks(")]
            data = data.replace(b"import numpy as np", b"")
        if not dest.exists() or dest.read_bytes() != data:
            dest.write_bytes(data)
    elif not dest.exists():
        dest.symlink_to(ROOT / path)

os.environ["W773_SRC"] = str(SRC)
sys.path.insert(0, str(SRC))
import w773lib as W
import w767lib as V

T = json.loads((SRC / "TIES.json").read_text())
NAMES = W.NAMES
A = W.ATLAS
P = sorted((p, a, q, b, n) for _, p, a, q, b, n in A)
R = sorted((p, a+1, q, b+1, n) for p, a, q, b, n in T["trim_windows"])
RE = {(p, a+1, q, b+1) for (p, a), (q, b) in T["trim_edges"]}
E = W.EYES
L = [len(row)-1 for row in E]
SOURCES = {"P": A, "R": [(None, *edge, 1) for edge in sorted(RE)], "N": []}
CELLS = [f"{s}-{law}-{lang}" for law in ("NC50", "NC100") for lang in ("EN", "FI")
         for s in ("P", "R", "N")] + ["N3"]


def rng_for(*parts):
    return random.Random(":".join(map(str, (785,) + parts)))


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=1, sort_keys=True) + "\n")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def expand(wins):
    return {(p, a+i, q, b+i) for p, a, q, b, n in wins for i in range(n)}


def breakpoints(rows):
    return {(p, q): next((i for i, (x, y) in enumerate(zip(rows[p], rows[q])) if x != y),
                         min(len(rows[p]), len(rows[q])))
            for p, q in it.combinations(range(9), 2)}


def check_inputs():
    rows = [[] for _ in range(9)]
    with (SRC / "trigrams.csv").open() as f:
        for record in csv.DictReader(f):
            r = rows[W.KEYS.index(record["message"])]
            assert len(r) == int(record["index"])
            val = int(record["digits_base5"], 5)
            assert val == int(record["value"])
            r.append(val)
    assert rows == E and sum(L) == 1027
    d = json.loads((SRC / "deck.json").read_text())
    deck = list(range(83))
    for k in range(1, 84):
        s = 234899046 * pow(16807, k, 2147483647) % 2147483647
        i = 83-k
        j = (2*i*s + 2147483647)//(2*2147483647)
        if k <= 82:
            assert d["raw_draws"][k-1] == s and d["j"][k-1] == j
        deck[i], deck[j] = deck[j], deck[i]
        if k == 9:
            assert deck == V.G["D9"] and s == 1465118639
        if k >= 82:
            assert deck == W.D == d["deck"]
            assert s == {82: 278659395, 83: 1914101305}[k]
    assert [r[0] for r in rows] == deck[74:] == d["c0_by_id"]
    assert all(r[1:3] == [66, 5] for r in rows)
    assert W.SPRE == breakpoints([r[1:] for r in rows]) == {(p,q):s for p,q,s in T["opening_pairs"]}
    assert sorted(set(W.SPRE.values())) == [2,5,9,20,24]
    assert len(P) == len(R) == 18
    assert P == sorted((p,a+1,q,b+1,n) for p,a,q,b,n in T["original_windows"])
    assert len(RE) == len(T["trim_edges"]) == 246 and expand(R) == RE and RE <= expand(P)
    for p,a,q,b,n in P + R:
        assert 0 <= p < q < 9 and a != b and a >= 1 and b >= 1 and a+n-1 <= L[p] and b+n-1 <= L[q]
    for lang in ("EN", "FI"):
        t, alphabet = W.TEXT[lang]
        raw = (SRC / f"kal_{lang.lower()}.txt").read_text(encoding="utf-8", errors="replace")
        s = re.sub(f"[^{alphabet[:-1]}]+", " ", unicodedata.normalize("NFC", raw).upper()).strip()
        assert s == "".join(map(alphabet.__getitem__, t))
    return dict(lengths=L, D=deck, text_lengths={k:len(v[0]) for k,v in W.TEXT.items()},
                inputs={v:digest(ROOT / v) for v in FILES.values()})


def runs(edges):
    groups = defaultdict(list)
    for p,a,q,b in edges:
        groups[p,q,b-a].append(a)
    for (p,q,d), cells in sorted(groups.items()):
        for _, seq in it.groupby(enumerate(sorted(cells)), lambda pair:pair[1]-pair[0]):
            a = [v for i,v in seq]
            yield p,a[0],q,a[0]+d,len(a)


def conflicts(rows, run):
    p,a,q,b,n = run
    pairs = list(zip(rows[p][a:a+n], rows[q][b:b+n]))
    assert len(pairs) == n
    f, g = defaultdict(list), defaultdict(list)
    bad = []
    for i, (x,y) in enumerate(pairs):
        for j in f[x]:
            if pairs[j][1] != y:
                bad.append((j,i))
        for j in g[y]:
            if pairs[j][0] != x:
                bad.append((j,i))
        f[x].append(i)
        g[y].append(i)
    # Independent exhaustive pairwise equality relation.
    assert sorted(bad) == [(i,j) for i,j in it.combinations(range(n),2)
                           if (rows[p][a+i] == rows[p][a+j]) != (rows[q][b+i] == rows[q][b+j])]
    assert (not bad) == W.iso(*zip(*pairs))
    return [[[a+k,b+k,*pairs[k]] for k in ij] for ij in sorted(bad)]


def audit(rows):
    out = {}
    for key,wins in (("P",P),("R",R)):
        assert all(not conflicts(rows,w) for w in wins)
        ed = expand(wins)
        unions = list(runs(ed))
        assert expand(unions) == ed
        result = []
        for p,a,q,b,n in unions:
            ids = [name for name,x,u,y,v,length in A if (p,q,b-a) == (x,y,v-u)
                   and u < a+n and a < u+length]
            result.append(dict(p=NAMES[p], q=NAMES[q], offset=b-a, first=[a,b], last=[a+n-1,b+n-1],
                               n=n, original_cover=ids, conflicts=conflicts(rows,(p,a,q,b,n))))
        out[key] = dict(cells=len(ed), windows=len(wins), runs=result)
    return out


def constraints(source, ks):
    eq = {(p,a,q,b) for _,p,u,q,v,n in SOURCES[source] for a,b in zip(range(u,u+n),range(v,v+n))}
    neq = {(p,s+1,q,s+1) for (p,q),s in W.SPRE.items()}
    for (p,q), s in W.SPRE.items():
        if (p,q) not in ((0,1),(6,8)):
            eq.update((p,c,q,c) for c in range(1,s+1))
    for p,q,end,edits in [(0,1,49,[(25,ks[0]),(33,ks[1])]), (6,8,31,[(21,ks[2]),(28,ks[3])])]:
        holes = set()
        for start,k in edits:
            holes.update(range(start,start+k))
            for c in (start,start+k-1):
                neq.add((p,c,q,c))
        neq.add((p,end+1,q,end+1))
        eq.update((p,c,q,c) for c in range(1,end+1) if c not in holes)
    return eq, neq


def preflight():
    summary = {}
    for source, links in SOURCES.items():
        W.ATLAS = links
        cases = []
        for k in it.product(range(1,5), repeat=3):
            ks = k + (1,)
            uf,_ = W.build_uf(ks, "N" if source == "N" else "P")
            eq, neq = constraints(source, ks)
            graph = defaultdict(set)
            for p,a,q,b in eq:
                graph[p,a].add((q,b))
                graph[q,b].add((p,a))
            label = {}
            for p,n in enumerate(L):
                for a in range(1,n+1):
                    if (p,a) not in label:
                        todo = [(p,a)]
                        while todo:
                            v = todo.pop()
                            if v not in label:
                                label[v] = W.node(p,a)
                                todo.extend(graph[v])
                    assert label[p,a] == uf.find(W.node(p,a))
            assert all(label[p,a] != label[q,b] for p,a,q,b in neq)
            cases.append([*ks,len(set(label.values())),len(eq),len(neq)])
        summary[source] = cases
    W.ATLAS = A
    return summary


if __name__ == "__main__":
    info = check_inputs()
    info["settings_k1234_components_links_differences"] = preflight()
    info["unions"] = audit(E)
    save("geometry.json", info)
    print("All inputs and preflight checks passed", L)
    for k,v in info["unions"].items():
        print(k,v["cells"])
        for r in v["runs"]:
            print(r["p"],r["q"],r["offset"],r["first"],r["last"],r["original_cover"],r["conflicts"])
