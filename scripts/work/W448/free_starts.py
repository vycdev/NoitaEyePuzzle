"""Follow-up 1: every contiguous literal window and a wrapping rank offset."""

import json
import random
import time
from collections import Counter, defaultdict
from itertools import combinations

from screen import ADDRESS, WARNING, ROOT, RANK_COUNT, csv_panels, fill, partition, read_eyes, short_name
from screen import chartless_row_render, physical_visits, write_clause

SEED = 20261211449
KNOWN = tuple((i, ADDRESS.index(token)) for i, token in enumerate(WARNING) if token in ADDRESS)
TOKENS = tuple(sorted(set(ADDRESS + WARNING)))


def glyph_sequences(panels):
    return {name: tuple(visit.glyph for visit in panel) for name, panel in panels.items()}


def windows(values, tokens, replay=None):
    signature = partition(tokens)
    accepted = []
    for pos in range(2, len(values) - len(tokens) + 1):
        segment = values[pos:pos + len(tokens)]
        exact = partition(segment) == signature
        if replay is not None:
            rows = replay[pos:pos + len(tokens)]
            last = tuple(visit.glyph for visit in rows)
            assert last == segment
            assert exact == all((tokens[i] == tokens[j]) == (last[i] == last[j])
                                for i, j in combinations(range(len(tokens)), 2))
        if exact:
            accepted.append((pos, segment))
    return accepted


def local_placements(address, warning):
    combined = partition(ADDRESS + WARNING)
    return [(a, w, left, right) for a, left in address for w, right in warning
            if w >= a + len(ADDRESS) and partition(left + right) == combined]


def transfers(local):
    results = []
    for a, b in combinations(local, 2):
        for p, q, first, warning in local[a]:
            for r, s, second, other_warning in local[b]:
                delta = (second[0] - first[0]) % RANK_COUNT
                if any((y - x) % RANK_COUNT != delta for x, y in zip(first, second)):
                    continue
                forecasts = tuple((s + w - 1, (first[t] + delta) % RANK_COUNT, other_warning[w])
                                  for w, t in KNOWN)
                if len(forecasts) < 8 or len({WARNING[i] for i, _ in KNOWN}) < 4:
                    continue
                if any(expected != actual for _, expected, actual in forecasts):
                    continue
                if any((y - x) % RANK_COUNT != delta for x, y in zip(warning, other_warning)):
                    continue
                chart = dict(zip(ADDRESS + WARNING, first + warning))
                assert len(chart) == len(set(chart.values()))
                for left, right, d in ((first, warning, 0), (second, other_warning, delta)):
                    assert tuple((chart[t] + d) % RANK_COUNT for t in ADDRESS) == left
                    assert tuple((chart[t] + d) % RANK_COUNT for t in WARNING) == right
                results.append((a, b, p, q, r, s, delta, forecasts))
    return results


def exact_menu(seqs, physical=None):
    census, local = {}, {}
    for name, values in seqs.items():
        replay = physical[name] if physical is not None else None
        a, w = (windows(values, tokens, replay) for tokens in (ADDRESS, WARNING))
        local[name] = local_placements(a, w)
        census[short_name(name)] = {
            "tested": [max(0, len(values) - len(tokens) - 1) for tokens in (ADDRESS, WARNING)],
            "exact_address_body_starts": [pos - 1 for pos, _ in a],
            "exact_warning_body_starts": [pos - 1 for pos, _ in w],
            "local_two_span": len(local[name]),
        }
    return census, transfers(local)


def steps(values):
    return bytes((y - x) % RANK_COUNT for x, y in zip(values, values[1:]))


def has_shared_substring(step_sequences, width):
    earlier = set()
    for seq in step_sequences:
        current = {seq[i:i + width] for i in range(len(seq) - width + 1)}
        if earlier.intersection(current):
            return True
        earlier.update(current)
    return False


