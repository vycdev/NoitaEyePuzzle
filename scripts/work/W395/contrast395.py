"""Test phase membership conditional on seeing a particular glyph."""

import argparse
from collections import Counter
from fractions import Fraction
from math import fsum, lcm, log
from pathlib import Path
from statistics import mean
from time import perf_counter

import starts395


DRIVER = starts395.DRIVER
BULK, RESULTS, NOTE = starts395.BULK, starts395.RESULTS, starts395.NOTE
DOSES = (0, 1, 2, 3)


def directory(root, dose):
    return root / f"exposure{dose}" if dose else root


def rates_for(fit, phase, glyph, partner, labels):
    a = (fit[phase][glyph] + 1) / (sum(fit[phase]) + labels)
    b = (fit[partner][glyph] + 1) / (sum(fit[partner]) + labels)
    return 2 * a / (a + b)


def floating(training, cells, starts, pairs, end_lengths, rules, predictor):
    bank = predictor.histograms(training, starts[:6], [rules.PREFIX] * 6)
    partner = {r: s for a, b in pairs for r, s in ((a, b), (b, a))}
    observations = [[] for _ in range(rules.PHASES)]
    for row, start, length in zip(cells, starts[6:], end_lengths):
        begin = rules.cut(length) + start - 1
        for i, glyph in enumerate(row, begin):
            phase = i % rules.PHASES
            observations[phase].append(log(rates_for(bank, phase, glyph, partner[phase], rules.LABELS)))
    assert all(observations)
    return fsum(mean(column) for column in observations) / len(observations)


