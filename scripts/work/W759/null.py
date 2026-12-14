"""W759 null: the same 2,016 naming cells on the eye glyphs with 99 random decks (w720lib.control_decks seed 759:
head shuffled, 66, 5 and the dealt tail pinned). Deck 0's trees are recorded and replayed independently.
Usage: python -I null.py OUTDIR [first_deck last_deck]"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w759lib as K  # noqa: E402
import eye  # noqa: E402


def main():
    out = Path(sys.argv[1])
    a, b = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (0, 99)
    wl = K.wires()
    nd = K.L.control_decks(99, seed=759)
    t0 = time.time()
    res = {}
    for k in range(a, b):
        rows = eye.naming_cells(wl, nd[k], record=(k == 0), verify=(k == 0))
        res[k] = [[r["status"][0], r["deepest"], r["splits"], r["nsurv"]] for r in rows]
        if k % 10 == 9:
            print(k + 1, round(time.time() - t0, 1), flush=True)
    (out / f"null_{a}_{b}.json").write_text(json.dumps(res, separators=(",", ":")))
    print("done", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
