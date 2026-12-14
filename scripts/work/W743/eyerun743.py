"""W743 eye run. Usage: python eyerun743.py PROFILES(comma) STARTS(comma, e.g. D9:c1) out.jsonl [cap] [cpu]"""
import json
import sys
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w743lib import Search, Profile, decks, load_eyes, events  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "W709"))
import w709lib as w9  # noqa: E402


def profile(name):
    if name == "P23-30":
        return Profile(30, {3: 23, 2: 7})
    if name == "P23-37":
        return Profile(37, {3: 9, 2: 28})
    if name == "PG-EN27":
        c = Counter(Counter(w9.allocation(0, 83, "group")).values())
        return Profile(27, dict(c))
    if name == "PG-FI30":
        c = Counter(Counter(w9.allocation(1, 83, "group")).values())
        return Profile(30, dict(c))
    if name.startswith("PU-"):
        return Profile(int(name[3:]))
    raise ValueError(name)


def main():
    profs = sys.argv[1].split(",")
    sts = [s.split(":") for s in sys.argv[2].split(",")]
    out = sys.argv[3]
    cap = int(sys.argv[4]) if len(sys.argv) > 4 else 5_000_000
    cpu = float(sys.argv[5]) if len(sys.argv) > 5 else 1800.0
    rows = load_eyes()
    D = decks()
    for pname in profs:
        for deck, frame in sts:
            B, s0 = D[deck]
            evp = events(rows, B, frame)
            pf = profile(pname)
            t0 = time.process_time()
            w0 = time.time()
            s = Search(evp, s0, pf, cap=cap, cpu_cap=cpu, keep=20, leafcap=300_000).run()
            res = {"profile": pname, "deck": deck, "frame": frame, "A": pf.A,
                   "sizes": None if pf.mult is None else {str(k): v for k, v in sorted(pf.mult.items())},
                   "nodes": s.nodes, "capped": s.capped, "leaves": s.leaves, "total": s.total,
                   "leafcapped": s.leafcapped, "maxdepth": s.maxdepth_reached,
                   "cpu_s": round(time.process_time() - t0, 2), "wall_s": round(time.time() - w0, 2),
                   "trie_nodes": s.trie.n, "survivors": s.survivors[:5],
                   "utc": time.strftime("%H:%M:%S", time.gmtime())}
            print(json.dumps(res), flush=True)
            with open(out, "a") as f:
                f.write(json.dumps(res) + "\n")


if __name__ == "__main__":
    main()
