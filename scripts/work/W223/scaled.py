"""Use candidate-level null scales with a separate whole-menu calibration."""

import math
import time
from collections import Counter

from comb import LAWS, decide
from detectors import PERIODS
from origins import HELD_OUT, WITHIN, SourceWindowCap, prepare_period, within_profiles
from panel import GENERATED, RESULTS, sha256, source_runes
from run import dump_row, write_json
from audit import read_json, read_lines

NAMESPACE = "W223|scaled|hold"
KINDS = ("aligned", "spread", "stationary", "hist")
EPSILON = 1e-9


def samples(run, law):
    for row in read_lines(GENERATED / f"{run}_cal_{law}.jsonl"):
        yield (row["null"] if law == "hist" else row)["clean"]


def maximum_profile(packet):
    return list(map(max, zip(*within_profiles(packet))))


def transform(scores, moments):
    return [
        min((value - moments[law][index][0]) / moments[law][index][1] for law in LAWS)
        for index, value in enumerate(scores)
    ]


def freeze():
    moments, references = {}, {}
    for law in LAWS:
        profiles = [maximum_profile(packet) for packet in samples("comb", law)]
        parameters = []
        for column in zip(*profiles):
            mean = math.fsum(column) / len(column)
            variance = math.fsum((value - mean) ** 2 for value in column) / len(column)
            parameters.append((mean, max(1e-12, math.sqrt(variance))))
        moments[law] = parameters
    for law in LAWS:
        references[law] = [
            max(transform(maximum_profile(packet), moments)) for packet in samples("robust", law)
        ]
    write_json(RESULTS / "scaled_calibration.json", {
        "moments": moments, "references": references,
        "bulk_sha256": {
            run: {law: sha256(GENERATED / f"{run}_cal_{law}.jsonl") for law in LAWS}
            for run in ("comb", "robust")
        },
        "baseline_sha256": sha256(RESULTS / "origin_calibration.json"),
    })
    return moments, references


def choose(values, references):
    maximum = max(values)
    peaks = [p for p, score in zip(PERIODS, values) if maximum - score <= EPSILON]
    ranks = {law: 1 + sum(value >= maximum - EPSILON for value in bank) for law, bank in references.items()}
    status = "tie" if len(peaks) > 1 else "call" if max(ranks.values()) <= 20 else "weak"
    return {
        "score": maximum, "peaks": peaks, "ranks": ranks, "decision": status,
        "call": peaks[0] if status == "call" else None,
    }


def main():
    start = time.perf_counter()
    moment, reference = freeze()
    baseline = read_json(RESULTS / "origin_calibration.json")["references"]
    runes = source_runes()
    source_path = GENERATED / "scaled_held_out.jsonl"
    cap_path = GENERATED / "scaled_caps.jsonl"
    case_path = GENERATED / "scaled_cases.jsonl"
    summary, paired, caps = {}, {}, []
    with source_path.open("x", encoding="utf-8") as handle, cap_path.open("x", encoding="utf-8") as capped:
        with case_path.open("x", encoding="utf-8") as output:
            for period in (17, 67):
                for index in range(HELD_OUT):
                    try:
                        sample = prepare_period(runes, index, period, NAMESPACE)
                    except SourceWindowCap as limit:
                        dump_row(capped, limit.details)
                        caps.append((period, index))
                        continue
                    dump_row(handle, sample)
                    for kind in KINDS:
                        for arm in ("clean", "copy"):
                            packet = sample["encoded"][kind][arm]
                            minimum = list(map(min, zip(*within_profiles(packet))))
                            scaled = choose(transform(minimum, moment), reference)
                            original = decide({WITHIN: minimum}, baseline)[WITHIN]
                            dump_row(output, {
                                "period": period, "index": index, "kind": kind, "arm": arm,
                                "original": original, "scaled": scaled,
                            })
                            key = f"{period}/{kind}/{arm}"
                            group = summary.setdefault(key, {"original": Counter(), "scaled": Counter()})
                            for name, result in (("original", original), ("scaled", scaled)):
                                value = result["call"]
                                group[name][str(value) if value is not None else result["decision"]] += 1
                            first, second = original["call"], scaled["call"]
                            paired.setdefault(key, Counter())["same" if first == second else f"{first}->{second}"] += 1
    write_json(RESULTS / "scaled.json", {
        "seconds": time.perf_counter() - start, "summary": summary, "paired": paired, "caps": caps,
        "calibration_sha256": sha256(RESULTS / "scaled_calibration.json"),
        "bulk_sha256": {
            "held_out": sha256(source_path), "caps": sha256(cap_path), "decisions": sha256(case_path),
        },
    })


if __name__ == "__main__":
    main()
