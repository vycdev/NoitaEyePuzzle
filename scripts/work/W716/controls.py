"""W716 controls, all before the eye run.

(1) data and deck checks; (2) tiny decks vs exhaustive whole-primer enumeration; (3) full-size L = 2, 3 brute force;
(4) sparse bilingual plants (EN27 / FI30 on scattered ranks containing 0 and 81) under all 48 machines;
(5) artificial chains individually legal but jointly impossible.
"""
import json
import random
import sys
import time

import numpy as np

from w701lib import (EN, FI, FRAMES, SHORT, decode, encrypt, load_messages, load_trigrams, normalize, payload,
                     shuffle, start_deck, y_stream, y_stream_inv)
from w716lib import (M, brute_min_union, brute_min_union_np, options_affine, options_direct, popcount,
                     pres_to_int_masks, search_A, search_B)

t0 = time.time()
rng = random.Random(716)
out = {}

# ---------------- (1) data and deck ----------------
msgs = load_messages("messages.json")
assert msgs == load_trigrams("trigrams.csv")
D9, s9 = shuffle(9)
D, s82 = shuffle(82)
ref = json.load(open("deck_w671.json"))
refdeck = ref.get("deck") or ref.get("D") or ref.get("final_deck")
assert refdeck is None or list(refdeck) == D, "deck mismatch"
assert s9 == 1465118639 and s82 == 278659395
assert D9[74:] == [m[0] for m in msgs] and D[74:] == [m[0] for m in msgs]
out["data"] = {"cells": sum(map(len, msgs)), "deck_equal_w671": refdeck is not None, "states": [s9, s82]}
print("data ok", round(time.time() - t0, 1), flush=True)

DECKS = {"D9": D9, "D": D}
MACHINES = [(b, f, u, sg, k) for b in ("D9", "D") for f in ("F2", "F3") for u in (0, 1)
            for sg in (1, -1) for k in ("KX", "KY", "KXY")]
assert len(MACHINES) == 48


def mname(mc):
    b, f, u, sg, k = mc
    return f"{b}/{f}/U{u}/{'+' if sg == 1 else '-'}/{k}"


def masks_both(ys_all, L, sign, key, m=M):
    pres = options_direct(ys_all, L, sign, key, m)
    a = pres_to_int_masks(pres)
    b = options_affine(ys_all, L, sign, key, m)
    assert a == b, "option masks differ between direct decoding and affine formulas"
    return a


# ---------------- (2) tiny decks ----------------
tiny = {"cases": 0, "limits_checked": 0, "agree": 0}
for case in range(400):
    n = rng.choice([6, 7, 8])
    m = n - 1
    npan = rng.choice([2, 3])
    L = rng.choice([1, 2, 3])
    sign = rng.choice([1, -1])
    key = rng.choice(["KX", "KY", "KXY"])
    rot = rng.choice([0, 1])
    deck = list(range(n))
    rng.shuffle(deck)
    planted = case % 2 == 0
    X = rng.sample(range(m), rng.choice([2, 3])) if planted else list(range(m))
    primer = [rng.randrange(m) for _ in range(L)]
    ys_all = []
    for _ in range(npan):
        xs = [rng.choice(X) for _ in range(rng.randint(6, 14))]
        c = encrypt(deck, xs, primer, sign, key, rot, n=n)
        ys, f = y_stream(deck, c, rot, n=n)
        ys2, f2 = y_stream_inv(deck, c, rot, n=n)
        assert f is None and ys == ys2
        assert decode(ys, primer, sign, key, m=m) == xs
        ys_all.append(ys)
    masks = masks_both(ys_all, L, sign, key, m)
    best = brute_min_union(masks, m)
    if planted:
        assert best <= len(X)
    for A in range(1, m + 1):
        ra = search_A(masks, A, m=m)
        rb = search_B(masks, A, m=m)
        want = "FEASIBLE" if best <= A else "REJECT"
        assert ra.verdict == want, (case, A, ra.verdict, want)
        assert rb.verdict == want, (case, A, rb.verdict, want)
        if ra.verdict == "FEASIBLE":
            v = 0
            for j, s in enumerate(ra.solution):
                assert s in masks[j]
                v |= s
            assert popcount(v) <= A
        tiny["limits_checked"] += 1
        tiny["agree"] += 1
    tiny["cases"] += 1
