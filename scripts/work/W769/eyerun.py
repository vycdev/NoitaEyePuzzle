"""W769 decision runs: eyes and null packets through the same code.
which = eye | relab | rdeck | rhead.  12 traces x j = 1..6 x arms (full, late)."""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w769lib as v  # noqa: E402

w = v.w
OUT = os.environ.get("W769_OUT", "out")
CAP = int(os.environ.get("W769_CAP", "2000000"))
TCAP = float(os.environ.get("W769_TCAP", "10"))


def run_packet(decks, wires, tag, verify=True, arms=("full", "late"), do_search=True):
    rows = []
    for bn, B in decks.items():
        for rule in w.RULES:
            try:
                ys = w.trace(B, wires, rule)
            except ValueError:   # SD c1: the first glyph equals B[0], the deleted predecessor (unreadable)
                ys = None
            if ys is None:
                rows.append({"deck": bn, "rule": "%s %s" % rule, "status": "topread", "tag": tag})
                continue
            for j in v.JS:
                for arm in arms:
                    tmin = 0 if arm == "full" else v.tmin_late(rule)
                    t0 = time.time()
                    r = v.decide(ys, j, tmin=tmin, cap=CAP, tcap=TCAP, do_search=do_search)
                    cons = v.constraints(ys, j, tmin)
                    uT, uF, _s, _f = v.closure(cons, maxT=999)
                    full_max = max(uT.sz[uT.find(x)] for x in range(82))
                    row = {"tag": tag, "deck": bn, "rule": "%s %s" % rule, "j": j, "arm": arm,
                           "status": r["status"], "how": r["how"], "constraints": r["constraints"],
                           "closure_steps": r["closure_steps"], "big_tclass": r.get("big_tclass"),
                           "fixpoint_max_tclass": full_max, "nodes": r.get("nodes"),
                           "seconds": round(time.time() - t0, 3)}
                    if verify and r["how"] == "closure":
                        ok, big = v.check_chain(ys, j, r["_steps"], tmin=tmin)
                        row["chain_verified"] = ok
                        Tc2, Fc2 = v.closure2(ys, j, tmin)
                        nodes = v.used_nodes(ys, j, tmin)
                        row["closure2_agrees"] = (v.parts(Tc2) == v.uf_parts(uT, range(82)) and
                                                  v.parts(Fc2, nodes) == v.uf_parts(uF, nodes))
                        row["closure2_max_tclass"] = max(len(s) for s in Tc2.values())
                    if r.get("_witness"):
                        row["witness_ok"] = v.check_witness(ys, j, *r["_witness"], tmin=tmin)
                    rows.append(row)
                    print(tag, bn, rule, j, arm, row["status"], row["how"], row.get("big_tclass"), full_max,
                          row.get("chain_verified"), row.get("closure2_agrees"), row.get("witness_ok"),
                          row["seconds"], flush=True)
    return rows


def main(which):
    wires = w.load_wires()
    decks = w.load_decks()
    t0 = time.time()
    out = []
    if which == "eye":
        out = run_packet(decks, wires, "eye")
    elif which == "relab":
        rng = random.Random(7691)
        for k in range(8):
            pk = v.relabelled_packet(rng, wires)
            out += run_packet(decks, pk, "relab%d" % k, do_search=False)
            print(which, k, round(time.time() - t0, 1), flush=True)
    elif which == "rdeck":
        rng = random.Random(7692)
        for k in range(8):
            dk = {bn: v.random_deck(rng, B) for bn, B in decks.items()}
            out += run_packet(dk, wires, "rdeck%d" % k, do_search=False)
            print(which, k, round(time.time() - t0, 1), flush=True)
    elif which == "rhead":
        for bn, B in decks.items():
            for k, nb in enumerate(w.random_head_decks(B, 20, 736 + (0 if bn == "D9" else 1))):
                out += run_packet({bn: nb}, wires, "rhead_%s_%d" % (bn, k), verify=False, do_search=False)
            print(which, bn, round(time.time() - t0, 1), flush=True)
    json.dump(out, open(os.path.join(OUT, "%s.json" % which), "w"))
    st = {}
    for r in out:
        key = (r.get("arm"), r["status"])
        st[str(key)] = st.get(str(key), 0) + 1
    print(which, len(out), st, "seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main(sys.argv[1])
