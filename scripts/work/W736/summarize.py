"""Compact summaries of the bulky Arm L / null outputs for publishing."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
from collections import Counter
O = os.environ.get("W736_OUT", "out") + "/"
e = json.load(open(O + "eyeL.json"))
distinct = {}
for r in e:
    k = (r["deck"], r["rule"], r["stop"], r["layout"], r["d"], r["mode"])
    distinct.setdefault(k, set()).add(tuple(r["legal"]))
assert all(len(v) == 1 for v in distinct.values()), "keys/languages are not pure aliases"
cells = [{"deck": k[0], "rule": k[1], "stop": k[2], "layout": k[3], "d": k[4], "mode": k[5], "legal_clocks_per_panel": list(next(iter(v)))}
         for k, v in sorted(distinct.items())]
nl = json.load(open(O + "nullL.json"))
summL = {"menu_cells": len(e), "distinct_legality_cells": len(cells), "aliases": "8 keys x 2 languages rename letters only (space keyed index 26 in all 16)",
         "survivors": sum(1 for r in e if r["survive"]),
         "eye_max_legal_hist": sorted(Counter(max(r["legal"]) for r in e).items()),
         "null_decks": 40, "null_cells": len(nl), "null_survivors": sum(1 for r in nl if r["survive"]),
         "null_max_legal_hist": sorted(Counter(r["maxlegal"] for r in nl).items()),
         "cells": cells}
json.dump(summL, open(O + "armL_summary.json", "w"), separators=(",", ":"))
nx = json.load(open(O + "nullX.json"))
summX = {"null_cells": len(nx), "status": dict(Counter(r["status"] for r in nx)), "how": dict(Counter(r["how"] for r in nx)),
         "chain_verified": sum(1 for r in nx if r.get("chain_verified")),
         "big_tclass_hist": sorted(Counter(r["big_tclass"] for r in nx).items())}
json.dump(summX, open(O + "nullX_summary.json", "w"), separators=(",", ":"))
print({k: v for k, v in summL.items() if k != "cells"})
print(summX)
