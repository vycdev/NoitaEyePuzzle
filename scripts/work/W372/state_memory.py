"""Audit exact state merge counts and replay physical common-suffix pairs."""

from collections import Counter, defaultdict
from itertools import product
from math import comb
from statistics import median
import subprocess
from time import process_time

import replay
import samples
from model import (
    BASE_KEYS, B_VALUES, BULK, OUT, PALETTES, RADIX, START_DRAWS, TRAIN,
    encrypt, pin, rng_for, utc, write,
)

HOPS = (1, 4, 8, 16, 24, 32, 64, 96, 128)
LABELS = RADIX + 1
STATE_COUNT = LABELS * RADIX
KEY_PAIRS = comb(STATE_COUNT, 2)


def one_step(charts):
    census = {}
    for b in B_VALUES:
        modular = Counter()
        for v in range(LABELS):
            residue_counts = Counter((b * u) % RADIX for u in range(LABELS) if u != v)
            modular.update(residue_counts.values())
            modular[0] += RADIX - len(residue_counts)
        for z in range(RADIX):
            outputs = Counter((v, charts[v][(z + b * u + v**2) % RADIX])
                              for u, v in product(range(LABELS), repeat=2) if u != v)
            histogram = Counter(outputs.values())
            histogram[0] = STATE_COUNT - len(outputs)
            assert histogram == modular
        pairs = sum(comb(n, 2) * number for n, number in modular.items())
        census[str(b)] = {"indegrees": sorted(modular.items()), "merged_pairs": pairs,
                          "possible_distinct_pairs": KEY_PAIRS}
    return census


def uniform_window(starts, n, used, rng):
    cache = starts.index
    if ("all", n) not in cache:
        cache["all", n] = [(runo, lo) for h in starts.source for runo, lo in starts.eligible(h, n)]
    for _ in range(START_DRAWS):
        runo, lo = rng.choice(cache["all", n])
        hi = lo + n
        if all(runo != other or hi <= start or lo >= end for other, start, end in used):
            return [runo, lo, hi], list(starts.runos[runo][lo:hi])
    raise samples.Exhausted(f"No nonoverlapping uniform window of length {n}")


def paths_for(books):
    for language, runos in books.items():
        starts = samples.Starts(runos, TRAIN)
        for ordinal, (k, a, b) in enumerate(BASE_KEYS):
            for draw in range(2):
                seed = ("state-memory", language, ordinal, draw)
                interval, text = uniform_window(starts, 129, [], rng_for(*seed, "natural"))
                values = [(k + q + a * p) % RADIX for p, q in zip(text, text[1:])]
                yield b, "natural", language, interval, values
                shuffled = values[:]
                rng_for(*seed, "shuffle").shuffle(shuffled)
                assert Counter(shuffled) == Counter(values)
                yield b, "shuffled", language, interval, shuffled
    for b, shift in product(B_VALUES, range(RADIX)):
        yield b, "constant", None, None, [shift] * HOPS[-1]


def trace_literal(shifts, tap, charts):
    states = [(u, v) for u, v in product(range(LABELS), repeat=2) if u != v]
    points = []
    mappers = []
    for z in range(RADIX):
        mappers.append({(u, v): (v, charts[v][(z + tap * u + v**2) % RADIX])
                        for u, v in states})
    for hop, z in enumerate(shifts, 1):
        lookup = mappers[z]
        states = [lookup[state] for state in states]
        if hop in HOPS:
            counts = Counter(states)
            points.append((len(counts), sum(comb(n, 2) for n in counts.values())))
    return points


