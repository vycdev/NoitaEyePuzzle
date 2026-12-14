"""Compact certificate file from the raw C++ output: for each deck/frame/A, cells in (d=1..82, h=0..82) order,
entry 'panel:prefixlen' = the failing panel (0=E1..8=E5) with the shortest search depth and the payload prefix
length that already has no path. Also per-panel verdict counts."""
import sys, json, os
A = int(sys.argv[1])
TAG = os.environ.get("W722_TAG", "")
out = {}
for deck in ("D9", "D"):
    for frame in ("c1", "c3"):
        raw = json.load(open("raw_%s%s_%s_A%d.json" % (TAG, deck, frame, A)))
        ent = []; counts = [dict(PASS=0, FAIL=0, CAP=0) for _ in range(9)]
        for r in raw:
            for i, x in enumerate(r["res"]): counts[i][x["v"]] += 1
            fl = sorted((x["dt"] + 1, i) for i, x in enumerate(r["res"]) if x["v"] == "FAIL")
            ent.append("%d:%d" % (fl[0][1], fl[0][0]) if fl else "none")
        assert [(r["d"], r["h"]) for r in raw] == [(d, h) for d in range(1, 83) for h in range(83)]
        out["%s_%s" % (deck, frame)] = dict(per_panel=counts, nodes=sum(x["nodes"] for r in raw for x in r["res"]),
                                            certs=" ".join(ent))
json.dump(out, open("%scerts_A%d.json" % (TAG, A), "w"))
print(A, {k: (v["nodes"], v["certs"].count("none")) for k, v in out.items()})
