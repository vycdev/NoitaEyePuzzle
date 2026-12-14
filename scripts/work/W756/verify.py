"""Check every FOUND witness of dfs.exe by forward letter trials on Q and C (not the decode table)."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w756lib as L  # noqa: E402


def read_cases(path):
    toks = Path(path).read_text().split()
    i = 0
    cases = {}
    while i < len(toks):
        tag = toks[i]; A, N, arm, NP = map(int, toks[i + 1:i + 5]); i += 5
        i += (A + 1) * N
        tl = int(toks[i]); tape = list(map(int, toks[i + 1:i + 1 + tl])); i += 1 + tl
        yss = []
        for _ in range(NP):
            n = int(toks[i]); yss.append(list(map(int, toks[i + 1:i + 1 + n]))); i += 1 + n
        npre = int(toks[i]); pre = list(map(int, toks[i + 1:i + 1 + 2 * npre])); i += 1 + 2 * npre
        cases[tag] = dict(A=A, arm=arm, tape=tape, yss=yss, pre=list(zip(pre[::2], pre[1::2])))
    return cases


def main(inp, outp):
    cases = read_cases(inp)
    ok = bad = 0
    for ln in Path(outp).read_text().splitlines():
        f = ln.split()
        if f[1] != "FOUND":
            continue
        tag = f[0]
        cid = int(re.search(r"(\d+)[SF]", tag).group(1))
        cell = L.Cell(cid)
        c = cases[tag]
        r0 = int(ln.split("r0=")[1].split()[0])
        Ls = list(map(int, ln.split("L=")[1].split()[0].split(",")))
        Ks = list(map(int, ln.split("K=")[1].split()[0].split(",")))
        A = cell.A
        free = [u for u in range(A) if u not in Ls]
        pi = [u if u >= 0 else free.pop() for u in Ls]
        assert sorted(pi) == list(range(A))
        assert all(pi[j] == u for j, u in c["pre"])
        if c["arm"] == 1:
            assert all(Ks[t] == c["tape"][t] for t in range(1, len(Ks)))
        k = [0] + [max(v, 0) for v in Ks[1:]]
        good = True
        for ys in c["yss"]:
            prev = None
            for t, y in enumerate(ys):
                row = r0 if t == 0 else (pi[prev] + k[t]) % A
                hits = [j for j in range(A) if cell.Q[row][cell.C[j]] == y]
                if len(hits) != 1:
                    good = False; break
                prev = hits[0]
            if not good:
                break
        ok += good; bad += not good
    print(f"{outp}: witnesses verified {ok}, failed {bad}")
    return bad


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
