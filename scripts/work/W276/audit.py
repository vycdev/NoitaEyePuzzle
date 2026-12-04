"""Rebuild W276 using literal source replay and independent exact score identities."""

import math
import random
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product

from model import BOOK, BULK, LEGACY, RESULTS
from run import lines, load, save
from score import additive_certificate, phase_contrast

from panel import sha256

N = 83
BASE = 17
DOUBLED = 34
SIZE = (98, 102, 117, 101, 136, 123, 118, 119, 113)
BODY_PAIRS = tuple(combinations(range(9), 2))
REFERENCE_CELLS = (("dose0", "independent"), ("dose0", "cycle"),
                   ("histogram", "independent"), ("histogram", "cycle"))
ALPHABET = "abcdefghijklmnopqrstuvwxyzäö"


def parse():
    sections = []
    for line in BOOK.read_text(encoding="utf-8").splitlines():
        if line.startswith("*** END OF"):
            break
        parts = line.strip().lower().split()
        if line.startswith("  ") and len(parts) == 2 and parts[1] == "runo":
            sections.append([])
        elif sections:
            for char in line.lower():
                if char in ALPHABET:
                    rank = ALPHABET.find(char)
                    if not sections[-1] or rank != sections[-1][-1]:
                        sections[-1].append(rank)
    assert len(sections) == 50
    return sections


def adjacent_unique(body):
    return not any(body[i] == body[i - 1] for i in range(1, len(body)))


def replay_chart(source, shifts, labels=N, origin=0):
    result = []
    phase = origin
    for rank in source:
        result.append((rank + shifts[phase]) % labels)
        phase = (phase + 1) % len(shifts)
    return result


def replay_copy(bodies, order, start, width=28):
    incoming = dict(zip(order[2:] + order[1:2], order[1:]))
    return [
        [bodies[incoming[body]][t - 34]
         if body in incoming and start + 34 <= t < start + 34 + width else value
         for t, value in enumerate(sequence)]
        for body, sequence in enumerate(bodies)
    ]


def replay_case(runes, case, namespace):
    index = case["index"]
    selected = random.Random(f"{namespace}|{index}|chart")
    base = [selected.randrange(83) for _ in range(17)]
    order_of_phases = selected.sample(range(17), 17)
    delta = selected.randrange(1, 83)
    assert (case["phase_order"], case["delta"]) == (order_of_phases, delta)
    shift_by_kind = case["shifts"]
    for kind, shifts in shift_by_kind.items():
        if kind == "stationary":
            assert shifts == [random.Random(f"{namespace}|{index}|stationary").randrange(83)]
        else:
            dose = int(kind[4:])
            assert shifts == base + [
                (value + delta * (order_of_phases.index(phase) < dose)) % 83
                for phase, value in enumerate(base)
            ]
        first_repeat = next(k for k in range(1, len(shifts) + 1)
                            if shifts[k:] + shifts[:k] == shifts)
        assert case["fundamentals"][kind] == first_repeat
        assert first_repeat == {"stationary": 1, "dose0": 17}.get(kind, 34)

    portion = case["source_portion"]
    lo, hi = (1, 17) if portion == "whole" else (17, 34) if index % 24 < 12 else (34, 51)
    ids = random.Random(f"{namespace}|{index}|runes").sample(range(lo, hi), 9)
    assert ids == [row[0] for row in case["windows"]]
    source = []
    for body, (rune_id, start, attempts) in enumerate(case["windows"]):
        rune = runes[rune_id - 1]
        boundary = len(rune) * 2 // 3
        begin = boundary if portion == "last_third" else 0
        end = boundary if portion == "first_two_thirds" else len(rune)
        proposals = random.Random(f"{namespace}|{index}|windows|{body}")
        assert 1 <= attempts <= 4096
        for attempt in range(1, attempts + 1):
            proposal = proposals.randrange(begin, end - SIZE[body] + 1)
            body_source = rune[proposal:proposal + SIZE[body]]
            valid = all(adjacent_unique(replay_chart(body_source, sequence))
                        for sequence in shift_by_kind.values())
            assert valid == (attempt == attempts)
        assert proposal == start
        source.append(body_source)

    clean = {kind: [replay_chart(body, shifts) for body in source]
             for kind, shifts in shift_by_kind.items()}
    erased = []
    for body, (folded, attempts) in enumerate(zip(clean["dose0"], case["histogram_attempts"])):
        rng = random.Random(f"{namespace}|{index}|17|erase|{body}")
        labels = folded[:]
        assert 1 <= attempts <= 4096
        for attempt in range(1, attempts + 1):
            rng.shuffle(labels)
            assert adjacent_unique(labels) == (attempt == attempts)
        assert Counter(labels) == Counter(folded)
        erased.append(labels)
    clean["histogram"] = erased
    layouts = random.Random(f"{namespace}|{index}|layout")
    for attempt in range(1, case["layout_attempts"] + 1):
        order = layouts.sample(range(9), 9)
        start = layouts.randrange(min(SIZE) - 61)
        copied = {kind: replay_copy(packet, order, start) for kind, packet in clean.items()}
        assert all(adjacent_unique(body) for packet in copied.values() for body in packet) == (
            attempt == case["layout_attempts"]
        )
    assert (order, start) == (case["order"], case["start"])
    copied_source = replay_copy(source, order, start)
    for kind, arms in case["packets"].items():
        assert arms == {"independent": clean[kind], "cycle": copied[kind]}
        if kind in shift_by_kind:
            assert [replay_chart(body, shift_by_kind[kind]) for body in copied_source] == arms["cycle"]
        for label_packet in arms.values():
            assert tuple(map(len, label_packet)) == SIZE
            assert all(adjacent_unique(body) for body in label_packet)
    return {"independent": source, "cycle": copied_source}


