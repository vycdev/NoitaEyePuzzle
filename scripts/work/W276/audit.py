"""Rebuild W276 using literal source replay and independent exact score identities."""

import argparse
import json
import math
import random
import time
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product

from model import BOOK, BULK, LEGACY, RESULTS
from rotation import transfer_score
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


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def lines(path):
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            yield json.loads(line)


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


def replay_copy(bodies, order, start, width=28, lag=34):
    incoming = dict(zip(order[2:] + order[1:2], order[1:]))
    return [
        [bodies[incoming[body]][t - lag]
         if body in incoming and start + lag <= t < start + lag + width else value
         for t, value in enumerate(sequence)]
        for body, sequence in enumerate(bodies)
    ]


def replay_inputs(runes, case, namespace):
    index = case["index"]
    selected = random.Random(f"{namespace}|{index}|chart")
    base = [selected.randrange(83) for _ in range(17)]
    order_of_phases = selected.sample(range(17), 17)
    delta = selected.randrange(1, 83)
    if "replacement" in case:
        replacement = random.Random(f"{namespace}|{index}|literal").randrange(1, 83)
        eligible = [r for r in range(17) if base[r] != replacement]
        order_of_phases = random.Random(f"{namespace}|{index}|eligible").sample(eligible, len(eligible))
        assert case["replacement"] == replacement and case["phase_order"] == order_of_phases
    else:
        assert (case["phase_order"], case["delta"]) == (order_of_phases, delta)
    shift_by_kind = case["shifts"]
    if "offsets" in case:
        rng = random.Random(f"{namespace}|{index}|distinct")
        offsets = rng.sample(range(1, 83), 8)
        assert case["offsets"] == offsets
    for kind, shifts in shift_by_kind.items():
        if kind == "stationary":
            assert shifts == [random.Random(f"{namespace}|{index}|stationary").randrange(83)]
        elif kind.startswith("distinct"):
            dose = int(kind[8:])
            changed = dict(zip(order_of_phases[:dose], offsets))
            assert shifts == base + [(value + changed.get(phase, 0)) % 83 for phase, value in enumerate(base)]
        elif kind.startswith("inc"):
            increment, dose = map(int, kind[3:].split("_"))
            changed = set(order_of_phases[:dose])
            assert shifts == base + [(value + increment * (phase in changed)) % 83 for phase, value in enumerate(base)]
        elif "replacement" in case:
            dose = int(kind[4:])
            assert shifts == base + [replacement if r in order_of_phases[:dose] else value for r, value in enumerate(base)]
            assert sum(a != b for a, b in zip(shifts[:17], shifts[17:])) == dose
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
    return source, clean, shift_by_kind


def replay_case(runes, case, namespace, prepared=None):
    source, clean, shift_by_kind = prepared if prepared is not None else replay_inputs(runes, case, namespace)
    lags = case.get("copy_lags", [34])
    if "rank" in case:
        attempts = 1
        proposals = [(case["order"], case["start"])]
    else:
        layouts = random.Random(f"{namespace}|{case['index']}|layout")
        attempts = case["layout_attempts"]
        assert 1 <= attempts <= 4096
        proposals = ((layouts.sample(range(9), 9), layouts.randrange(min(SIZE) - max(lags) - 27))
                     for _ in range(attempts))
    for attempt, (order, start) in enumerate(proposals, start=1):
        bank = {}
        for lag in lags:
            copied = {kind: replay_copy(packet, order, start, lag=lag) for kind, packet in clean.items()}
            # Move the original ciphertext and transport it between chart rows.
            for kind, shifts in shift_by_kind.items():
                for receiver in order[1:]:
                    for target in range(start + lag, start + lag + 28):
                        copied[kind][receiver][target] = (
                            copied[kind][receiver][target] + shifts[target % len(shifts)]
                            - shifts[(target - lag) % len(shifts)]
                        ) % N
            bank[f"lag{lag}" if "copy_lags" in case else "cycle"] = copied
        assert all(adjacent_unique(body) for copied in bank.values() for seqs in copied.values() for body in seqs) == (
            attempt == attempts)
    assert (order, start) == (case["order"], case["start"])
    sources = {"independent": source, **{
        (f"lag{lag}" if "copy_lags" in case else "cycle"): replay_copy(source, order, start, lag=lag)
        for lag in lags
    }}
    for kind, arms in case["packets"].items():
        assert arms == {"independent": clean[kind], **{arm: copied[kind] for arm, copied in bank.items()}}
        for arm, label_packet in arms.items():
            if kind in shift_by_kind:
                assert [replay_chart(body, shift_by_kind[kind]) for body in sources[arm]] == label_packet
            assert tuple(map(len, label_packet)) == SIZE
            assert all(adjacent_unique(body) for body in label_packet)
    return sources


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


def write_receipt(filename, receipt):
    with (RESULTS / filename).open("x", encoding="utf-8") as handle:
        json.dump(receipt, handle, sort_keys=True)
        handle.write("\n")


def primary_audit():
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
    reproduced_prefixes = 0
    for stem in ("holdout", "case_results"):
        partial = BULK / f"{stem}_partial.jsonl"
        if partial.is_file():
            assert (BULK / f"{stem}.jsonl").read_bytes().startswith(partial.read_bytes())
            reproduced_prefixes += 1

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
    write_receipt("audit.json", {
        "counts": tallies, "calibration_cases": len(cal_values["phase"]),
        "partial_prefixes_reproduced": reproduced_prefixes, "seconds": time.perf_counter() - started,
    })
    print(tallies, flush=True)


def literal_gains(packet, half, labels, split):
    gains = {}
    for r in range(half):
        groups = [
            [label for body in bodies for label in body[phase::2 * half] if label is not None]
            for bodies in (packet[:split], packet[split:])
            for phase in (r, r + half)
        ]
        if not all(groups):
            continue
        row = []
        for left, right in (groups[:2], groups[2:]):
            diffs = Counter((b - a) % labels for a in left for b in right)
            row.append([Fraction(diffs[d] - diffs[0], len(left) * len(right)) for d in range(labels)])
        gains[r] = row
    return gains


