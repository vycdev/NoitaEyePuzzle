"""Follow-up E. Exact plaintext separation and closely spaced outside clocks."""

import itertools
import math
import time

from ambiguity import N_SOURCES, allowable_additions, bit_count
from audit import (
    check_solution, clock, grouped, independent_books, independent_census,
    independent_counts, independent_scores, inverse, physical,
)
from clock_search import models, solve_ticket
from protocol import (
    BULK, CALIBRATION, DOSE, HALF, LENGTHS, MOD, OUT, PALETTES, PERIOD, SUBSETS,
    TRAIN, difference, read, rng_for, utc, write,
)
from sampling import encode, load_books, sample_text, train

FULL = (1 << HALF) - 1
CHECK_CENTERS = (1, 2, 40, 79)
ASSIGNMENTS = tuple(itertools.permutations(range(4)))


def phase_loads():
    formula = [
        sum(max(0, 1 + (length - 1 - HALF - phase) // PERIOD) for length in LENGTHS)
        for phase in range(HALF)
    ]
    direct = [0] * HALF
    for length in LENGTHS:
        for bank, phase, _ in clock(length):
            if bank:
                direct[phase] += 1
    assert formula == direct
    return formula


def certify_distance(loads):
    weights = [0] * (1 << HALF)
    for mask in range(1, len(weights)):
        low = mask & -mask
        weights[mask] = weights[mask ^ low] + loads[low.bit_length() - 1]
    subsets = [mask for _, mask in SUBSETS]
    same = min((weights[a ^ b], a, b) for a, b in itertools.combinations(subsets, 2))
    different = min((weights[a | b], a, b)
                    for a, b in itertools.combinations_with_replacement(subsets, 2))
    assert same[0] == sum(sorted(loads)[:2])
    assert different[0] == sum(sorted(loads)[:4])

    witness = {}
    plain = [[12] * length for length in LENGTHS]
    for label, (expected, a, b), offsets in (
        ("same_delta", same, (1, 1)), ("different_delta", different, (1, 2)),
    ):
        left, right = [
            {r: delta for r in range(HALF) if mask >> r & 1}
            for mask, delta in zip((a, b), offsets)
        ]
        cipher = [encode(body, left) for body in plain]
        changed = inverse(cipher, right)
        assert physical(plain, left) == physical(changed, right) == cipher
        assert all(rank in PALETTES["EN"] for body in changed for rank in body)
        assert difference(plain, changed) == expected
        witness[label] = {"distance": expected, "producing": sorted(left.items()),
                          "decoding": sorted(right.items()), "constant_plain_rank": 12}
    return witness


def closest_alias(allowed_shifts, loads, phases, shifts):
    full_phases = sum(1 << r for r in phases)
    nonactive = FULL ^ full_phases
    required = sum(1 << r for r, shifted in zip(phases, shifts)
                   if not allowed_shifts[shifted] >> r & 1)
    total = sum(loads[r] for r in phases)
    k = DOSE - bit_count(required)
    count, best = 0, None
    forced = [r for r in phases if required >> r & 1]
    rows = list(zip(phases, shifts))
    negative_gains = dict(zip(shifts, phases))
    for delta in range(1, MOD):
        permit = allowed_shifts[-delta % MOD] & nonactive
        for r, shifted in rows:
            if allowed_shifts[(shifted - delta) % MOD] >> r & 1:
                permit |= 1 << r
        if permit & required != required or bit_count(permit) < DOSE:
            continue
        count += math.comb(bit_count(permit ^ required), k)
        agrees = negative_gains.get(delta)
        forced_credit = loads[agrees] if agrees is not None and required >> agrees & 1 else 0
        available = []
        for phase in range(HALF):
            if (permit ^ required) >> phase & 1:
                cost = -loads[phase] if phase == agrees else loads[phase] if (
                    nonactive >> phase & 1
                ) else 0
                available.append((cost, phase))
        choose = sorted(available)[:k]
        distance = total - forced_credit + sum(cost for cost, _ in choose)
        sites = tuple(sorted([*forced, *(phase for _, phase in choose)]))
        result = distance, delta, sites
        if best is None or result < best:
            best = result
    return count, best


def main():
    started = utc()
    cpu_start = time.process_time()
    loads = phase_loads()
    bounds = certify_distance(loads)
    books = load_books()
    counts = train(books, TRAIN)
    assert books == independent_books() and counts == independent_counts(books)
    tables, audit_tables = models(counts), independent_scores(counts)
    cutoffs = read(OUT / "freeze.json")["cutoffs"]
    result, nearest = [], {}
    direct = 0
    for language in PALETTES:
        for ordinal in range(1, N_SOURCES + 1):
            case = sample_text(books[language], CALIBRATION, [],
                               rng_for("ambiguity", language, ordinal, "source"))
            text = case["text"]
            allowed = allowable_additions(text)
            n_shifts = [sum(mask >> phase & 1 for mask in allowed) for phase in range(HALF)]
            arms = {
                "uniform": sorted(rng_for("distance", language, ordinal, "phases")
                                  .sample(range(HALF), DOSE)),
                "permissive": sorted(sorted(range(HALF), key=lambda r: (-n_shifts[r], r))[:DOSE]),
            }
            for arm, phases in arms.items():
                legal, keys, minimum = 0, 0, None
                for center in range(1, 80):
                    for index, pattern in enumerate(ASSIGNMENTS):
                        shifts = tuple(center + offset for offset in pattern)
                        count, best = closest_alias(allowed, loads, phases, shifts)
                        legal += count > 0
                        keys += count
                        if best is not None:
                            minimum = min(minimum, best[0]) if minimum is not None else best[0]
                            merit = (best[0], ordinal, center, pattern)
                            kind = (language, arm)
                            if kind not in nearest or merit < nearest[kind]["merit"]:
                                nearest[kind] = {
                                    "merit": merit, "plaintext": text, "actual_phases": phases,
                                    "actual_offsets": shifts, "key": best[1:],
                                }
                        if center not in CHECK_CENTERS or index not in (0, len(ASSIGNMENTS) - 1):
                            continue
                        q = dict(zip(phases, shifts))
                        cipher = [encode(body, q) for body in text]
                        assert physical(text, q) == cipher
                        census = independent_census(grouped(cipher), PALETTES["FI"])
                        assert len(census) == count
                        distances = []
                        for delta, sites in census:
                            other = dict.fromkeys(sites, delta)
                            decoded = inverse(cipher, other)
                            assert physical(decoded, other) == cipher
                            distances.append(difference(text, decoded))
                        assert (min(distances) if distances else None) == (best[0] if best else None)
                        direct += 1
                result.append({"language": language, "ordinal": ordinal, "arm": arm, "phases": phases,
                               "settings": 79 * len(ASSIGNMENTS), "admitted": legal,
                               "alternative_keys": keys, "nearest_alternate_distance": minimum})
        print(language, "admitted", sum(r["admitted"] for r in result if r["language"] == language),
              flush=True)
    records, review = {}, {}
    for (language, arm), row in nearest.items():
        name = f"{language}-{arm}"
        actual = dict(zip(row["actual_phases"], row["actual_offsets"]))
        cipher = physical(row["plaintext"], actual)
        delta, phases = row["key"]
        candidate_key = dict.fromkeys(phases, delta)
        candidate = inverse(cipher, candidate_key)
        assert physical(candidate, candidate_key) == cipher
        assert difference(candidate, row["plaintext"]) == row["merit"][0]
        assert all(rank in PALETTES["FI"] for body in candidate for rank in body)
        solution = solve_ticket(cipher, tables, cutoffs)
        check_solution(cipher, solution, audit_tables, cutoffs, truth=(delta, phases))
        offer = solution["offer"]
        records[name] = {
            "chosen_distance": row["merit"][0], "source": row["merit"][1],
            "actual_phases": row["actual_phases"], "actual_offsets": row["actual_offsets"],
            "nearest_key": row["key"], "offered": bool(offer),
            "offer_key": offer["key"] if offer else None,
            "offer_distance": difference(offer["text"], row["plaintext"]) if offer else None,
        }
        review[name] = solution
    write(OUT / "distance.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "phase_loads": loads, "bounds": bounds, "distinct_shift_subset_pairs": math.comb(len(SUBSETS) + 1, 2),
        "same_shift_subset_pairs": math.comb(len(SUBSETS), 2), "direct_checks": direct,
        "nearest": records, "settings": sum(r["settings"] for r in result), "rows": result,
        "review_sha256": write(BULK / "distinct_close_review.json", {"rows": review}),
    })


if __name__ == "__main__":
    main()
