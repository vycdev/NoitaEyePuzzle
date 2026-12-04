"""Independent histogram, copy, spectrum and rank checks for Follow-up A."""

import time
from collections import Counter
from itertools import permutations

from audit import (
    GENERATED, METHODS, RESULTS, check_numeric, check_sample, direct_observations,
    direct_scores, max_and_peaks, read_json, read_lines, reconstruct_runes,
)
from histogram import load_reference
from run import write_json


def finite_support():
    source = (0, 0, 1, 1, 2, 3)
    findings = Counter()
    for ordering in permutations(range(len(source))):
        labels = tuple(source[position] for position in ordering)
        copied = labels[:3] + labels[:2] + labels[5:]
        if all(a != b for packet in (labels, copied) for a, b in zip(packet, packet[1:])):
            findings[labels] += 1
    expected = {
        labels for labels in set(permutations(source))
        if all(labels[position] != labels[position + 1] for position in range(5))
        and labels[2] != labels[0] and labels[1] != labels[-1]
    }
    assert set(findings) == expected and set(findings.values()) == {4}
    return {"labelled_orders": 720, "legal_distinct_orders": len(expected), "multiplicity": 4}


def check_histogram(sample):
    plant, null = sample["plant"], sample["null"]
    copied_bodies = dict(plant["copies"])
    assert len(plant["clean"]) == len(null["clean"]) == len(null["copy"]) == len(null["attempts"])
    for body, (before, shuffled, copied, attempts) in enumerate(
        zip(plant["clean"], null["clean"], null["copy"], null["attempts"])
    ):
        assert Counter(before) == Counter(shuffled) and 1 <= attempts <= 4096
        assert all(a != b for row in (shuffled, copied) for a, b in zip(row, row[1:]))
        donor = copied_bodies.get(body)
        expected = list(shuffled)
        if donor is not None:
            receiver = donor + plant["copy_lag"]
            for delta in range(28):
                expected[receiver + delta] = shuffled[donor + delta]
        assert expected == copied


def check_calls(scores, calls, reference):
    for method_index, method in enumerate(METHODS):
        best, peaks = max_and_peaks(scores, method_index)
        info = calls[method]
        check_numeric(method, info["score"], best)
        margin = 1e-12 if method == "spectrum" else 0
        rank = 1 + sum(best - value <= margin for value in reference[method])
        assert info["rank"] == rank and info["peaks"] == peaks
        assert info["call"] == (peaks[0] if rank <= 20 and len(peaks) == 1 else None)


def main():
    start = time.perf_counter()
    runes = reconstruct_runes()
    finite = finite_support()
    original_reference = load_reference(RESULTS / "calibration.json")
    calibration = read_json(RESULTS / "hist_calibration.json")
    reference = {method: [] for method in METHODS}

    for sample in read_lines(GENERATED / "hist_calibration.jsonl"):
        plant = sample["plant"]
        check_sample(runes, plant)
        check_histogram(sample)
        scores = direct_scores(*direct_observations(sample["null"]["clean"]))
        for method_index, method in enumerate(METHODS):
            best, _ = max_and_peaks(scores, method_index)
            check_numeric(method, calibration["reference_maxima"][method][plant["index"]], best)
            reference[method].append(best)

    actual = read_json(RESULTS / "hist.json")
    observed = {
        label: {(case["nuisance_period"], case["index"], case["arm"]): case["outputs"]
                for case in actual[label]}
        for label in ("planted", "erased", "original_cutoff")
    }
    for sample in read_lines(GENERATED / "hist_held_out.jsonl"):
        plant = sample["plant"]
        check_sample(runes, plant)
        check_histogram(sample)
        for arm in ("clean", "copy"):
            index = (plant["period"], plant["index"], arm)
            scores = direct_scores(*direct_observations(plant[arm]))
            check_calls(scores, observed["planted"].pop(index), reference)
            check_calls(scores, observed["original_cutoff"].pop(index), original_reference)
            scores = direct_scores(*direct_observations(sample["null"][arm]))
            check_calls(scores, observed["erased"].pop(index), reference)

    assert not any(observed.values()) and all(len(bank) == 399 for bank in reference.values())
    write_json(RESULTS / "hist_audit.json", {
        "seconds": time.perf_counter() - start,
        "tiny_uniformity_check": finite,
        "clock_erased_samples_audited": 495,
        "independent_reference_maxima": 1197,
        "independent_held_out_ranks": 1728,
    })


if __name__ == "__main__":
    main()
