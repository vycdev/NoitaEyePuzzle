"""W561 fixed chart. Run from repository root with the eyeloop Python."""
import csv
import hashlib
import json
from pathlib import Path
import sys
import time
import unicodedata
from collections import Counter
import numpy as np

sys.path.insert(0, str(Path("scripts").resolve()))
from corpus import NAMES, triangles
from work.W060.solver import ALPHABET, LENGTHS

OUT = Path("results/work/W561")
J = Path("data/derived/messages.json")
CSV = J.with_name("trigrams.csv")
K = Path("data/reference_texts/kalevala_finnish_pg7000.txt")
ABC = ALPHABET[:29]
CODE = "BFNC"
GROUPS = ["AOU", "ÄÖY", "EI", "".join(x for x in ABC if x not in "AOUÄÖYEI")]
FEATURE = np.array([next(i for i, g in enumerate(GROUPS) if x in g) for x in ABC])
R = np.arange(83)
I, T = np.triu_indices(83, 1)


def rng(arm, case):
    s = f"W561|{arm}|{case}".encode()
    return np.random.default_rng(int.from_bytes(hashlib.sha256(s).digest(), "big"))


def load():
    m = json.loads(J.read_text())["messages"]
    wires = []
    with CSV.open() as f:
        rows = csv.reader(f)
        next(rows)
        for n, length in zip(NAMES, LENGTHS, strict=True):
            obj = m[n]
            data = triangles(obj["rows"])
            assert data == obj["trigrams"]
            for t in data:
                assert next(rows) == [n, str(t["index"]), str(t["row_pair"]), t["type"],
                                      "".join(map(str, t["digits"])), str(t["value"])]
            v = [t["value"] for t in data]
            assert v == obj["values"] and len(v) == length + 1 and v[1] == 66
            wires.append(v[1:])
        assert next(rows, None) is None
    values = sorted(set(sum(wires, [])))
    assert len(values) == 83
    return values, [[values.index(x) for x in w] for w in wires]


def plant(head, case):
    gen = rng("wire", case)
    while True:
        wires = []
        for length in LENGTHS:
            w = [head]
            for x in gen.integers(82, size=length-1).tolist():
                w.append(x + (x >= w[-1]))
            wires.append(w)
        if len(set(sum(wires, []))) == 83:
            return wires


def perms(n, arm, case, size):
    return rng(arm, case).permuted(np.tile(np.arange(size), (n, 1)), axis=1)


def digest(x):
    return hashlib.sha256(np.asarray(x, dtype="<i8").tobytes()).hexdigest()


class Screen:
    def __init__(self, values, wires):
        assert all(w[0] == values.index(66) and all(a != b for a,b in zip(w,w[1:]))
                   for w in wires)
        self.count = np.bincount(sum([w[1:] for w in wires], []), minlength=83)
        self.bins = np.array_split(np.lexsort((R, self.count)), 4)
        digits = np.array(values)[:, None] // [25, 5, 1] % 5
        self.d = np.sum(digits[I] != digits[T], axis=1)
        self.w = self.count[I] * self.count[T]
        a, b = [self.w * (self.d == k) for k in (1, 3)]
        self.c = a*b.sum() - b*a.sum()
        self.den = int(a.sum()*b.sum())
        assert self.den > 0

    def scores(self, charts):
        return (charts[:, I] == charts[:, T]) @ self.c

    def test(self, table, arm, case, n):
        chart = FEATURE[table[R % 29]]
        obs = int(self.scores(chart[None])[0])
        names = table[perms(n, arm+"-letter", case, 29)]
        raw = np.tile(chart, (n, 1))
        gen = rng(arm+"-bin", case)
        for b in self.bins:
            raw[:, b] = gen.permuted(raw[:, b], axis=1)
        nulls = [self.scores(FEATURE[names[:, R % 29]]), self.scores(raw)]
        exceed = [int(sum(z >= obs)) for z in nulls]
        lo, hi = sorted(x+1 for x in exceed)
        return dict(table="".join(ABC[i] for i in table), numerator=obs, denominator=self.den,
                    D=obs/self.den, exceed=exceed, hashes=list(map(digest, nulls)),
                    means=[float(z.mean()/self.den) for z in nulls],
                    sd=[float(z.std()/self.den) for z in nulls],
                    call=obs > 0 and 40*lo <= n+1 and 20*hi <= n+1)

    def describe(self):
        same = (I%29 == T%29)
        eq = FEATURE[I%29] == FEATURE[T%29]
        out = {}
        for k in (1, 2, 3):
            s = self.d == k
            out[k] = [int(s.sum()), int((s & same).sum()), int(self.w[s].sum()),
                      int(self.w[s & same].sum()), int(self.w[s & eq].sum())]
        return dict(counts=self.count.tolist(), bins=[b.tolist() for b in self.bins],
                    pairs=out, identical=int(sum(self.count*(self.count-1)//2)))


def kalevala():
    runs = []
    for line in unicodedata.normalize("NFC", K.read_text()).split("*** END OF")[0].splitlines():
        if line.startswith("  ") and line.rstrip().endswith(" runo"):
            runs.append("")
        elif runs:
            runs[-1] += "".join(x for x in line.upper() if x.isalpha())
    assert len(runs) == 50 and all(runs)
    freq = Counter("".join(runs))
    adj = Counter(a+b for r in runs for a,b in zip(r,r[1:]))
    return dict(letters=freq, lengths=list(map(len,runs)), adjacent=adj)


def run():
    t = time.perf_counter()
    values, wires = load()
    cases = []
    for case in range(24):
        s = Screen(values, plant(values.index(66), case))
        p = perms(256, "tables", case, 29)
        ds = s.scores(FEATURE[p[:,R%29]])
        best = int(ds.argmax())
        cases.append(dict(best=best, candidates=digest(ds), counts=s.count.tolist(),
                          pos=s.test(p[best], "pos", case, 199), neg=s.test(p[0], "neg", case, 199)))
    calls = [sum(x[a]["call"] for x in cases) for a in ("pos","neg")]
    print("calibration", calls)
    s = Screen(values, wires)
    result = dict(values=values, calibration=calls, cases=cases, K=kalevala(),
                  eye=s.test(np.arange(29), "eye", 0, 999), **s.describe(),
                  inputs={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (J,CSV,K)},
                  seconds=time.perf_counter()-t)
    (OUT/"screen.json").write_text(json.dumps(result, ensure_ascii=False, indent=1)+"\n")
    for key in ("eye","pairs","identical","seconds"):
        print(key, result[key])
    print(result["K"]["letters"])


if __name__ == "__main__":
    run()
