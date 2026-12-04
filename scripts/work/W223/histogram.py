"""Recalibrate the same detectors on exact, clock-erased body histograms."""

import json
import time
from fractions import Fraction

from detectors import METHODS, encode_score, peak, score, select, summarize
from run import CALIBRATION, HELD_OUT, dump_row, write_json
from panel import CLOCKS, GENERATED, RESULTS, draw_pair, non_double, overwrite
from panel import seeded, sha256, source_runes


def erase_clock(sample, namespace):
    jitter, copied, attempts = [], [], []
    copies = dict(sample["copies"])
    for body, source in enumerate(sample["clean"]):
        rng = seeded(namespace, sample["index"], sample["period"], "erase", body)
        shuffled = list(source)
        for attempt in range(1, 4097):
            rng.shuffle(shuffled)
            if not non_double(shuffled):
                continue
            with_copy = shuffled
            if body in copies:
                with_copy = overwrite(shuffled, copies[body], sample["copy_lag"])
                if not non_double(with_copy):
                    continue
            jitter.append(shuffled)
            copied.append(list(with_copy))
            attempts.append(attempt)
            break
        else:
            raise RuntimeError(f"UNKNOWN histogram shuffle cap: {namespace=} {body=}")
    return {"clean": jitter, "copy": copied, "attempts": attempts}


def load_reference(path):
    values = json.loads(path.read_text(encoding="utf-8"))["reference_maxima"]
    values["lag"] = [Fraction(*pair) for pair in values["lag"]]
    return values


def initialize_reference(runes):
    reference = {method: [] for method in METHODS}
    path = GENERATED / "hist_calibration.jsonl"
    with path.open("x", encoding="utf-8") as handle:
        for index in range(CALIBRATION):
            period = CLOCKS[index % 4]
            plant = draw_pair(runes, index, period, "W223|hist|cal")
            null = erase_clock(plant, "W223|hist|cal")
            dump_row(handle, {"plant": plant, "null": null})
            for method, values in score(null["clean"]).items():
                best, _ = peak(method, values)
                reference[method].append(best)
    write_json(RESULTS / "hist_calibration.json", {
        "bulk_sha256": sha256(path),
        "reference_maxima": {
            method: [encode_score(value) for value in bank]
            for method, bank in reference.items()
        },
        "upper_cutoff": {
            method: encode_score(sorted(bank, reverse=True)[19])
            for method, bank in reference.items()
        },
    })
    return reference


def choose(plant, packet, arm, reference, truth):
    return {
        "index": plant["index"],
        "period": truth,
        "nuisance_period": plant["period"],
        "arm": arm,
        "copy_lag": plant["copy_lag"],
        "outputs": select(score(packet), reference),
    }


def main():
    start = time.perf_counter()
    runes = source_runes()
    reference = initialize_reference(runes)
    original_reference = load_reference(RESULTS / "calibration.json")
    planted, erased, original_calls = [], [], []
    path = GENERATED / "hist_held_out.jsonl"
    with path.open("x", encoding="utf-8") as handle:
        for period in CLOCKS[:4]:
            for index in range(HELD_OUT):
                plant = draw_pair(runes, index, period, "W223|hist|hold")
                null = erase_clock(plant, "W223|hist|hold")
                dump_row(handle, {"plant": plant, "null": null})
                for arm in ("clean", "copy"):
                    planted.append(choose(plant, plant[arm], arm, reference, period))
                    erased.append(choose(plant, null[arm], arm, reference, 0))
                    original_calls.append(choose(plant, plant[arm], arm, original_reference, period))

    summary = {
        "plant_new_cutoff": summarize(planted),
        "plant_original_cutoff": summarize(original_calls),
        "erased_by_nuisance_period": {
            period: summarize([row for row in erased if row["nuisance_period"] == period])["arms"]
            for period in CLOCKS[:4]
        },
    }
    write_json(RESULTS / "hist.json", {
        "summary": summary,
        "bulk_sha256": sha256(path),
        "calibration_sha256": sha256(RESULTS / "hist_calibration.json"),
        "seconds": time.perf_counter() - start,
        "planted": planted,
        "erased": erased,
        "original_cutoff": original_calls,
    })
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