out["tiny"] = tiny
print("tiny", tiny, round(time.time() - t0, 1), flush=True)

# ---------------- plants ----------------
SHARE = {}
for a in range(9):
    for b in range(a + 1, 9):
        nn = 0
        while nn + 1 < min(len(msgs[a]), len(msgs[b])) and msgs[a][nn + 1] == msgs[b][nn + 1]:
            nn += 1
        SHARE[a, b] = nn  # shared c1..cnn


def plant_texts(source_ranks, frame, rng):
    """Nine plaintext rank lists with the eye payload lengths and the eye's shared openings."""
    st = FRAMES[frame]["start"]
    texts = []
    for i in range(9):
        n = len(msgs[i]) - st
        o = rng.randrange(0, len(source_ranks) - n - 1)
        t = list(source_ranks[o:o + n])
        for b in range(i):
            sh = SHARE[b, i] - st + 1
            if sh > 0:
                t[:sh] = texts[b][:sh]
        texts.append(t)
    return texts


def encrypt_packet(B, frame, rot, sign, key, texts, primer, check_open=True):
    ys_all, ciphers = [], []
    for i, xs in enumerate(texts):
        deck = start_deck(B, msgs[i], frame)
        c = encrypt(deck, xs, primer, sign, key, rot)
        ys, f = y_stream(deck, c, rot)
        ys2, f2 = y_stream_inv(deck, c, rot)
        assert f is None and ys == ys2
        ys_all.append(ys)
        ciphers.append(c)
    # shared openings must survive encryption (common start)
    st = FRAMES[frame]["start"]
    for (a, b), sh in SHARE.items():
        k = sh - st + 1
        if k > 0 and check_open:
            assert ciphers[a][:k] == ciphers[b][:k]
    return ys_all, ciphers


def digits_from_solution(masks, sol):
    return [masks[j].index(s) for j, s in enumerate(sol)]


def check_solution(B, frame, rot, sign, key, ys_all, ciphers, masks, sol, A):
    primer = digits_from_solution(masks, sol)
    used = set()
    for i, ys in enumerate(ys_all):
        xs = decode(ys, primer, sign, key)
        used |= set(xs)
        deck = start_deck(B, msgs[i], frame)
        assert encrypt(deck, xs, primer, sign, key, rot) == ciphers[i]
    assert len(used) <= A
    return len(used)


TEXT = {"EN": normalize(open("kal_en.txt", encoding="utf-8").read(), EN),
        "FI": normalize(open("kal_fi.txt", encoding="utf-8").read(), FI)}
ALPH = {"EN": " " + EN, "FI": " " + FI}

plants = {"cases": 0, "A_feasible": 0, "B_feasible": 0, "B_cap": 0, "reencrypt": 0, "true_union_ok": 0,
          "max_ext_A": 0, "max_ext_B": 0, "by_lang_L": {}}
for mc in MACHINES:
    bname, frame, rot, sign, key = mc
    for lang in ("EN", "FI"):
        alpha = ALPH[lang]
        A = len(alpha)
        for L in (1, 7, 23, 41):
            # scattered set containing 0 and 81
            Xs = [0, 81] + rng.sample(range(1, 81), A - 2)
            rng.shuffle(Xs)
            name_of = {ch: Xs[i] for i, ch in enumerate(alpha)}
            src = [name_of[ch] for ch in TEXT[lang]]
            texts = plant_texts(src, frame, rng)
            primer = [rng.randrange(M) for _ in range(L)]
            ys_all, ciphers = encrypt_packet(DECKS[bname], frame, rot, sign, key, texts, primer)
            masks = masks_both(ys_all, L, sign, key)
            used = set(x for t in texts for x in t)
            tv = 0
            for j in range(L):
                tv |= masks[j][primer[j]]
            assert popcount(tv) == len(used) <= A
            plants["true_union_ok"] += 1
            for lim in (A, 37):
                ra = search_A(masks, lim)
                assert ra.verdict == "FEASIBLE", (mname(mc), lang, L, lim, ra.as_dict())
                plants["A_feasible"] += 1
                plants["max_ext_A"] = max(plants["max_ext_A"], ra.ext)
                check_solution(DECKS[bname], frame, rot, sign, key, ys_all, ciphers, masks, ra.solution, lim)
                plants["reencrypt"] += 1
                if lim != A:
                    continue
                rb = search_B(masks, lim, cap=300_000)
                if rb.verdict == "UNKNOWN":
                    plants["B_cap"] += 1
                else:
                    assert rb.verdict == "FEASIBLE", (mname(mc), lang, L, lim, rb.as_dict())
                    plants["B_feasible"] += 1
                plants["max_ext_B"] = max(plants["max_ext_B"], rb.ext)
            plants["cases"] += 1
    print("plants", mname(mc), plants["cases"], round(time.time() - t0, 1), flush=True)
