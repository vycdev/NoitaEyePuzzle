"""W711 always law: for each deck/stop and frame, the pool counts for which any contiguous partition reproduces all
nine panels (boundary recursion), and the smallest such count.  Also the same for the relabelled null (20 reps)."""
import json
import random

from w711lib import decks, load_eyes, events, states, always_dp
from nullrun import relabel

dk = decks()
rows = load_eyes()
out = {"eyes": {}, "null_min_pools": {}}
for name in ("D9", "D82", "D83"):
    B, s0 = dk[name]
    st = states(s0, 200)
    for frame in ("c1", "c3"):
        _, cnt = always_dp(events(rows, B, frame), st)
        nz = [k for k, v in enumerate(cnt) if v]
        out["eyes"][f"{name}/{frame}"] = {"min_pools": min(nz) if nz else None,
                                          "counts_at_27_30_37": [cnt[27], cnt[30], cnt[37]],
                                          "count_at_min": str(cnt[min(nz)]) if nz else "0"}
        rng = random.Random(711)
        mins = []
        for rep in range(20):
            _, c2 = always_dp(events(relabel(rows, rng), B, frame), st)
            nz2 = [k for k, v in enumerate(c2) if v]
            mins.append(min(nz2) if nz2 else None)
        out["null_min_pools"][f"{name}/{frame}"] = mins
print(json.dumps(out, indent=1))
json.dump(out, open("always_counts.json", "w"), indent=1)
