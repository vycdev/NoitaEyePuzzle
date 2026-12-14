"""Negative controls: random rank packets with the eye lengths and the eye opening/rejoin rank structure."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, random, sys, time
import w736lib as w

def rand_packet(rng, wires, rule):
    st = w.start_of(rule)
    lengths = [len(m) - st for m in wires]
    ys = [[rng.randrange(82) for _ in range(L)] for L in lengths]
    off = st - 1
    def copy(src, dsts, upto):
        k = upto - off
        for d in dsts:
            ys[d][:k] = ys[src][:k]
    copy(0, range(1, 9), 2); copy(3, range(4, 9), 5); copy(4, (6, 7, 8), 9); copy(6, (7, 8), 20); copy(0, (1, 2), 24)
    for c in range(38, 50):
        ys[1][c - st] = ys[0][c - st]
    return ys

def main(cap):
    rng = random.Random(7360)
    wires = w.load_wires()
    rows = []
    for k in range(6):
        rule = w.RULES[k]
        ys = rand_packet(rng, wires, rule)
        for d in range(1, 13):
            t0 = time.time()
            r = w.decide(ys, d, cap=cap)
            row = {"packet": k, "rule": "%s %s" % rule, "d": d, "status": r["status"], "how": r["how"],
                   "big": r.get("big_tclass"), "max_tclass": r.get("max_tclass"), "nodes": r.get("nodes"),
                   "seconds": round(time.time() - t0, 2)}
            if r["how"] == "closure":
                ok, big = w.check_chain(ys, d, r["_steps"])
                row["chain_verified"] = ok
            rows.append(row)
            print(row, flush=True)
    json.dump(rows, open(os.environ.get("W736_OUT", "out") + "/neg.json", "w"))

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 50000)