def literal_rotation(packet, half=17, labels=83, split=6, budget=4, exhaustive=False):
    gains = literal_gains(packet, half, labels, split)
    if not gains:
        return None, None, ()

    candidates = []
    for d in range(1, labels):
        positives = [r for r in gains if gains[r][0][d] > 0]
        ranked = sorted(positives, key=lambda r: (-gains[r][0][d], r))
        if exhaustive:
            subsets = [subset for count in range(min(budget, len(ranked)) + 1)
                       for subset in combinations(ranked, count)]
            phases = max(subsets, key=lambda subset: (sum(gains[r][0][d] for r in subset),
                                                       tuple(-ranked.index(r) for r in subset)))
        else:
            phases = tuple(ranked[:budget])
        candidates.append((sum(gains[r][0][d] for r in phases), -d, phases))
    _, negative_offset, phases = max(candidates)
    offset = -negative_offset
    return sum((gains[r][1][offset] for r in phases), Fraction()) / budget, offset, phases


def tiny_transfer():
    count = 0
    for flat in product(range(3), repeat=8):
        packet = [flat[:4], flat[4:]]
        for budget in (1, 2):
            assert transfer_score(packet, 2, 3, 1, budget) == literal_rotation(
                packet, 2, 3, 1, budget, exhaustive=True,
            )
            count += 1
    base = (0, 1, 2, 1, 1, 2, 0, 2)
    for mask in product((False, True), repeat=8):
        kept = tuple(value if include else None for value, include in zip(base, mask))
        packet = [kept[:4], kept[4:]]
        assert transfer_score(packet, 2, 3, 1, 2) == literal_rotation(packet, 2, 3, 1, 2, exhaustive=True)
        count += 1
    return count


def check_transfer_row(packet, row):
    rotation, offset, phases = literal_rotation(packet)
    assert row["offset"] == offset and tuple(row["phases"]) == phases
    terms = phase_terms(packet)
    independent = {"rotation": rotation, "phase": sum(terms.values()) / len(terms),
                   "pooled": pool_edges(list(edge_bins(packet)))}
    assert {name: Fraction(*value) for name, value in row["scores"].items()} == independent
    return independent


def transfer_audit():
    began = time.perf_counter()
    cal_path = RESULTS / "transfer_calibration.json"
    cal, hold = load(cal_path), load(RESULTS / "transfer_holdout.json")
    assert not cal["caps"] and not hold["caps"]
    assert hold["calibration_sha256"] == sha256(cal_path)
    bulk_cal, bulk_hold = BULK / "transfer_cal.jsonl", BULK / "transfer_hold.jsonl"
    row_path = RESULTS / "transfer_cases.jsonl"
    assert cal["bulk_sha256"] == sha256(bulk_cal)
    assert hold["bulk_sha256"] == sha256(bulk_hold)
    assert hold["cases_sha256"] == sha256(row_path)
    old = {key: Fraction(*value) for key, value in load(RESULTS / "calibration.json")["cutoffs"].items()}
    runes = parse()
    null_groups = {(kind, arm) for kind in ("dose0", "histogram", "stationary") for arm in ("independent", "cycle")}
    cal_values = {group: [] for group in null_groups}
    stored = {(row["index"], *group.split("/")): row for group, bank in cal["banks"].items() for row in bank}
    for case in lines(bulk_cal):
        replay_case(runes, case, "W276|transfer|cal")
        assert case["source_portion"] == "whole"
        for kind, arm in null_groups:
            row = stored.pop((case["index"], kind, arm))
            cal_values[kind, arm].append(check_transfer_row(case["packets"][kind][arm], row))
    assert not stored and all(len(bank) == 120 for bank in cal_values.values())
    assert cal["order_statistic"] == 117
    cutoffs = {name: max(sorted(row[name] for row in bank)[-4] for bank in cal_values.values())
               for name in ("rotation", "phase", "pooled")}
    assert {key: Fraction(*value) for key, value in cal["cutoffs"].items()} == cutoffs

    cases = {(row["index"], row["kind"], row["arm"]): row for row in lines(row_path)}
    groups, tallies = {}, Counter()
    for case in lines(bulk_hold):
        texts = replay_case(runes, case, "W276|transfer|hold")
        assert case["source_portion"] == "last_third"
        for kind, arms in case["packets"].items():
            for arm, packet in arms.items():
                row = cases.pop((case["index"], kind, arm))
                values = check_transfer_row(packet, row)
                fresh = {name: values[name] > limit for name, limit in cutoffs.items()}
                original = {name: values[name] > limit for name, limit in old.items()}
                assert row["calls"] == fresh and row["primary_calls"] == original
                tally = groups.setdefault((kind, arm), Counter())
                tally.update(fresh)
                tally["n"] += 1
                if kind.startswith("dose"):
                    dose = int(kind[4:])
                    check_certificates(texts[arm], packet, row, dose)
                    tallies["certificates"] += 2
                    if dose:
                        assert row["right_offset"] == (row["offset"] == case["delta"])
                        assert row["phase_overlap"] == len(set(row["phases"]) & set(case["phase_order"][:dose]))
                tallies["heldout_packets"] += 1
                tallies["heldout_cells"] += sum(map(len, packet))
    assert not cases and all(value["n"] == 48 for value in groups.values())
    for (kind, arm), counts in groups.items():
        assert all(counts[method] == hold["summary"][f"{kind}/{arm}"][method] for method in cutoffs)
    for method in cutoffs:
        qualified = max(groups[group][method] for group in null_groups) <= 4 and min(
            counts[method] for (kind, _), counts in groups.items() if kind in ("dose4", "dose8")
        ) >= 36
        assert hold["qualification"][method] == qualified
    tallies["tiny_scores"] = tiny_transfer()
    tallies["calibration_scores"] = sum(map(len, cal_values.values()))
    write_receipt("transfer_audit.json", {"counts": tallies, "seconds": time.perf_counter() - began})
    print(tallies, flush=True)


