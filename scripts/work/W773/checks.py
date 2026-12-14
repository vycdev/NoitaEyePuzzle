"""W773 code checks: independent S2 count, S5 iso by equality kernels, plant opening tree under d0."""
import json, random, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w773lib as L

def s2_indep(rows):
    ev = 0
    for c in range(1, max(len(r) for r in rows)):
        alive = [p for p in range(9) if len(rows[p]) > c]
        rep = {}
        for p in alive:
            rep[p] = min(q for q in alive if rows[q][1:c + 1] == rows[p][1:c + 1])
        seen = set()
        for p in alive:
            for q in alive:
                if p < q and rep[p] != rep[q] and rows[p][c] == rows[q][c] and L.eligible(p, q, c):
                    seen.add((rep[p], rep[q]) if rep[p] < rep[q] else (rep[q], rep[p]))
        ev += len(seen)
    return ev

def iso_kernel(a, b):
    return all((a[i] == a[j]) == (b[i] == b[j]) for i in range(len(a)) for j in range(i + 1, len(a)))

out = {}
assert s2_indep(L.EYES) == L.s2(L.EYES)
out["eye_s2_two_routes"] = L.s2(L.EYES)
rng = random.Random(7731)
mism = 0; tree_bad = 0; iso_bad = 0; n = 0
for version in ("P", "N"):
    for fam in L.FAMILIES:
        for lang in ("EN", "FI"):
            for _ in range(6):
                while True:
                    texts, ks, _f = L.plaintext(rng, lang, version)
                    try:
                        rows, _r = L.encode_packet(fam, rng, texts, lang); break
                    except L.Impossible:
                        pass
                n += 1
                mism += s2_indep(rows) != L.s2(rows)
                mism += L.s3(rows) != L.s3_direct(rows)
                for _id, A, a, B, b, Ln in L.ATLAS:
                    iso_bad += L.iso(rows[A][a:a + Ln], rows[B][b:b + Ln]) != iso_kernel(rows[A][a:a + Ln], rows[B][b:b + Ln])
                if fam == "d0":
                    sp = L.shared_prefix(rows)
                    tree_bad += sum(sp[k] != L.SPRE[k] for k in sp if k not in ((0, 1), (6, 8)))
                    # E1/W1, E4/E5: first difference at the edit start
                    tree_bad += (sp[(0, 1)] != 24) + (sp[(6, 8)] != 20)
                    # copy links: every planted atlas copy has equal letters
                for _id, A, a, B, b, Ln in (L.ATLAS if version == "P" else []):
                    assert texts[A][a - 1:a - 1 + Ln] == texts[B][b - 1:b - 1 + Ln]
out.update(packets=n, s2_s3_mismatches=mism, iso_route_mismatches=iso_bad, d0_tree_mismatches=tree_bad)
print(out)
json.dump(out, open("generated/checks.json", "w"))
