"""Fresh phase-only reference maxima from intact verse, and their held-out evaluation."""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys
import time

from phase_lag import (
    ARMS, BODY_COUNT, MODULUS, NOTE, PERIODS, RESULTS, RUNES, SOURCE, Unavailable,
    audited_menu, build_pair, count_menu, read_runes, sha, utc,
)

REFERENCE_COUNT = 199
TEST_COUNT = 12
BANDS = tuple(RUNES.values())
REFERENCE = RESULTS / "SOURCE_NULL_REFERENCE.json"
EVALUATION = RESULTS / "SOURCE_NULL_EVALUATION.json"


def cell_name(period, band):
    return f"{period}/{band}"


def protocol_sha():
    section = NOTE.read_text().split("### Follow-up A — Intact-verse phase null\n", 1)[1]
    return sha(section.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0].encode())


def write_receipt(path, payload, start, clock, source):
    receipt = {
        "start_utc": start, "end_utc": utc(),
        "elapsed_seconds": time.perf_counter() - clock,
        "source_sha256": sha(source), "python": sys.version.split()[0],
        "protocol_sha256": protocol_sha(),
        "script_sha256": sha(Path(__file__).read_bytes()),
        "primary_script_sha256": sha(Path(__file__).with_name("phase_lag.py").read_bytes()),
        **payload,
    }
    path.write_text(json.dumps(receipt, indent=2) + "\n")


def phase_scores(ciphertext, plaintext):
    counts, scores = audited_menu(ciphertext, MODULUS)
    assert count_menu(plaintext, MODULUS) == counts
    return counts, scores


def reference():
    start = utc()
    clock = time.perf_counter()
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    cells = {}
    for period in PERIODS:
        for band, runes in enumerate(BANDS):
            stream = hashlib.sha256()
            maxima, incomplete = [], []
            search_attempts = 0
            namespace = f"W062-source-null-reference-band-{band}"
            for number in range(1, REFERENCE_COUNT + 1):
                ciphertext, plaintext, records = build_pair(poems, period, number, namespace, runes)
                bodies = records["phase"]["bodies"]
                search_attempts += sum(body["attempts"] for body in bodies)
                if len(ciphertext["phase"]) != BODY_COUNT:
                    incomplete.append({"number": number, "bodies": bodies})
                    continue
                try:
                    _, scores = phase_scores(ciphertext["phase"], plaintext["phase"])
                except Unavailable as issue:
                    incomplete.append({"number": number, "reason": str(issue), "bodies": bodies})
                    continue
                maxima.append(str(max(scores.values())))
                stream.update(b"".join(ciphertext["phase"]))
            cells[cell_name(period, band)] = {
                "maxima": maxima, "incomplete": incomplete, "phase_proposals": search_attempts,
                "phase_cipher_stream_sha256": stream.hexdigest(),
            }
            print("reference", period, band, len(maxima), flush=True)
    write_receipt(REFERENCE, {
        "reference_per_cell": REFERENCE_COUNT, "cells": cells,
        "phase_packets_complete": sum(len(cell["maxima"]) for cell in cells.values()),
    }, start, clock, source)


def evaluate():
    start = utc()
    clock = time.perf_counter()
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    ref_bytes = REFERENCE.read_bytes()
    ref = json.loads(ref_bytes)
    assert ref["protocol_sha256"] == protocol_sha()
    assert ref["source_sha256"] == sha(source)
    assert ref["script_sha256"] == sha(Path(__file__).read_bytes())
    assert ref["primary_script_sha256"] == sha(Path(__file__).with_name("phase_lag.py").read_bytes())
    reference_maxima = {
        cell: list(map(Fraction, entry["maxima"])) for cell, entry in ref["cells"].items()
    }
    assert len(reference_maxima) == len(PERIODS) * len(BANDS)
    reference_complete = all(len(pool) == REFERENCE_COUNT for pool in reference_maxima.values())
    cells = {}
    for period in PERIODS:
        for band, runes in enumerate(BANDS):
            namespace = f"W062-source-null-evaluation-band-{band}"
            rows = []
            passes = flags = incomplete = 0
            for number in range(1, TEST_COUNT + 1):
                ciphertext, plaintext, records = build_pair(poems, period, number, namespace, runes)
                row = {"number": number}
                for arm in ARMS:
                    if len(ciphertext[arm]) != BODY_COUNT:
                        row[arm] = {"status": "incomplete", "bodies": records[arm]["bodies"]}
                        incomplete += 1
                        continue
                    try:
                        if arm == "phase":
                            counts, scores = phase_scores(ciphertext[arm], plaintext[arm])
                        else:
                            counts, scores = audited_menu(ciphertext[arm], MODULUS)
                    except Unavailable as issue:
                        row[arm] = {"status": "incomplete", "reason": str(issue)}
                        incomplete += 1
                        continue
                    maximum = max(scores.values())
                    winners = [lag for lag, value in scores.items() if value == maximum]
                    threshold = scores[period] if arm == "feedback" else maximum
                    row[arm] = {
                        "status": "complete" if reference_complete else "incomplete reference",
                        "counts": counts, "top_lags": winners, "threshold": str(threshold),
                        "cipher_sha256": sha(b"".join(ciphertext[arm])),
                        "proposals": sum(body["attempts"] for body in records[arm]["bodies"]),
                    }
                    if reference_complete:
                        tails = {cell: sum(x >= threshold for x in pool)
                                 for cell, pool in reference_maxima.items()}
                        worst = max(tails.values())
                        row[arm].update(null_ge_by_cell=tails, p_union=(1 + worst) / (1 + REFERENCE_COUNT))
                        if arm == "feedback":
                            passes += winners == [period] and worst <= 9
                        else:
                            flags += worst <= 9
                rows.append(row)
            cell = cell_name(period, band)
            cells[cell] = {"rows": rows, "plant_passes": passes, "phase_flags": flags,
                           "incomplete_arms": incomplete}
            print("evaluation", cell, passes, flags, incomplete, flush=True)
    flag_total = sum(cell["phase_flags"] for cell in cells.values())
    complete = reference_complete and not any(cell["incomplete_arms"] for cell in cells.values())
    qualified = complete and flag_total <= 5 and all(
        cell["plant_passes"] >= 9 and cell["phase_flags"] <= 1 for cell in cells.values()
    )
    write_receipt(EVALUATION, {
        "reference_sha256": sha(ref_bytes),
        "test_pairs_per_cell": TEST_COUNT, "cells": cells,
        "qualification": {
            "decision": "passed" if qualified else ("failed" if complete else "incomplete"),
            "plant_passes": sum(cell["plant_passes"] for cell in cells.values()),
            "phase_flags": flag_total,
        },
    }, start, clock, source)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("reference", "evaluate"))
    args = parser.parse_args()
    {"reference": reference, "evaluate": evaluate}[args.stage]()