def literal_local(packet, half=17, labels=83, split=6, budget=4, exhaustive=False):
    gains = literal_gains(packet, half, labels, split)
    if not gains:
        return None, ()
    winners = []
    for r, (training, _) in gains.items():
        gain, negative_rotation = max((value, -d) for d, value in enumerate(training) if d)
        if gain > 0:
            winners.append((gain, -r, negative_rotation))
    choices = tuple((-r, -d) for _, r, d in sorted(winners, reverse=True)[:budget])
    if exhaustive:
        candidates = [list(enumerate(row[0][1:], start=1)) for row in gains.values()]
        optimum = max(
            sum(values) for count in range(min(budget, len(gains)) + 1)
            for subset in combinations(candidates, count)
            for values in product(*([gain for _, gain in phase] for phase in subset))
        )
        assert sum(gains[r][0][d] for r, d in choices) == optimum
    score = sum((gains[r][1][d] for r, d in choices), Fraction()) / budget
    return score, choices


def tiny_local():
    from distinct import local_score

    count = 0
    for flat in product(range(3), repeat=8):
        packet = [flat[:4], flat[4:]]
        for budget in (1, 2):
            assert local_score(packet, 2, 3, 1, budget) == literal_local(packet, 2, 3, 1, budget, exhaustive=True)
            count += 1
    base = (0, 1, 2, 1, 1, 2, 0, 2)
    for mask in product((False, True), repeat=8):
        flat = tuple(value if include else None for value, include in zip(base, mask))
        packet = [flat[:4], flat[4:]]
        assert local_score(packet, 2, 3, 1, 2) == literal_local(packet, 2, 3, 1, 2, exhaustive=True)
        count += 1
    return count


def distinct_audit():
    begun = time.perf_counter()
    cal_path = RESULTS / "distinct_calibration.json"
    cal, hold = load(cal_path), load(RESULTS / "distinct_holdout.json")
    assert not hold["caps"]
    assert hold["calibration_sha256"] == sha256(cal_path)
    bulk_cal, bulk_hold, row_path = [BULK / f"{name}.jsonl" for name in (
        "transfer_cal", "distinct_hold", "distinct_cases",
    )]
    assert cal["inputs_sha256"][bulk_cal.name] == sha256(bulk_cal)
    assert hold["bulk_sha256"] == sha256(bulk_hold) and hold["cases_sha256"] == sha256(row_path)
    cutoffs = {name: Fraction(*value) for name, value in hold["cutoffs"].items()}
    transfer_cutoffs = load(RESULTS / "transfer_calibration.json")["cutoffs"]
    assert cutoffs["common_rotation"] == Fraction(*transfer_cutoffs["rotation"])
    assert cutoffs["phase"] == Fraction(*transfer_cutoffs["phase"])
    cal_rows = {(row["index"], *group.split("/")): row for group, bank in cal["banks"].items() for row in bank}
    banks = {tuple(group.split("/")): [] for group in cal["banks"]}
    for case in lines(bulk_cal):
        for kind, arm in banks:
            score, choices = literal_local(case["packets"][kind][arm])
            row = cal_rows.pop((case["index"], kind, arm))
            assert Fraction(*row["score"]) == score
            assert tuple(map(tuple, row["choices"])) == choices
            banks[kind, arm].append(score)
    assert not cal_rows and all(len(bank) == 120 for bank in banks.values())
    quantiles = {f"{kind}/{arm}": sorted(bank)[116] for (kind, arm), bank in banks.items()}
    assert {group: Fraction(*value) for group, value in cal["quantiles"].items()} == quantiles
    assert Fraction(*cal["cutoff"]) == max(quantiles.values()) == cutoffs["phase_specific"]

    runes = parse()
    cases = {(row["index"], row["kind"], row["arm"]): row for row in lines(row_path)}
    groups, tallies = {}, Counter()
    for case in lines(bulk_hold):
        texts = replay_case(runes, case, "W276|distinct|hold")
        for arm in ("independent", "cycle"):
            fold = case["packets"]["dose0"][arm]
            stationary = case["packets"]["stationary"][arm]
            rotation = [(delta - case["shifts"]["stationary"][0]) % 83 for delta in case["shifts"]["dose0"][:17]]
            assert all((x - y) % 83 == rotation[t % 17]
                       for as_fold, as_stationary in zip(fold, stationary)
                       for t, (x, y) in enumerate(zip(as_fold, as_stationary)))
            assert cases[case["index"], "dose0", arm]["scores"] == cases[case["index"], "stationary", arm]["scores"]
            tallies["equal_fold_stationary_scores"] += 1
        for kind, arms in case["packets"].items():
            for arm, packet in arms.items():
                row = cases.pop((case["index"], kind, arm))
                local, choices = literal_local(packet)
                shared, offset, phases = literal_rotation(packet)
                terms = phase_terms(packet)
                values = {"phase_specific": local, "common_rotation": shared, "phase": sum(terms.values()) / len(terms)}
                assert {name: Fraction(*value) for name, value in row["scores"].items()} == values
                assert row["shared_choice"] == [offset, list(phases)] and row["choices"] == list(map(list, choices))
                calls = {name: score > cutoffs[name] for name, score in values.items()}
                assert row["calls"] == calls
                summary = groups.setdefault((kind, arm), Counter())
                summary.update(calls)
                summary["n"] += 1
                if kind in case["shifts"] and kind != "stationary":
                    dose = int(kind[-1])
                    check_certificates(texts[arm], packet, row, dose)
                    tallies["certificates"] += 2
                    if dose:
                        shifts = case["shifts"][kind]
                        assert row["exact_phase_offsets"] == sum((shifts[r + 17] - shifts[r]) % 83 == d for r, d in choices)
                tallies["heldout_packets"] += 1
                tallies["heldout_cells"] += sum(map(len, packet))
    assert not cases and all(group["n"] == 96 for group in groups.values())
    for (kind, arm), summary in groups.items():
        assert all(summary[method] == hold["summary"][f"{kind}/{arm}"][method] for method in cutoffs)
    for method in cutoffs:
        controls_clear = all(groups[group][method] <= 8 for group in banks)
        for law in ("dose", "distinct"):
            powers_clear = all(groups[law + str(dose), arm][method] >= 72
                               for dose in (4, 8) for arm in ("independent", "cycle"))
            assert hold["qualification"][method][law] == (controls_clear and powers_clear)
    tallies["tiny_scores"] = tiny_local()
    tallies["calibration_scores"] = sum(map(len, banks.values()))
    write_receipt("distinct_audit.json", {"counts": tallies, "seconds": time.perf_counter() - begun})
    print(tallies, flush=True)


