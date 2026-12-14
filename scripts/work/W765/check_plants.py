"""W765 control: plant packets reproduce the eyes' first-difference matrix; copy runs give equal ranks."""
import os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w765lib as L
eyes = L.load_eyes(); DK = L.decks()
F = [[L.first_diff(eyes[i], eyes[j]) for j in range(9)] for i in range(9)]
rng = random.Random(76599)
bad = 0; tot = 0; cr_ok = 0; cr_tot = 0
for lang in ("EN27", "FI30"):
    for h in (1, 2, 3):
        hh = "all" if (lang == "FI30" and h == 3) else h
        for st in (1, 3):
            for dn, B in DK.items():
                for _ in range(10):
                    pk = L.plant_packet(rng, lang, hh, B, eyes, st)
                    assert [len(m) for m in pk] == [len(m) for m in eyes]
                    Fp = [[L.first_diff(pk[i], pk[j]) for j in range(9)] for i in range(9)]
                    tot += 1; bad += Fp != F
                    R = [L.ranks_explicit(B, m, st) for m in pk]
                    for cp, src, rr in L.COPY_RUNS:
                        for a, b in rr:
                            for c in range(a, b + 1):
                                cr_tot += 1; cr_ok += R[cp][c] == R[src][c]
print("first-diff matrix mismatches", bad, "of", tot, "; copy-run equal ranks", cr_ok, "of", cr_tot)