def integral_score(train, test, pairs, alphabet):
    observations = [sum(column.values()) for column in test]
    sizes = [sum(column.values()) + alphabet for column in train]
    assert all(observations)
    common = lcm(*observations)
    combined = Fraction(1)
    for a, b in pairs:
        for r, s in ((a, b), (b, a)):
            for glyph, count in test[r].items():
                u = (train[r][glyph] + 1) * sizes[s]
                v = (train[s][glyph] + 1) * sizes[r]
                combined *= Fraction(2 * u, u + v) ** (count * (common // observations[r]))
    value = (log(combined.numerator) - log(combined.denominator)) / (common * len(test))
    return value, combined <= 1


def small():
    cases = [
        ([Counter({0: 3, 1: 4}), Counter({0: 3, 1: 4})], [Counter({0: 3}), Counter({1: 2})], 0),
        ([Counter({0: 10}), Counter({1: 10})], [Counter({0: 3}), Counter({1: 2})], 1),
        ([Counter({0: 10}), Counter({1: 10})], [Counter({1: 3}), Counter({0: 2})], -1),
    ]
    for train, test, sign in cases:
        score, nonpositive = integral_score(train, test, [(0, 1)], 2)
        assert (score > 0) - (score < 0) == sign and nonpositive == (sign <= 0)
    return len(cases)


def audit_score(training, test, starts, chosen, rules, replay):
    a = replay.phase_counts(training, starts[:6], [rules.PREFIX] * 6, rules.PHASES)
    b = replay.phase_counts(test, starts[6:], [rules.cut(n) for n in rules.LENGTHS[6:]], rules.PHASES)
    return integral_score(a, b, chosen, rules.LABELS)


def score(drivers):
    began = perf_counter()
    rules, replay, predictor, audits = (drivers[name] for name in ("protocol", "replay", "predictor", "replay395"))
    content = NOTE.read_text(encoding="utf-8").split("### Follow-up F", 1)[1].split("\n### ", 1)[0].split("\n## ", 1)[0]
    rules.store(RESULTS / "contrast_freeze.json", {"utc": DRIVER["stamp"](), "protocol": "### Follow-up F" + content,
                "code_sha256": rules.sha(Path(__file__)), "primary_freeze_sha256": rules.sha(RESULTS / "freeze.json"),
                "dose": 3})
    checked = small()
    outputs = {}
    for dose in DOSES:
        panels, sealed = audits.read_sealed(directory(BULK, dose), directory(RESULTS, dose))
        rows = {}
        for token, fit in sealed["selection"].items():
            if fit["status"] != "complete":
                rows[token] = {"status": fit["status"]}
                continue
            width24 = sealed["registration"][token]["widths"]["24"]["pooled"]["starts"]
            learned = rules.starts(fit["start_mask"] << 3)[:6] + width24
            train, test = panels["training"][token], panels["holdout"][token]
            pairs = fit["matching"]
            expected = floating(train, test, learned, pairs, rules.LENGTHS[6:], rules, predictor)
            actual, sign = audit_score(train, test, learned, pairs, rules, replay)
            assert abs(expected - actual) < 1e-12
            pooled, separate, _ = sealed["score"][token]["widths"]["24"]
            gain = (pooled - separate) / sum(map(len, test))
            rows[token] = {"status": "complete", "score": actual, "equivalence_call": sign and gain >= .02,
                           "nonpositive": sign, "gain": gain, "numeric_error": abs(expected - actual)}
        outputs[dose] = rows
    data = BULK / "contrast_sealed.json"
    rules.store(data, outputs)
    rules.store(RESULTS / "contrast_seal.json", {"sha256": rules.sha(data), "tiny": checked, "seconds": perf_counter() - began})


def grade(drivers):
    began = perf_counter()
    rules, replay, packet_rules, audit = (drivers[name] for name in ("protocol", "replay", "packets395", "replay395"))
    freeze = rules.read(RESULTS / "contrast_freeze.json")
    assert rules.sha(Path(__file__)) == freeze["code_sha256"]
    path = BULK / "contrast_sealed.json"
    assert rules.sha(path) == rules.read(RESULTS / "contrast_seal.json")["sha256"]
    conditional = rules.read(path)
    cases = rules.read(BULK / "quartets.json")["cases"]
    report, cohorts = {}, {}
    for dose in DOSES:
        bulk, compact = directory(BULK, dose), directory(RESULTS, dose)
        panels, fitted = audit.read_sealed(bulk, compact)
        draws = conditional[str(dose)]
        truth = rules.read(compact / "audit.json")["cases"]
        rows = []
        seen = set()
        for case, graded in zip(cases, truth):
            lang, index = case["language"], case["index"]
            assert (lang, index) == (graded["language"], graded["index"])
            result = {"language": lang, "index": index}
            rows.append(result)
            if case["status"] != "complete":
                continue
            oracle = rules.starts(case["mask"])[6:]
            for arm in packet_rules.ARMS:
                token = case["tickets"][arm] if dose == 0 else rules.ticket(f"W395|exposure|dose{dose}", lang, index, arm)
                if token not in draws:
                    continue
                seen.add(token)
                selected = draws[token]
                result[arm] = selected
                previous = graded[arm]
                assert selected["status"] == previous["status"]
                if selected["status"] != "complete":
                    continue
                assert abs(selected["gain"] - previous["widths"]["24"]["gain"]) < 1e-12
                assert selected["equivalence_call"] == (selected["nonpositive"] and previous["widths"]["24"]["call"])
                recovered = previous["correct_pairs"]
                pick = fitted["selection"][token]
                learned = replay.origins(pick["start_mask"] << 3, rules.OFFSET)[:6] + oracle
                extra, nonpositive = audit_score(panels["training"][token], panels["holdout"][token],
                                                 learned, pick["matching"], rules, replay)
                result[arm] = dict(selected, correct_pairs=recovered, oracle_test_score=extra, oracle_nonpositive=nonpositive)
        assert seen == draws.keys()
        summary = {}
        for lang in packet_rules.EDITIONS:
            arms = {}
            for arm in packet_rules.ARMS:
                found = [row[arm] for row in rows if row["language"] == lang
                         and row.get(arm, {}).get("status") == "complete"]
                caps = packet_rules.PACKETS - len(found)
                calls = sum(r["equivalence_call"] for r in found)
                matched = sum(r["equivalence_call"] and r["correct_pairs"] >= 12 for r in found)
                arms[arm] = {"complete": len(found), "calls_bounds": [calls, calls + caps],
                             "joint_calls_bounds": [matched, matched + caps],
                             "mean_score": mean(r["score"] for r in found) if found else None,
                             "oracle_mean_score": mean(r["oracle_test_score"] for r in found) if found else None,
                             "nonpositive": sum(r["nonpositive"] for r in found),
                             "max_numeric_error": max((r["numeric_error"] for r in found), default=0)}
            summary[lang] = {"arms": arms,
                "qualifies": arms["paired"]["joint_calls_bounds"][0] >= 6
                and all(arms[a]["calls_bounds"][1] <= 1 for a in packet_rules.ARMS[1:])}
        report[dose], cohorts[dose] = summary, rows
    rules.store(RESULTS / "contrast_audit.json", {"summary": report, "cases": cohorts, "seconds": perf_counter() - began})
    print({"max_exposure": report[3]})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("score", "grade"))
    stage = parser.parse_args().stage
    drivers = DRIVER["load_modules"](BULK, RESULTS)
    (score if stage == "score" else grade)(drivers)


if __name__ == "__main__":
    main()
