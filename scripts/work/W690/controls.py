"""W690 controls: key material, trace implementations, extension decisions, prose plants.
Run before any eye decoding:  python -I controls.py <workdir>"""
import itertools
import json
import random
import re
import sys
import time

import numpy as np

sys.path.insert(0, sys.argv[1] if len(sys.argv) > 1 else ".")
import w690lib as L  # noqa: E402

WD = sys.argv[1] if len(sys.argv) > 1 else "."
rng = random.Random(690)
report = {}
t0 = time.time()

# 1. key material, second scalar implementation (R(n) formula + affine jumps for states)
def R(n, s):
    return ((n - 1) * s + L.P31 // 2) // L.P31

def shuffle2(s, upto):
    deck = list(range(L.N))
    for i in range(L.N - 1, upto - 1, -1):
        s = s * 16807 % L.P31
        k = R(i + 1, s)
        deck[i], deck[k] = deck[k], deck[i]
    return deck, s

km = L.key_material()
d2, s2 = shuffle2(L.SEED, 1)
assert d2 == km["D"]["X"] and s2 == 278659395 == L.SEED * pow(16807, 82, L.P31) % L.P31
d9, s9 = shuffle2(L.SEED, 74)
assert d9 == km["D9"]["X"] and s9 == L.SEED * pow(16807, 9, L.P31) % L.P31
for name, s0 in (("D9", s9), ("D", s2)):
    u, su = shuffle2(s0, 1)
    v, sv = shuffle2(su, 1)
    assert u == km[name]["U"] and v == km[name]["V"]
    assert su == s0 * pow(16807, 82, L.P31) % L.P31 and sv == s0 * pow(16807, 164, L.P31) % L.P31
report["key_material"] = {k: dict(X_head=v["X"][:12], U_head=v["U"][:16], V_head=v["V"][:16],
                                  state_after_X=v["state_after_X"], state_after_U=v["state_after_U"],
                                  state_after_V=v["state_after_V"]) for k, v in km.items()}
print("key material ok", time.time() - t0)

# 2. forced traces: vectorised (inverse card positions) vs physical deck, on random synthetic ciphertexts
#    (no eye data here; eye traces are cross-checked in run.py)
mism = 0
checked = 0
for trial in range(60):
    name = rng.choice(["D9", "D"])
    k = km[name]
    form = rng.choice(L.FORMS)
    mode = rng.choice(["gather", "scatter"])
    left = rng.random() < 0.5
    d = 1 if left else -1
    PU, PV = L.form_perm(k["U"], form), L.form_perm(k["V"], form)
    MU, MV = L.slot_map(PU, mode), L.slot_map(PV, mode)
    bodies = [[rng.randrange(L.N) for _ in range(rng.randrange(40, 140))] for _ in range(3)]
    h, jj, valid = L.all_rows()
    pick = np.array(sorted(rng.sample([i for i in range(len(h)) if valid[i]], 50)))
    tr = L.forced_traces(bodies, k["X"], d, MU, MV, h[pick], jj[pick])
    for ri, row in enumerate(pick):
        phys = L.physical_run(k["X"], left, int(h[row]), int(jj[row]), PU, PV, mode, bodies=bodies)
        for b in range(3):
            checked += 1
            if list(tr[b][ri]) != phys[b]:
                mism += 1
report["trace_crosscheck_random_bodies"] = dict(settings=60 * 50, panels=checked, mismatches=mism)
assert mism == 0
print("trace crosscheck ok", checked, time.time() - t0)

# 3. extension decisions vs brute force on small decks
def brute(F, g, A, n):
    if not L.legal_set(F, g):
        return False
    rest = [v for v in range(n) if v not in F]
    for extra in itertools.combinations(rest, A - len(F)):
        if L.legal_set(list(F) + list(extra), g):
            return True
    return False

agree = dis = 0
pos = 0
for trial in range(2000):
    n = rng.randrange(7, 13)
    d = rng.choice([1, -1])
    h = rng.randrange(n)
    j = rng.choice([None] + [x for x in range(n) if x != h])
    PU = list(range(n)); rng.shuffle(PU)
    PV = list(range(n)); rng.shuffle(PV)
    g = [(a - d) % n for a in range(n)]
    g[h] = PU[(h - d) % n]
    if j is not None:
        g[j] = PV[(j - d) % n]
    F = rng.sample(range(n), rng.randrange(1, 4))
    A = rng.randrange(len(F), n // 2 + 2)
    ok, _ = L.extendable(F, g, A, n)
    bb = brute(F, g, A, n)
    pos += bb
    if ok == bb:
        agree += 1
    else:
        dis += 1
report["extension_vs_bruteforce"] = dict(cases=2000, agree=agree, disagree=dis, feasible=pos)
assert dis == 0
print("extension ok", pos, time.time() - t0)

# 4. prose plants in both trigger regimes
def prose(path, alpha):
    txt = open(path, encoding="utf-8").read().upper()
    allowed = set(alpha) - {" "}
    txt = "".join(ch if ch in allowed else " " for ch in txt)
    return re.sub(" +", " ", txt)

texts = {"EN": prose(WD + "/kal_en.txt", L.EN), "FI": prose(WD + "/kal_fi.txt", L.FI)}
body_lens = [n - 1 for n in L.LENGTHS]  # c1 start
plants = []
h_all, jj_all, valid_all = L.all_rows()
for lang, alpha in (("EN", L.EN), ("FI", L.FI)):
    A = len(alpha)
    for name in ("D9", "D"):
        for regime in ("space", "space+" + ("E" if lang == "EN" else "A")):
            k = km[name]
            while True:
                form = rng.choice(L.FORMS)
                left = rng.random() < 0.5
                d = 1 if left else -1
                h = rng.randrange(L.N)
                j = L.NONE if regime == "space" else rng.choice([x for x in range(L.N) if x != h])
                PU, PV = L.form_perm(k["U"], form), L.form_perm(k["V"], form)
                MU, MV = L.slot_map(PU, "gather"), L.slot_map(PV, "gather")
                g = L.landing(d, h, j, MU, MV)
                bank = L.fixed_bank(alpha, h, j, k["U"], g)
                if bank is not None:
                    break
            off = rng.randrange(len(texts[lang]) - 2000)
            src = texts[lang][off:off + sum(body_lens)]
            plain, o = [], 0
            for n_ in body_lens:
                plain.append(src[o:o + n_]); o += n_
            sites = [[bank[alpha.index(ch)] for ch in p] for p in plain]
            cipher = L.physical_run(k["X"], left, h, j, PU, PV, "gather", plain_sites=sites)
            doubles = sum(a == b for c in cipher for a, b in zip(c, c[1:]))
            # true setting through the vectorised pipeline
            row = h * (L.N + 1) + j
            tr = L.forced_traces(cipher, k["X"], d, MU, MV, h_all[[row]], jj_all[[row]])
            F = set(int(x) for t in tr for x in t[0]) | {h} | ({j} if j != L.NONE else set())
            ok, m = L.extendable(F, g, A)
            inv = {s: ch for ch, s in zip(alpha, bank)}
            dec = ["".join(inv[int(x)] for x in t[0]) for t in tr]
            # false passes over the full primary menu for this deck (both directions, all forms, gather)
            passes = 0
            total = 0
            for dd in (1, -1):
                for ff in L.FORMS:
                    PU2, PV2 = L.form_perm(k["U"], ff), L.form_perm(k["V"], ff)
                    MU2, MV2 = L.slot_map(PU2, "gather"), L.slot_map(PV2, "gather")
                    tr2 = L.forced_traces(cipher, k["X"], dd, MU2, MV2, h_all, jj_all)
                    seen = np.zeros((len(h_all), L.N), dtype=bool)
                    for t in tr2:
                        seen[np.arange(len(h_all))[:, None], t] = True
                    seen[np.arange(len(h_all)), h_all] = True
                    jv = jj_all < L.N
                    seen[np.nonzero(jv)[0], jj_all[jv]] = True
                    W = seen.sum(1)
                    for r in np.nonzero((W <= A) & valid_all)[0]:
                        hh, jx = int(h_all[r]), int(jj_all[r])
                        g2 = L.landing(dd, hh, jx, MU2, MV2)
                        Fr = list(np.nonzero(seen[r])[0])
                        if L.extendable(Fr, g2, A)[0]:
                            passes += 1
                    total += int(valid_all.sum())
            plants.append(dict(lang=lang, deck=name, regime=regime, form=form, left=left, h=h,
                               j=None if j == L.NONE else j, doubles=doubles, true_width=len(F),
                               true_extendable=ok, true_max_set=m, literal_exact=dec == plain,
                               menu_settings=total, menu_passes=passes, sample=plain[0][:60]))
            assert doubles == 0 and ok and dec == plain and len(F) <= A and passes >= 1
            print(plants[-1], time.time() - t0)
report["plants"] = plants
json.dump(report, open(WD + "/controls.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("all controls passed", time.time() - t0)