out["plants"] = plants
print("plants", plants, round(time.time() - t0, 1), flush=True)

# ---------------- (3) + (5) artificial jointly impossible chains, brute force at L = 2, 3 ----------------
joint = {"cases": 0, "brute": 0, "agree_brute": 0, "A_reject": 0, "A_feasible": 0, "B_cap": 0,
         "single_legal_all": 0, "examples": []}
for mc in MACHINES:
    bname, frame, rot, sign, key = mc
    for L in (2, 3, 4, 7, 23, 41):
        if L <= 4:
            pool = rng.sample(range(M), 20 * L)
            Xj = [pool[20 * j:20 * j + 20] for j in range(L)]
        else:
            Xj = [rng.sample(range(M), 18) for _ in range(L)]
        st = FRAMES[frame]["start"]
        texts = []
        for i in range(9):
            n = len(msgs[i]) - st
            texts.append([rng.choice(Xj[t % L]) for t in range(n)])
        primer = [rng.randrange(M) for _ in range(L)]
        ys_all, ciphers = encrypt_packet(DECKS[bname], frame, rot, sign, key, texts, primer, check_open=False)
        masks = masks_both(ys_all, L, sign, key)
        # each chain individually legal at 37 (its true option is inside its own 18/20-set)
        assert all(popcount(masks[j][primer[j]]) <= 20 for j in range(L))
        joint["single_legal_all"] += 1
        ra = search_A(masks, 37)
        rb = search_B(masks, 37)
        if L <= 3:
            best = brute_min_union_np(masks)
            want = "FEASIBLE" if best <= 37 else "REJECT"
            joint["brute"] += 1
            assert ra.verdict == want, (mname(mc), L, ra.as_dict(), best)
            assert rb.verdict in (want, "UNKNOWN"), (mname(mc), L, rb.as_dict(), best)
            joint["agree_brute"] += 1
            # also check exact limits around the brute minimum
            for lim in (best - 1, best):
                if 1 <= lim <= M:
                    assert search_A(masks, lim).verdict == ("FEASIBLE" if best <= lim else "REJECT")
            if len(joint["examples"]) < 12:
                joint["examples"].append([mname(mc), L, best, ra.verdict, ra.reason])
        if rb.verdict == "UNKNOWN":
            joint["B_cap"] += 1
        elif ra.verdict != "UNKNOWN":
            assert ra.verdict == rb.verdict, (mname(mc), L, ra.as_dict(), rb.as_dict())
        if ra.verdict == "UNKNOWN" or rb.verdict == "UNKNOWN":
            joint.setdefault("unknown_cases", []).append([mname(mc), L, ra.verdict, ra.ext, rb.verdict, rb.ext])
        joint["A_reject"] += ra.verdict == "REJECT"
        joint["A_feasible"] += ra.verdict == "FEASIBLE"
        joint["cases"] += 1
    print("joint", mname(mc), joint["cases"], round(time.time() - t0, 1), flush=True)
out["joint"] = joint
print("joint", {k: v for k, v in joint.items() if k != "examples"}, round(time.time() - t0, 1), flush=True)

out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open("controls.json", "w"), indent=1)
print("ALL CONTROLS PASSED", out["seconds"])