def literal_components(packet, origins):
    split = [[], []]
    for r in range(34):
        split[0].append([(body[t], origin[t]) for body, origin in zip(packet[:6], origins[:6])
                         for t in range(r, len(body), 34)])
        split[1].append([(body[t], origin[t]) for body, origin in zip(packet[6:], origins[6:])
                         for t in range(r, len(body), 34)])
    phase, direct, same_half, opposite_half = Fraction(), Fraction(), 0, 0
    for r in range(17):
        for a, b in product((r, r + 17), repeat=2):
            same = a == b
            left, right = split[0][a], split[1][b]
            hits, shared_hits = 0, 0
            for label, identity in left:
                for other, source in right:
                    if label == other:
                        hits += 1
                        shared_hits += identity == source
            n = len(left) * len(right)
            phase += Fraction(hits if same else -hits, n)
            direct += Fraction(shared_hits if same else -shared_hits, n)
            same_half += shared_hits if same else 0
            opposite_half += 0 if same else shared_hits
    return phase / 17, direct / 17, same_half, opposite_half


def lag_audit():
    began = time.perf_counter()
    hold = load(RESULTS / "copy_lags_holdout.json")
    assert hold["namespace"] == "W276|lag|hold"
    capped = {receipt["index"] for receipt in hold["caps"]}
    bulk, row_path = BULK / "copy_lags_hold.jsonl", BULK / "copy_lags_cases.jsonl"
    assert hold["bulk_sha256"] == sha256(bulk) and hold["cases_sha256"] == sha256(row_path)
    a = load(RESULTS / "transfer_calibration.json")["cutoffs"]
    b = load(RESULTS / "distinct_calibration.json")["cutoff"]
    cutoffs = {"common_rotation": Fraction(*a["rotation"]), "phase_specific": Fraction(*b), "phase": Fraction(*a["phase"])}
    assert cutoffs == {name: Fraction(*value) for name, value in hold["cutoffs"].items()}
    runes = parse()
    rows = {(row["index"], row["kind"], row["arm"]): row for row in lines(row_path)}
    summaries, sums = {}, {}
    tallies, seen = Counter(), set()
    original = [[(b, t) for t in range(length)] for b, length in enumerate(SIZE)]
    for case in lines(bulk):
        assert case["copy_lags"] == [17, 34, 51]
        assert case["index"] not in seen and case["index"] not in capped
        seen.add(case["index"])
        texts = replay_case(runes, case, hold["namespace"])
        origins = {"independent": original, **{
            f"lag{lag}": replay_copy(original, case["order"], case["start"], lag=lag) for lag in (17, 34, 51)
        }}
        for kind, arms in case["packets"].items():
            for arm, packet in arms.items():
                row = rows.pop((case["index"], kind, arm))
                phase, direct, same, opposite = literal_components(packet, origins[arm])
                assert Fraction(*row["direct"]) == direct
                assert (row["same_half_direct_hits"], row["opposite_half_direct_hits"]) == (same, opposite)
                if arm == "lag34":
                    assert opposite == 0
                else:
                    assert same == 0
                if arm == "independent":
                    assert opposite == 0
                shared, offset, phases = literal_rotation(packet)
                local, choices = literal_local(packet)
                values = {"common_rotation": shared, "phase_specific": local, "phase": phase}
                assert values == {name: Fraction(*value) for name, value in row["scores"].items()}
                assert row["choices"] == list(map(list, choices)) and row["shared_choice"] == [offset, list(phases)]
                calls = {name: values[name] > cutoffs[name] for name in cutoffs}
                assert calls == row["calls"]
                group = f"{kind}/{arm}"
                summary = summaries.setdefault(group, Counter())
                summary.update(calls)
                summary["n"] += 1
                summary["same_half_direct_hits"] += same
                summary["opposite_half_direct_hits"] += opposite
                phase_sum, direct_sum = sums.get(group, (Fraction(), Fraction()))
                sums[group] = phase_sum + phase, direct_sum + direct
                if kind.startswith("dose"):
                    check_certificates(texts[arm], packet, row, int(kind[4:]))
                    summary["legal_additive"] += row["additive_fold"]["minimum_errors"] == 0
                    summary["legal_permutation"] += "period_17_chart" in row["permutation_fold"]
                    tallies["certificates"] += 2
                tallies["heldout_packets"] += 1
                tallies["heldout_cells"] += sum(map(len, packet))
    assert not rows and summaries == hold["summary"] and (capped | seen) == set(range(256))
    for group, (phase_sum, direct_sum) in sums.items():
        n = summaries[group]["n"]
        assert n == len(seen)
        assert Fraction(*hold["mean_phase"][group]) * n == phase_sum
        assert Fraction(*hold["mean_direct"][group]) * n == direct_sum
    for arm, value in hold["qualification"].items():
        assert value == (not capped and max(summaries[f"{kind}/{arm}"]["common_rotation"] for kind in
                             ("dose0", "histogram", "stationary")) <= 21
                         and min(summaries[f"{kind}/{arm}"]["common_rotation"] for kind in
                                 ("dose4", "dose8")) >= 192)
    tallies["capped_layouts"] = len(capped)
    write_receipt("copy_lags_audit.json", {"counts": tallies, "seconds": time.perf_counter() - began})
    print(tallies, flush=True)


