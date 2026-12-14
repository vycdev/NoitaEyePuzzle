"""B. Compile repository-local scanners and check aggregate coverage."""
from collections import Counter
from itertools import product, combinations
import os
import subprocess
import sys
from time import perf_counter

from screen import ROOT, OUT, I, M, S, A, initial, primary, save, PANELS, EN, FI
import scalar
import json

SRC = ROOT / "scripts/work/W682"
TMP = ROOT / "generated/work_W682"
TMP.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(TMP), CLANG_MODULE_CACHE_PATH=str(TMP/"modules"))


def pack(values):
    return str(len(values))+" "+" ".join(map(str, values))


def build(name, filtered=False):
    exe = TMP/(name+("82" if filtered else ""))
    flags = ["-DFILTERED"] if filtered else []
    subprocess.run(["clang++", "-std=c++17", "-O3", *flags, str(SRC/(name+".cpp")),
                    "-o", str(exe)], check=True)
    return exe


def exhaustive(tape, roots, word, k):
    for n in range(len(word), 0, -1):
        for path in combinations(range(len(tape)), n):
            if path[0] >= roots or tuple(tape[i] for i in path) != word[:n]:
                continue
            if all(len(set(tape[i:j+1])) <= k+1 for i,j in zip(path, path[1:])):
                return n
    return 0


def controls():
    counts = Counter()
    jobs = []
    def add(kind, tape, roots, word, k, depth=None):
        if depth is None:
            depth = exhaustive(tape, roots, word, k)
        counts[kind] += 1
        jobs.append(f"{k} {roots} {pack(tape)} {pack(word)} {depth}")
    for v in product(range(3), repeat=5):
        for k, w in product((1,2), product(range(3), repeat=3)):
            add("tiny", v, len(v), w, k)
    for v in product(range(3), repeat=3):
        for w in product(range(3), repeat=3):
            add("circular", v*3, len(v), w, 1)
    for k in (1, 27, 30, 41):
        add("edge", list(range(k+2)), 1, (0,k), k, 2)
        add("edge", list(range(k+2)), 1, (0,k+1), k, 1)
        add("wrap", list(range(k+2))*2, k+2, (k+1, 0, 1), k, 3)
    for m, n, mapped, rule, text in product("RF", (9,82), (False,True),
                                             ("eligible","distinct","raw"), (EN,FI)):
        s = scalar.Stream(n,m,mapped)
        word = [" ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ".index(c) for c in text]
        result, size = scalar.encode(s, 5, word, rule)
        v = [s[i] for i in range(size)]
        add("plant", v, len(v), result, 41, len(result))
        add("reverse_plant", v[::-1], len(v), result[::-1], 41, len(result))
    return counts, str(len(jobs))+"\n"+"\n".join(jobs)+"\n"


def order():
    factors = (2,3,7,11,31,151,331)
    q = M-1
    for f in factors:
        assert all(f%d for d in range(2, int(f**0.5)+1))
        assert pow(A,(M-1)//f,M) != 1
        while q % f == 0:
            q //= f
    assert q == 1 and pow(A,M-1,M)==1 and 0<S<M
    return {f:pow(A,(M-1)//f,M) for f in factors}


def setup(alt):
    if alt:
        data = scalar.rows()
        decks = [scalar.deck(n) for n in (9,82)]
        labels = [I]+[[d.index(i) for i in I] for d in decks]+decks
    else:
        data = primary()
        decks = [list(initial(n)[0]) for n in (9,82)]
        labels = []
        for d in [I]+decks+[[d.index(i) for i in I] for d in decks]:
            inverse = [0]*83
            for i,c in enumerate(d):
                inverse[c] = i
            labels.append(inverse)
    for panel, row in zip(PANELS, data):
        for name, chart in zip(("I","D9","D","inv9","invD"), labels):
            for direction in (1,-1):
                w = tuple(chart[c] for c in row[16::])[::direction]
                yield (panel, name, direction), w


def bins(mode, sample_size=83):
    # Number of nonzero states whose monotone draw is each value.
    a,b = (sample_size-1,M//2) if mode else (sample_size,0)
    cut = [max(1,min(M,(i*M-b+a-1)//a)) for i in range(sample_size+1)]
    return [hi-lo for lo,hi in zip(cut,cut[1:])]


def scan(exe, keys, words, mode, sample_size=83):
    t = perf_counter()
    for limit in (256,512,1024,2048,4096):
        lines = [f"0 {mode} {len(words)} {limit}"]+[pack(w) for w in words]
        proc = subprocess.run([exe], input="\n".join(lines)+"\n", text=True,
                              stdout=subprocess.PIPE)
        if proc.returncode != 7:
            break
    proc.check_returncode()
    numbers = [list(map(int, row.split())) for row in proc.stdout.splitlines()]
    coverage, gap, first, second = numbers.pop(0)
    counts = bins(mode, sample_size)
    assert coverage == sum(counts) == M-1 and gap <= limit
    assert first == sum(i*c for i,c in enumerate(counts))
    assert second == sum(i*i*c for i,c in enumerate(counts))
    assert len(numbers) == len(keys)
    results = []
    for key, word, (depth, roots, peak, nodes) in zip(keys, words, numbers):
        assert roots == counts[word[0]] and peak <= 100000 and nodes >= roots
        results.append(dict(key=key, length=len(word), depth=depth, roots=roots,
                            peak=peak, nodes=nodes))
    return dict(coverage=coverage, limit=limit, gap=gap, moments=[first,second],
                seconds=perf_counter()-t, cases=results)


def main():
    name = sys.argv[1]
    assert name in ("orbit","reverse")
    t = perf_counter()
    exe = build(name)
    cert = order()
    totals,jobs = controls()
    subprocess.run([exe], input=jobs, text=True, check=True)
    print("verified", totals, flush=True)
    alt = name=="reverse"
    keys, words = zip(*setup(alt))
    for mode in (0,1):
        basename = ("F","R")[mode]
        actual = words
        if alt:
            assert list(setup(False)) == list(setup(True))
            actual = [w[::-1] for w in words]
        report = scan(exe, keys, actual, mode)
        report.update(order=cert, controls=totals, unique=len(set(actual)))
        if alt and (OUT/("orbit"+basename+".json")).exists():
            primary_run = json.loads((OUT/("orbit"+basename+".json")).read_text())
            assert report["gap"]==primary_run["gap"]
            for a,b in zip(report["cases"],primary_run["cases"]):
                assert list(a["key"])==b["key"]
                assert (a["depth"]==a["length"]) == (b["depth"]==b["length"])
        save(name+basename+".json",report)
        print(name,basename,report["gap"],report["seconds"],
              max(c["depth"] for c in report["cases"]),flush=True)
    print("total",perf_counter()-t)


if __name__ == "__main__":
    main()
