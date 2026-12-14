"""W701 controls, run before the eye counts: deck/data checks, tiny-deck enumeration, plants, wrap, conflicts."""
import itertools
import json
import random
import sys
import time

import numpy as np

from w701lib import (ALPHAS, FRAMES, M, N, SETTINGS, MaskTable, chain_max, count_affine, counts_from_max,
                     decode, encrypt, load_messages, load_trigrams, normalize, shuffle, start_deck,
                     verify_cert, y_stream, y_stream_inv)

t0 = time.time()
out = {}
msgs = load_messages("messages.json")
tri = load_trigrams("trigrams.csv")
assert msgs == tri, "messages.json differs from trigrams.csv"
out["data_cells_checked"] = sum(map(len, msgs))

D9, s9 = shuffle(9)
D, s82 = shuffle(82)
dk = json.load(open("deck_w671.json"))
assert D == dk["deck"] and s82 == dk["state_after_shuffle"] == 278659395
assert s9 == 1465118639
c0s = [m[0] for m in msgs]
assert D[74:] == c0s and D9[74:] == c0s
out["deck_checks"] = {"D_matches_W671": True, "state_D": s82, "state_D9": s9, "tail": c0s}
DECKS = {"D9": D9, "D": D}

# ---------- tiny decks: whole-primer enumeration vs product count ----------
rng = random.Random(701)
tiny = {"instances": 0, "planted": 0, "nonzero": 0, "zero": 0}
for inst in range(600):
    n = rng.choice([5, 6, 7])
    m = n - 1
    A = rng.choice([2, 3])
    L = rng.choice([1, 2, 3])
    sign = rng.choice([1, -1])
    key = rng.choice(["KX", "KY", "KXY"])
    rotate = rng.choice([0, 1])
    npan = rng.choice([2, 3])
    deck = list(range(n))
    rng.shuffle(deck)
    planted = inst % 2 == 0
    ystreams = []
    if planted:
        primer = [rng.randrange(m) for _ in range(L)]
        for _ in range(npan):
            xs = [rng.randrange(A) for _ in range(rng.randint(4, 8))]
            c = encrypt(deck, xs, primer, sign, key, rotate, n=n)
            ys, fail = y_stream(deck, c, rotate, n=n)
            ys2, fail2 = y_stream_inv(deck, c, rotate, n=n)
            assert fail is None and ys == ys2
            assert decode(ys, primer, sign, key, m) == xs
            ystreams.append(ys)
    else:
        for _ in range(npan):
            ystreams.append([rng.randrange(m) for _ in range(rng.randint(4, 8))])
    brute = 0
    for pr in itertools.product(range(m), repeat=L):
        if all(max(decode(ys, list(pr), sign, key, m)) < A for ys in ystreams):
            brute += 1
    c1, _ = counts_from_max(chain_max(ystreams, L, sign, key, m), A)
    c2, _, cert = count_affine(ystreams, L, sign, key, A, MaskTable(A, m), m, want_cert=True)
    assert brute == c1 == c2, (brute, c1, c2)
    if cert:
        assert verify_cert(ystreams, L, sign, key, A, cert, m)
    if planted:
        assert brute >= 1
        tiny["planted"] += 1
    tiny["instances"] += 1
    tiny["nonzero" if brute else "zero"] += 1
out["tiny_enumeration"] = tiny
print("tiny ok", tiny, round(time.time() - t0, 1), flush=True)

# ---------- plants ----------
kal = {"EN27_sp_first": open("kal_en.txt", encoding="utf-8").read(),
       "FI30_sp_first": open("kal_fi.txt", encoding="utf-8").read()}
LETTERS = {"EN27_sp_first": ALPHAS["EN27_sp_first"][1:], "FI30_sp_first": ALPHAS["FI30_sp_first"][1:]}
texts = {k: normalize(v, LETTERS[k]) for k, v in kal.items()}
plant = {"packets": 0, "true_primer_legal": 0, "decoded_exact": 0, "reencrypt_exact": 0, "y_impls_agree": 0,
         "count_methods_agree": 0, "delayed_wrap_packets": 0, "conflict_packets": 0,
         "conflict_joint_zero": 0, "conflict_each_panel_nonzero": 0}
Ls = [1, 7, 24, 136]
for lang, text in texts.items():
    alpha = ALPHAS[lang]
    A = len(alpha)
    table = MaskTable(A)
    for si, (bname, frame, rot, sign, key) in enumerate(SETTINGS):
        B = DECKS[bname]
        start = FRAMES[frame]["start"]
        for L in Ls:
            for variant in ("plain", "wrap", "conflict"):
                if variant != "plain" and L != 7:
                    continue
                if variant == "wrap":
                    primer = [rng.choice([80, 81]) for _ in range(L)]
                else:
                    primer = [rng.randrange(M) for _ in range(L)]
                ystreams, xss, ok = [], [], True
                per_panel_nonzero = True
                for pi, msg in enumerate(msgs):
                    n_pay = len(msg) - start
                    off = rng.randrange(len(text) - n_pay)
                    xs = [alpha.index(ch) for ch in text[off:off + n_pay]]
                    pr = primer if variant != "conflict" else [rng.randrange(M) for _ in range(L)]
                    prefix = msg[:start]
                    deck = start_deck(B, prefix + [None], frame)
                    c = encrypt(deck, xs, pr, sign, key, rot)
                    assert all(a != b for a, b in zip(prefix[-1:] + c, c)) or frame == "F3"
                    ys, fail = y_stream(deck, c, rot)
                    ys2, fail2 = y_stream_inv(deck, c, rot)
                    assert fail is None and fail2 is None
                    plant["y_impls_agree"] += ys == ys2
                    dx = decode(ys, pr, sign, key)
                    plant["decoded_exact"] += dx == xs
                    plant["reencrypt_exact"] += encrypt(deck, dx, pr, sign, key, rot) == c
                    if variant == "conflict":
                        cc, _, _ = count_affine([ys], L, sign, key, A, table)
                        per_panel_nonzero &= cc >= 1
                    ystreams.append(ys)
                    xss.append(xs)
                mx = chain_max(ystreams, L, sign, key)
                c1, legal = counts_from_max(mx, A)
                c2, masks, cert = count_affine(ystreams, L, sign, key, A, table, want_cert=True)
                plant["count_methods_agree"] += c1 == c2
                assert c1 == c2
                if cert:
                    assert verify_cert(ystreams, L, sign, key, A, cert)
                plant["packets"] += 1
                if variant == "conflict":
                    plant["conflict_packets"] += 1
                    plant["conflict_joint_zero"] += c1 == 0
                    plant["conflict_each_panel_nonzero"] += per_panel_nonzero
                    continue
                if variant == "wrap":
                    plant["delayed_wrap_packets"] += 1
                ok = all((masks[j] >> primer[j]) & 1 for j in range(L)) and c1 >= 1
                plant["true_primer_legal"] += ok
                assert ok, (lang, bname, frame, rot, sign, key, L, variant)
    print("plants", lang, plant, round(time.time() - t0, 1), flush=True)
n_panels_nonconflict = (plant["packets"]) * 9
assert plant["decoded_exact"] == plant["reencrypt_exact"] == plant["y_impls_agree"] == n_panels_nonconflict
assert plant["true_primer_legal"] == plant["packets"] - plant["conflict_packets"]
out["plants"] = plant
out["seconds"] = round(time.time() - t0, 1)
json.dump(out, open("controls.json", "w"), indent=1)
print(json.dumps(out, indent=1))