def literal_invariant(packet, half=17, budget=4):
    # Enumerate both orientations independently. Exchanging the two splits only
    # transposes the four literal equality rates and leaves each phase unchanged.
    by_phase = {}
    sides = tuple(combinations(range(6), 3))
    for keep in sides:
        order = [*keep, *(i for i in range(6) if i not in keep)]
        terms = phase_terms([packet[i] for i in order], half=half, split=3)
        for r, value in terms.items():
            by_phase.setdefault(r, []).append(value)
    held = phase_terms(packet, half=half, split=6)
    eligible = [(sum(by_phase[r]) / 20, r) for r in held if len(by_phase.get(r, ())) == 20]
    if not eligible:
        return None, ()
    selected = tuple(r for gain, r in sorted(eligible, key=lambda x: (-x[0], x[1]))[:budget] if gain > 0)
    return sum((held[r] for r in selected), Fraction()) / budget, selected


def tiny_invariant():
    from invariant import invariant_score

    fixed = [[1, 0, 2, 1], [1, 1, 0, 2], [2, 1, 1, 1], [2, 0, 0, 0],
             [0, 2, 1, 2], [2, 1, 0, 1], [1, 1, 1, 1]]
    count = 0
    for flat in product(range(3), repeat=8):
        packet = [flat[:4], flat[4:], *fixed]
        assert invariant_score(packet, half=2, budget=1) == literal_invariant(packet, half=2, budget=1)
        count += 1
    for mask in product((False, True), repeat=8):
        flat = tuple(value if include else None for value, include in zip((0, 1, 2, 0, 2, 1, 0, 0), mask))
        packet = [*fixed[:4], flat[:4], fixed[4], flat[4:], *fixed[5:]]
        assert invariant_score(packet, half=2) == literal_invariant(packet, half=2)
        count += 1
    for masked_residues in ((), (0,), (1,), (0, 1)):
        packet = [*fixed[:6], *[[val if t % 2 not in masked_residues else None for t, val in enumerate(body)]
                                for body in fixed[4:]]]
        expected = literal_invariant(packet, half=2)
        for naming in permutations(range(3)):
            renamed = [[naming[x] if x is not None else None for x in body] for body in packet]
            assert invariant_score(renamed, half=2) == expected
            count += 1
    return count


def invariant_audit():
    from score import known_source_fold

    started = time.perf_counter()
    cal_path = RESULTS / "invariant_calibration.json"
    cal, hold = load(cal_path), load(RESULTS / "invariant_holdout.json")
    assert not hold["caps"] and hold["calibration_sha256"] == sha256(cal_path)
    cal_bulk, held_bulk, path = [BULK / f"{name}.jsonl" for name in (
        "transfer_cal", "invariant_hold", "invariant_cases",
    )]
    assert cal["inputs_sha256"][cal_bulk.name] == sha256(cal_bulk)
    assert hold["bulk_sha256"] == sha256(held_bulk) and hold["cases_sha256"] == sha256(path)
    cal_rows = {(row["index"], *group.split("/")): row for group, bank in cal["banks"].items() for row in bank}
    groups = {tuple(group.split("/")): [] for group in cal["banks"]}
    for case in lines(cal_bulk):
        for kind, arm in groups:
            score, selected = literal_invariant(case["packets"][kind][arm])
            row = cal_rows.pop((case["index"], kind, arm))
            assert score == Fraction(*row["score"]) and selected == tuple(row["chosen"])
            groups[kind, arm].append(score)
    assert not cal_rows and all(len(bank) == 120 for bank in groups.values())
    group_cutoffs = {f"{kind}/{arm}": sorted(bank)[116] for (kind, arm), bank in groups.items()}
    assert group_cutoffs == {group: Fraction(*value) for group, value in cal["group_cutoffs"].items()}
    threshold = max(group_cutoffs.values())
    assert threshold == Fraction(*cal["cutoff"])
    common_cutoff = Fraction(*load(RESULTS / "transfer_calibration.json")["cutoffs"]["rotation"])
    local_cutoff = Fraction(*load(RESULTS / "distinct_calibration.json")["cutoff"])
    runes = parse()
    rows = {(row["index"], row["kind"], row["arm"]): row for row in lines(path)}
    summaries, tallies, seen = {}, Counter(), set()
    for record in lines(held_bulk):
        case, names = record["case"], record["bijection"]
        index = case["index"]
        seen.add(index)
        assert names == random.Random(f"W276|invariant|labels|{index}").sample(range(83), 83)
        texts = replay_case(runes, case, "W276|distinct|hold")
        for kind, arms in case["packets"].items():
            for arm, packet in arms.items():
                row = rows.pop((index, kind, arm))
                score, phases = literal_invariant(packet)
                mapped = [[names[label] for label in body] for body in packet]
                assert literal_invariant(mapped) == (score, phases)
                assert Fraction(*row["score"]) == score and tuple(row["chosen"]) == phases
                original = (literal_rotation(packet)[0], literal_local(packet)[0])
                renamed = (literal_rotation(mapped)[0], literal_local(mapped)[0])
                assert original == tuple(Fraction(*value) for value in row["rotation_original"])
                assert renamed == tuple(Fraction(*value) for value in row["rotation_hidden"])
                calls = {
                    "invariant": score > threshold, "common_original": original[0] > common_cutoff,
                    "common_hidden": renamed[0] > common_cutoff, "local_original": original[1] > local_cutoff,
                    "local_hidden": renamed[1] > local_cutoff,
                }
                assert calls == row["calls"]
                summary = summaries.setdefault(f"{kind}/{arm}", Counter())
                summary.update(calls)
                summary["n"] += 1
                if kind in case["shifts"] and kind != "stationary":
                    source = texts[arm]
                    witnesses = {"additive_fold": additive_certificate(source, packet),
                                 "permutation_fold": known_source_fold(source, list(map(tuple, packet)))}
                    check_certificates(source, packet, witnesses, int(kind[-1]))
                    tallies["certificates"] += 2
                tallies["heldout_packets"] += 1
                tallies["heldout_cells"] += sum(map(len, packet))
    assert not rows and seen == set(range(96, 224))
    assert summaries == hold["summary"]
    qualifies = max(summaries[f"{kind}/{arm}"]["invariant"] for kind, arm in groups) <= 10 and min(
        counts["invariant"] for group, counts in summaries.items() if tuple(group.split("/")) not in groups
    ) >= 96
    assert hold["qualification"] == qualifies
    tallies["calibration_scores"] = sum(map(len, groups.values()))
    tallies["tiny_scores"] = tiny_invariant()
    write_receipt("invariant_audit.json", {"counts": tallies, "seconds": time.perf_counter() - started})
    print(tallies, flush=True)


