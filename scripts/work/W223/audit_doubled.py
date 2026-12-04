"""Verify observability, folded keys and ciphertext-only calls on the double."""

import time
from collections import Counter
from fractions import Fraction

from audit import GENERATED, LENGTHS, RESULTS, read_json, read_lines, reconstruct_runes
from audit_comb import check_decision, direct_likelihood
from audit_robust import all_and_deleted, exact_hits, project
from run import write_json


def chart_period(charts, support):
    return next(
        shift for shift in range(1, 35)
        if all(charts[(shift + position) % 34][:support] == row[:support]
               for position, row in enumerate(charts))
    )


def parse_case(sample, runes):
    full_period = 17 if sample["law"] == "tied" else 34
    active_period = 17 if sample["law"] in ("tied", "inactive") else 34
    chart = sample["charts"]
    assert len(chart) == 34 and all(set(row) == set(range(83)) for row in chart)
    assert chart_period(chart, 83) == full_period and chart_period(chart, 26) == active_period
    assert len({rune for rune, _, _ in sample["windows"]}) == 9
    copies = dict(sample["copies"])
    assert len(copies) == 2
    plain = {"clean": [], "copy": []}
    for body, (rune, start, attempts) in enumerate(sample["windows"]):
        length = LENGTHS[body]
        text = runes[rune][start:start + length]
        duplicate = list(text)
        assert len(text) == length and 1 <= attempts <= 4096
        if body in copies:
            donor = copies[body]
            assert 0 <= donor < donor + 28 <= donor + 34 <= length - 28
            for position in range(donor + 34, donor + 62):
                duplicate[position] = text[position - 34]
        for arm, source in (("clean", text), ("copy", duplicate)):
            encoded = sample[arm][body]
            assert len(encoded) == length
            assert all(chart[position % 34].index(label) == source[position]
                       for position, label in enumerate(encoded))
            assert all(encoded[position] != encoded[position - 1] for position in range(1, length))
            plain[arm].append(source)
    return plain


def check_witness(packet, texts, witness):
    edges = [set() for _ in range(17)]
    for source, body in zip(texts, packet):
        for t, (letter, label) in enumerate(zip(source, body)):
            edges[t % 17].add((letter, label))
    legal = all(len(graph) == len({letter for letter, _ in graph}) == len({label for _, label in graph})
                for graph in edges)
    if legal:
        rows = witness["period_17_chart"]
        assert len(rows) == 17 and all(set(row) == set(range(83)) for row in rows)
        assert all(rows[t % 17][letter] == label for text, cipher in zip(texts, packet)
                   for t, (label, letter) in enumerate(zip(cipher, text)))
    else:
        (b1, t1), (b2, t2) = witness["conflict"]
        assert (b1, t1) != (b2, t2) and t1 % 17 == t2 % 17
        same_letter = texts[b1][t1] == texts[b2][t2]
        same_cipher = packet[b1][t1] == packet[b2][t2]
        assert same_letter != same_cipher
    return legal


def fold_from_pairs(equal, exposure):
    divisible = [lag - 1 for lag in (34, 68)]
    remaining = [lag - 1 for lag in (17, 51, 85)]
    rates = [
        Fraction(sum(equal[index] for index in group), sum(exposure[index] for index in group))
        for group in (divisible, remaining)
    ]
    return rates[0] - rates[1]


def robust_scores(edges, projected_exposure):
    from audit_robust import score_from_margins

    projected_hits = all_and_deleted([project(edge) for edge in edges])
    subset_scores = [
        [score_from_margins(hits[-1], pairs[-1], hits[index], pairs[index]) for index in range(79)]
        for hits, pairs in zip(projected_hits, projected_exposure)
    ]
    return list(map(min, zip(*subset_scores)))


def main():
    from itertools import combinations

    start = time.perf_counter()
    runes = reconstruct_runes()
    geometry = [[0] * 100 for _ in range(36)]
    for row, (first, second) in zip(geometry, combinations(LENGTHS, 2)):
        for a in range(first):
            for b in range(second):
                if 1 <= abs(a - b) <= 100:
                    row[abs(a - b) - 1] += 1
    cross_exposure = list(map(sum, zip(*geometry)))
    projected_exposure = all_and_deleted([project(edge) for edge in geometry])
    stored_reference = read_json(RESULTS / "fold_calibration.json")["references"]
    fold_reference = {arm: [] for arm in ("clean", "copy")}
    for index, serialized in enumerate(read_lines(GENERATED / "fold_calibration.jsonl")):
        parse_case(serialized, runes)
        for arm, values in fold_reference.items():
            hits = list(map(sum, zip(*exact_hits(serialized[arm]))))
            contrast = fold_from_pairs(hits, cross_exposure)
            assert contrast == Fraction(*stored_reference[arm][index])
            values.append(contrast)

    comb_reference = read_json(RESULTS / "comb_calibration.json")["references"]
    robust_reference = read_json(RESULTS / "robust_calibration.json")["references"]
    cases = {(row["index"], row["law"], row["arm"]): row
             for row in read_lines(RESULTS / "fold_cases.jsonl")}
    saved = {}
    summary = Counter()
    for item in read_lines(GENERATED / "fold_held_out.jsonl"):
        sample = item["sample"]
        texts = parse_case(sample, runes)
        law, index = sample["law"], sample["index"]
        if law == "tied":
            saved[index] = sample
        earlier = saved[index]
        assert earlier["charts"][:17] == sample["charts"][:17]
        assert earlier["copies"] == sample["copies"]
        if law == "inactive":
            assert earlier["clean"] == sample["clean"] and earlier["copy"] == sample["copy"]
        for arm in ("clean", "copy"):
            packet = sample[arm]
            observed = cases.pop((index, law, arm))
            legal = check_witness(packet, texts[arm], item["known_source_certificates"][arm])
            changed = sum(
                earlier["charts"][t % 17][letter] != label
                for text, cipher in zip(texts[arm], packet)
                for t, (letter, label) in enumerate(zip(text, cipher))
            )
            assert changed == observed["changed_cells"] and legal == observed["known_source_fold_legal"]
            edge_hits = exact_hits(packet)
            hits = list(map(sum, zip(*edge_hits)))
            contrast = fold_from_pairs(hits, cross_exposure)
            rank = 400 - sum(value < contrast for value in fold_reference[arm])
            assert contrast == Fraction(*observed["fold_rate_diff"]) and rank == observed["fold_rank"]
            assert observed["fold_call"] == (34 if rank <= 20 else 17)
            check_decision(direct_likelihood(hits, cross_exposure), observed["cross"], comb_reference, "cross")
            check_decision(robust_scores(edge_hits, projected_exposure),
                           observed["robust"], robust_reference, "robust_cross")
            summary["fold_witnesses" if legal else "fold_conflicts"] += 1
    assert not cases
    write_json(RESULTS / "fold_audit.json", {
        "seconds": time.perf_counter() - start,
        "reference_ranks_replayed": 399 * 2,
        "held_out_detector_calls_replayed": 96 * 6 * 2 * 3,
        "known_source_tests": summary,
    })


if __name__ == "__main__":
    main()