def phase_terms(packet, half=BASE, split=6):
    """The contrast equals a signed sum of four cross-body equality rates."""
    interaction = {}
    for r in range(half):
        groups = [
            [label for body in bodies for label in body[phase::2 * half] if label is not None]
            for bodies in (packet[:split], packet[split:])
            for phase in (r, r + half)
        ]
        if all(groups):
            a, b, c, d = groups

            def equality(left, right):
                hits = sum(val == other for val in left for other in right)
                return Fraction(hits, len(left) * len(right))

            interaction[r] = equality(a, c) + equality(b, d) - equality(a, d) - equality(b, c)
    return interaction


def edge_bins(packet):
    indexes = []
    for body in packet:
        bits = [0] * N
        for time_slot, label in enumerate(body):
            bits[label] |= 1 << time_slot
        indexes.append(bits)
    for first, second in BODY_PAIRS:
        length_a, length_b = len(packet[first]), len(packet[second])
        masks = [(left, right) for left, right in zip(indexes[first], indexes[second]) if left and right]
        hits, exposure = [], []
        for lag in range(1, 101):
            hits.append(sum(
                bin(left & (right >> lag)).count("1") + bin(right & (left >> lag)).count("1")
                for left, right in masks
            ))
            exposure.append(
                min(length_a, max(0, length_b - lag)) + min(length_b, max(0, length_a - lag))
            )
        yield (first, second), hits, exposure


def pool_edges(rows):
    even = (33, 67)
    odd = (16, 50, 84)
    return (
        Fraction(sum(hits[i] for _, hits, _ in rows for i in even),
                 sum(exposure[i] for _, _, exposure in rows for i in even))
        - Fraction(sum(hits[i] for _, hits, _ in rows for i in odd),
                   sum(exposure[i] for _, _, exposure in rows for i in odd))
    )


PERIOD_MENU = range(2, 81)


def project(values):
    return [sum(values[period - 1::period]) for period in PERIOD_MENU] + [sum(values)]


def lr(on_hits, on_count, off_hits, off_count):
    if on_hits * off_count <= off_hits * on_count:
        return 0.0
    total = on_count + off_count
    hits = on_hits + off_hits
    terms = []
    for count, group, full in (
        (on_hits, on_count, hits), (on_count - on_hits, on_count, total - hits),
        (off_hits, off_count, hits), (off_count - off_hits, off_count, total - hits),
    ):
        if count:
            terms.append(count * math.log(count * total / (group * full)))
    return math.fsum(terms) / total


