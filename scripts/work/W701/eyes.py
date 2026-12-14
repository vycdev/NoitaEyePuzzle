"""W701 eye run: y streams, opening agreement, shared-primer counts (three methods), certificates, literal primers."""
import json
import time

import numpy as np

from w701lib import (ALPHAS, FRAMES, M, SETTINGS, SHORT, MaskTable, chain_max, chain_max_fast, count_affine,
                     counts_from_max, decode, encrypt, load_messages, min_width, payload, shuffle, start_deck,
                     verify_cert, y_stream, y_stream_inv)

t0 = time.time()
msgs = load_messages("messages.json")
D9, _ = shuffle(9)
D, _ = shuffle(82)
DECKS = {"D9": D9, "D": D}
AS = (27, 30, 37)
TABLES = {A: MaskTable(A) for A in AS}

# y streams per (deck, frame, rotate)
ycache = {}
opening = {}
for bname, B in DECKS.items():
    for frame in FRAMES:
        for rot in (0, 1):
            ys_all, fails = [], []
            for msg in msgs:
                deck = start_deck(B, msg, frame)
                c = payload(msg, frame)
                ys, f = y_stream(deck, c, rot)
                ys2, f2 = y_stream_inv(deck, c, rot)
                assert ys == ys2 and f == f2
                ys_all.append(ys)
                fails.append(f)
            ycache[bname, frame, rot] = (ys_all, fails)
            # opening agreement: same payload prefix must give same y
            first_div = None
            pays = [payload(m, frame) for m in msgs]
            for a in range(9):
                for b in range(a + 1, 9):
                    n = 0
                    while n < min(len(pays[a]), len(pays[b])) and pays[a][n] == pays[b][n]:
                        n += 1
                    for t in range(n):
                        if ys_all[a][t] != ys_all[b][t]:
                            if first_div is None or t < first_div[0]:
                                first_div = (t, SHORT[a], SHORT[b])
                            break
            opening[f"{bname}/{frame}/U{rot}"] = {
                "top_read_fail": [None if f is None else [SHORT[i], f] for i, f in enumerate(fails) if f is not None],
                "first_opening_disagreement": first_div,
            }
print("y streams", round(time.time() - t0, 1), flush=True)

results = []
certs = []
cert_checked = 0
for (bname, frame, rot, sign, key) in SETTINGS:
    ys_all, fails = ycache[bname, frame, rot]
    name = f"{bname}/{frame}/U{rot}/{'+' if sign == 1 else '-'}/{key}"
    rec = {"setting": name, "top_read_fail": any(f is not None for f in fails)}
    if rec["top_read_fail"]:
        results.append(rec)
        continue
    Lmax = max(map(len, ys_all))
    Ws, nz = [], {A: [] for A in AS}
    for L in range(1, Lmax + 1):
        mx = chain_max(ys_all, L, sign, key)
        mxf = chain_max_fast(ys_all, L, sign, key)
        assert (mx == mxf).all()
        Ws.append(min_width(mx))
        for A in AS:
            c1, _ = counts_from_max(mx, A)
            want = (A == 37) or c1 == 0 and counts_from_max(mx, 37)[0] > 0
            c2, _, cert = count_affine(ys_all, L, sign, key, A, TABLES[A], want_cert=want)
            assert c1 == c2
            if c1:
                nz[A].append([L, str(c1)])
            if cert:
                ok = verify_cert(ys_all, L, sign, key, A, cert)
                assert ok
                cert_checked += 1
                certs.append({"setting": name, "L": L, "A": A, **cert})
    rec.update({"Lmax": Lmax, "W_by_L": Ws, "W_min": min(Ws), "L_at_W_min": Ws.index(min(Ws)) + 1,
                "nonzero": {str(A): nz[A] for A in AS}})
    results.append(rec)
    print(name, "Wmin", rec["W_min"], "at L", rec["L_at_W_min"], "nonzero", {A: len(nz[A]) for A in AS},
          round(time.time() - t0, 1), flush=True)

# ---------- literal primers ----------
WORDS = ["NOITA", "LUMIKKI", "SAMPO", "SALAKIELI", "KIRJOKANSI", "TAIVAANNUPPI"]
literal = []
renders = []
reenc = 0
for (bname, frame, rot, sign, key) in SETTINGS:
    ys_all, fails = ycache[bname, frame, rot]
    if any(f is not None for f in fails):
        continue
    for aname, alpha in ALPHAS.items():
        A = len(alpha)
        for w in WORDS:
            primer = [alpha.index(ch) for ch in w]
            pre, complete, panels = [], [], []
            for pi, (msg, ys) in enumerate(zip(msgs, ys_all)):
                xs = decode(ys, primer, sign, key)
                deck = start_deck(DECKS[bname], msg, frame)
                assert encrypt(deck, xs, primer, sign, key, rot) == payload(msg, frame)
                reenc += 1
                bad = next((t for t, x in enumerate(xs) if x >= A), len(xs))
                pre.append(bad)
                complete.append(bad == len(xs))
                panels.append("".join(alpha[x] if x < A else "·" for x in xs))
            name = f"{bname}/{frame}/U{rot}/{'+' if sign == 1 else '-'}/{key}/{aname}/{w}"
            literal.append({"setting": name, "legal_prefix": pre, "complete_panels": sum(complete),
                            "in_range_fraction": round(sum(p.count("·") == 0 for p in panels) / 9, 3),
                            "in_range_cells": sum(len(p) - p.count("·") for p in panels),
                            "cells": sum(len(p) for p in panels)})
            renders.append((name, pre, panels))

summary = {
    "settings": len(SETTINGS),
    "settings_with_top_read_fail": sum(r["top_read_fail"] for r in results),
    "count_cells": sum(len(r.get("W_by_L", [])) for r in results) * len(AS),
    "nonzero_cells": {str(A): sum(len(r["nonzero"][str(A)]) for r in results if "nonzero" in r) for A in AS},
    "W_min_overall": min(r["W_min"] for r in results if "W_min" in r),
    "certificates_verified": cert_checked,
    "literal_settings": len(literal),
    "literal_panels_reencrypted": reenc,
    "literal_complete_panels": sum(r["complete_panels"] for r in literal),
    "literal_longest_prefix": max(max(r["legal_prefix"]) for r in literal),
    "literal_best_in_range_fraction_cells": max(r["in_range_cells"] / r["cells"] for r in literal),
    "seconds": round(time.time() - t0, 1),
}
json.dump({"summary": summary, "opening": opening, "results": results}, open("eye_counts.json", "w"))
json.dump(certs, open("certificates.json", "w"))
json.dump({"summary": summary, "literal": literal}, open("literal.json", "w"))
renders.sort(key=lambda r: -max(r[1]))
with open("literal_render.txt", "w", encoding="utf-8") as f:
    for name, pre, panels in renders:
        f.write(f"## {name} legal prefixes {pre}\n")
        for s, p in zip(SHORT, panels):
            f.write(f"{s}: {p}\n")
print(json.dumps(summary, indent=1))
print(json.dumps(opening, indent=1))
