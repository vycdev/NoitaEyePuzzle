"""Independently replay balanced sampling and conditional score contributions."""

from collections import Counter
from hashlib import sha256
from itertools import combinations
import json
from math import fsum, lcm, log
from statistics import mean
from time import perf_counter

from replay350 import BULK, RESULTS, ROOT, GLYPHS, HEAD, PERIOD, SOURCES
from replay350 import digest, difference, histogram, load, log_score, rng, sign_tail, symbolic_score

SPLITS = list(combinations(range(9), 3))
NAMESPACE = "W350|balance"


def reconstructed_counts(panels, body_set, side, split, layout):
    coordinates = []
    for phase in range(PERIOD):
        eligible = [(body, index) for body in body_set
                    for index in range(1 + phase, len(panels[body]), PERIOD) if index >= HEAD]
        coordinates.append(eligible)
    required = min(map(len, coordinates))
    split_name = "-".join(str(body) for body in split)
    counts = []
    for phase, candidates in enumerate(coordinates):
        stream = rng(NAMESPACE, layout, split_name, side, phase)
        selected = stream.sample(candidates, required)
        assert len(set(selected)) == required
        counts.append(Counter(panels[body][index] for body, index in selected))
    return counts, required


def decomposition(panels, matchings):
    train = histogram(panels, range(6))
    heldout = histogram(panels, range(6, 9))
    output = []
    for grouping in matchings:
        totals = [0] * 4
        symbols = [Counter() for _ in range(4)]
        for a, b in grouping:
            pair_size = GLYPHS + sum(train[a].values()) + sum(train[b].values())
            for phase, other in ((a, b), (b, a)):
                single_size = GLYPHS + sum(train[phase].values())
                for glyph, uses in heldout[phase].items():
                    first, second = train[phase][glyph], train[other][glyph]
                    bin_index = (2 if first else 0) + (1 if second else 0)
                    totals[bin_index] += uses
                    terms = symbols[bin_index]
                    terms[1 + first + second] += uses
                    terms[1 + first] -= uses
                    terms[single_size] += uses
                    terms[pair_size] -= uses
        output.append([[count, log_score(terms)] for count, terms in zip(totals, symbols)])
    return output


