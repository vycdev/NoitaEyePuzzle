"""W736 eye run: Arm L literal menu (4,608 cells) and Arm X decision cells (12 traces x d=1..12), plus nulls."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, time
import w736lib as w

def arm_L(decks, wires, tag):
    streams = {s: w.clock_stream(v, 140) for s, v in w.STOPS.items()}
    rows = []
    for bn, B in decks.items():
        for rule in w.RULES:
            ys = w.trace(B, wires, rule)
            if ys is None:
                rows.append({"deck": bn, "rule": "%s %s" % rule, "status": "topread"})
                continue
            for lang in ("EN", "FI"):
                for kw in w.KEYWORDS:
                    key = w.keyed(w.ALPHAS[lang], kw)
                    jsp = key.index(" ")
                    for sname, stream in streams.items():
                        for layout in ("A3", "A27"):
                            for d in (1, 2, 3, 4):
                                for mode in ("W", "I"):
                                    fails = []
                                    texts = []
                                    for p in range(9):
                                        xs, f = w.decode_panel(ys[p], stream, d, layout, mode, jsp)
                                        fails.append(len(ys[p]) if f is None else f)
                                        texts.append("".join(key[j] for j in xs))
                                    surv = all(fails[p] == len(ys[p]) for p in range(9))
                                    row = {"deck": bn, "rule": "%s %s" % rule, "lang": lang, "key": kw, "stop": sname,
                                           "layout": layout, "d": d, "mode": mode, "legal": fails,
                                           "survive": surv}
                                    if surv:
                                        row["texts"] = texts
                                    rows.append(row)
    return rows

def arm_X(decks, wires, cap, verify=True):
    rows = []
    for bn, B in decks.items():
        for rule in w.RULES:
            ys = w.trace(B, wires, rule)
            if ys is None:
                rows.append({"deck": bn, "rule": "%s %s" % rule, "status": "topread"})
                continue
            for d in range(1, 13):
                t0 = time.time()
                r = w.decide(ys, d, cap=cap)
                row = {"deck": bn, "rule": "%s %s" % rule, "d": d, "status": r["status"], "how": r["how"],
                       "constraints": r["constraints"], "closure_steps": r["closure_steps"],
                       "big_tclass": r.get("big_tclass"), "max_tclass": r.get("max_tclass"), "nodes": r.get("nodes"),
                       "seconds": round(time.time() - t0, 3)}
                if verify and r["how"] == "closure":
                    ok, big = w.check_chain(ys, d, r["_steps"])
                    row["chain_verified"] = ok
                    row["chain_steps"] = len(r["_steps"])
                if r.get("_witness"):
                    row["witness_ok"] = w.check_witness(ys, d, *r["_witness"]) and w.build_cipher(ys, d, *r["_witness"])
                rows.append(row)
    return rows

def main(which):
    wires = w.load_wires()
    decks = w.load_decks()
    t0 = time.time()
    if which == "eyeX":
        rows = arm_X(decks, wires, cap=5_000_000)
        json.dump(rows, open(os.environ.get("W736_OUT", "out") + "/eyeX.json", "w"))
        for r in rows:
            print(r)
    elif which == "eyeL":
        rows = arm_L(decks, wires, "eye")
        json.dump(rows, open(os.environ.get("W736_OUT", "out") + "/eyeL.json", "w"))
        surv = [r for r in rows if r.get("survive")]
        print("cells", len(rows), "survivors", len(surv))
        best = sorted(rows, key=lambda r: -max(r["legal"]))[:5]
        for r in best:
            print(r["deck"], r["rule"], r["lang"], r["key"], r["stop"], r["layout"], r["d"], r["mode"], r["legal"])
    elif which == "nullX":
        out = []
        for bn, B in decks.items():
            for k, nb in enumerate(w.random_head_decks(B, 20, 736 + (0 if bn == "D9" else 1))):
                rows = arm_X({bn: nb}, wires, cap=200_000)
                for r in rows:
                    r["null"] = k
                out += rows
        json.dump(out, open(os.environ.get("W736_OUT", "out") + "/nullX.json", "w"))
        st = {}
        for r in out:
            st[r["status"]] = st.get(r["status"], 0) + 1
        print("nullX", len(out), st)
    elif which == "nullL":
        out = []
        for bn, B in decks.items():
            for k, nb in enumerate(w.random_head_decks(B, 20, 736 + (0 if bn == "D9" else 1))):
                rows = arm_L({bn: nb}, wires, "null")
                for r in rows:
                    r["null"] = k
                    r.pop("texts", None)
                out += [{"deck": r["deck"], "rule": r["rule"], "null": r["null"], "maxlegal": max(r["legal"]) if "legal" in r else None,
                         "survive": r.get("survive")} for r in rows]
        json.dump(out, open(os.environ.get("W736_OUT", "out") + "/nullL.json", "w"))
        print("nullL", len(out), "survivors", sum(1 for r in out if r["survive"]))
    print("seconds", round(time.time() - t0, 1))

if __name__ == "__main__":
    main(sys.argv[1])
