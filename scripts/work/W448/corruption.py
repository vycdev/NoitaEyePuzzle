"""Follow-up 2: exact necessary condition for bounded substitutions."""

import json
import random
import time
from itertools import combinations, product

from free_starts import glyph_sequences, modular_chart
from screen import ADDRESS, WARNING, ROOT, RANK_COUNT, csv_panels, fill, read_eyes, short_name
from screen import chartless_row_render, physical_visits, write_clause

SEED = 20261211450


def counts_for_window(x, y, i, j, width, n):
    counts = [0] * n
    for a, b in zip(x[i:i + width], y[j:j + width]):
        counts[(b - a) % n] += 1
    return counts


def forward_prefix(x, y, a, w, n):
    nx, ny = len(x) - a - w + 1, len(y) - a - w + 1
    if nx < 1 or ny < 1:
        return None
    ranks = range(n)
    empty = [0] * n
    prior = [empty] * (ny + 1)
    best = (-1, 0, 0, 0)
    for i in range(nx):
        current = [empty]
        for j in range(ny):
            address = counts_for_window(x, y, i, j, a, n)
            warning = counts_for_window(x, y, i + a, j + a, w, n)
            above, left = prior[j + 1], current[-1]
            prefix = [max(u, v, t) for u, v, t in zip(above, left, address)]
            current.append(prefix)
            total = [u + v for u, v in zip(prefix, warning)]
            matches = max(total)
            if matches > best[0]:
                best = (matches, i + a, j + a, next(d for d in ranks if total[d] == matches))
        prior = current
    matches, wi, wj, delta = best
    ci, cj = max(product(range(wi - a + 1), range(wj - a + 1)),
                 key=lambda ij: count_delta(x, y, *ij, a, delta, n))
    assert count_delta(x, y, ci, cj, a, delta, n) + count_delta(x, y, wi, wj, w, delta, n) == matches
    return a + w - matches, (ci, cj, wi, wj, delta)


def count_delta(x, y, i, j, width, delta, n):
    return sum((v - u) % n == delta for u, v in zip(x[i:i + width], y[j:j + width]))


def diagonal_scores(x, y, width, nx, ny, n):
    """Build histograms by advancing along diagonals, not by reslicing windows."""
    grid = [[None] * ny for _ in range(nx)]
    for diagonal in range(1 - nx, ny):
        i, j = max(0, -diagonal), max(0, diagonal)
        differences = [(v - u) % n for u, v in zip(x[i:], y[j:])]
        histogram = bytearray(n)
        for t in differences[:width]:
            histogram[t] += 1
        for offset in range(min(nx - i, ny - j)):
            if offset:
                histogram[differences[offset - 1]] -= 1
                histogram[differences[offset + width - 1]] += 1
            grid[i + offset][j + offset] = bytes(histogram)
    return grid


def reverse_suffix(x, y, a, w, n):
    nx, ny = len(x) - a - w + 1, len(y) - a - w + 1
    if nx < 1 or ny < 1:
        return None
    addr = diagonal_scores(x, y, a, nx, ny, n)
    warn = diagonal_scores(x[a:], y[a:], w, nx, ny, n)
    empty = bytes(n)
    south = [empty] * (ny + 1)
    best = 0
    for i in reversed(range(nx)):
        row = [None] * ny + [empty]
        for j in reversed(range(ny)):
            suffix = bytes(max(u, v, t) for u, v, t in zip(south[j], row[j + 1], warn[i][j]))
            row[j] = suffix
            best = max(best, max(u + v for u, v in zip(suffix, addr[i][j])))
        south = row
    return a + w - best


def brute(x, y, a, w, n):
    best = a + w
    for ai, aj in product(range(len(x) - a - w + 1), range(len(y) - a - w + 1)):
        for wi, wj in product(range(ai + a, len(x) - w + 1), range(aj + a, len(y) - w + 1)):
            for delta in range(n):
                matches = count_delta(x, y, ai, aj, a, delta, n) + count_delta(x, y, wi, wj, w, delta, n)
                best = min(best, a + w - matches)
    return best


def tiny_control(seed):
    rng = random.Random(seed)
    n = 5
    a, w = rng.randint(2, 4), rng.randint(2, 4)
    x = tuple(rng.randrange(n) for _ in range(a + w + rng.randrange(5)))
    y = tuple(rng.randrange(n) for _ in range(a + w + rng.randrange(5)))
    assert forward_prefix(x, y, a, w, n)[0] == reverse_suffix(x, y, a, w, n) == brute(x, y, a, w, n)


def set_spans(address, warning, tokens1, tokens2):
    reserved = {1: 66}
    reserved.update(zip(range(address, address + len(tokens1)), tokens1))
    reserved.update(zip(range(warning, warning + len(tokens2)), tokens2))
    return reserved


def no_double_small(rng, palette, count):
    wire = [rng.choice(palette)]
    for _ in range(count - 1):
        wire.append(rng.choice([x for x in palette if x != wire[-1]]))
    return tuple(wire)


