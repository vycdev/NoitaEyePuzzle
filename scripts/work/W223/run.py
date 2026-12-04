"""Freeze the three reference-maxima banks before scoring the held-out packets."""

import json
import time
from pathlib import Path

from detectors import LAGS, METHODS, PERIODS, encode_score, peak, score, select, summarize
from panel import BOOK, CLOCKS, GENERATED, LENGTHS, RESULTS, ROOT, draw_pair, sha256, source_runes

CALIBRATION = 399
HELD_OUT = 24


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def dump_row(handle, row):
    print(json.dumps(row, separators=(",", ":")), file=handle)


def run():
    start = time.perf_counter()
    runes = source_runes()
    note = ROOT / "notes/work/WORK_W223.md"
    scripts = Path(__file__).parent
    reference = {method: [] for method in METHODS}

    with (GENERATED / "calibration.jsonl").open("x", encoding="utf-8") as handle:
        for index in range(CALIBRATION):
            sample = draw_pair(runes, index, 0, "W223|main|cal")
            for method, values in score(sample["clean"]).items():
                best, _ = peak(method, values)
                reference[method].append(best)
            dump_row(handle, sample)

    frozen = {
        "protocol_sha256": sha256(note),
        "book_sha256": sha256(BOOK),
        "source_runes": len(runes),
        "normalized_rune_lengths": [len(rune) for rune in runes],
        "scripts": {name: sha256(scripts / name) for name in ("panel.py", "detectors.py", "run.py")},
        "phase_helper_sha256": sha256(ROOT / "scripts/work/W129/phase.py"),
        "calibration_bulk_sha256": sha256(GENERATED / "calibration.jsonl"),
        "reference_maxima": {
            method: [encode_score(value) for value in bank]
            for method, bank in reference.items()
        },
        "upper_cutoff": {
            method: encode_score(sorted(bank, reverse=True)[19])
            for method, bank in reference.items()
        },
        "periods": PERIODS,
        "lags": LAGS,
        "lengths": LENGTHS,
        "seconds": time.perf_counter() - start,
    }
    write_json(RESULTS / "calibration.json", frozen)
    print("Frozen reference banks", frozen["upper_cutoff"], flush=True)

    rows = []
    with (GENERATED / "held_out.jsonl").open("x", encoding="utf-8") as handle:
        for period in CLOCKS:
            for index in range(HELD_OUT):
                sample = draw_pair(runes, index, period, "W223|main|hold")
                dump_row(handle, sample)
                for arm in ("clean", "copy"):
                    rows.append({
                        "index": index,
                        "period": period,
                        "arm": arm,
                        "copy_lag": sample["copy_lag"],
                        "outputs": select(score(sample[arm]), reference),
                    })
    summary = summarize(rows)
    write_json(RESULTS / "main.json", {
        "calibration_sha256": sha256(RESULTS / "calibration.json"),
        "held_out_bulk_sha256": sha256(GENERATED / "held_out.jsonl"),
        "seconds": time.perf_counter() - start,
        "summary": summary,
        "rows": rows,
    })
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    run()