def maximum_run(seqs, raw_floor):
    difference_wires = [steps(v[raw_floor:]) for v in seqs.values()]
    lo, hi = 0, sorted(map(len, difference_wires))[-2] + 1
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if has_shared_substring(difference_wires, mid):
            lo = mid
        else:
            hi = mid
    return lo + 1


def direct_pair_runs(seqs, raw_floor):
    reports = {}
    for a, b in combinations(seqs, 2):
        x, y = seqs[a], seqs[b]
        best = (0, None, None, None)
        for diagonal in range(raw_floor - len(x) + 1, len(y) - raw_floor):
            previous, run = None, 0
            bounds = range(max(raw_floor, raw_floor - diagonal), min(len(x), len(y) - diagonal))
            for i in bounds:
                j = i + diagonal
                delta = (y[j] - x[i]) % RANK_COUNT
                run = run + 1 if delta == previous else 1
                previous = delta
                if run > best[0]:
                    best = (run, i - run + 1, j - run + 1, delta)
        length, start, target, delta = best
        assert [(a + delta) % RANK_COUNT for a in x[start:start + length]] == list(y[target:target + length])
        reports[f"{short_name(a)}/{short_name(b)}"] = (length, start - 1, target - 1, delta)
    return reports


def null_bits(visits):
    seqs = glyph_sequences(visits)
    groups = defaultdict(list)
    for pos in range(25, min(map(len, seqs.values())) - 1, 2):
        key = tuple((panel[pos].pair, panel[pos].rail) for panel in visits.values())
        groups[key].append(pos)
    bits = []
    for group in groups.values():
        for i, j in zip(group[::2], group[1::2]):
            if all(v[i] == v[j] for v in seqs.values()):
                continue
            if all(v[j] not in (v[i - 1], v[i + 1]) and v[i] not in (v[j - 1], v[j + 1])
                   for v in seqs.values()):
                bits.append((i, j))
    assert len({pos for bit in bits for pos in bit}) == 2 * len(bits)
    assert all(pos % 2 == 1 for bit in bits for pos in bit)
    return bits


def swapped(seqs, bits, mask):
    result = {}
    for name, values in seqs.items():
        wire = list(values)
        for bit, (i, j) in enumerate(bits):
            if mask & (1 << bit):
                wire[i], wire[j] = wire[j], wire[i]
        result[name] = tuple(wire)
    return result


def strata(visits, sequence):
    return Counter((visit.pair, visit.rail, rank) for visit, rank in zip(visits, sequence))


def assert_null_invariants(seqs, physical, trial, baseline_strata, columns):
    for name, wire in trial.items():
        assert wire[:25] == seqs[name][:25]
        assert strata(physical[name], wire) == baseline_strata[name]
        assert all(x != y for x, y in zip(wire[1:], wire[2:]))
    assert Counter(zip(*trial.values())) == columns


def modular_chart(chart, delta):
    return {token: (rank + delta) % RANK_COUNT for token, rank in chart.items()}


def physical_panel(widths, start, warning, chart, warning_chart, filler_seed):
    reserved = {1: 66}
    write_clause(reserved, start, ADDRESS, chart)
    write_clause(reserved, warning, WARNING, warning_chart)
    wire = fill(sum(widths), reserved, filler_seed)
    visits = physical_visits(chartless_row_render(widths, wire))
    assert list(visit.glyph for visit in visits) == wire
    assert tuple(wire[start:start + len(ADDRESS)]) == tuple(chart[t] for t in ADDRESS)
    assert tuple(wire[warning:warning + len(WARNING)]) == tuple(warning_chart[t] for t in WARNING)
    return visits


