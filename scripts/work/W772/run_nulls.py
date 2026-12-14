"""W772: eye counts (recomputed, must equal the published values), N3 (99 packets), header packets (8 relabelled,
8 random-deck; Random(772)). Usage: python -I run_nulls.py"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w772lib as X  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
t0 = time.time()
res = {}
# eye counts, two routes
eye = X.reader_counts(X.EYES)
for dn, B in X.DK.items():
    for st in (1, 3):
        s, _ = X.L.stats_one(B, X.EYES, st, check_explicit=True)
        assert s["other"]["K_rank"] == eye["SD/" + dn], (dn, st)
        assert s["other"]["K_glyph"] == eye["RF"]
for k, v in X.EYE_COUNTS.items():
    assert eye[k] == v, (k, eye[k], v)
res["eye"] = eye
print("eye", eye, flush=True)

rng = random.Random(7720)
n3 = [X.reader_counts(X.n3_packet(rng)) for _ in range(99)]
res["N3"] = {k: X.pct([d[k] for d in n3 if d[k] is not None], (1, 5, 50, 95, 99)) for k in eye}
res["N3_raw"] = {k: [d[k] for d in n3] for k in eye}
print("N3 done", round(time.time() - t0, 1), flush=True)

rng = random.Random(772)
rel = [X.reader_counts(X.relabelled(rng, X.EYES)) for _ in range(8)]
rdk = []
for _ in range(8):
    decks = {"D9": X.random_deck(rng, X.DK["D9"]), "D": X.random_deck(rng, X.DK["D"])}
    rdk.append(X.reader_counts(X.EYES, decks))
for d in rel + rdk:
    assert d["RF"] == eye["RF"]  # code check: K_glyph unchanged
res["relabelled"] = rel
res["random_deck"] = rdk
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(os.path.join(OUT, "nulls.json"), "w"), indent=1)
for k in eye:
    print(k, "eye", eye[k], "N3", res["N3"][k], "relab", [d[k] for d in rel], "rdeck", [d[k] for d in rdk])
