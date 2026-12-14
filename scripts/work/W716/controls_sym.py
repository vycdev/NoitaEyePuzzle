"""W716 controls for the translation-symmetry pin (sign -1 with KX / KXY), before the eye run.

(a) tiny decks: pinned A (pick_fix chain) and pinned B (chain 0) equal exhaustive enumeration at every limit;
(b) artificial jointly impossible plants at L = 2, 3 (full-size brute force) and L = 7, 23, 41 (pinned vs unpinned
    wherever both decide; pinned A vs pinned B);
(c) EN27 / FI30 scattered plants at L = 7, 23, 41 stay FEASIBLE under the pin, with exact re-encryption.
"""
import json
import random
import time

from w701lib import EN, FI, FRAMES, decode, encrypt, y_stream, y_stream_inv
from w716lib import (M, brute_min_union, brute_min_union_np, pick_fix, popcount, search_A, search_B,
                     translation_symmetric)

src = open("controls.py").read()
g = {}
exec(src.split("# ---------------- (2) tiny decks")[0], g)
exec(src.split("# ---------------- plants ----------------")[1].split('plants = {"cases"')[0], g)
masks_both, encrypt_packet, plant_texts, check_solution = (g["masks_both"], g["encrypt_packet"], g["plant_texts"],
                                                         g["check_solution"])
MACHINES, DECKS, msgs, mname, TEXT, ALPH = g["MACHINES"], g["DECKS"], g["msgs"], g["mname"], g["TEXT"], g["ALPH"]
t0 = time.time()
rng = random.Random(7160)
out = {}

tiny = {"cases": 0, "limits": 0}
for case in range(300):
    n = rng.choice([6, 7, 8])
    m = n - 1
    L = rng.choice([1, 2, 3])
    key = rng.choice(["KX", "KXY"])
    rot = rng.choice([0, 1])
    deck = list(range(n))
    rng.shuffle(deck)
    X = rng.sample(range(m), rng.choice([2, 3])) if case % 2 == 0 else list(range(m))
    primer = [rng.randrange(m) for _ in range(L)]
    ys_all = []
    for _ in range(rng.choice([2, 3])):
        xs = [rng.choice(X) for _ in range(rng.randint(6, 14))]
        c = encrypt(deck, xs, primer, -1, key, rot, n=n)
        ys, f = y_stream(deck, c, rot, n=n)
        ys_all.append(ys)
    masks = masks_both(ys_all, L, -1, key, m)
    best = brute_min_union(masks, m)
    for A in range(1, m + 1):
        want = "FEASIBLE" if best <= A else "REJECT"
        assert search_A(masks, A, m=m, fix=pick_fix(masks, A)).verdict == want
        assert search_B(masks, A, m=m, fix=0).verdict == want
        tiny["limits"] += 1
    tiny["cases"] += 1
out["tiny"] = tiny
print("tiny", tiny, round(time.time() - t0, 1), flush=True)

joint = {"cases": 0, "brute_agree": 0, "pinned_vs_unpinned_agree": 0, "A_pin": {}, "B_pin": {}, "unpinned_A": {}}
SYM = [mc for mc in MACHINES if translation_symmetric(mc[3], mc[4])]
for mc in SYM:
    bname, frame, rot, sign, key = mc
    for L in (2, 3, 7, 23, 41):
        if L <= 3:
            pool = rng.sample(range(M), 20 * L)
            Xj = [pool[20 * j:20 * j + 20] for j in range(L)]
        else:
            Xj = [rng.sample(range(M), 18) for _ in range(L)]
        st = FRAMES[frame]["start"]
        texts = [[rng.choice(Xj[t % L]) for t in range(len(msgs[i]) - st)] for i in range(9)]
        primer = [rng.randrange(M) for _ in range(L)]
        ys_all, ciphers = encrypt_packet(DECKS[bname], frame, rot, sign, key, texts, primer, check_open=False)
        masks = masks_both(ys_all, L, sign, key)
        ra = search_A(masks, 37, fix=pick_fix(masks, 37))
        rb = search_B(masks, 37, fix=0)
        joint["A_pin"][ra.verdict] = joint["A_pin"].get(ra.verdict, 0) + 1
        joint["B_pin"][rb.verdict] = joint["B_pin"].get(rb.verdict, 0) + 1
        if "UNKNOWN" not in (ra.verdict, rb.verdict):
            assert ra.verdict == rb.verdict, (mname(mc), L)
        if L <= 3:
            best = brute_min_union_np(masks)
            want = "FEASIBLE" if best <= 37 else "REJECT"
            assert ra.verdict == want and rb.verdict in (want, "UNKNOWN")
            joint["brute_agree"] += 1
        else:
            ru = search_A(masks, 37)
            joint["unpinned_A"][ru.verdict] = joint["unpinned_A"].get(ru.verdict, 0) + 1
            if "UNKNOWN" not in (ru.verdict, ra.verdict):
                assert ru.verdict == ra.verdict
                joint["pinned_vs_unpinned_agree"] += 1
        if ra.verdict == "FEASIBLE":
            check_solution(DECKS[bname], frame, rot, sign, key, ys_all, ciphers, masks, ra.solution, 37)
        joint["cases"] += 1
    print("joint", mname(mc), joint["cases"], round(time.time() - t0, 1), flush=True)
out["joint"] = joint
print("joint", joint, flush=True)

plants = {"cases": 0, "A_feasible": 0, "B": {}}
for mc in SYM:
    bname, frame, rot, sign, key = mc
    for lang in ("EN", "FI"):
        alpha = ALPH[lang]
        A = len(alpha)
        for L in (7, 23, 41):
            Xs = [0, 81] + rng.sample(range(1, 81), A - 2)
            rng.shuffle(Xs)
            name_of = {ch: Xs[i] for i, ch in enumerate(alpha)}
            texts = plant_texts([name_of[ch] for ch in TEXT[lang]], frame, rng)
            primer = [rng.randrange(M) for _ in range(L)]
            ys_all, ciphers = encrypt_packet(DECKS[bname], frame, rot, sign, key, texts, primer)
            masks = masks_both(ys_all, L, sign, key)
            for lim in (A, 37):
                ra = search_A(masks, lim, fix=pick_fix(masks, lim))
                assert ra.verdict == "FEASIBLE", (mname(mc), lang, L, lim, ra.as_dict())
                check_solution(DECKS[bname], frame, rot, sign, key, ys_all, ciphers, masks, ra.solution, lim)
                plants["A_feasible"] += 1
            rb = search_B(masks, A, cap=300_000, fix=0)
            assert rb.verdict in ("FEASIBLE", "UNKNOWN")
            plants["B"][rb.verdict] = plants["B"].get(rb.verdict, 0) + 1
            plants["cases"] += 1
out["plants"] = plants
out["seconds"] = round(time.time() - t0, 1)
print("plants", plants)
json.dump(out, open("controls_sym.json", "w"), indent=1)
print("ALL SYMMETRY CONTROLS PASSED", out["seconds"])