def replay_legacy(rows, legacy, outcomes):
    margins = [(edge, project(hits), project(exposure)) for edge, hits, exposure in rows]
    for name, kept in (("robust_cross", 7), ("robust_five", 5)):
        minimum = [math.inf] * len(PERIOD_MENU)
        for subset in map(set, combinations(range(9), kept)):
            retained = [(hits, exposure) for (a, b), hits, exposure in margins
                        if a in subset and b in subset]
            hit_counts = [sum(column) for column in zip(*(hits for hits, _ in retained))]
            opportunities = [sum(column) for column in zip(*(pairs for _, pairs in retained))]
            all_hits, all_pairs = hit_counts[-1], opportunities[-1]
            for index, (hits, pairs) in enumerate(zip(hit_counts[:-1], opportunities[:-1])):
                score = lr(hits, pairs, all_hits - hits, all_pairs - pairs)
                minimum[index] = min(minimum[index], score)
        highest = max(minimum)
        peaks = [period for period, score in zip(PERIOD_MENU, minimum) if highest - score <= 1e-12]
        ranks = {law: 1 + sum(value >= highest - 1e-12 for value in bank[name])
                 for law, bank in legacy.items()}
        status = "tie" if len(peaks) > 1 else "call" if max(ranks.values()) <= 20 else "weak"
        row = outcomes[name]
        assert abs(highest - row["score"]) <= 1e-14
        assert (peaks, ranks, status) == (row["peaks"], row["ranks"], row["decision"])
        assert row["call"] == (peaks[0] if status == "call" else None)


def observations(sources, packet, half):
    rows = [[] for _ in range(half)]
    for body, (source, cipher) in enumerate(zip(sources, packet)):
        for t, (rank, label) in enumerate(zip(source, cipher)):
            if label is not None:
                rows[t % half].append((rank, label, (body, t)))
    return rows


def check_certificates(sources, packet, row, dose):
    additive = row["additive_fold"]
    pure_cost = 0
    for phase, observations_at_phase in enumerate(observations(sources, packet, 17)):
        errors = [sum((rank + shift) % 83 != label for rank, label, _ in observations_at_phase)
                  for shift in range(83)]
        pure_cost += min(errors)
        assert errors.index(min(errors)) == additive["best_shifts"][phase]
    assert additive["minimum_errors"] == pure_cost
    assert bool(pure_cost) == bool(dose)
    if pure_cost:
        (a, i), (b, j) = additive["conflict"]
        assert i % 17 == j % 17 and i % 34 != j % 34
        assert (packet[a][i] - sources[a][i]) % 83 != (packet[b][j] - sources[b][j]) % 83
    else:
        assert [replay_chart(body, additive["best_shifts"]) for body in sources] == packet
    perm = row["permutation_fold"]
    if "conflict" in perm:
        (a, i), (b, j) = perm["conflict"]
        assert i % 17 == j % 17 and i % 34 != j % 34
        assert (sources[a][i] == sources[b][j]) != (packet[a][i] == packet[b][j])
    else:
        key = perm["period_17_chart"]
        assert len(key) == 17 and all(sorted(chart) == list(range(83)) for chart in key)
        assert [
            [key[t % 17][letter] for t, letter in enumerate(body)]
            for body in sources
        ] == packet


def check_scores(packet, row):
    terms = phase_terms(packet)
    assert {str(phase): [val.numerator, val.denominator] for phase, val in terms.items()} == row["phase_terms"]
    observed = sum(terms.values()) / len(terms)
    assert observed == Fraction(*row["phase"])
    edges = list(edge_bins(packet))
    pooled = pool_edges(edges)
    assert pooled == Fraction(*row["pooled"])
    return {"phase": observed, "pooled": pooled}, edges


