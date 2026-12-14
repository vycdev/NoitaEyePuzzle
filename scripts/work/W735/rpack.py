"""W735: required counts R_d on Kalevala packets (no eye glyphs used; only the eye panel lengths)."""
import json
import os
import random
import sys
import time

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w735lib as W  # noqa: E402
L = W.L

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
NPK = 1999
t0 = time.time()
wires = L.load_wires()
rng = random.Random(735)
R = {}
summary = {}
for lang in L.LANGS:
    codes, alpha = W.book_codes(lang)
    A = len(alpha)
    for start in (1, 3):
        lengths = W.eye_lengths(wires, start)
        offs = W.sample_offsets(rng, len(codes), lengths, NPK)
        for law in ("L1", "L2", "L3"):
            for d in range(6):
                panels = W.build_law(codes, offs, lengths, start, law, d)
                r = W.pair_counts(panels, d + 3, A)
                key = f"{lang}/c{start}/{law}/d{d}"
                R[key] = r.tolist()
                cum = [int((r <= v).sum()) for v in range(0, 101)]
                summary[key] = {"min": int(r.min()), "q01": float(np.quantile(r, .01)),
                                "median": float(np.median(r)), "max": int(r.max()),
                                "n_le_v_for_v0_100": cum}
        # spot check: direct count on first 3 packets, every law and depth
        for law in ("L1", "L2", "L3"):
            for d in range(6):
                panels = W.build_law(codes, offs[:3], lengths, start, law, d)
                for k in range(3):
                    seqs = [list(map(int, p[k])) for p in panels]
                    assert len(W.pair_set(seqs, d + 3)) == R[f"{lang}/c{start}/{law}/d{d}"][k]
json.dump(R, open(f"{OUT}/R_full.json", "w"))
json.dump(summary, open(f"{OUT}/R_summary.json", "w"), indent=0)
for k, v in summary.items():
    print(k, v["min"], v["q01"], v["median"], v["max"])
print("seconds", round(time.time() - t0, 1))