def control_packets(seed):
    rng = random.Random(seed)
    a, w = len(ADDRESS), len(WARNING)
    widths = [[rng.randint(12, 20) for _ in range(10)] for _ in range(2)]
    starts = [rng.randint(2, 35) for _ in range(2)]
    late = [start + a + rng.randint(0, 16) for start in starts]
    delta = rng.randrange(1, RANK_COUNT)
    types = sorted(set(ADDRESS + WARNING))
    legal = [rank for rank in range(RANK_COUNT) if 66 not in (rank, (rank + delta) % RANK_COUNT)]
    chart = dict(zip(types, rng.sample(legal, len(types))))
    chart_target = modular_chart(chart, delta)
    good = []
    changes = rng.sample(range(a + w), 8)
    for index, key in enumerate((chart, chart_target)):
        reserved = {1: 66}
        write_clause(reserved, starts[index], ADDRESS, key)
        write_clause(reserved, late[index], WARNING, key)
        for pos in changes[4 * index:4 * index + 4]:
            raw = starts[index] + pos if pos < a else late[index] + pos - a
            avoid = {66, reserved[raw], reserved.get(raw - 1), reserved.get(raw + 1)}
            reserved[raw] = rng.choice([rank for rank in range(RANK_COUNT) if rank not in avoid])
        good.append(reserved)
    train_a = no_double_small(rng, (5, 6, 7), a)
    train_w = no_double_small(rng, (24, 25, 26), w)
    offset_a, offset_w = rng.randint(12, 16), rng.randint(45, 49)
    wrong = [
        set_spans(starts[0], late[0], train_a, train_w),
        set_spans(starts[1], late[1], [t + offset_a for t in train_a], [t + offset_w for t in train_w]),
    ]
    assert {(b - a) % RANK_COUNT for a in range(5, 8) for b in range(5 + offset_a, 8 + offset_a)}.isdisjoint(
        {(b - a) % RANK_COUNT for a in range(24, 27) for b in range(24 + offset_w, 27 + offset_w)}
    )
    filler = [rng.getrandbits(64) for _ in range(2)]
    packets = []
    for packet in (good, wrong):
        sequences = []
        for reserved, layout, fill_seed in zip(packet, widths, filler):
            glyphs = fill(sum(layout), reserved, fill_seed)
            replayed = physical_visits(chartless_row_render(layout, glyphs))
            assert list(visit.glyph for visit in replayed) == glyphs
            sequences.append(tuple(visit.glyph for visit in replayed))
        packets.append(tuple(sequences))
    meta = {"seed": seed, "plant_body_starts": [(u - 1, v - 1) for u, v in zip(starts, late)],
            "delta": delta, "changed_clause_positions": changes, "crossed_offsets": (offset_a, offset_w)}
    return packets, meta


def full_control(seed):
    packets, meta = control_packets(seed)
    a, w = len(ADDRESS), len(WARNING)
    starts, late = zip(*[(i + 1, j + 1) for i, j in meta["plant_body_starts"]])
    x, y = packets[0]
    delta = meta["delta"]
    assert count_delta(x, y, *starts, a, delta, RANK_COUNT) + count_delta(
        x, y, *late, w, delta, RANK_COUNT
    ) == a + w - 8
    minima = []
    for x, y in packets:
        forward = forward_prefix(x[2:], y[2:], a, w, RANK_COUNT)[0]
        assert forward == reverse_suffix(x[2:], y[2:], a, w, RANK_COUNT)
        minima.append(forward)
    return {**meta, "positive_minimum": minima[0], "negative_minimum": minima[1]}


def eye_minima(sequences, physical, raw_floor):
    results = {}
    a, w = len(ADDRESS), len(WARNING)
    for p, q in combinations(sequences, 2):
        x, y = sequences[p][raw_floor:], sequences[q][raw_floor:]
        left, right = (tuple(visit.glyph for visit in physical[name][raw_floor:]) for name in (p, q))
        result = forward_prefix(x, y, a, w, RANK_COUNT)
        name = f"{short_name(p)}/{short_name(q)}"
        if result is None:
            assert reverse_suffix(left, right, a, w, RANK_COUNT) is None
            results[name] = None
            continue
        defect, (i, j, k, l, delta) = result
        assert defect == reverse_suffix(left, right, a, w, RANK_COUNT)
        wrong = [
            [offset for offset, (u, v) in enumerate(zip(left[s:s + n], right[t:t + n]))
             if (v - u) % RANK_COUNT != delta]
            for s, t, n in ((i, j, a), (k, l, w))
        ]
        assert sum(map(len, wrong)) == defect
        results[name] = {
            "minimum": defect, "offset": delta, "body_starts": (
                (i + raw_floor - 1, k + raw_floor - 1), (j + raw_floor - 1, l + raw_floor - 1)
            ), "relative_defects": wrong,
        }
    return results


def main():
    started = time.monotonic()
    rng = random.Random(SEED)
    for _ in range(128):
        tiny_control(rng.getrandbits(64))
    controls = [full_control(rng.getrandbits(64)) for _ in range(24)]
    physical = read_eyes()
    csv_visits = csv_panels()
    assert csv_visits == physical
    sequences = glyph_sequences(csv_visits)
    eye = {str(floor - 1): eye_minima(sequences, physical, floor) for floor in (2, 25)}
    minima = {key: min(row["minimum"] for row in value.values() if row is not None)
              for key, value in eye.items()}
    results = {
        "seed": SEED, "tiny_exhaustions": 128, "controls": controls,
        "positive_calls": sum(c["positive_minimum"] <= 8 for c in controls),
        "wrong_calls": sum(c["negative_minimum"] <= 8 for c in controls),
        "eye_minimum": minima, "eye": eye, "seconds": time.monotonic() - started,
    }
    out = ROOT / "results/work/W448/CORRUPTION.json"
    out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print({k: results[k] for k in ("positive_calls", "wrong_calls", "eye_minimum", "seconds")})


if __name__ == "__main__":
    main()
