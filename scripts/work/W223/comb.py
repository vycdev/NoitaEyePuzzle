"""Fit periods from all positive multiples, within and between bodies."""

import math
import time
from itertools import combinations

from detectors import EPSILON, LAGS, PERIODS, lag_counts
from histogram import erase_clock
from panel import CLOCKS, COPY_LAG, GENERATED, LENGTHS, RESULTS, WIDTH, draw_pair
from panel import non_double, seeded, sha256, source_runes
from run import CALIBRATION, HELD_OUT, dump_row, write_json

METHODS = ("within", "cross")
LAWS = ("stationary", "hist")
ARMS = ("clean", "within_copy", "cross_copy")
PAIRS = tuple(combinations(range(len(LENGTHS)), 2))
NAMESPACE = "W223|comb|"


def cross_exposures(lengths):
    return [
        sum(max(0, min(left, right - lag)) + max(0, min(right, left - lag))
            for left, right in combinations(lengths, 2))
        for lag in LAGS
    ]


def label_positions(packet):
    positions = []
    for body in packet:
        index = {}
        for pos, label in enumerate(body):
            index.setdefault(label, []).append(pos)
        positions.append(index)
    return positions


def cross_pair_counts(left, right):
    equal = [0] * 101
    for label in left.keys() & right.keys():
        for first in left[label]:
            for second in right[label]:
                distance = abs(first - second)
                if 1 <= distance <= 100:
                    equal[distance] += 1
    return equal[1:]


def cross_counts(packet):
    positions = label_positions(packet)
    equal_by_pair = [cross_pair_counts(positions[left], positions[right]) for left, right in PAIRS]
    return list(map(sum, zip(*equal_by_pair))), cross_exposures(tuple(map(len, packet)))


def best_log_likelihood(hits, trials):
    if hits == 0 or hits == trials:
        return 0.0
    probability = hits / trials
    return hits * math.log(probability) + (trials - hits) * math.log1p(-probability)


def infer_all(hits, exposure):
    total_hits, total_pairs = sum(hits), sum(exposure)
    flat = best_log_likelihood(total_hits, total_pairs)
    scores = []
    for period in PERIODS:
        on_hits, on_pairs = sum(hits[period - 1::period]), sum(exposure[period - 1::period])
        off_hits, off_pairs = total_hits - on_hits, total_pairs - on_pairs
        if on_hits * off_pairs <= off_hits * on_pairs:
            scores.append(0.0)
        else:
            separate = best_log_likelihood(on_hits, on_pairs) + best_log_likelihood(off_hits, off_pairs)
            scores.append((separate - flat) / total_pairs)
    return scores


def packet_scores(packet):
    return {
        "within": infer_all(*lag_counts(packet)),
        "cross": infer_all(*cross_counts(packet)),
    }


def make_nulls(runes, law):
    namespace = f"{NAMESPACE}cal|{law}"
    path = GENERATED / f"comb_cal_{law}.jsonl"
    reference = {method: [] for method in METHODS}
    with path.open("x", encoding="utf-8") as handle:
        for index in range(CALIBRATION):
            period = CLOCKS[index % 4] if law == "hist" else 0
            plant = draw_pair(runes, index, period, namespace)
            null = erase_clock(plant, namespace) if period else plant
            dump_row(handle, {"plant": plant, "null": null} if period else plant)
            for method, values in packet_scores(null["clean"]).items():
                reference[method].append(max(values))
    return reference, sha256(path)


def transplant(packet, charts, layout):
    edited = list(packet)
    for donor, receiver, start in layout:
        left = packet[donor][start:start + WIDTH]
        receive_at = start + COPY_LAG
        if charts is not None:
            left = [
                charts[(receive_at + i) % len(charts)][
                    charts[(start + i) % len(charts)].index(label)
                ]
                for i, label in enumerate(left)
            ]
        body = list(packet[receiver])
        body[receive_at:receive_at + WIDTH] = left
        if not non_double(body):
            return None
        edited[receiver] = body
    return edited


