"""Follow-up 4: same corruption bound but the offset may reset at the gap."""

import json
import random
import time
from itertools import combinations, product

from corruption import control_packets, count_delta, counts_for_window, diagonal_scores
from corruption import SEED as CONTROL_SEED
from free_starts import glyph_sequences
from screen import ADDRESS, WARNING, ROOT, RANK_COUNT, csv_panels, read_eyes, short_name
from screen import chartless_row_render, physical_visits

SEED = 20261211452


def forward(x, y, a, w, n):
    nx, ny = len(x) - a - w + 1, len(y) - a - w + 1
    prior = [(-1, None)] * (ny + 1)
    best = (-1, None)
    for i in range(nx):
        current = [(-1, None)]
        for j in range(ny):
            u = counts_for_window(x, y, i, j, a, n)
            v = counts_for_window(x, y, i + a, j + a, w, n)
            a_matches, w_matches = max(u), max(v)
            prefix = max(prior[j + 1], current[-1], (a_matches, (i, j, u.index(a_matches))),
                         key=lambda item: item[0])
            current.append(prefix)
            total = prefix[0] + w_matches
            if total > best[0]:
                best = (total, prefix[1] + (i + a, j + a, v.index(w_matches)))
        prior = current
    return a + w - best[0], best[1]


def reverse(x, y, a, w, n):
    nx, ny = len(x) - a - w + 1, len(y) - a - w + 1
    addr = diagonal_scores(x, y, a, nx, ny, n)
    warn = diagonal_scores(x[a:], y[a:], w, nx, ny, n)
    south = [0] * (ny + 1)
    best = 0
    for i in range(nx - 1, -1, -1):
        row = [0] * (ny + 1)
        for j in range(ny - 1, -1, -1):
            row[j] = max(south[j], row[j + 1], max(warn[i][j]))
            best = max(best, max(addr[i][j]) + row[j])
        south = row
    return a + w - best


def paired(x, y, a, w, n, independent=None):
    if min(len(x), len(y)) < a + w:
        return None
    defect, positions = forward(x, y, a, w, n)
    u, v = independent if independent is not None else (x, y)
    ai, aj, ad, wi, wj, wd = positions
    assert ai + a <= wi and aj + a <= wj
    assert a + w - count_delta(u, v, ai, aj, a, ad, n) - count_delta(u, v, wi, wj, w, wd, n) == defect
    assert reverse(u, v, a, w, n) == defect
    return defect, positions


def tiny(seed):
    rng = random.Random(seed)
    n = 5
    a, w = rng.randint(2, 4), rng.randint(2, 4)
    x, y = tuple(tuple(rng.randrange(n) for _ in range(a + w + rng.randrange(5))) for _ in range(2))
    peak = 0
    for i, j in product(range(len(x) - a - w + 1), range(len(y) - a - w + 1)):
        for k, l in product(range(i + a, len(x) - w + 1), range(j + a, len(y) - w + 1)):
            for d, e in product(range(n), repeat=2):
                count = count_delta(x, y, i, j, a, d, n) + count_delta(x, y, k, l, w, e, n)
                peak = max(peak, count)
    assert paired(x, y, a, w, n)[0] == a + w - peak


def positive(seed):
    (_, (x, y)), meta = control_packets(seed)
    a, w = len(ADDRESS), len(WARNING)
    (i, k), (j, l) = [(u + 1, v + 1) for u, v in meta["plant_body_starts"]]
    ad, wd = meta["crossed_offsets"]
    replay = (count_delta(x, y, i, j, a, ad, RANK_COUNT), count_delta(x, y, k, l, w, wd, RANK_COUNT))
    defect, _ = paired(x[2:], y[2:], a, w, RANK_COUNT)
    return {**meta, "planted_agreements": replay, "minimum_defect": defect}


def negative(seed):
    rng = random.Random(seed)
    pool = rng.sample([rank for rank in range(RANK_COUNT) if rank != 66], 5)
    wires = []
    for ranks in (pool[:2], pool[2:]):
        widths = [rng.randint(12, 20) for _ in range(10)]
        phase = rng.randrange(len(ranks))
        payload = [ranks[(j + phase) % len(ranks)] for j in range(sum(widths) - 2)]
        values = [rng.choice(ranks), 66, *payload]
        visits = physical_visits(chartless_row_render(widths, values))
        assert [visit.glyph for visit in visits] == values
        wires.append(tuple(values[2:]))
    a, w = len(ADDRESS), len(WARNING)
    result = paired(*wires, a, w, RANK_COUNT)[0]
    assert result >= a // 3 + w // 3
    return {"seed": seed, "minimum_defect": result}


def main():
    start = time.monotonic()
    rng = random.Random(SEED)
    for _ in range(128):
        tiny(rng.getrandbits(64))
    original = random.Random(CONTROL_SEED)
    for _ in range(128):
        original.getrandbits(64)
    positives = [positive(original.getrandbits(64)) for _ in range(24)]
    negatives = [negative(rng.getrandbits(64)) for _ in range(24)]
    original_wires, reconstructed = (glyph_sequences(r()) for r in (csv_panels, read_eyes))
    eye = {}
    for raw in (2, 25):
        pairs = {}
        for u, v in combinations(original_wires, 2):
            name = f"{short_name(u)}/{short_name(v)}"
            x, y = original_wires[u][raw:], original_wires[v][raw:]
            other = reconstructed[u][raw:], reconstructed[v][raw:]
            result = paired(x, y, len(ADDRESS), len(WARNING), RANK_COUNT, independent=other)
            if result is None:
                pairs[name] = None
                continue
            n, (i, j, d, k, l, e) = result
            pairs[name] = {"minimum": n, "body_starts": [(i + raw - 1, k + raw - 1),
                                                         (j + raw - 1, l + raw - 1)],
                           "offsets": (d, e)}
        eye[str(raw - 1)] = pairs
    receipt = {"seed": SEED, "tiny_exhaustions": 128, "positive": positives, "negative": negatives,
               "positive_calls": sum(r["planted_agreements"] == (len(ADDRESS), len(WARNING))
                                     and r["minimum_defect"] == 0 for r in positives),
               "wrong_calls": sum(r["minimum_defect"] <= 8 for r in negatives),
               "eye_minimum": {k: min(p["minimum"] for p in v.values() if p) for k, v in eye.items()},
               "eye": eye, "seconds": time.monotonic() - start}
    out = ROOT / "results/work/W448/GAP_RESET.json"
    out.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print({k: receipt[k] for k in ("positive_calls", "wrong_calls", "eye_minimum", "seconds")})


if __name__ == "__main__":
    main()