def audit_packet(packet, scored, layout, primary_row):
    panels = packet["panels"]
    partitions = [[[phase] for phase in range(PERIOD)], *packet["matchings"]]
    folds, aggregate = [], Counter()
    max_error = 0.0
    unit = lcm(*(fold["q"][1] for fold in scored["folds"]))
    for split, fold in zip(SPLITS, scored["folds"]):
        train, a = reconstructed_counts(panels, [n for n in range(9) if n not in split], "train", split, layout)
        held, b = reconstructed_counts(panels, split, "test", split, layout)
        assert [a, b] == fold["q"]
        symbols = [symbolic_score(train, held, grouping) for grouping in partitions]
        scores = [log_score(symbol) for symbol in symbols]
        observed = fold["log_probabilities"]
        assert len(scores) == len(observed) == 41
        max_error = max(max_error, *(abs(x - y) for x, y in zip(scores, observed)))
        folds.append([(score - scores[0]) / (b * PERIOD) for score in scores[1:]])
        shift = difference(symbols[1], symbols[0])
        for base, power in shift.items():
            aggregate[base] += power * (unit // b)
    assert max_error < 1e-10 and len(folds) == len(SPLITS)
    assert abs(mean(gains[0] for gains in folds) - log_score(aggregate) / (unit * PERIOD * len(SPLITS))) < 1e-12
    parts = decomposition(panels, packet["matchings"])
    for index, (after, declared) in enumerate(zip(parts, scored["support_bins"]), 1):
        assert all(m == n and abs(a - b) < 1e-10 for (m, a), (n, b) in zip(after, declared))
        assert sum(count for count, value in after) == primary_row["heldout"]
        assert abs(fsum(value for count, value in after) - (primary_row["log_probabilities"][index]
                   - primary_row["log_probabilities"][0])) < 1e-10
    return {"unit": unit, "contrast": aggregate, "folds": folds, "parts": parts, "max_error": max_error}


def summarize(cohort, arm):
    rows = [case[arm] for case in cohort]
    packet_means = [mean(fold[0] for fold in row["folds"]) for row in rows]
    split_means = [mean(row["folds"][split][0] for row in rows) for split in range(len(SPLITS))]
    random_means = [mean(mean(fold[column] for fold in row["folds"]) for row in rows) for column in range(1, 40)]
    assert len({row["unit"] for row in rows}) == 1
    bins = {f"{kind}_{target}": [fsum(row["parts"][0][index][column] for row in rows)
                                 if kind == "supplied" else fsum(part[index][column] / 39
                                      for row in rows for part in row["parts"][1:])
                                 for index in range(4)]
            for kind in ("supplied", "random") for column, target in enumerate(("counts", "total_nats"))}
    return {"gain": mean(packet_means), "sign_tail": sign_tail([row["contrast"] for row in rows]),
            "folds_meeting_point02": sum(value >= .02 for value in split_means),
            "fold_range": [min(split_means), max(split_means)],
            "original_panel_split": split_means[SPLITS.index((6, 7, 8))],
            "all_split_gains": split_means, "random_mean": mean(random_means),
            "random_range": [min(random_means), max(random_means)], "original_support_bins": bins}


def main():
    begin = perf_counter()
    for path, pin in load(RESULTS / "balance_freeze.json")["sha256"].items():
        assert digest(ROOT / path) == pin, path
    seal = load(RESULTS / "balance_seal.json")
    packet_path = BULK / "primary_packets.json"
    assert digest(ROOT / "scripts/work/W350/balance350.py") == seal["scorer_sha256"]
    assert digest(packet_path) == seal["primary_packets_sha256"]
    score_path = BULK / "balance_scores.json"
    assert digest(score_path) == seal["scores_sha256"]
    packets = {packet["id"]: packet for packet in load(packet_path)}
    scores = {row["id"]: row for row in load(score_path)}
    originals = {row["id"]: row for row in load(RESULTS / "primary_scores.json")}
    assert packets.keys() == scores.keys() == originals.keys()
    assert len(packets) == seal["tickets"] and len(SPLITS) == seal["folds_each"] == 84
    cases = []
    for case in load(BULK / "primary_answers.json")["cases"]:
        keys = case["tickets"]
        layout = sha256(f"{keys['plant']}|{keys['euler']}".encode()).hexdigest()[:24]
        row = {"language": case["language"], "index": case["index"], "tickets": keys}
        for arm, token in keys.items():
            row[arm] = audit_packet(packets[token], scores[token], layout, originals[token])
        cases.append(row)
    grades = {}
    for language in SOURCES:
        cohort = [case for case in cases if case["language"] == language]
        plant = summarize(cohort, "plant")
        euler = summarize(cohort, "euler")
        grades[language] = {"plant": plant, "euler": euler,
                            "qualified": (len(cohort) == 16 and plant["gain"] >= .02
                                          and plant["sign_tail"]["p"] <= .05 and euler["gain"] < .02
                                          and plant["folds_meeting_point02"] >= 80)}
    max_error = max(case[arm]["max_error"] for case in cases for arm in ("plant", "euler"))
    quotas = [fold["q"] for row in scores.values() for fold in row["folds"]]
    result = {"grades": grades, "validation_seconds": perf_counter() - begin, "max_error": max_error,
              "verified_scores": len(scores) * len(SPLITS) * 41,
              "train_per_phase_range": [min(a for a, b in quotas), max(a for a, b in quotas)],
              "test_per_phase_range": [min(b for a, b in quotas), max(b for a, b in quotas)],
              "packet_gains": [{"language": case["language"], "index": case["index"],
                                **{arm: mean(fold[0] for fold in case[arm]["folds"])
                                   for arm in ("plant", "euler")}} for case in cases]}
    with (RESULTS / "balance_audit.json").open("x", encoding="utf-8") as handle:
        json.dump(result, handle, separators=(",", ":"), allow_nan=False)
        handle.write("\n")
    for language, grade in grades.items():
        for arm in ("plant", "euler"):
            print(language, arm, {key: value for key, value in grade[arm].items() if key != "all_split_gains"})
    print(f"Audited {result['verified_scores']} scores in {result['validation_seconds']:.3f}s")


if __name__ == "__main__":
    main()
