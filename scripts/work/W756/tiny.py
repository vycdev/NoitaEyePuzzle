"""Tiny exhaustive oracle for W756: enumerate every pi, first row and digit path; compare with both searches."""
import random
import subprocess
import sys
from itertools import permutations, product
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w756lib as L  # noqa: E402  (only for the generated-files folder)


def make(rng):
    A = rng.choice([3, 4])
    N = rng.randrange(A + 3, A + 6)
    cols = rng.sample(range(N), A)                       # C(j)
    Q = []
    for _ in range(A + 1):
        r = list(range(N)); rng.shuffle(r); Q.append(r)
    Cinv = {c: j for j, c in enumerate(cols)}
    D = [[Cinv.get(Q[r].index(y), -1) for y in range(N)] for r in range(A + 1)]
    T = rng.randrange(2, 5 if A == 3 else 4)
    npan = rng.randrange(2, 5)
    tape = [rng.randrange(A) for _ in range(T)]
    arm = rng.choice("SF")
    # half: planted from a real key with shared prefixes; half: random observations
    if rng.random() < 0.5:
        pi = list(range(A)); rng.shuffle(pi)
        r0 = rng.randrange(A + 1)
        k = tape if arm == "S" else [rng.randrange(A) for _ in range(T)]
        base_js = [rng.randrange(A) for _ in range(T)]
        yss = []
        for p in range(npan):
            L = rng.randrange(1, T + 1)
            js = list(base_js[:L])
            for i in range(rng.randrange(0, L + 1), L):
                js[i] = rng.randrange(A)
            ys, prev = [], None
            for t, j in enumerate(js):
                row = r0 if t == 0 else (pi[prev] + k[t]) % A
                ys.append(Q[row][cols[j]]); prev = j
            # occasionally corrupt one symbol
            if rng.random() < 0.3:
                i = rng.randrange(L); ys[i] = rng.randrange(N)
            yss.append(ys)
    else:
        yss = []
        for p in range(npan):
            L = rng.randrange(1, T + 1)
            yss.append([rng.randrange(N) for _ in range(L)])
    return dict(A=A, N=N, D=D, tape=tape, arm=arm, yss=yss)


def brute(c):
    A, D, yss = c["A"], c["D"], c["yss"]
    pre = c.get("pre", [])
    T = max(len(y) for y in yss)
    digit_paths = [c["tape"]] if c["arm"] == "S" else [[0] + list(p) for p in product(range(A), repeat=T - 1)]
    for pi in permutations(range(A)):
        if any(pi[j] != u for j, u in pre):
            continue
        for r0 in range(A + 1):
            for k in digit_paths:
                ok = True
                for ys in yss:
                    prev = None
                    for t, y in enumerate(ys):
                        row = r0 if t == 0 else (pi[prev] + k[t]) % A
                        j = D[row][y]
                        if j < 0:
                            ok = False; break
                        prev = j
                    if not ok:
                        break
                if ok:
                    return True
    return False


def write(f, tag, c):
    print(tag, c["A"], c["N"], 1 if c["arm"] == "S" else 0, len(c["yss"]), file=f)
    for r in c["D"]:
        print(*r, file=f)
    print(len(c["tape"]), *c["tape"], file=f)
    for ys in c["yss"]:
        print(len(ys), *ys, file=f)
    pre = c.get("pre", [])
    print(len(pre), *[v for q in pre for v in q], file=f)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    rng = random.Random(756)
    cases = [make(rng) for _ in range(n)]
    for c in cases[: n // 3]:                     # a third get some labels supplied (no gauge then)
        A = c["A"]
        labs = rng.sample(range(A), rng.randrange(1, A))
        c["pre"] = list(zip(rng.sample(range(A), len(labs)), labs))
    truth = [brute(c) for c in cases]
    inp = L.GEN / "tiny.in"
    with inp.open("w") as f:
        for i, c in enumerate(cases):
            write(f, f"tiny{i}", c)
    res = {}
    for prog in ("dfs", "layer"):
        out = subprocess.run([str(L.GEN / f"{prog}.exe")], stdin=inp.open(), capture_output=True, text=True).stdout
        res[prog] = [ln.split()[1] == "FOUND" for ln in out.strip().splitlines()]
        assert len(res[prog]) == n, prog
    bad = [i for i in range(n) if not (truth[i] == res["dfs"][i] == res["layer"][i])]
    print(f"tiny cases {n}, feasible {sum(truth)}, arms S {sum(c['arm']=='S' for c in cases)}, "
          f"disagreements {len(bad)} {bad[:10]}")
    # zero-budget cap control
    for prog in ("dfs", "layer"):
        out = subprocess.run([str(L.GEN / f"{prog}.exe"), "0"], stdin=inp.open(), capture_output=True, text=True).stdout
        st = [ln.split()[1] for ln in out.strip().splitlines()]
        print(prog, "zero budget statuses", {s: st.count(s) for s in set(st)})
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