def literal_alphabet_feasible(packet, period, cuts, letters=range(28), labels=83):
    observations_at_phase = [set() for _ in range(period)]
    transitions = [set() for _ in range(period)]
    for body, sequence in enumerate(packet):
        for t in range(len(sequence)):
            observations_at_phase[t % period].add(sequence[t])
        for t in range(1, len(sequence)):
            if t not in cuts[body]:
                transitions[(t - 1) % period].add((sequence[t - 1], sequence[t]))
    domains = [tuple(key for key in range(labels) if all((value - key) % labels in letters for value in cells))
               for cells in observations_at_phase]
    if not all(domains):
        return False
    links = [{left: {right for right in domains[(r + 1) % period]
                     if all((a - left) % labels != (b - right) % labels for a, b in transitions[r])}
              for left in domains[r]} for r in range(period)]
    if period == 1:
        return any(key in links[0][key] for key in domains[0])
    for first in domains[0]:
        end = {key for key, options in links[-1].items() if first in options}
        for r in range(period - 2, 0, -1):
            end = {key for key, options in links[r].items() if options & end}
            if not end:
                break
        if links[0][first] & end:
            return True
    return False


def verify_alphabet_witness(packet, key, cuts, alphabet=range(28), labels=83):
    text = [[(value - key[t % len(key)]) % labels for t, value in enumerate(body)] for body in packet]
    assert all(value in alphabet for body in text for value in body)
    assert all(t in cuts[b] or body[t] != body[t - 1] for b, body in enumerate(text) for t in range(1, len(body)))
    assert [replay_chart(body, key, labels=labels) for body in text] == list(map(list, packet))
    return text


def tiny_alphabet():
    from alphabet_fold import folded_key

    cases = 0
    letters, labels = (0, 1), 3
    for flat in product(range(labels), repeat=6):
        packet = [flat[:3], flat[3:]]
        for period in (1, 2, 3):
            for cuts in [([], []), ([1], [2])]:
                brute = False
                for key in product(range(labels), repeat=period):
                    text = [[(value - key[t % period]) % labels for t, value in enumerate(body)] for body in packet]
                    brute = all(value in letters for body in text for value in body) and all(
                        t in cuts[b] or body[t] != body[t - 1] for b, body in enumerate(text) for t in range(1, len(body))
                    )
                    if brute:
                        break
                key = folded_key(packet, period, cuts, letters, labels)
                assert literal_alphabet_feasible(packet, period, cuts, letters, labels) == brute == (key is not None)
                if key is not None:
                    verify_alphabet_witness(packet, key, cuts, letters, labels)
                cases += 1
    return cases


def alphabet_cap_support(runes, caps, namespace):
    findings = []
    for cap in caps:
        index = cap["index"]
        assert cap["reason"].startswith(f"window cap for {namespace} case {index}, body ")
        body = int(cap["reason"].split()[-1])
        chart_rng = random.Random(f"{namespace}|{index}|chart")
        base = [chart_rng.randrange(83) for _ in range(17)]
        order = chart_rng.sample(range(17), 17)
        uniform = chart_rng.randrange(1, 83)
        charts = [base, [random.Random(f"{namespace}|{index}|stationary").randrange(83)]]
        for amount in (1, 2, 4, 8, uniform):
            for dose in (4, 8):
                charts.append(base + [(shift + amount * (r in order[:dose])) % 83 for r, shift in enumerate(base)])
        pool = range(17, 34) if index % 24 < 12 else range(34, 51)
        rune_id = random.Random(f"{namespace}|{index}|runes").sample(pool, 9)[body]
        rune = runes[rune_id - 1]
        begin, end = 2 * len(rune) // 3, len(rune) - SIZE[body] + 1
        valid = {start for start in range(begin, end) if all(
            adjacent_unique(replay_chart(rune[start:start + SIZE[body]], chart)) for chart in charts
        )}
        rng = random.Random(f"{namespace}|{index}|windows|{body}")
        assert all(rng.randrange(begin, end) not in valid for _ in range(4096))
        findings.append({"index": index, "body": body, "rune": rune_id, "starts": end - begin,
                         "legal_starts": len(valid)})
    return findings


