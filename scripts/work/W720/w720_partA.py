"""W720 Part A: literal menu (384 settings). Modes: checks | eyes | null"""
import json, os
sys_path_fix = None
import random
import sys
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from w720lib import (PANELS, Setting, all_settings, book, control_decks, decode, decode_forward, decks, encode,
                     load_wires, C0)

OUT = sys.argv[2] if len(sys.argv) > 2 else "out"


def frame_wire(st, wire):
    return wire[st.frame:]


def checks():
    rng = random.Random(720)
    res = {"settings": 0, "roundtrips": 0, "fwd_agree": 0}
    for st in all_settings():
        res["settings"] += 1
        bk = book(st.lang)
        for panel_len in (98, 64):
            o = rng.randrange(0, len(bk) - panel_len)
            txt = bk[o:o + panel_len]
            g = encode(st, txt)
            assert all(a != b for a, b in zip(g, g[1:]))
            assert g[0] != st.initial_prev()
            d, f = decode(st, g)
            assert f is None and d == txt, st.label()
            d2, f2 = decode_forward(st, g)
            assert f2 is None and d2 == txt
            res["roundtrips"] += 1
        # random wire: both decoders agree on first failure
        w = [rng.randrange(83) for _ in range(60)]
        w = [x for k, x in enumerate(w) if k == 0 or x != w[k - 1]]
        a, fa = decode(st, w)
        b, fb = decode_forward(st, w)
        assert (a, fa) == (b, fb)
        res["fwd_agree"] += 1
    # framing replay: plant a 9-panel packet with eye frames under one setting and decode
    st = Setting(1, "row", "EN27", "NOITA", "id", 3)
    bk = book("EN27")
    packet = []
    for k in range(9):
        o = rng.randrange(0, len(bk) - 120)
        packet.append([C0[k], 66, 5] + encode(st, bk[o:o + 100]))
    for wv in packet:
        d, f = decode(st, wv[3:])
        assert f is None
    res["packet_ok"] = True
    return res


def run_eyes(deck_override=None, read=True):
    wires = load_wires()
    rows = []
    for st in all_settings(deck_override):
        rec = {"setting": st.label(), "first_fail": [], "complete": []}
        for k, w in enumerate(wires):
            pay = frame_wire(st, w)
            d, f = decode(st, pay)
            if deck_override is None:
                d2, f2 = decode_forward(st, pay)
                assert (d, f) == (d2, f2), st.label()
            rec["first_fail"].append(len(pay) if f is None else f)
            if f is None:
                rec["complete"].append({"panel": PANELS[k], "text": d})
            rec.setdefault("prefixes", []).append(d)
        rows.append(rec)
    return rows


def main():
    mode = sys.argv[1]
    t0 = time.time()
    if mode == "checks":
        r = checks()
        json.dump(r, open(f"{OUT}/partA_checks.json", "w"), indent=1)
        print(r)
    elif mode == "eyes":
        rows = run_eyes()
        mx = max(max(r["first_fail"]) for r in rows)
        ncomp = sum(len(r["complete"]) for r in rows)
        best = sorted(rows, key=lambda r: -max(r["first_fail"]))[:10]
        summ = {"settings": len(rows), "panel_decodes": 9 * len(rows), "complete_panels": ncomp,
                "longest_legal_prefix": mx,
                "hist_max_prefix": {}, "best": [{"setting": r["setting"], "first_fail": r["first_fail"],
                                                 "prefixes": r["prefixes"]} for r in best]}
        from collections import Counter
        summ["hist_max_prefix"] = dict(sorted(Counter(max(r["first_fail"]) for r in rows).items()))
        summ["hist_panel_prefix"] = dict(sorted(Counter(f for r in rows for f in r["first_fail"]).items()))
        json.dump(summ, open(f"{OUT}/partA_eyes.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
        json.dump(rows, open(f"{OUT}/partA_eyes_full.json", "w", encoding="utf-8"), ensure_ascii=False)
        print(json.dumps({k: summ[k] for k in ("settings", "complete_panels", "longest_legal_prefix",
                                                "hist_max_prefix", "hist_panel_prefix")}))
        for b in summ["best"][:5]:
            print(b["setting"], b["first_fail"], b["prefixes"])
    elif mode == "null":
        reps = control_decks()
        mx = []
        for rep in reps:
            rows = run_eyes(rep)
            mx.append(max(max(r["first_fail"]) for r in rows))
        from collections import Counter
        r = {"replicates": len(reps), "max_prefix_hist": dict(sorted(Counter(mx).items())), "values": mx}
        json.dump(r, open(f"{OUT}/partA_null.json", "w"))
        print(r["max_prefix_hist"])
    print("seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
