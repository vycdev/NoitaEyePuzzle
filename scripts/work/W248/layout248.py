"""Sweep the actual third-view layout while holding control support fixed."""

import argparse
import time
from collections import Counter

from census248 import Null, SourceAudit, summarize_null
from model248 import (
    LEFT, W012, Carriers, Index, corpus, direct_types, equal_pairs,
    induced_bijection, load, observe, pattern, write,
)

SHARED = slice(12, 30)
OFFSETS = tuple(range(2, 13))


def history_read(old, span):
    results = Counter(baseline=0, retained=0, alternatives_by_binding=0)
    for case in old["stress_cases"]:
        for hypothesis in case["aliases"]:
            if not hypothesis["replayable"]:
                continue
            results["baseline"] += 1
            if hypothesis["old_complete_32"]:
                results["baseline_complete32"] += 1
            observed = observe(case["third_body"]["body_glyphs"], span)
            fits = []
            for option in hypothesis["assignments"]:
                alternate = direct_types(option["third_source"])[span]
                admitted = induced_bijection(alternate, observed) is not None
                assert admitted == (pattern(alternate) == pattern(observed))
                results["alternatives_by_binding"] += 1
                fits.append(admitted)
            if any(fits):
                results["retained"] += 1
                results["retained_complete32"] += hypothesis["old_complete_32"]
    results["eliminates_75pct_with_support"] = results["baseline"] >= 8 and 4 * results["retained"] <= results["baseline"]
    return results


def layouts(language):
    begin, clock = W012.utc(), time.perf_counter()
    inputs = {}
    short, long, alphabet = corpus(language, inputs)
    old = load(f"results/work/W248/screen_{language}.json", inputs)
    reference = load(f"results/work/W248/census_{language}.json", inputs)
    hosts = Carriers([row for row in short if row.rune <= 25])
    index = Index(long, hosts)
    audit = SourceAudit(index)
    cohort = [row for row in long if row.rune >= 26 and row.word == 0 and row.text in audit.streams]
    present = {row.text: audit.by_left[equal_pairs(audit.streams[row.text][LEFT])] for row in cohort}
    checked = {i * (len(cohort) - 1) // 3 for i in range(4)}
    reports = {}
    for offset in OFFSETS:
        span = slice(offset, offset + 28)
        null = Null(SHARED, span, audit)
        fixed = Counter(starts=len(cohort), singletons=0, gains=0, audits=0)
        probe = [[], []]
        for k, row in enumerate(cohort):
            stream = audit.streams[row.text]
            local = stream[span]
            base = present[row.text]
            accepted = {other for other in base if
                        induced_bijection(audit.streams[other][span], local) is not None}
            by_partition = {other for other in base if
                            equal_pairs(audit.streams[other][span]) == equal_pairs(local)}
            assert accepted == by_partition and row.text in accepted
            fixed["audits"] += len(base)
            fixed["singletons"] += len(accepted) == 1
            fixed["gains"] += len(accepted) == 1 and len(base) > 1
            counts, _ = null.count(row, base, k in checked)
            for results, values in zip(probe, counts):
                results.append(values)
        fixed["material_gain"] = 20 * fixed["gains"] >= len(cohort)
        history = history_read(old, span)
        controls = dict(zip(("all", "different_core"), map(summarize_null, probe)))
        assert null.straight_counts == 4
        if offset in (2, 12):
            where = "repeat" if offset == 2 else "flank"
            assert history["retained"] == old["stress_counts"]["all"][f"{where}_retained"]
            expect = reference["conditioned"][f"shared18_{where}"]
            for name, result in zip(("all", "different_overlap_plaintext"), controls.values()):
                assert result == expect[name]
        if offset <= 4:
            assert fixed["gains"] == 0 and history["baseline"] == history["retained"]
        reports[offset] = {
            "truths": fixed, "stress": history, "conditioned": controls,
            "direct_groups": null.buckets_replayed, "complete_control_ranks": sorted(checked),
        }
    for field in ("support", "supported"):
        assert len({data["conditioned"]["all"][field] for data in reports.values()}) == 1
    report = {
        "language": language, "inputs": inputs, "start": begin, "finish": W012.utc(),
        "seconds": time.perf_counter() - clock, "reports": reports,
    }
    write(f"layout_{language}.json", report)
    print(language, {key: (data["truths"]["gains"], data["stress"]["retained"],
                           data["conditioned"]["all"]["mean_singleton"])
                     for key, data in reports.items()}, report["seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    layouts(parser.parse_args().language)
