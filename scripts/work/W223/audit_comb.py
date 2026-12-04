"""Replay the two likelihood contrasts and the cross-body transplant."""

import math
import time
from collections import Counter

from audit import (
    GENERATED, LENGTHS, RESULTS, check_sample, read_json, read_lines, reconstruct_runes,
)
from audit_histogram import check_histogram
from run import write_json


def independent_pairs(packet, cross):
    pair_rows = []
    if cross:
        pairs = ((first, second) for first in range(len(packet)) for second in range(first + 1, len(packet)))
    else:
        pairs = ((body, body) for body in range(len(packet)))
    for first, second in pairs:
        left, right = packet[first], packet[second]
        hits, exposure = [], []
        for lag in range(1, 101):
            windows = ((left, right[lag:]), (left[lag:], right)) if cross else ((left, right[lag:]),)
            exposure.append(sum(min(len(a), len(b)) for a, b in windows))
            hits.append(sum(sum(x == y for x, y in zip(a, b)) for a, b in windows))
        pair_rows.append((hits, exposure))
    return pair_rows


def direct_likelihood(hits, exposure):
    scores = []
    for period in range(2, 81):
        on_h = off_h = on_m = off_m = 0
        for lag, (equal, total) in enumerate(zip(hits, exposure), 1):
            if lag % period == 0:
                on_h += equal
                on_m += total - equal
            else:
                off_h += equal
                off_m += total - equal
        n = on_h + off_h + on_m + off_m
        if on_h * off_m <= off_h * on_m:
            scores.append(0.0)
            continue
        gain = 0.0
        for count, other, own_remaining in (
            (on_h, off_h, on_m), (on_m, off_m, on_h),
            (off_h, on_h, off_m), (off_m, on_m, off_h),
        ):
            if count:
                gain += count * math.log((count * n) / ((count + other) * (count + own_remaining)))
        scores.append(gain / n)
    return scores


def direct_comb(packet, method):
    pair_rows = independent_pairs(packet, method == "cross")
    hits = list(map(sum, zip(*(hits for hits, _ in pair_rows))))
    exposure = list(map(sum, zip(*(counts for _, counts in pair_rows))))
    return direct_likelihood(hits, exposure)


def check_transplant(sample, count=2):
    chart = sample["clock"]["charts"]
    inverse = [{label: symbol for symbol, label in enumerate(row)} for row in chart]
    layout = sample["layout"]
    assert len(layout) == count
    assert len({body for donor, recipient, _ in layout for body in (donor, recipient)}) == 2 * count
    assert 1 <= sample["layout_attempts"] <= 4096
    matches = {}
    for kind in ("clock", "stationary", "hist"):
        clear = sample[kind]["clean"]
        transplanted = sample["cross"][kind]
        overwritten = {}
        exact = 0
        for donor, recipient, start in layout:
            stop, receiving = start + 28, start + 34
            assert 0 <= start < stop <= LENGTHS[donor] and receiving + 28 <= LENGTHS[recipient]
            assert recipient not in overwritten
            donor_labels = clear[donor][start:stop]
            taken = donor_labels
            if kind == "clock":
                donor_symbols = [inverse[t % len(chart)][label]
                                 for t, label in enumerate(donor_labels, start)]
                taken = [chart[(receiving + k) % len(chart)][symbol]
                         for k, symbol in enumerate(donor_symbols)]
            patched = clear[recipient][:receiving] + taken + clear[recipient][receiving + 28:]
            overwritten[recipient] = patched
            exact += sum(a == b for a, b in zip(donor_labels, taken))
        for body, observed in enumerate(transplanted):
            assert observed == overwritten.get(body, clear[body])
            assert all(a != b for a, b in zip(observed, observed[1:]))
        if kind != "clock" or 34 % len(chart) == 0:
            assert exact == 28 * count
        matches[kind] = exact
    return matches


def check_decision(values, stored, reference, method):
    maximum = max(values)
    assert abs(maximum - stored["score"]) <= 1e-14
    peaks = [period for period, score in enumerate(values, 2)
             if math.isclose(maximum, score, rel_tol=0.0, abs_tol=1e-12)]
    ranks = {
        law: 400 - sum(maximum - value > 1e-12 for value in bank[method])
        for law, bank in reference.items()
    }
    assert peaks == stored["peaks"] and ranks == stored["ranks"]
    call = peaks[0] if max(ranks.values()) <= 20 and len(peaks) == 1 else None
    expected_decision = "tie" if len(peaks) > 1 else "weak" if call is None else "call"
    assert call == stored["call"] and expected_decision == stored["decision"]


def main():
    start = time.perf_counter()
    runes = reconstruct_runes()
    recorded = read_json(RESULTS / "comb_calibration.json")
    reference = {}
    for law in ("hist", "stationary"):
        bank = {"within": [], "cross": []}
        for index, sample in enumerate(read_lines(GENERATED / f"comb_cal_{law}.jsonl")):
            clear = sample
            if law == "hist":
                check_sample(runes, sample["plant"])
                check_histogram(sample)
                clear = sample["null"]
            else:
                check_sample(runes, sample)
            for method in bank:
                maximum = max(direct_comb(clear["clean"], method))
                assert abs(maximum - recorded["references"][law][method][index]) <= 1e-14
                bank[method].append(maximum)
        reference[law] = bank

    receipt = read_json(RESULTS / "comb.json")
    outputs = {(case["period"], case["index"], case["kind"], case["arm"]): case["outputs"]
               for case in receipt["rows"]}
    tallies = {}
    alignments = Counter()
    for sample in read_lines(GENERATED / "comb_held_out.jsonl"):
        clock, stationary = sample["clock"], sample["stationary"]
        check_sample(runes, clock)
        check_sample(runes, stationary)
        assert clock["copies"] == stationary["copies"]
        assert [row[0] for row in clock["windows"]] == [row[0] for row in stationary["windows"]]
        check_histogram({"plant": clock, "null": sample["hist"]})
        matches = check_transplant(sample)
        for kind, aligned in matches.items():
            alignments[f"{kind}/{clock['period']}"] += aligned
        for kind in ("clock", "stationary", "hist"):
            for arm, packet in (
                ("clean", sample[kind]["clean"]),
                ("within_copy", sample[kind]["copy"]),
                ("cross_copy", sample["cross"][kind]),
            ):
                period = clock["period"]
                observed = outputs.pop((period, clock["index"], kind, arm))
                group = tallies.setdefault(f"{kind}/{period}/{arm}", {})
                for method, result in observed.items():
                    check_decision(direct_comb(packet, method), result, reference, method)
                    counts = group.setdefault(method, dict(calls=0, exact=0, copy_lag=0, ties=0))
                    call = result["call"]
                    counts["calls"] += call is not None
                    counts["exact"] += kind == "clock" and call == period
                    counts["copy_lag"] += call == 34
                    counts["ties"] += len(result["peaks"]) > 1
    assert not outputs and all(len(values) == 399 for bank in reference.values() for values in bank.values())
    assert tallies == receipt["summary"]
    write_json(RESULTS / "comb_audit.json", {
        "seconds": time.perf_counter() - start,
        "reference_maxima_replayed": 2 * 399 * 2,
        "held_out_calls_replayed": 864 * 2,
        "cross_body_copy_alignments": alignments,
    })


if __name__ == "__main__":
    main()
