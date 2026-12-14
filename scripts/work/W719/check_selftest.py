"""Self-test of check.py's certificates against brute force on tiny books (N = 6..8). python -I check_selftest.py"""
import random
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import controls as C  # noqa: E402


def main():
    rng = random.Random(7190)
    n_single = n_pair = 0
    for N in (6, 7, 8):
        check.N = N
        for sel in ("draw", "key"):
            for kind in ("planted", "random", "mixed"):
                for _ in range(40):
                    ev = C.tiny_case(rng, N, sel, kind)[0]
                    cons = {}
                    for a, b, par in ev:
                        cons.setdefault(b, set()).add((a, ("d" if sel == "draw" else "k", par)))
                    vis = sorted(cons)
                    for e in vis:
                        for m in range(2, N + 1):
                            bf = any(all(C.arc_count(set(S) | {e}, a, e, N) == check.fv(f, m) for a, f in cons[e])
                                     for S in combinations([x for x in range(N) if x != e], m - 1))
                            assert check.single_infeasible(e, cons[e], m) == (not bf)
                            n_single += 1
                    for e1, e2 in combinations(vis, 2):
                        for m in range(2, N + 1):
                            bf = any(all(C.arc_count(set(S) | {e1, e2}, a, e, N) == check.fv(f, m)
                                         for e in (e1, e2) for a, f in cons[e])
                                     for S in combinations([x for x in range(N) if x not in (e1, e2)], m - 2))
                            got = check.pair_infeasible(e1, e2, cons[e1], cons[e2], m)
                            # pair_infeasible assumes both singles feasible only via its own points; compare directly
                            assert got == (not bf), (N, sel, e1, e2, m)
                            n_pair += 1
    print({"single_checks": n_single, "pair_checks": n_pair, "result": "all agree with brute force"})


if __name__ == "__main__":
    main()