def alphabet_audit():
    started = time.perf_counter()
    hold = load(RESULTS / "alphabet_fold_holdout.json")
    assert hold["namespace"] == "W276|alphabet|hold"
    bulk, path = BULK / "alphabet_fold_hold.jsonl", BULK / "alphabet_fold_cases.jsonl"
    assert hold["bulk_sha256"] == sha256(bulk) and hold["cases_sha256"] == sha256(path)
    rows = {(row["index"], row["kind"], row["arm"]): row for row in lines(path)}
    runes = parse()
    summaries, tallies, seen = {}, Counter(), set()
    for case in lines(bulk):
        index = case["index"]
        seen.add(index)
        sources = replay_case(runes, case, hold["namespace"])
        layout = case["order"]
        start = case["start"]
        for kind, arms in case["packets"].items():
            for arm, packet in arms.items():
                row = rows.pop((index, kind, arm))
                cuts = [[start + 34, start + 62] if arm == "cycle" and i != layout[0] else [] for i in range(9)]
                fit = {}
                witnesses = {}
                for period in (17, 34):
                    feasible = literal_alphabet_feasible(packet, period, cuts)
                    key = row[f"key{period}"]
                    assert feasible == (key is not None)
                    fit[period] = feasible
                    if feasible:
                        assert len(key) == period
                        text = verify_alphabet_witness(packet, key, cuts)
                        if arm == "cycle":
                            assert replay_copy(text, layout, start) == text
                        witnesses[period] = text
                        tallies["keys_reencrypted"] += 1
                call = fit[34] and not fit[17]
                assert row["call"] == call
                summary = summaries.setdefault(f"{kind}/{arm}", Counter())
                summary.update({"n": 1, "feasible17": int(fit[17]), "feasible34": int(fit[34]), "call_34_only": int(call)})
                if kind in case["shifts"]:
                    tallies["same_source_certificates"] += 1
                    source = sources[arm]
                    observed = observations(source, packet, 17)
                    minimum = 0
                    for phase in observed:
                        required = [(label - rank) % 83 for rank, label, _ in phase]
                        minimum += len(required) - max(Counter(required).values())
                    certificate = row["same_source_fold"]
                    assert certificate["minimum_errors"] == minimum
                    summary["same_source_infeasible"] += minimum > 0
                    if minimum:
                        (b, i), (c, j) = certificate["conflict"]
                        assert i % 17 == j % 17 and i % 34 != j % 34
                        assert (packet[b][i] - source[b][i]) % 83 != (packet[c][j] - source[c][j]) % 83
                        if fit[17]:
                            assert witnesses[17] != source
                            summary["different_source_aliases"] += 1
                    else:
                        assert [replay_chart(body, certificate["best_shifts"]) for body in source] == packet
                tallies["heldout_packets"] += 1
                tallies["heldout_cells"] += sum(map(len, packet))
    assert not rows and summaries == hold["summary"]
    capped = {cap["index"] for cap in hold["caps"]}
    assert not (seen & capped) and seen | capped == set(range(128))
    controls_clear = max(summaries[f"{kind}/{arm}"]["call_34_only"]
                         for kind in ("dose0", "histogram", "stationary") for arm in ("independent", "cycle")) <= 10
    powers_clear = min(summaries[f"dose{dose}/{arm}"]["call_34_only"]
                       for dose in (4, 8) for arm in ("independent", "cycle")) >= 96
    assert hold["qualification"] == (not capped and controls_clear and powers_clear)
    tallies["tiny_feasibility_tests"] = tiny_alphabet()
    cap_support = alphabet_cap_support(runes, hold["caps"], hold["namespace"])
    write_receipt("alphabet_fold_audit.json", {
        "counts": tallies, "cap_support": cap_support, "seconds": time.perf_counter() - started,
    })
    print(tallies, flush=True)


def tiny_exact_cycles():
    from cycle_support import cycle_count
    from exact_cycles import ranked_order

    tested = 0
    for n in (3, 4):
        arcs = [(a, b) for a in range(n) for b in range(n) if a != b]
        for mask in range(1 << len(arcs)):
            graph = [0] * n
            complement = [0] * n
            for bit, (a, b) in enumerate(arcs):
                side = graph if mask >> bit & 1 else complement
                side[a] |= 1 << b
            graphs = [graph, complement]
            frequency = Counter()
            for start, rows in enumerate(graphs):
                for order in permutations(range(n)):
                    vertices = order[1:]
                    if all(rows[a] >> b & 1 for a, b in zip(vertices, vertices[1:] + vertices[:1])):
                        root = vertices.index(min(vertices))
                        frequency[start, (order[0], *vertices[root:], *vertices[:root])] += 1
            counts = [((start, unused), cycle_count(rows, unused))
                      for start, rows in enumerate(graphs) for unused in range(n)]
            assert sum(value for _, value in counts) == len(frequency)
            assert all(value == n - 1 for value in frequency.values())
            for rank, expected in enumerate(sorted(frequency)):
                assert ranked_order(graphs, counts, rank) == expected
                tested += 1
    return tested


def literal_cycle_order(graph, omitted):
    first, *others = [body for body in range(9) if body != omitted]

    def paths(path, remaining):
        if not remaining:
            if graph[path[-1]] >> first & 1:
                yield (omitted, *path)
        else:
            for body in sorted(remaining):
                if graph[path[-1]] >> body & 1:
                    yield from paths(path + (body,), remaining - {body})

    yield from paths((first,), set(others))


