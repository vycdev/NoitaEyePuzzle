"""Census of adjacent equal ciphertext glyphs on continuous Kalevala windows."""

import itertools
import json
import random
import sys
import time
from array import array
from collections import Counter
from fractions import Fraction
from math import inf

from trial import LENGTHS, NOTE, RESULT, ROOT, TITLES, digest, menu, steps, total, trace
from common_naming import cardinality

SEEDS = {"EN": 202612054078, "FI": 202612054079}
CAP = 900
MOD = 83
REGULAR = steps(TITLES)
IGNORED = {"one-shot": (34,), "repeat-35": (34, 69, 104)}


def load_editions():
    # W060's standalone scripts resolve their peer modules by directory.
    sys.path.insert(0, str(ROOT / "scripts/work/W060"))
    try:
        from work.W060.gate import EDITIONS, halves
        return {code: (path, halves(code)[1]) for code, path in EDITIONS.items()}
    finally:
        sys.path.pop(0)


def spent(deadline):
    if time.process_time() >= deadline:
        raise TimeoutError


def differences(text):
    return bytes((a - b) % MOD for a, b in zip(text, text[1:]))


def step_prefixes(deltas):
    return [
        array("I", itertools.accumulate(
            (delta == REGULAR[(i - start_residue) % 14] for i, delta in enumerate(deltas)),
            initial=0,
        ))
        for start_residue in range(14)
    ]


