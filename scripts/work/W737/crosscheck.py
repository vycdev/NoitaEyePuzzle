"""Compare primary (w737lib) with the independent checker (w737indep) on planted packets (no eye data)."""
import json
import os
import random
import subprocess
import sys
import w737lib  # noqa: F401  (puts scripts/work/W711 on the path in the repository layout)
from w711lib import decks, load_eyes, events
from w737lib import Setting, event_states
from plants737 import make


def main(n):
    dk = decks()
    L = [len(r) for r in load_eyes()]
    rng = random.Random(7370 + int(sys.argv[2]) if len(sys.argv) > 2 else 7370)
    out = []
    for i in range(n):
        lang, A = rng.choice([("EN", 27), ("FI", 30), ("EN37", 37)])
        deck = rng.choice(["D9", "D82", "D83"])
        frame = rng.choice(["c1", "c3"])
        h = rng.choice([1, rng.randint(2, 83)])
        pools, rows, full, _, _ = make(rng, lang, A, deck, frame, h, L, dk)
        json.dump(full, open("cc_rows.json", "w"))
        B, s0 = dk[deck]
        evp = events(full, B, frame)
        st = event_states(s0, h, max(len(e) for e in evp) + 1)
        S = Setting(evp, st)
        prim = {}
        for mode in ("rel", "B"):
            loc = S.card_level(mode, local_only=True)
            full_dom = S.card_level(mode)
            prim[mode] = {"local_entries": sum(len(v) for d in loc.values() for v in d.values()),
                          "local_cards": len({x for d in loc.values() for x in d}),
                          "fix_cards": sorted({x for d in full_dom.values() for x in d}),
                          "fix_savings": S.savings_bound(full_dom)[0]}
        env = dict(os.environ, W737_ROWS="cc_rows.json")
        subprocess.run([sys.executable, "w737indep.py", deck, frame, str(h), str(h), "cc_ind.json"], env=env,
                       check=True, capture_output=True)
        ind = json.load(open("cc_ind.json"))[0]
        rec = {"i": i, "lang": lang, "deck": deck, "frame": frame, "h": h}
        ok = True
        for mode in ("rel", "B"):
            a, b = prim[mode], ind[mode]
            same_local = a["local_entries"] == b["local_entries"] and a["local_cards"] == b["local_cards"]
            superset = set(a["fix_cards"]) <= {int(x) for x in b["live_sizes"]}
            bound_ok = b["prop_savings"] >= a["fix_savings"] - 1e-3
            rec[mode] = {"local_P": a["local_entries"], "local_I": b["local_entries"], "same_local": same_local,
                         "superset": superset, "sav_P": round(a["fix_savings"], 3), "sav_I": b["prop_savings"]}
            ok = ok and same_local and superset and bound_ok
        rec["agree"] = ok
        out.append(rec)
        print(json.dumps(rec), flush=True)
    json.dump(out, open("crosscheck_plants_%s.json" % (sys.argv[2] if len(sys.argv) > 2 else "0"), "w"), indent=0)


if __name__ == "__main__":
    main(int(sys.argv[1]))
