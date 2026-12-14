"""W737 eye cells. Usage: python eyerun737.py <h_from> <h_to> <out.jsonl>"""
import json
import sys
import time
import w737lib  # noqa: F401  (puts scripts/work/W711 on the path in the repository layout)
from w711lib import decks, load_eyes, events
from w737lib import Setting, event_states, count_covers

NEED = {27: 56, 30: 53, 37: 46}


def run(h0, h1, outp):
    dk = decks()
    rows = load_eyes()
    f = open(outp, "a")
    for h in range(h0, h1 + 1):
        for deck in ("D9", "D82", "D83"):
            B, s0 = dk[deck]
            for frame in ("c1", "c3"):
                t = time.time()
                evp = events(rows, B, frame)
                st = event_states(s0, h, max(len(e) for e in evp) + 1)
                S = Setting(evp, st)
                rec = {"deck": deck, "frame": frame, "h": h}
                doms = {}
                for mode in ("rel", "B"):
                    loc = S.card_level(mode, local_only=True)
                    dom = S.card_level(mode)
                    doms[mode] = dom
                    ls = S.live_sizes(dom)
                    sb, nc = S.savings_bound(dom)
                    lsb, lnc = S.savings_bound(loc)
                    rec[mode] = {"local_entries": sum(len(v) for d in loc.values() for v in d.values()),
                                 "local_cards": lnc, "local_savings": round(lsb, 4),
                                 "cards": nc, "savings": round(sb, 4),
                                 "forced_singletons": 83 - nc,
                                 "max_size": max((max(v) for v in ls.values()), default=1),
                                 "live": {str(x): v for x, v in sorted(ls.items())}}
                dec = {}
                pools = None
                for A, need in NEED.items():
                    if rec["rel"]["savings"] < need:
                        dec[A] = "excluded_any_order"
                    elif rec["B"]["savings"] < need:
                        dec[A] = "excluded_B_order"
                    else:
                        if pools is None:
                            pools, nodes, capped = S.enumerate_pools(doms["B"])
                            rec["pool_nodes"], rec["pool_capped"], rec["pools"] = nodes, capped, len(pools)
                        if capped:
                            dec[A] = "UNKNOWN_cap"
                        else:
                            c, cc = count_covers(pools, A, cap=2_000_000)
                            dec[A] = "UNKNOWN_cover_cap" if cc else ("survivors=%d" % c if c else "excluded_B_order_cover")
                rec["decision"] = dec
                rec["s"] = round(time.time() - t, 2)
                f.write(json.dumps(rec) + "\n")
                f.flush()
                short = {k: v for k, v in rec.items() if k not in ("rel", "B")}
                short.update({"rel_sav": rec["rel"]["savings"], "B_sav": rec["B"]["savings"],
                              "rel_cards": rec["rel"]["cards"], "B_cards": rec["B"]["cards"]})
                print(json.dumps(short), flush=True)


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
