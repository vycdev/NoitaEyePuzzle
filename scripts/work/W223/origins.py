"""Compare leave-two-body clocks with and without a shared reset origin."""

import time
from collections import Counter
from contextlib import ExitStack

from comb import LAWS, decide, infer_all
from histogram import erase_clock
from panel import CLOCKS, COPY_LAG, GENERATED, LABELS, LENGTHS, RESULTS, design, encode
from panel import non_double, overwrite, seeded, sha256, source_runes
from robust import METHOD, SUBSETS, seven_body_scores
from run import dump_row, write_json
from audit import read_json, read_lines

NAMESPACE = "W223|origin|hold"
ORIGINS = ("aligned", "shift_two", "shift_four", "spread")
WITHIN = "robust_within"
HELD_OUT = 48
CAP = 16384
SUBSET_EXPOSURE = [
    [sum(max(0, LENGTHS[body] - lag) for body in subset) for lag in range(1, 101)]
    for subset in SUBSETS
]


class SourceWindowCap(RuntimeError):
    def __init__(self, details):
        super().__init__("UNKNOWN joint source window cap")
        self.details = details


def within_profiles(packet):
    pair_counts = [
        [sum(a == b for a, b in zip(body, body[lag:])) for lag in range(1, 101)]
        for body in packet
    ]
    return [
        infer_all(list(map(sum, zip(*(pair_counts[body] for body in subset)))), exposure)
        for subset, exposure in zip(SUBSETS, SUBSET_EXPOSURE)
    ]


def fixed_references():
    frozen_cross = read_json(RESULTS / "robust_calibration.json")["references"]
    references, hashes = {}, {}
    for law in LAWS:
        values = []
        source = GENERATED / f"robust_cal_{law}.jsonl"
        for sample in read_lines(source):
            packet = sample["null"]["clean"] if law == "hist" else sample["clean"]
            values.append(max(map(max, within_profiles(packet))))
        references[law] = {WITHIN: values, METHOD: frozen_cross[law][METHOD]}
        hashes[law] = sha256(source)
    write_json(RESULTS / "origin_calibration.json", {
        "references": references, "reused_bulk_sha256": hashes,
        "reused_cross_reference_sha256": sha256(RESULTS / "robust_calibration.json"),
        "within_upper_cutoffs": {
            law: sorted(bank[WITHIN], reverse=True)[19] for law, bank in references.items()
        },
    })
    return references


def origins(index, period, namespace):
    rng = seeded(namespace, index, "origins")
    bodies = rng.sample(range(9), 9)
    phases = rng.sample(range(period), period)
    return {
        "aligned": [0] * 9,
        "shift_two": [int(body in bodies[:2]) for body in range(9)],
        "shift_four": [int(body in bodies[:4]) for body in range(9)],
        "spread": [phases[body % period] for body in range(9)],
    }


def prepare_period(runes, index, period, namespace=NAMESPACE):
    rng = seeded(namespace, index, "charts", period)
    charts = [rng.sample(range(LABELS), LABELS) for _ in range(period)]
    stationary_rng = seeded(namespace, index, "stationary")
    stationary_chart = [stationary_rng.sample(range(LABELS), LABELS)]
    offsets = origins(index, period, namespace)
    rune_ids, copies = design(index, namespace)
    encoded = {arm: {"clean": [], "copy": []} for arm in (*ORIGINS, "stationary")}
    windows = []

    for body, (length, rune_id) in enumerate(zip(LENGTHS, rune_ids)):
        bank = {}
        for name, shift in offsets.items():
            origin = shift[body]
            bank[name] = charts[origin:] + charts[:origin]
        bank["stationary"] = stationary_chart
        rune = runes[rune_id]
        proposal = seeded(namespace, index, "windows", body)
        for attempt in range(1, CAP + 1):
            start = proposal.randrange(len(rune) - length + 1)
            source = rune[start:start + length]
            pasted = overwrite(source, copies[body], COPY_LAG) if body in copies else source
            proposed = {}
            for kind, body_charts in bank.items():
                clean = encode(source, body_charts)
                copy = encode(pasted, body_charts)
                if not (non_double(clean) and non_double(copy)):
                    break
                proposed[kind] = (clean, copy)
            if len(proposed) == len(bank):
                for kind, (clean, copy) in proposed.items():
                    encoded[kind]["clean"].append(clean)
                    encoded[kind]["copy"].append(copy)
                windows.append((rune_id, start, attempt))
                break
        else:
            raise SourceWindowCap({
                "period": period, "index": index, "body": body, "rune": rune_id,
                "donor": copies.get(body), "charts": bank,
            })
    encoded["hist"] = erase_clock({
        "index": index, "period": period, "copies": sorted(copies.items()), "copy_lag": COPY_LAG,
        "clean": encoded["aligned"]["clean"],
    }, namespace)
    return {
        "index": index, "period": period, "charts": charts, "stationary_chart": stationary_chart,
        "offsets": offsets, "windows": windows, "copies": sorted(copies.items()), "encoded": encoded,
    }


def main():
    start = time.perf_counter()
    runes = source_runes()
    references = fixed_references()
    print("Both within-body reference banks frozen", flush=True)
    summary = {}
    path = GENERATED / "origin_held_out.jsonl"
    cap_path = GENERATED / "origin_capped.jsonl"
    clock_path = RESULTS / "origin_clock.jsonl"
    null_path = RESULTS / "origin_null.jsonl"
    capped = []
    with ExitStack() as stack:
        handle = stack.enter_context(path.open("x", encoding="utf-8"))
        capped_rows = stack.enter_context(cap_path.open("x", encoding="utf-8"))
        clock_cases = stack.enter_context(clock_path.open("x", encoding="utf-8"))
        null_cases = stack.enter_context(null_path.open("x", encoding="utf-8"))
        for period in CLOCKS[:4]:
            for index in range(HELD_OUT):
                try:
                    sample = prepare_period(runes, index, period)
                except SourceWindowCap as cap:
                    detail = {key: cap.details[key] for key in ("period", "index", "body", "rune")}
                    capped.append(detail)
                    dump_row(capped_rows, cap.details)
                    print("UNKNOWN", detail, flush=True)
                    continue
                dump_row(handle, sample)
                for kind, twin in sample["encoded"].items():
                    is_clock = kind in ORIGINS
                    for arm in ("clean", "copy"):
                        packet = twin[arm]
                        scores = {
                            WITHIN: list(map(min, zip(*within_profiles(packet)))),
                            METHOD: list(map(min, zip(*seven_body_scores(packet)))),
                        }
                        result = decide(scores, references)
                        dump_row(clock_cases if is_clock else null_cases, {
                            "period": period, "index": index, "kind": kind, "arm": arm, "outputs": result,
                        })
                        group = summary.setdefault(f"{period}/{kind}/{arm}", {WITHIN: Counter(), METHOD: Counter()})
                        for method, call in result.items():
                            name = str(call["call"]) if call["call"] is not None else call["decision"]
                            group[method][name] += 1
    write_json(RESULTS / "origin.json", {
        "summary": summary, "seconds": time.perf_counter() - start,
        "capped": capped, "capped_bulk_sha256": sha256(cap_path),
        "calibration_sha256": sha256(RESULTS / "origin_calibration.json"),
        "held_out_bulk_sha256": sha256(path),
        "compact_results_sha256": {"clock": sha256(clock_path), "null": sha256(null_path)},
    })


if __name__ == "__main__":
    main()