def shifted_start_masks(deltas, amounts):
    masks = {amount: bytearray((len(deltas) + 7) // 8) for amount in amounts}
    for pos, delta in enumerate(deltas):
        if delta in masks:
            masks[delta][pos // 8] |= 1 << (pos % 8)
    return {amount: int.from_bytes(mask, "little") for amount, mask in masks.items()}


def advances(offer, length):
    phase = trace(offer, length)
    return tuple((b - a) % MOD for a, b in zip(phase, phase[1:]))[:length - 1]


def literal_doubles(text, switches, ignored=()):
    phase = 0
    wire = [text[0]]
    for rank, advance in zip(text[1:], switches):
        phase = (phase + advance) % MOD
        wire.append((rank + phase) % MOD)
    return sum(a == b and t not in ignored for t, (a, b) in enumerate(zip(wire, wire[1:])))


def census(text, offers, rng, deadline):
    deltas = differences(text)
    prefixes = step_prefixes(deltas)
    exception = total(offers[0].title) % MOD
    masks = shifted_start_masks(deltas, set(REGULAR) | {exception})
    result = {}
    audits = 0
    for length in LENGTHS:
        spent(deadline)
        edge_count = length - 1
        windows = len(text) - edge_count
        start_mask = (1 << windows) - 1
        clocks = {offer.name: advances(offer, length) for offer in offers}
        ordinary = clocks["regular"]
        replacements = {
            name: tuple((t, before, after) for t, (before, after) in enumerate(zip(ordinary, clock))
                        if before != after)
            for name, clock in clocks.items()
        }
        backup = {"one-shot-free": tuple(t for t in IGNORED["one-shot"] if t < edge_count),
                  "repeat-35-free": tuple(t for t in IGNORED["repeat-35"] if t < edge_count)}
        zero = dict.fromkeys((*clocks, *backup), 0)
        for start in range(windows):
            if start % 4096 == 0:
                spent(deadline)
            prefix = prefixes[start % 14]
            count = prefix[start + edge_count] - prefix[start]
            for name, changes in replacements.items():
                adjusted = count + sum((deltas[start + t] == after) - (deltas[start + t] == before)
                                       for t, before, after in changes)
                zero[name] += adjusted == 0
            for name, skipped in backup.items():
                zero[name] += count == sum(deltas[start + t] == ordinary[t] for t in skipped)

        for name, clock in clocks.items():
            invalid = 0
            for t, shift in enumerate(clock):
                invalid |= masks[shift] >> t
            assert zero[name] == cardinality(start_mask & ~invalid)
        for name, skipped in backup.items():
            invalid = 0
            for t, shift in enumerate(ordinary):
                if t not in skipped:
                    invalid |= masks[shift] >> t
            assert zero[name] == cardinality(start_mask & ~invalid)

        for _ in range(256):
            start = rng.randrange(windows)
            sample = text[start:start + length]
            for clock in clocks.values():
                assert literal_doubles(sample, clock) == sum(
                    deltas[start + t] == step for t, step in enumerate(clock)
                )
                audits += 1
        result[str(length)] = {"starts": windows, "zero_counts": zero}
    product = {}
    for name in zero:
        rate = Fraction(1, 1)
        for length in LENGTHS:
            row = result[str(length)]
            rate *= Fraction(row["zero_counts"][name], row["starts"])
        product[name] = {"numerator": rate.numerator, "denominator": rate.denominator,
                         "approximation": float(rate)}
    return {"by_length": result, "independent_window_product": product,
            "literal_window_replays": audits}


def assignment(cost):
    """Square minimum-cost Hungarian assignment, adapted from W368's dual update."""
    n = len(cost)
    rows = [0] * (n + 1)
    left = [0] * (n + 1)
    right = [0] * (n + 1)
    previous = [0] * (n + 1)
    for row in range(1, n + 1):
        rows[0] = row
        col = 0
        slack = [inf] * (n + 1)
        visited = set()
        while True:
            visited.add(col)
            active = rows[col]
            free = [j for j in range(1, n + 1) if j not in visited]
            for other in free:
                residual = cost[active - 1][other - 1] - left[active] - right[other]
                if residual < slack[other]:
                    previous[other] = col
                    slack[other] = residual
            dest = min(free, key=slack.__getitem__)
            increment = slack[dest]
            for chosen in visited:
                left[rows[chosen]] += increment
                right[chosen] -= increment
            for other in free:
                slack[other] -= increment
            col = dest
            if rows[col] == 0:
                break
        while col != 0:
            source = previous[col]
            rows[col] = rows[source]
            col = source

    order = [0] * n
    for col, row in enumerate(rows[1:]):
        order[row - 1] = col
    assert sorted(order) == list(range(n))
    minimum = sum(cost[row][col] for row, col in enumerate(order))
    assert minimum == sum(left[1:]) + sum(right[1:])
    assert all(left[i + 1] + right[j + 1] <= cost[i][j] for i in range(n) for j in range(n))
    return minimum, order


def subset_minimum(cost):
    # Same-cost columns represent interchangeable title identities. The mixed-
    # radix subset state counts how many from each identical class are used.
    n = len(cost)
    classes = Counter(zip(*cost))
    columns = list(classes)
    limits = list(classes.values())
    multipliers = [1]
    for limit in limits:
        multipliers.append(multipliers[-1] * (limit + 1))
    cache = [inf] * multipliers[-1]
    cache[0] = 0
    for code in range(len(cache) - 1):
        used = [(code // factor) % (limit + 1) for factor, limit in zip(multipliers, limits)]
        row = sum(used)
        for column, count in enumerate(used):
            if count < limits[column]:
                dest = code + multipliers[column]
                candidate = cache[code] + columns[column][row]
                if candidate < cache[dest]:
                    cache[dest] = candidate
    return cache[-1]


def relaxed(rows, ignored):
    counts = [Counter() for _ in range(14)]
    for row in rows:
        for t, delta in enumerate(differences(row)):
            if t not in ignored:
                counts[t % 14][delta] += 1
    cost = [[stage[title_step] for title_step in REGULAR] for stage in counts]
    minimum, order = assignment(cost)
    assert minimum == subset_minimum(cost)
    schedule = [REGULAR[index] for index in order]
    assert minimum == sum(literal_doubles(row, itertools.cycle(schedule), ignored) for row in rows)
    return minimum


def control():
    rng = random.Random(202612054080)
    for size in (2, 3, 4, 5):
        for _ in range(16):
            cost = [[rng.randrange(8) for _ in range(size)] for _ in range(size)]
            result = min(sum(cost[i][j] for i, j in enumerate(order))
                         for order in itertools.permutations(range(size)))
            assert result == assignment(cost)[0] == subset_minimum(cost)
    for edges in IGNORED.values():
        assert relaxed([bytes(97)] * 9, edges) == 0
    return 66


def packet_draw(text, rng):
    origins = []
    packet = []
    for length in LENGTHS:
        for _ in range(1000):
            lo = rng.randrange(len(text) - length + 1)
            hi = lo + length
            if all(hi <= a or b <= lo for a, b in origins):
                origins.append((lo, hi))
                packet.append(text[lo:hi])
                break
        else:
            raise RuntimeError("could not construct a nonoverlapping text packet")
    return packet


def paired_packets(text, offers, seed, deadline):
    rng = random.Random(seed)
    runs = {"source": [], "histogram_shuffle": []}
    for _ in range(99):
        spent(deadline)
        original = packet_draw(text, rng)
        shuffle = [list(row) for row in original]
        for one, two in zip(original, shuffle):
            rng.shuffle(two)
            assert Counter(one) == Counter(two)
        for name, rows in zip(runs, (original, shuffle)):
            literal = {
                offer.name: sum(literal_doubles(row, advances(offer, len(row))) for row in rows)
                for offer in offers
            }
            relaxed_minima = {f"{arm}-any-order": relaxed(rows, ignored)
                              for arm, ignored in IGNORED.items()}
            runs[name].append({**literal, **relaxed_minima})
    return {
        tag: {
            name: {"zero_packets": sum(values[name] == 0 for values in measurements),
                   "minimum_doubles": min(values[name] for values in measurements),
                   "maximum_doubles": max(values[name] for values in measurements)}
            for name in measurements[0]
        }
        for tag, measurements in runs.items()
    }


def main():
    started = time.monotonic()
    start_cpu = time.process_time()
    deadline = start_cpu + CAP
    assert "Follow-up 6 as fixed before running" in NOTE.read_text(encoding="utf-8")
    preflight = control()
    offers = menu()[:5]
    editions = load_editions()
    result = {}
    try:
        for language, (path, text) in editions.items():
            record = {"source": str(path.relative_to(ROOT)), "digest": digest(path),
                      "second_half_length": len(text), "seed": SEEDS[language]}
            result[language] = record
            audit_rng = random.Random(SEEDS[language] + 10)
            record["census"] = census(text, offers, audit_rng, deadline)
            record["paired_packets"] = paired_packets(text, offers, SEEDS[language], deadline)
        status = "exhausted"
    except TimeoutError:
        status = "capped"
    receipt = {"status": status, "controls": preflight, "results": result,
               "process_seconds": time.process_time() - start_cpu,
               "seconds": time.monotonic() - started}
    (RESULT / "source_doubles.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    for language, values in result.items():
        if "census" in values:
            print(language, "window product", {name: rate["approximation"] for name, rate in
                                              values["census"]["independent_window_product"].items()})
        if "paired_packets" in values:
            print(language, "paired", values["paired_packets"])
    print(status, receipt["seconds"])


if __name__ == "__main__":
    main()
