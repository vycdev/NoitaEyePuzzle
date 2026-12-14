"""W736 qualification: inputs, trace replay, planted EN/FI packets for Arm L and Arm X, negative controls."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, random, sys, time
import w736lib as w

OUT = os.environ.get("W736_OUT", "out") + "/"
rng = random.Random(736)
LOG = []

def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)

def books():
    out = {}
    for lang in ("EN", "FI"):
        txt = open(w.BOOKS[lang], encoding="utf-8").read()
        out[lang] = w.normalize(txt, w.ALPHAS[lang])
    return out

def packet_text(book, lengths, start):
    """Nine plaintext strings with the eye payload lengths and the eye opening structure copied."""
    panels = []
    for L in lengths:
        o = rng.randrange(len(book) - L)
        panels.append(list(book[o:o + L]))
    off = start - 1  # c1 -> t=0
    def copy(src, dsts, upto_c):
        k = upto_c - off  # letters for c1..upto_c at this start
        for dd in dsts:
            panels[dd][:k] = panels[src][:k]
    copy(0, range(1, 9), 2)            # c1,c2 shared by all
    copy(3, range(4, 9), 5)            # W2..E5 share 5
    copy(4, (6, 7, 8), 9)              # E3,E4,W4,E5 share 9
    copy(6, (7, 8), 20)                # E4,W4,E5 share 20
    copy(0, (1, 2), 24)                # E1,W1,E2 share 24
    for c in range(37, 50):            # E1/W1 rejoin run c37..c49
        panels[1][c - start] = panels[0][c - start]
    return ["".join(p) for p in panels]

def main():
    t0 = time.time()
    wires = w.load_wires()
    decks = w.load_decks()
    res = {"inputs": {}, "armL": {}, "armX": {}, "neg": {}}
    # ---- inputs and traces
    for bn, B in decks.items():
        for rule in w.RULES:
            ys = w.trace(B, wires, rule)
            yi = w.trace_indep(B, wires, rule)
            assert ys is not None and ys == yi, (bn, rule)
            st = w.start_of(rule)
            for p in range(9):
                assert w.encode(B, ys[p], rule, wires[p][:st]) == wires[p]
            used = len({y for yy in ys for y in yy})
            res["inputs"]["%s %s %s" % (bn, *rule)] = {"events": sum(map(len, ys)), "ranks_used": used}
    log("inputs ok", res["inputs"])
    # openings
    for (grp, k) in (((0, 1, 2), 24), ((6, 7, 8), 20)):
        for a in grp:
            for b in grp:
                assert wires[a][1:1 + k] == wires[b][1:1 + k]
        assert len({wires[a][1 + k] for a in grp}) > 1
    bk = books()
    streams = {s: w.clock_stream(v, 140) for s, v in w.STOPS.items()}
    # ---- Arm L plants: every trace x stop x layout x lag x mode, key cycling, both languages
    nL = okL = 0
    ci = 0
    for lang in ("EN", "FI"):
        alpha = w.ALPHAS[lang]
        for bn, B in decks.items():
            for rule in w.RULES:
                st = w.start_of(rule)
                lengths = [len(m) - st for m in wires]
                for sname, stream in streams.items():
                    for layout in ("A3", "A27"):
                        for d in (1, 2, 3, 4):
                            for mode in ("W", "I"):
                                kw = w.KEYWORDS[ci % 8]; ci += 1
                                key = w.keyed(alpha, kw)
                                jsp = key.index(" ")
                                texts = packet_text(bk[lang], lengths, st)
                                xs = [[key.index(ch) for ch in tx] for tx in texts]
                                ysP = [w.encode_panel(x, stream, d, layout, mode, jsp) for x in xs]
                                glyph = [w.encode(B, ysP[p], rule, wires[p][:st]) for p in range(9)]
                                ysR = w.trace(B, glyph, rule)
                                good = ysR == ysP
                                dec = [w.decode_panel(ysR[p], stream, d, layout, mode, jsp) for p in range(9)]
                                good &= all(f is None and x == xs[p] for p, (x, f) in enumerate(dec))
                                nL += 1; okL += good
                                if not good:
                                    log("ARM L PLANT FAIL", lang, bn, rule, sname, layout, d, mode, kw)
    res["armL"] = {"plants": nL, "exact": okL, "characters": None}
    log("arm L plants", nL, okL, round(time.time() - t0, 1))
    # ---- Arm X plants: arbitrary sigma_t, random rank order, random features, spare in each tag
    nX = 0
    rowsX = []
    parity_seen = set()
    for lang in ("EN", "FI"):
        alpha = w.ALPHAS[lang]
        for bn, B in decks.items():
            for rule in w.RULES:
                st = w.start_of(rule)
                lengths = [len(m) - st for m in wires]
                for d in (1, 2, 4, 8, 12):
                    perm = list(range(82)); rng.shuffle(perm)
                    lets = list(alpha); rng.shuffle(lets)
                    lid = {ch: i for i, ch in enumerate(lets)}
                    rk = {(l, u): perm[3 * l + u] for l in range(27) for u in range(3)}
                    spu = nX % 3
                    spl = rng.randrange(27)
                    Hl = [rng.randrange(3) for _ in range(27)]
                    sig = [list(rng.choice(w.PERMS)) for _ in range(140)]
                    for s in sig:
                        parity_seen.add(sum(1 for i in range(3) for j in range(i) if s[j] > s[i]) % 2)
                    texts = packet_text(bk[lang], lengths, st)
                    xs = [[lid[ch] for ch in tx] for tx in texts]
                    ysP = []
                    for x in xs:
                        y = []
                        for t, l in enumerate(x):
                            h = Hl[x[t - d]] if t >= d else 0
                            u = sig[t][h]
                            r = rk[(l, u)]
                            if (l, u) == (spl, spu) and rng.random() < 0.5:
                                r = perm[81]
                            y.append(r)
                        ysP.append(y)
                    glyph = [w.encode(B, ysP[p], rule, wires[p][:st]) for p in range(9)]
                    ysR = w.trace(B, glyph, rule)
                    assert ysR == ysP
                    Tc = [0] * 82; Hc = [0] * 82
                    for (l, u), r in rk.items():
                        Tc[r] = u; Hc[r] = Hl[l]
                    Tc[perm[81]] = spu; Hc[perm[81]] = Hl[spl]
                    wit_ok = w.check_witness(ysR, d, Tc, Hc) and w.build_cipher(ysR, d, Tc, Hc)
                    tt = time.time()
                    dec = w.decide(ysR, d, cap=200000)
                    row = {"lang": lang, "deck": bn, "rule": "%s %s" % rule, "d": d, "spare_tag": spu,
                           "planted_witness_ok": wit_ok, "status": dec["status"], "how": dec["how"],
                           "nodes": dec.get("nodes"), "max_tclass": dec.get("max_tclass"),
                           "seconds": round(time.time() - tt, 2)}
                    if dec["status"] == "FEASIBLE":
                        row["found_witness_ok"] = w.check_witness(ysR, d, *dec["_witness"])
                    rowsX.append(row); nX += 1
                    if dec["status"] == "EXCLUDED" or not wit_ok:
                        log("ARM X PLANT WRONG", row)
                    log("X", lang, bn, rule, d, dec["status"], dec.get("nodes"), dec.get("max_tclass"), row["seconds"])
    res["armX"] = {"plants": nX, "excluded": sum(r["status"] == "EXCLUDED" for r in rowsX),
                   "feasible": sum(r["status"] == "FEASIBLE" for r in rowsX),
                   "unknown": sum(r["status"] == "UNKNOWN" for r in rowsX),
                   "planted_witness_ok": sum(r["planted_witness_ok"] for r in rowsX),
                   "sigma_parities": sorted(parity_seen), "rows": rowsX}
    log("arm X plants", {k: v for k, v in res["armX"].items() if k != "rows"})
    json.dump(res, open(OUT + "controls.json", "w"), indent=0)
    log("seconds", round(time.time() - t0, 1))

if __name__ == "__main__":
    main()
