"""Common inputs, public menu and synthetic controls. Run from repository root with -B."""
import csv
import hashlib
import itertools
import json
import os
import random
import sys
import types
from functools import lru_cache
from operator import itemgetter
from pathlib import Path

OUT = Path("results/work/W777")
TMP = Path("generated/work_W777").resolve()
SRC = Path("scripts/work")
TMP.mkdir(exist_ok=True, parents=True)
OUT.mkdir(exist_ok=True, parents=True)
# W773 expects a flat input directory. Only point at these public files.
inputs = {
    "messages.json": "data/derived/messages.json",
    "trigrams.csv": "data/derived/trigrams.csv",
    "ATLAS.json": "results/eye_passage_context_atlas_20261029/ATLAS.json",
    "deck.json": "results/work/W671/deck.json",
    "kal_en.txt": "data/reference_texts/kalevala_english_pg5186.txt",
    "kal_fi.txt": "data/reference_texts/kalevala_finnish_pg7000.txt",
}
for short, path in inputs.items():
    link = TMP / short
    if not link.exists():
        link.symlink_to(Path(path).resolve())
    assert link.resolve() == Path(path).resolve()

os.environ["W773_SRC"] = str(TMP)
for name in ("W773", "W767", "W679", "W766", "W758F"):
    sys.path.insert(0, str(SRC / name))
# W721 is used by W767 only for decks(). Load its scalar definitions only.
path721 = SRC / "W721/w721lib.py"
deck_source = path721.read_text().split("def random_head_decks")[0]
scalar = types.ModuleType("w721lib")
exec(compile(deck_source.replace("import numpy as np", ""), str(path721), "exec"), vars(scalar))
sys.modules["w721lib"] = scalar
import w773lib as W
import w767lib as V
import w679 as H

P = 2147483647
M = 16807
START = 234899046
I = list(range(83))
TAIL = [50,80,36,76,63,34,27,77,33]
FIXED = set(TAIL + [66,5])
BASE = [W.G7["D9"], W.D]
GROUPS = [(0,9), (1,82), (1,83), (0,-82), (1,-82)]
LABELS = ["D9.9", "D.82", "D.83", "D9.pre", "D.pre"]


def seed(*parts):
    return random.Random("/".join(map(str, (777,) + parts))).getrandbits(64)


def rng(*parts):
    return random.Random(seed(*parts))


def dump(name, obj):
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, separators=(",",":")) + "\n")