def cross_layout(index, clock, erased, stationary):
    rng = seeded(NAMESPACE + "hold", index, "cross_layout")
    for attempt in range(1, 4097):
        body_order = rng.sample(range(len(LENGTHS)), 4)
        layout = []
        for donor, receiver in zip(body_order[::2], body_order[1::2]):
            last = min(LENGTHS[donor], LENGTHS[receiver] - COPY_LAG) - WIDTH
            if last >= 0:
                layout.append((donor, receiver, rng.randrange(last + 1)))
        if len(layout) < 2:
            continue
        plants = {
            "clock": transplant(clock["clean"], clock["charts"], layout),
            "hist": transplant(erased["clean"], None, layout),
            "stationary": transplant(stationary["clean"], None, layout),
        }
        if all(value is not None for value in plants.values()):
            return layout, plants, attempt
    raise RuntimeError(f"UNKNOWN cross-body copy layout cap: {index=}")


def decide(score_map, references):
    output = {}
    for method, scores in score_map.items():
        highest = max(scores)
        peaks = [period for period, score in zip(PERIODS, scores) if highest - score <= EPSILON]
        ranks = {
            law: 1 + sum(score >= highest - EPSILON for score in references[law][method])
            for law in LAWS
        }
        decision = "tie" if len(peaks) > 1 else "call" if max(ranks.values()) <= 20 else "weak"
        output[method] = {"score": highest, "peaks": peaks, "ranks": ranks, "decision": decision,
                          "call": peaks[0] if decision == "call" else None}
    return output


def tally(cases, methods):
    groups = {}
    for case in cases:
        kind, period, arm = (case[key] for key in ("kind", "period", "arm"))
        row = groups.setdefault(f"{kind}/{period}/{arm}", {})
        for method in methods:
            counts = row.setdefault(method, {"calls": 0, "exact": 0, "copy_lag": 0, "ties": 0})
            selected = case["outputs"][method]["call"]
            counts["calls"] += selected is not None
            counts["exact"] += selected is not None and kind == "clock" and selected == period
            counts["copy_lag"] += selected == COPY_LAG
            counts["ties"] += case["outputs"][method]["decision"] == "tie"
    return groups


def main():
    start = time.perf_counter()
    runes = source_runes()
    references, references_hash = {}, {}
    for law in LAWS:
        references[law], references_hash[law] = make_nulls(runes, law)
    write_json(RESULTS / "comb_calibration.json", {
        "references": references,
        "bulk_sha256": references_hash,
        "seconds": time.perf_counter() - start,
        "upper_cutoffs": {
            law: {method: sorted(values, reverse=True)[19] for method, values in bank.items()}
            for law, bank in references.items()
        },
    })
    cases = []
    path = GENERATED / "comb_held_out.jsonl"
    with path.open("x", encoding="utf-8") as handle:
        for period in CLOCKS[:4]:
            for index in range(HELD_OUT):
                clock = draw_pair(runes, index, period, NAMESPACE + "hold")
                stationary = draw_pair(runes, index, 0, NAMESPACE + "hold")
                erased = erase_clock(clock, NAMESPACE + "hold")
                layout, cross, attempts = cross_layout(index, clock, erased, stationary)
                dump_row(handle, {
                    "clock": clock, "stationary": stationary, "hist": erased, "cross": cross,
                    "layout": layout, "layout_attempts": attempts,
                })
                for kind, variant in (("clock", clock), ("hist", erased), ("stationary", stationary)):
                    packets = (variant["clean"], variant["copy"], cross[kind])
                    for arm, packet in zip(ARMS, packets):
                        cases.append({
                            "period": period, "index": index, "kind": kind, "arm": arm,
                            "outputs": decide(packet_scores(packet), references),
                        })
    summary = tally(cases, METHODS)
    write_json(RESULTS / "comb.json", {
        "summary": summary, "rows": cases, "seconds": time.perf_counter() - start,
        "calibration_sha256": sha256(RESULTS / "comb_calibration.json"),
        "bulk_sha256": sha256(path),
    })
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