def known_answer(seed):
    rng = random.Random(seed)
    names = ("east1", "west1")
    widths = {name: [rng.randint(12, 20) for _ in range(10)] for name in names}
    start = {name: rng.randint(2, 35) for name in names}
    warning = {name: start[name] + len(ADDRESS) + rng.randint(0, 16) for name in names}
    first = rng.randint(67, 82)
    delta = rng.randint(18, 65)
    excluded = {66, (66 - delta) % RANK_COUNT, first}
    chart = {ADDRESS[0]: first}
    rest = [t for t in TOKENS if t != ADDRESS[0]]
    chart.update(zip(rest, rng.sample([rank for rank in range(RANK_COUNT) if rank not in excluded], len(rest))))
    target = modular_chart(chart, delta)
    assert target[ADDRESS[0]] < first
    other = []
    for alternative in range(RANK_COUNT):
        if alternative == delta:
            continue
        alternate = modular_chart(chart, alternative)
        if any(alternate[token] == 66 for token in WARNING):
            continue
        if warning[names[1]] == start[names[1]] + len(ADDRESS) and alternate[WARNING[0]] == target[ADDRESS[-1]]:
            continue
        other.append(alternative)
    crossed = rng.choice(other)
    a, b = names
    a_seed, b_seed = rng.getrandbits(64), rng.getrandbits(64)
    shared = physical_panel(widths[a], start[a], warning[a], chart, chart, a_seed)
    good = {a: shared, b: physical_panel(widths[b], start[b], warning[b], target, target, b_seed)}
    wrong = {a: shared, b: physical_panel(widths[b], start[b], warning[b],
                                         target, modular_chart(chart, crossed), b_seed)}
    _, positives = exact_menu(glyph_sequences(good), good)
    _, negatives = exact_menu(glyph_sequences(wrong), wrong)
    required = (a, b, start[a], warning[a], start[b], warning[b], delta)
    return {
        "seed": seed, "true_coordinates_raw": required, "wrong_warning_offset": crossed,
        "true_call": any(row[:7] == required for row in positives),
        "positive_calls": len(positives), "wrong_calls": len(negatives),
        "forecasts": [row[-1] for row in positives if row[:7] == required],
    }


def main():
    started = time.monotonic()
    rng = random.Random(SEED)
    controls = [known_answer(rng.getrandbits(64)) for _ in range(24)]
    physical = read_eyes()
    csv_visits = csv_panels()
    assert csv_visits == physical
    seqs = glyph_sequences(csv_visits)
    census, exact = exact_menu(seqs, physical)
    runs = [maximum_run(seqs, floor) for floor in (2, 25)]
    replays = [direct_pair_runs(seqs, floor) for floor in (2, 25)]
    assert runs == [max(row[0] for row in result.values()) for result in replays]
    bits = null_bits(physical)
    assert bits
    masks, null_scores = set(), []
    baseline_strata = {n: strata(physical[n], wire) for n, wire in seqs.items()}
    columns = Counter(zip(*seqs.values()))
    for _ in range(399):
        draw = random.Random(rng.getrandbits(64))
        mask = draw.getrandbits(len(bits))
        masks.add(mask)
        trial = swapped(seqs, bits, mask)
        assert_null_invariants(seqs, physical, trial, baseline_strata, columns)
        _, witnesses = exact_menu(trial)
        null_scores.append((len(witnesses), *[maximum_run(trial, floor) for floor in (2, 25)]))
    eye_scores = [len(exact), *runs]
    results = {
        "seed": SEED, "controls": controls,
        "positive_calls": sum(c["true_call"] for c in controls),
        "wrong_calls": sum(c["wrong_calls"] > 0 for c in controls),
        "eye_windows": census, "eye_transfers": exact, "eye_scores": eye_scores,
        "pair_replay": replays, "exchanges_raw": bits, "distinct_masks": len(masks),
        "null_scores": null_scores,
        "inclusive_tails": [(1 + sum(row[i] >= value for row in null_scores)) / 400
                            for i, value in enumerate(eye_scores)],
        "seconds": time.monotonic() - started,
    }
    out = ROOT / "results/work/W448/FREE_STARTS.json"
    out.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    print({k: results[k] for k in ("positive_calls", "wrong_calls", "eye_scores",
                                  "distinct_masks", "inclusive_tails", "seconds")})
    print(census)


if __name__ == "__main__":
    main()