def table(name, header, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def menu(s=START):
    cells = []
    for label, (b, d) in zip(LABELS, GROUPS):
        a = s * pow(M, d, P) % P
        perm, end = H.shuffle(a)
        if d == -82:
            assert end == s
        for direction, move in [("+", perm), ("-", H.inv(perm))]:
            for f in (1,3):
                cells.append((f"{label}{direction}.c{f}", b, move, f))
    return cells


CELLS = menu()


def check_input():
    deck = json.loads((TMP / "deck.json").read_text())
    raw = [START * pow(M,i,P) % P for i in range(1,84)]
    js = [round(i*s/P) for i,s in zip(range(82,0,-1), raw)]
    assert deck["initial_state"] == START and deck["multiplier"] == M and deck["p"] == P
    assert raw[:82] == deck["raw_draws"] and js == deck["j"] and deck["deck"] == BASE[1]
    assert [raw[i-1] for i in (9,82,83)] == [1465118639,278659395,1914101305]
    assert deck["state_after_shuffle"] == raw[81]
    assert deck["c0_by_id"] == [r[0] for r in W.EYES] == BASE[0][74:] == BASE[1][74:] == TAIL
    assert all(r[1:3] == [66,5] for r in W.EYES)
    assert [len(r)-1 for r in W.EYES] == [98,102,117,101,136,123,118,119,113]
    re = {k: [] for k in W.KEYS}
    with (TMP / "trigrams.csv").open() as f:
        for x in csv.DictReader(f):
            v = int(x["digits_base5"], 5)
            assert v == int(x["value"]) and len(re[x["message"]]) == int(x["index"])
            re[x["message"]].append(v)
    assert list(map(re.get, W.KEYS)) == W.EYES
    for (i,j), v in W.SPRE.items():
        assert v == (24 if j <= 2 else 20 if i>=6 else
                     9 if i==4 and j>=6 else 5 if i>=3 else 2), (i,j,v)
    assert len(W.SPRE)==36 and len(W.ATLAS)==18
    assert CELLS[4][2] == H.N
    assert len({(b, tuple(S), f) for _,b,S,f in CELLS})==20
    return {p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in list(inputs.values()) +
            [str(SRC / p) for p in ["W773/w773lib.py","W767/w767lib.py","W721/w721lib.py",
                                     "W679/w679.py","W766/w766lib.py","W758F/w758flib.py"]]}


def cycles(S):
    unseen = set(range(len(S)))
    result = []
    while unseen:
        j = min(unseen)
        cyc = []
        while j in unseen:
            unseen.remove(j)
            cyc.append(j)
            j = S[j]
        assert j == cyc[0]
        result.append(cyc)
    return result


class Banks:
    """One integer rank per independent set; forbid fixed points and both ends of a cycle."""
    def __init__(self, S, A):
        C = cycles(S)
        order = [x for c in C for x in c]
        starts = {c[0] for c in C}
        ends = {c[-1] for c in C}
        self.capacity = sum(len(c)//2 for c in C)
        # A node is (number of completions, next position, skip branch, take branch).
        @lru_cache(None)
        def count(i, remaining, prev, first):
            if remaining == 0:
                return (1,None,None,None)
            if remaining > len(S)-i:
                return (0,None,None,None)
            pos = order[i]
            last = pos in ends
            begin = pos in starts
            z = count(i+1, remaining, False, False if last or begin else first)
            y = None
            if not prev and not (last and (first or begin)):
                y = count(i+1, remaining-1, not last, not last and (first or begin))
            return (z[0] + (y[0] if y else 0), pos, z, y)
        self.root = count(0,A,False,False)
        count.cache_clear()
        self.total = self.root[0]
        assert bool(self.total) == (self.capacity >= A)

    def unrank(self, rank):
        node = self.root
        assert 0 <= rank < node[0]
        result = []
        while node[1] is not None:
            _, pos, z, y = node
            if rank < z[0]:
                node = z
            else:
                result.append(pos)
                rank -= z[0]
                node = y
        assert rank == 0
        return result

    def draw(self, rand):
        R = self.unrank(rand.randrange(self.total))
        rand.shuffle(R)
        return R


def exhaust():
    nperm = nsets = 0
    for n in range(1,8):
        for S in itertools.permutations(range(n)):
            nperm += 1
            by_len = [set() for _ in range(n//2+2)]
            for mask in range(1<<n):
                subset = frozenset(i for i in range(n) if mask>>i & 1)
                if subset.isdisjoint(S[i] for i in subset):
                    by_len[len(subset)].add(subset)
            for a, truth in enumerate(by_len):
                t = Banks(S,a)
                assert t.total == len(truth)
                assert {frozenset(t.unrank(j)) for j in range(t.total)} == truth
                nsets += t.total
    return nperm, nsets


@lru_cache(None)
def banks(S, A):
    return Banks(S, A)


def legal(rand, A, S, activity, bank):
    R = bank.draw(rand)
    assert len(set(R)) == A and set(R).isdisjoint(S[r] for r in R)
    actions, swaps = [], []
    for r in R:
        U = S.copy()
        pair = None
        if rand.random() < activity:
            while True:
                i,j = rand.sample(I,2)
                U[i],U[j] = U[j],U[i]
                if all(U[x] != r for x in R):
                    pair = (i,j)
                    break
                U[i],U[j] = U[j],U[i]
        assert all(U[x]!=r for x in R)
        actions.append(itemgetter(*U))
        swaps.append(pair)
    return dict(slots=R,U=actions), swaps


def physical(text, B, S, R, swaps):
    # Forward card locations instead of gathering a deck through U.
    step = H.inv(S)
    loc = H.inv(B)
    out = []
    for a in text:
        out.append(loc.index(R[a]))
        loc = [step[x] for x in loc]
        if swaps[a] is not None:
            i,j = swaps[a]
            x,y = loc.index(i), loc.index(j)
            loc[x],loc[y] = j,i
    return out, H.inv(loc)


def encode(texts, B, S, key, swaps, frame):
    rows = []
    for i, plain in enumerate(texts):
        tx = plain[frame-1:]
        glyphs, last = V.encode("NC50",key,tx,B,B,{})
        assert physical(tx,B,S,key["slots"],swaps) == (glyphs,last)
        assert not V.has_double(glyphs)
        rows.append(([TAIL[i],66,5][:frame]) + glyphs)
    return rows


def pair(tag, lang, activity, cell, version="P"):
    label,b,S,f = CELLS[cell]
    A = len(W.TEXT[lang][1])
    texts, edits, _ = W.plaintext(rng(tag,"text"),lang,version)
    assert W.shared_prefix([[0]+list(t) for t in texts]) == W.SPRE
    if version=="P":
        for _,i,a,j,c,L in W.ATLAS:
            assert texts[i][a-1:a-1+L] == texts[j][c-1:c-1+L]
    bt = banks(tuple(S),A)
    assert bt.total
    rand = rng(tag,"unrelated")
    redraws = 0
    while True:
        other = rand.sample(I,83)
        if sum(len(c)//2 for c in cycles(other))>=A:
            break
        redraws += 1
    assert all(other != t[2] for t in CELLS)
    for arm,move,bank in [("T",S,bt),("U",other,Banks(other,A))]:
        key,swaps = legal(rng(tag,arm,"key"),A,move,activity,bank)
        rows = encode(texts,BASE[b],move,key,swaps,f)
        assert W.shared_prefix(rows) == W.SPRE
        yield tag+arm,rows,sum(x is not None for x in swaps),redraws


if __name__ == "__main__":
    hashes = check_input()
    toy = exhaust()
    info = []
    for label,b,S,f in CELLS:
        if f == 3:
            continue
        cs = list(map(len,cycles(S)))
        info.append([label[:-3],cs,sum(n//2 for n in cs),banks(tuple(S),27).total,banks(tuple(S),30).total])
    for n in [0,5,10,15]:
        list(pair("check"+str(n),"FI",1,n))
    dump("checks.json",dict(files=hashes,toy=toy,oriented=info))
    print("Toy permutations, banks",toy,"\n",info)
