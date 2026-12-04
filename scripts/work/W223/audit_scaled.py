"""Verify the two independent calibration stages and matched method outcomes."""

import math
import statistics
import time
from collections import Counter

from audit import GENERATED, RESULTS, read_json, read_lines, reconstruct_runes
from audit_comb import check_decision
from audit_origins import cap_support, independent_within, verify_origins, within_geometry
from run import write_json


def sources(run, law):
    for data in read_lines(GENERATED / f"{run}_cal_{law}.jsonl"):
        yield (data["null"] if law == "hist" else data)["clean"]


def rescale(scores, mean_and_std):
    return list(map(min, zip(*[
        [(score - mean) / sigma for score, (mean, sigma) in zip(scores, moments)]
        for moments in mean_and_std.values()
    ])))


def check_scaled(values, result, bank):
    score = max(values)
    assert math.isclose(score, result["score"], rel_tol=0.0, abs_tol=1e-8)
    peaks = [p for p, value in enumerate(values, 2) if math.isclose(score, value, rel_tol=0, abs_tol=1e-9)]
    ranks = {law: 400 - sum(score - sample > 1e-9 for sample in pool) for law, pool in bank.items()}
    assert peaks == result["peaks"] and ranks == result["ranks"]
    call = peaks[0] if max(ranks.values()) <= 20 and len(peaks) == 1 else None
    status = "tie" if len(peaks) != 1 else "weak" if call is None else "call"
    assert result["call"] == call and result["decision"] == status


def main():
    start = time.perf_counter()
    exposures = within_geometry()
    recorded = read_json(RESULTS / "scaled_calibration.json")
    moments, bank = {}, {}
    for law in ("hist", "stationary"):
        profiles = [
            list(map(max, zip(*independent_within(packet, exposures)))) for packet in sources("comb", law)
        ]
        moments[law] = [
            (statistics.fmean(column), max(statistics.pstdev(column), 1e-12)) for column in zip(*profiles)
        ]
        assert all(abs(a - c) <= 1e-15 and abs(b - d) <= 1e-15
                   for (a, b), (c, d) in zip(moments[law], recorded["moments"][law]))
    for law in moments:
        bank[law] = [
            max(rescale(list(map(max, zip(*independent_within(packet, exposures)))), moments))
            for packet in sources("robust", law)
        ]
        assert all(abs(a - b) <= 1e-8 for a, b in zip(bank[law], recorded["references"][law]))

    baseline = read_json(RESULTS / "origin_calibration.json")["references"]
    runes = reconstruct_runes()
    rows = {(row["period"], row["index"], row["kind"], row["arm"]): row
            for row in read_lines(GENERATED / "scaled_cases.jsonl")}
    tallies, paired = {}, {}
    replayed = 0
    for case in read_lines(GENERATED / "scaled_held_out.jsonl"):
        verify_origins(case, runes)
        period, index = case["period"], case["index"]
        for kind in ("aligned", "spread", "stationary", "hist"):
            for arm in ("clean", "copy"):
                packet = case["encoded"][kind][arm]
                candidates = list(map(min, zip(*independent_within(packet, exposures))))
                outcomes = rows.pop((period, index, kind, arm))
                check_decision(candidates, outcomes["original"], baseline, "robust_within")
                check_scaled(rescale(candidates, moments), outcomes["scaled"], bank)
                key = f"{period}/{kind}/{arm}"
                tally = tallies.setdefault(key, {"original": Counter(), "scaled": Counter()})
                first, second = [outcomes[which]["call"] for which in ("original", "scaled")]
                for which, call in (("original", first), ("scaled", second)):
                    label = str(call) if call is not None else outcomes[which]["decision"]
                    tally[which][label] += 1
                paired.setdefault(key, Counter())["same" if first == second else f"{first}->{second}"] += 1
                replayed += 2
    limits = [
        cap_support(case, runes, "W223|scaled|hold") for case in read_lines(GENERATED / "scaled_caps.jsonl")
    ]
    summary = read_json(RESULTS / "scaled.json")
    assert not rows and summary["summary"] == tallies and summary["paired"] == paired
    assert summary["caps"] == [[cap["period"], cap["index"]] for cap in limits]
    write_json(RESULTS / "scaled_audit.json", {
        "seconds": time.perf_counter() - start, "moments_replayed": 79 * 4,
        "second_bank_maxima_replayed": 798, "paired_ranks_and_calls": replayed,
        "cap_witnesses": limits,
    })


if __name__ == "__main__":
    main()