def tiny_oracle():
    """Enumerate all 3^4 plants, their two-body binary sources and all folds."""
    perm_rows = tuple(permutations(range(3)))
    binary_bodies = tuple(product(range(2), repeat=4))
    tally = Counter()
    for shifts in product(range(3), repeat=4):
        for sources in product(binary_bodies, repeat=2):
            packet = [replay_chart(body, shifts, labels=3) for body in sources]
            rows = observations(sources, packet, 2)
            # A legal folded chart uses independent rows at each of the two phases.
            affine = [
                min(sum((rank + offset) % 3 != label for rank, label, _ in cells) for offset in range(3))
                for cells in rows
            ]
            exact = [
                any(all(chart[rank] == label for rank, label, _ in cells) for chart in perm_rows)
                for cells in rows
            ]
            witness = additive_certificate(sources, packet, half=2, labels=3)
            assert witness["minimum_errors"] == sum(affine)
            for cells, row_legal in zip(rows, exact):
                assert row_legal == all(
                    (rank == other_rank) == (label == other_label)
                    for (rank, label, _), (other_rank, other_label, _) in combinations(cells, 2)
                )
            terms = phase_terms(packet, half=2, split=1)
            contrast, computed = phase_contrast(packet, half=2, split=1)
            assert computed == terms and contrast == sum(terms.values()) / len(terms)
            tally["tiny_plants"] += 1
            tally["legal_additive"] += sum(affine) == 0
            tally["legal_permutation"] += all(exact)
    packet = [[0, 1, 2, 1], [1, 2, 0, 2]]
    for present in product((False, True), repeat=8):
        kept = [[value if present[4 * body + position] else None for position, value in enumerate(sequence)]
                for body, sequence in enumerate(packet)]
        terms = phase_terms(kept, half=2, split=1)
        score, computed = phase_contrast(kept, half=2, split=1)
        assert computed == terms
        assert score == (sum(terms.values()) / len(terms) if terms else None)
        tally["tiny_mask_patterns"] += 1
        tally["tiny_masks_undefined"] += not terms
    return tally


def main():
    started = time.perf_counter()
    cal = load(RESULTS / "calibration.json")
    hold = load(RESULTS / "holdout.json")
    for record in (cal, hold):
        assert record["source_sha256"] == sha256(BOOK)
        assert record["legacy_reference_sha256"] == sha256(LEGACY)
        assert not record["caps"]
    assert hold["calibration_sha256"] == sha256(RESULTS / "calibration.json")
    assert cal["bulk_sha256"] == sha256(BULK / "calibration.jsonl")
    assert hold["bulk_sha256"] == sha256(BULK / "holdout.jsonl")
    assert hold["case_results_sha256"] == sha256(BULK / "case_results.jsonl")
    for stem in ("holdout", "case_results"):
        partial = (BULK / f"{stem}_partial.jsonl").read_bytes()
        assert (BULK / f"{stem}.jsonl").read_bytes().startswith(partial)

    runes = parse()
    legacy = load(LEGACY)["references"]
    cal_rows = {row["index"]: row for row in cal["records"]}
    cal_values = {"phase": [], "pooled": []}
    for case in lines(BULK / "calibration.jsonl"):
        replay_case(runes, case, cal["namespace"])
        row = cal_rows.pop(case["index"])
        assert (row["kind"], row["arm"]) == REFERENCE_CELLS[case["index"] % 4]
        scores, _ = check_scores(case["packets"][row["kind"]][row["arm"]], row)
        for name, score in scores.items():
            cal_values[name].append(score)
    assert not cal_rows
    thresholds = {name: sorted(values)[-3] for name, values in cal_values.items()}
    assert {name: Fraction(*value) for name, value in cal["cutoffs"].items()} == thresholds

    rows = {(row["index"], row["kind"], row["arm"]): row for row in lines(BULK / "case_results.jsonl")}
    tallies = Counter()
    for case in lines(BULK / "holdout.jsonl"):
        texts = replay_case(runes, case, hold["namespace"])
        for kind, arms in case["packets"].items():
            for arm, packet in arms.items():
                row = rows.pop((case["index"], kind, arm))
                scores, edges = check_scores(packet, row)
                for name, score in scores.items():
                    assert row["calls_34"][name] == (score > thresholds[name])
                replay_legacy(edges, legacy, row["legacy"])
                if kind.startswith("dose"):
                    check_certificates(texts[arm], packet, row, int(kind[4:]))
                    tallies["certificates"] += 2
                tallies["held_out_packets"] += 1
                tallies["fully_replayed_held_out_cells"] += sum(map(len, packet))
    assert not rows
    tallies.update(tiny_oracle())
    save(RESULTS / "audit.json", {
        "counts": tallies, "calibration_cases": len(cal_values["phase"]),
        "partial_prefixes_reproduced": 2, "seconds": time.perf_counter() - started,
    })
    print(tallies, flush=True)


if __name__ == "__main__":
    main()
