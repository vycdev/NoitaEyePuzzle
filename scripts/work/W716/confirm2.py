"""Independent B confirmation for the two eye cells where B capped at 5M (A proved REJECT): B on 12-chain subsets
(first the 12 chains with the largest minimal option sets, then windows of 12 consecutive residues), each first
rejected by A; then B on the full cell with a 40M cap. Output confirm2.json."""
import json, time
from w701lib import load_messages, payload, shuffle, start_deck, y_stream
from w716lib import options_direct, options_affine, popcount, pres_to_int_masks, search_A, search_B
msgs = load_messages("messages.json")
DECKS = {"D9": shuffle(9)[0], "D": shuffle(82)[0]}
out = []
for (bname, frame, rot, sign, key, L) in [("D", "F3", 0, 1, "KXY", 41), ("D", "F3", 1, 1, "KX", 39)]:
    ys_all = [y_stream(start_deck(DECKS[bname], m, frame), payload(m, frame), rot)[0] for m in msgs]
    masks = pres_to_int_masks(options_direct(ys_all, L, sign, key))
    assert masks == options_affine(ys_all, L, sign, key)
    mins = [min(popcount(v) for v in row) for row in masks]
    subsets = [sorted(sorted(range(L), key=lambda j: (-mins[j], j))[:12])] + [list(range(s, s + 12)) for s in range(L - 11)]
    rec = {"cell": f"{bname}/{frame}/U{rot}/{'+' if sign == 1 else '-'}/{key} L={L}", "subsets": []}
    t0 = time.time()
    for sub in subsets:
        sm = [masks[j] for j in sub]
        ra = search_A(sm, 37)
        if ra.verdict != "REJECT":
            rec["subsets"].append([sub, ra.verdict, None]); continue
        rb = search_B(sm, 37)
        rec["subsets"].append([sub, ra.verdict, rb.verdict, ra.ext, rb.ext])
        if rb.verdict == "REJECT":
            rec["confirmed_by_B_on_subset"] = sub
            break
    if "confirmed_by_B_on_subset" not in rec:
        rb = search_B(masks, 37, cap=40_000_000)
        rec["full_B_40M"] = [rb.verdict, rb.ext, rb.depth]
    rec["seconds"] = round(time.time() - t0, 1)
    print(rec, flush=True)
    out.append(rec)
json.dump(out, open("confirm2.json", "w"), indent=1)