def aggregate_paths(paths, one, charts):
    input_path = BULK / "state_paths.txt"
    output_path = BULK / "state_images.txt"
    with input_path.open("x") as stream:
        for index, (b, _, _, _, shifts) in enumerate(paths):
            stream.write(" ".join(map(str, (index, B_VALUES.index(b), *shifts))) + "\n")
    with input_path.open() as inputs, output_path.open("x") as output:
        subprocess.run([str(BULK / "state_images")], stdin=inputs, stdout=output, check=True,
                       timeout=600)
    by_arm = defaultdict(list)
    traces = {}
    with output_path.open() as stream:
        for row in stream:
            index, *counts = map(int, row.split())
            b, arm, _, _, _ = paths[index]
            pairs = list(zip(counts[::2], counts[1::2]))
            assert len(pairs) == len(HOPS)
            assert pairs[0][1] == one[str(b)]["merged_pairs"]
            assert pairs[0][0] == STATE_COUNT - one[str(b)]["indegrees"][0][1]
            assert all(live <= old_live and merged >= old_merged
                       for (old_live, old_merged), (live, merged) in zip(pairs, pairs[1:]))
            traces[index] = pairs
            by_arm[b, arm].append(index)
    assert len(traces) == len(paths)
    rows = []
    independent = 0
    for (b, arm), indices in sorted(by_arm.items()):
        for index in rng_for("state-memory", b, arm, "audit").sample(indices, 4):
            assert traces[index] == trace_literal(paths[index][-1], b, charts)
            independent += 1
        measures = []
        for j, hop in enumerate(HOPS):
            alive, joins = zip(*(traces[index][j] for index in indices))
            measures.append({"steps": hop, "distinct_running_states": [min(alive), median(alive), max(alive)],
                             "merged_distinct_start_pairs": [min(joins), median(joins), max(joins)]})
        rows.append({"b": b, "arm": arm, "paths": len(indices), "measures": measures})
    return {"paths": len(paths), "independently_replayed": independent,
            "input": pin(input_path), "count_output": pin(output_path), "strata": rows}


def pair_control(books):
    results = []
    for language, runos in books.items():
        starts = samples.Starts(runos, TRAIN)
        for b in B_VALUES:
            summaries = {"common": Counter(), "matched": Counter()}
            first = {"common": Counter(), "matched": Counter()}
            for draw in range(96):
                rng = rng_for("state-memory", "physical", language, b, draw)
                used = []
                lo, p = uniform_window(starts, 24, used, rng)
                used.append(lo)
                try:
                    hi, q = starts.window(p[0], 24, used, rng)
                    used.append(hi)
                    continuation, tail = uniform_window(starts, 74, used, rng)
                    used.append(continuation)
                    comparison, other = uniform_window(starts, 74, used, rng)
                    used.append(comparison)
                except samples.Exhausted:
                    for values in summaries.values():
                        values["source_cap"] += 1
                    continue
                assert len(used) == 4 and p[0] == q[0]
                for i, (n, start, end) in enumerate(used):
                    assert all(n != m or end <= begin or start >= finish
                               for m, begin, finish in used[:i])
                key = (rng.randrange(RADIX), rng.choice((1, -1, 3)), b, p[0])
                left_plain, common_plain, matched_plain = p + tail, q + tail, q + other
                left, common, matched = [encrypt(body, key) for body in
                                         (left_plain, common_plain, matched_plain)]
                assert [left, common, matched] == [replay.emit(body, key) for body in
                                                   (left_plain, common_plain, matched_plain)]
                for now in range(25, 98):
                    previous_labels_agree = left[now - 1] == common[now - 1]
                    zero_bias = b * (left[now - 2] - common[now - 2]) % RADIX == 0
                    assert (left[now - 1:now + 1] == common[now - 1:now + 1]) == (
                        previous_labels_agree and zero_bias
                    )
                for arm, wire in (("common", common), ("matched", matched)):
                    joins = [left[hop - 1:hop + 1] == wire[hop - 1:hop + 1]
                             for hop in range(24, 98)]
                    totals = summaries[arm]
                    totals["complete"] += 1
                    totals["ends_equal"] += int(joins[-1])
                    if any(joins):
                        joined = joins.index(True)
                        first[arm][joined + 1] += 1
                        totals["ever_equal"] += 1
                        totals["persistently_joined_after_first"] += int(all(joins[joined:]))
                        if arm == "common":
                            assert all(joins[joined:])
            results.append({"language": language, "b": b, "totals": summaries,
                            "first_pair_cell": {arm: sorted(counts.items())
                                                for arm, counts in first.items()}})
    return results


def main():
    before = process_time()
    charts = replay.charts_for(RADIX)
    one = one_step(charts)
    books = samples.load_books()
    aggregate = aggregate_paths(list(paths_for(books)), one, charts)
    trials = pair_control(books)
    write(OUT / "state_memory.json", {"utc": utc(), "python_cpu_seconds": process_time() - before,
                                      "one_step": one, "exact_state_paths": aggregate,
                                      "seeded_physical_pairs": trials})


if __name__ == "__main__":
    main()
