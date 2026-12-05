"""Bound optimal glyph-only power by a fresh integrated likelihood-ratio tail."""

import csv
import json
from collections import defaultdict
from itertools import chain
from math import exp, expm1, fsum, log, sqrt
from statistics import median

from diagnostic_report import coverage_data
from geometry import NAMES, PROTECTED, WORK
from replay import (ALL, CHARTS, LABELS, PACKET_SIZE, RESULTS, SUFFIX_LENGTHS, backward_scores, chart_of,
                    midpoint, rng_for, split_packet, ticket_tables, validate_packet, wilson)


ALPHA = .01
FAILURE_PROBABILITY = .0025
POWER_TARGET = 70 / 128


def reproduce(heads, entry):
    phase, c, i = (int(entry[k]) for k in ("phase", "chart", "index"))
    rng = rng_for(405120551, 4 * c + i // 65536, phase, i % 65536)
    tickets = ticket_tables(chart_of(LABELS, c))
    for attempts in range(1, 1025):
        common = rng.choose(2) if phase == 10 else None
        packet = []
        assignments = []
        for head, length in zip(heads, SUFFIX_LENGTHS):
            which = rng.choose(2) if common is None else common
            assignments.append(which)
            row = bytearray(head)
            state = rng.choose(2)
            for k in range(length):
                if k and rng.choose(200) < (2, 20)[which]:
                    state ^= 1
                bucket = tickets[state][row[-1]]
                row.append(bucket[rng.choose(len(bucket))])
            packet.append(bytes(row))
        if set(chain.from_iterable(row[1:] for row in packet)) == ALL:
            assert attempts == int(entry["attempts"]) and "".join(map(str, assignments)) == entry["assignment"]
            return tuple(packet)
    raise AssertionError("Independent power generation replay capped")


def bound(threshold, residual_mean, n):
    sampling = sqrt(log(1 / FAILURE_PROBABILITY) / (2 * n))
    value = ALPHA * exp(threshold) + residual_mean
    upper = min(1., value + sampling)
    return {"log_t": threshold, "shared_replicates": n, "expected_residual_estimate": residual_mean,
            "alpha_times_t": ALPHA * exp(threshold), "unadjusted_bound_estimate": value,
            "simultaneous_99pct_upper": upper, "sampling_allowance": sampling,
            "below_70_128": upper < POWER_TARGET}


def main():
    previous = json.loads((RESULTS / "diagnostic.json").read_text())
    thresholds = [previous["cutoffs"]["supplied_independent_only"][str(i)] for i in range(3)]
    common = median(thresholds)
    heads = split_packet((WORK / "head.bin").read_bytes(), (PROTECTED,) * len(NAMES))
    normalizers, _, norm_error = coverage_data(heads)
    support_shift = [log(row[3]) - log((row[0] + row[1]) / 2) for row in normalizers]
    max_lr = [log(256) + shift for shift in support_shift]
    values = defaultdict(list)
    false_and_true = defaultdict(int)
    pooled_calls = defaultdict(int)
    counts = defaultdict(int)
    replay_count = 0
    back_error = 0.
    checked_alternate = 0.
    proposal_rejections = defaultdict(int)
    with (WORK / "power.tsv").open(newline="") as handle, (WORK / "power_examples.bin").open("rb") as examples:
        for row in csv.DictReader(handle, delimiter="\t"):
            c, phase, i, attempts = (int(row[k]) for k in ("chart", "phase", "index", "attempts"))
            lr = float(row["log_lr"])
            assert lr <= max_lr[c] + 1e-9 and 1 <= attempts <= 1024
            assert i == counts[c, phase]
            counts[c, phase] += 1
            proposal_rejections[c, phase] += attempts - 1
            false_and_true[c, phase] += lr > thresholds[c]
            pooled_calls[phase] += lr > common
            if phase == 10:
                for name, threshold in ((c, thresholds[c]), ("pooled", common)):
                    residual = -expm1(threshold - lr) if lr > threshold else 0.
                    alternate = max(0., 1 - exp(threshold - lr))
                    checked_alternate = max(checked_alternate, abs(residual - alternate))
                    values[name].append(residual)
            if i < 32 or attempts > 1:
                selected = split_packet(examples.read(PACKET_SIZE))
                assert selected == reproduce(heads, row)
                validate_packet(selected, heads)
                a, b, _, j = backward_scores(selected, chart_of(LABELS, c))
                check_lr = midpoint(a, b) - j + support_shift[c]
                back_error = max(back_error, abs(lr - check_lr))
                replay_count += 1
        assert not examples.read(1)
    assert back_error <= 1e-9 and checked_alternate <= 1e-12
    assert len(counts) == 6 and all(n == (262144 if p == 10 else 65536) for (_, p), n in counts.items())
    summary = {}
    for k in (0, 1, 2, "pooled"):
        t = common if k == "pooled" else thresholds[k]
        e = fsum(values[k]) / len(values[k])
        spectrum = bound(t, e, len(values[k]))
        for phase, label in ((10, "shared_calls"), (11, "independent_calls")):
            if k == "pooled":
                n = sum(counts[c, phase] for c in range(3))
                calls = pooled_calls[phase]
            else:
                n, calls = counts[k, phase], false_and_true[k, phase]
            spectrum[label] = {"n": n, "calls": calls, "wilson95": wilson(calls, n)}
        summary[k if k == "pooled" else CHARTS[k]] = spectrum
    payload = {"simultaneous_best_power_bounds": summary, "size": ALPHA, "power_target": POWER_TARGET,
               "audit": {"seed_replayed_packets": replay_count, "maximum_backward_error": back_error,
                         "independent_normalizer_error": norm_error, "alternate_residual_error": checked_alternate,
                         "exact_log_ratio_limits": dict(zip(CHARTS, max_lr))},
               "proposal_rejections": {f"{CHARTS[c]}_{p}": num for (c, p), num in proposal_rejections.items()}}
    (RESULTS / "power_bound.json").write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
