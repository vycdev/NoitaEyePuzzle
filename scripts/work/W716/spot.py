"""Spot check (third method): for eye cells whose proof is a chain pair, brute-force all 82 x 82 primer digits of that
pair by plain sequential decoding (no masks, no search) and confirm the union of the pair alone exceeds 37; for KY cells
confirm the primer-free letters already exceed 37 ranks. Writes spot.json."""
import json, random
from w701lib import decode, load_messages, payload, shuffle, start_deck, y_stream
msgs = load_messages("messages.json")
DECKS = {"D9": shuffle(9)[0], "D": shuffle(82)[0]}
cells = json.load(open("eye_cells.json"))
rng = random.Random(716)
def ys_for(mn):
    b, f, u, sg, k = mn.split("/")
    return [y_stream(start_deck(DECKS[b], m, f), payload(m, f), int(u[1]))[0] for m in msgs], (1 if sg == "+" else -1), k
def chain_vals(ys, L, j, p, sign, key):
    out = set()
    for Y in ys:
        xs = {}
        for t in range(j, len(Y), L):
            k = p if t < L else (xs[t - L] if key == "KX" else Y[t - L] if key == "KY" else xs[t - L] + Y[t - L])
            xs[t] = (Y[t] - sign * k) % 82
        out |= set(xs.values())
    return out
pairs = [c for c in cells if isinstance(c["37"].get("pair_exclusion"), list)]
res = {"pair_cells_checked": 0, "pair_confirmed": 0, "ky_checked": 0, "ky_confirmed": 0}
for c in rng.sample(pairs, 25):
    ys, sign, key = ys_for(c["machine"])
    a, b = c["37"]["pair_exclusion"]
    L = c["L"]
    Sa = [chain_vals(ys, L, a, p, sign, key) for p in range(82)]
    Sb = [chain_vals(ys, L, b, p, sign, key) for p in range(82)]
    best = min(len(x | y) for x in Sa for y in Sb)
    res["pair_cells_checked"] += 1
    res["pair_confirmed"] += best > 37
for c in [c for c in cells if c["machine"].endswith("KY") and c["L"] >= 24][:40]:
    ys, sign, key = ys_for(c["machine"])
    L = c["L"]
    fixed = set((Y[t] - sign * Y[t - L]) % 82 for Y in ys for t in range(L, len(Y)))
    res["ky_checked"] += 1
    res["ky_confirmed"] += len(fixed) > 37
    res.setdefault("ky_fixed_sizes", []).append(len(fixed))
print(res)
json.dump(res, open("spot.json", "w"))