def exact_cycles_audit():
    from cycle_support import enumerate_cycles, literal_graph
    from exact_cycles import base_case
    from model import Capped

    begun = time.perf_counter()
    hold = load(RESULTS / "exact_cycles_holdout.json")
    namespace = "W276|lag|exact"
    assert hold["namespace"] == namespace
    bulk, path = BULK / "exact_cycles_hold.jsonl", BULK / "exact_cycles_cases.jsonl"
    assert hold["bulk_sha256"] == sha256(bulk) and hold["cases_sha256"] == sha256(path)
    calc = load(RESULTS / "transfer_calibration.json")["cutoffs"]
    threshold, phase_cutoff = Fraction(*calc["rotation"]), Fraction(*calc["phase"])
    assert Fraction(*hold["cutoff"]) == threshold and Fraction(*hold["phase_cutoff"]) == phase_cutoff
    runes = parse()
    rows = {(row["index"], row["kind"], row["arm"]): row for row in lines(path)}
    summaries, tallies, zero_support, caps = {}, Counter(), [], []
    for index, case in enumerate(lines(bulk)):
        assert case["index"] == index
        tallies["attempted_sources"] += 1
        if "source_cap" in case:
            try:
                base_case(runes, index)
            except Capped as limit:
                assert str(limit) == case["source_cap"]
                caps.append({"index": index, "reason": str(limit)})
                continue
            raise AssertionError("Expected a source cap")

        source, clean, shifts = replay_inputs(runes, case, namespace)
        assert case["copy_lags"] == [17, 34, 51]
        counts = {}
        for start, graph in enumerate(case["graphs"]):
            components = [literal_graph([tuple(body) for body in source], clean, shifts, start, lag)
                          for lag in (17, 34, 51)]
            combined = [a & b & c for a, b, c in zip(*components)]
            assert combined == graph
            for unused in range(9):
                counts[start, unused] = enumerate_cycles(combined, unused)
            tallies["legal_graphs_rebuilt"] += 3
        support = sum(counts.values())
        assert support == case["support"]
        if support == 0:
            zero_support.append(index)
            continue

        location = (case["start"], case["order"][0])
        sorted_rank = sum(count for key, count in counts.items() if key < location)
        for rank, item in enumerate(literal_cycle_order(case["graphs"][location[0]], location[1])):
            if item == tuple(case["order"]):
                sorted_rank += rank
                break
        else:
            raise AssertionError("Chosen order is missing from literal cycle enumeration")
        assert case["rank"] == sorted_rank == random.Random(f"{namespace}|{index}|rank").randrange(support)
        replay_case(runes, case, namespace, (source, clean, shifts))
        tallies["accepted_sources"] += 1
        for kind, arms in case["packets"].items():
            for arm, packet in arms.items():
                row = rows.pop((index, kind, arm))
                score, offset, phases = literal_rotation(packet)
                terms = phase_terms(packet)
                phase = sum(terms.values()) / len(terms)
                assert tuple(row["phases"]) == phases and row["offset"] == offset
                assert Fraction(*row["rotation"]) == score and Fraction(*row["phase"]) == phase
                call = score > threshold
                assert row["call"] == call
                group = summaries.setdefault(f"{kind}/{arm}", Counter())
                group.update({"n": 1, "calls": int(call), "phase_calls": int(phase > phase_cutoff)})
                tallies["heldout_packets"] += 1
                tallies["heldout_cells"] += sum(map(len, packet))
        if tallies["accepted_sources"] % 32 == 0:
            print(f"Replayed {tallies['accepted_sources']} exact-sampling layouts", flush=True)
    assert not rows and summaries == hold["summary"]
    assert hold["attempted"] == tallies["attempted_sources"] and hold["accepted"] == tallies["accepted_sources"]
    assert hold["zero_support"] == zero_support and hold["source_caps"] == caps
    assert (hold["accepted"] == 192 and hold["attempted"] <= 320) or hold["attempted"] == 320
    for arm, decision in hold["qualification"].items():
        yes = hold["accepted"] == 192 and all(
            summaries[f"{kind}/{arm}"]["calls"] >= limit if kind in ("dose4", "dose8")
            else summaries[f"{kind}/{arm}"]["calls"] <= limit
            for kind, limit in {"dose4": 144, "dose8": 144, "dose0": 16, "stationary": 16, "histogram": 16}.items()
        )
        assert yes == decision
    tallies["tiny_rank_checks"] = tiny_exact_cycles()
    write_receipt("exact_cycles_audit.json", {"counts": tallies, "seconds": time.perf_counter() - begun})
    print(tallies, flush=True)


def replacement_audit():
    begun = time.perf_counter()
    hold = load(RESULTS / "replacement_holdout.json")
    assert hold["namespace"] == "W276|replacement|hold"
    bulk, path = BULK / "replacement_hold.jsonl", BULK / "replacement_cases.jsonl"
    assert hold["bulk_sha256"] == sha256(bulk) and hold["cases_sha256"] == sha256(path)
    a = load(RESULTS / "transfer_calibration.json")["cutoffs"]["rotation"]
    b = load(RESULTS / "distinct_calibration.json")["cutoff"]
    primary = load(RESULTS / "calibration.json")["cutoffs"]["phase"]
    cutoffs = {"phase": Fraction(*primary), "common_rotation": Fraction(*a), "phase_specific": Fraction(*b)}
    assert {name: Fraction(*value) for name, value in hold["cutoffs"].items()} == cutoffs
    cases = {(row["index"], row["kind"], row["arm"]): row for row in lines(path)}
    runes = parse()
    seen, groups, tallies = set(), {}, Counter()
    for case in lines(bulk):
        seen.add(case["index"])
        texts = replay_case(runes, case, hold["namespace"])
        for kind, arms in case["packets"].items():
            for arm, packet in arms.items():
                row = cases.pop((case["index"], kind, arm))
                terms = phase_terms(packet)
                scores = {"phase": sum(terms.values()) / len(terms), "common_rotation": literal_rotation(packet)[0],
                          "phase_specific": literal_local(packet)[0]}
                assert {name: Fraction(*value) for name, value in row["scores"].items()} == scores
                calls = {name: score > cutoffs[name] for name, score in scores.items()}
                assert row["calls"] == calls
                counts = groups.setdefault(f"{kind}/{arm}", Counter())
                counts.update(calls)
                counts["n"] += 1
                if kind.startswith("dose"):
                    check_certificates(texts[arm], packet, row, int(kind[4:]))
                    counts["exact_fold_additive"] += row["additive_fold"]["minimum_errors"] == 0
                    counts["exact_fold_permutation"] += "period_17_chart" in row["permutation_fold"]
                    tallies["certificates"] += 2
                tallies["heldout_packets"] += 1
                tallies["heldout_cells"] += sum(map(len, packet))
    assert not cases and groups == hold["summary"]
    capped = {cap["index"] for cap in hold["caps"]}
    assert not (seen & capped) and seen | capped == set(range(96))
    for method, decision in hold["qualification"].items():
        assert decision == (not capped and max(
            groups[f"{kind}/{arm}"][method] for kind in ("dose0", "histogram", "stationary")
            for arm in ("independent", "cycle")
        ) <= 8 and min(groups[f"dose{dose}/{arm}"][method] for dose in (4, 8) for arm in ("independent", "cycle")) >= 72)
    write_receipt("replacement_audit.json", {"counts": tallies, "seconds": time.perf_counter() - begun})
    print(tallies, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("primary", "transfer", "distinct", "lags", "invariant", "alphabet", "exact",
                                          "replacement"), default="primary", nargs="?")
    {"primary": primary_audit, "transfer": transfer_audit, "distinct": distinct_audit,
     "lags": lag_audit, "invariant": invariant_audit, "alphabet": alphabet_audit,
     "exact": exact_cycles_audit, "replacement": replacement_audit}[parser.parse_args().stage]()
