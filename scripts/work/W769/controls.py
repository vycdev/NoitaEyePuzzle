"""W769 qualification on synthetic data only (no eye glyphs read for decisions): planted Kalevala packets
(must never be excluded; planted witness must pass) and random rank packets with the eye lengths/openings."""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w769lib as v  # noqa: E402

w = v.w
OUT = os.environ.get("W769_OUT", "out")
rng = random.Random(769 + (1 if len(sys.argv) > 1 and sys.argv[1] == 'FI' else 0))


def books():
    out = {}
    for lang in ("EN", "FI"):
        txt = open(w.BOOKS[lang], encoding="utf-8").read()
        out[lang] = w.normalize(txt, w.ALPHAS[lang])
    return out


def packet_text(book, lengths, start):
    """Nine plaintext strings with the eye payload lengths; openings and the E1/W1 c37..c49 run copied (W736)."""
    panels = []
    for L in lengths:
        o = rng.randrange(len(book) - L)
        panels.append(list(book[o:o + L]))
    off = start - 1

    def copy(src, dsts, upto_c):
        k = upto_c - off
        for dd in dsts:
            panels[dd][:k] = panels[src][:k]
    copy(0, range(1, 9), 2)
    copy(3, range(4, 9), 5)
    copy(4, (6, 7, 8), 9)
    copy(6, (7, 8), 20)
    copy(0, (1, 2), 24)
    for c in range(37, 50):
        panels[1][c - start] = panels[0][c - start]
    for c in range(38, 41):  # E4/E5 c38..c40 copy run (also c25..27, c29..31)
        panels[8][c - start] = panels[6][c - start]
    return ["".join(p) for p in panels]


def rand_packet(lengths, start):
    ys = [[rng.randrange(82) for _ in range(L)] for L in lengths]
    off = start - 1

    def copy(src, dsts, upto):
        k = upto - off
        for d in dsts:
            ys[d][:k] = ys[src][:k]
    copy(0, range(1, 9), 2); copy(3, range(4, 9), 5); copy(4, (6, 7, 8), 9); copy(6, (7, 8), 20); copy(0, (1, 2), 24)
    for c in range(38, 50):
        ys[1][c - start] = ys[0][c - start]
    return ys


def main():
    t0 = time.time()
    wires = w.load_wires()   # used only for lengths and the c0/c1/c2 heads of the planted encodings
    decks = w.load_decks()
    bk = books()
    rows = []
    langs = sys.argv[1].split(",") if len(sys.argv) > 1 else ["EN", "FI"]
    for lang in langs:
        alpha = w.ALPHAS[lang]
        for bn, B in decks.items():
            for rule in w.RULES:
                st = w.start_of(rule)
                lengths = [len(m) - st for m in wires]
                for j in v.JS:
                    lets = list(alpha)
                    rng.shuffle(lets)
                    lid = {ch: i for i, ch in enumerate(lets)}
                    texts = packet_text(bk[lang], lengths, st)
                    xs = [[lid[ch] for ch in tx] for tx in texts]
                    ysP, Tc, Fc, _info = v.plant_ranks(rng, xs, j)
                    glyph = [w.encode(B, ysP[p], rule, wires[p][:st]) for p in range(9)]
                    ysR = w.trace(B, glyph, rule)
                    assert ysR == ysP
                    assert all(x != y for g in glyph for x, y in zip(g[1:], g[2:])) or rule[0] == "M"  # body from c1
                    wit = v.check_witness(ysR, j, Tc, Fc)
                    tt = time.time()
                    for arm, tmin in (("full", 0), ("late", v.tmin_late(rule))):
                        r = v.decide(ysR, j, tmin=tmin, cap=300_000, tcap=3)
                        row = {"lang": lang, "deck": bn, "rule": "%s %s" % rule, "j": j, "arm": arm,
                               "planted_witness_ok": wit, "status": r["status"], "how": r["how"],
                               "max_tclass": r.get("max_tclass"), "max_fclass": r.get("max_fclass"),
                               "constraints": r["constraints"], "nodes": r.get("nodes"),
                               "seconds": round(time.time() - tt, 2)}
                        if r.get("_witness"):
                            row["found_witness_ok"] = v.check_witness(ysR, j, *r["_witness"], tmin=tmin)
                        rows.append(row)
                        if r["status"] == "EXCLUDED" or not wit:
                            print("PLANT WRONG", row, flush=True)
                print(lang, bn, rule, round(time.time() - t0, 1), flush=True)
    neg = []
    for k, rule in enumerate(w.RULES * 2 if "EN" in langs else []):
        st = w.start_of(rule)
        lengths = [len(m) - st for m in wires]
        ys = rand_packet(lengths, st)
        for j in v.JS:
            r = v.decide(ys, j, cap=300_000, tcap=3)
            row = {"packet": k, "rule": "%s %s" % rule, "j": j, "status": r["status"], "how": r["how"],
                   "big": r.get("big_tclass"), "max_tclass": r.get("max_tclass"), "nodes": r.get("nodes")}
            if r["how"] == "closure":
                row["chain_verified"] = v.check_chain(ys, j, r["_steps"])[0]
            if r.get("_witness"):
                row["found_witness_ok"] = v.check_witness(ys, j, *r["_witness"])
            neg.append(row)
    summ = {"plants": len(rows), "plant_excluded": sum(r["status"] == "EXCLUDED" for r in rows),
            "plant_feasible": sum(r["status"] == "FEASIBLE" for r in rows),
            "plant_unknown": sum(r["status"] == "UNKNOWN" for r in rows),
            "planted_witness_ok": sum(r["planted_witness_ok"] for r in rows),
            "found_witness_ok": sum(bool(r.get("found_witness_ok")) for r in rows),
            "neg_cells": len(neg), "neg_status": {s: sum(r["status"] == s for r in neg) for s in
                                                  ("EXCLUDED", "FEASIBLE", "UNKNOWN")},
            "neg_found_witness_ok": sum(bool(r.get("found_witness_ok")) for r in neg),
            "seconds": round(time.time() - t0, 1)}
    print(summ)
    json.dump({"summary": summ, "plants": rows, "neg": neg}, open(os.path.join(OUT, "controls_%s.json" % "_".join(langs)), "w"))


if __name__ == "__main__":
    main()
