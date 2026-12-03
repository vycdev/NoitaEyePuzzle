"""Cross-test the intact-verse null on another local edition of the same poem."""

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import time
import unicodedata

from phase_lag import (
    ARMS, BODY_COUNT, MODULUS, NOTE, PERIODS, RESULTS, ROOT, RUNES, Unavailable,
    audited_menu, build_pair, sha, utc,
)
from source_null import BANDS, EVALUATION as ENGLISH_EVAL
from source_null import REFERENCE as ENGLISH_REF
from source_null import REFERENCE_COUNT, cell_name, phase_scores

FINNISH = ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt"
REFERENCE = RESULTS / "FINNISH_REFERENCE.json"
EVALUATION = RESULTS / "FINNISH_TRANSFER.json"
CASES = 64
HEADING = re.compile(r" {2,4}[A-ZÄÖ][a-zäö]+ runo")


def poem(data):
    text = data.decode("utf-8-sig")
    parts = []
    current = None
    for line in text.splitlines():
        if line.startswith("*** END OF THE PROJECT GUTENBERG EBOOK"):
            break
        if HEADING.fullmatch(line):
            current = []
            parts.append(current)
        elif current is not None:
            current.append(line)
    names = [name for band in RUNES.values() for name in band]
    assert len(parts) == len(names) == 50
    verses = {}
    for rune, lines in zip(names, parts):
        normalized = unicodedata.normalize("NFD", "".join(lines))
        verses[rune] = bytes(ord(c.upper()) - 65 for c in normalized if c.isascii() and c.isalpha())
        assert len(verses[rune]) > 136
    return verses


def protocol_sha():
    section = NOTE.read_text().split("### Follow-up L — Finnish source transfer\n", 1)[1]
    return sha(section.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0].encode())


def write(path, fields, data, start, clock):
    output = {"start_utc": start, "end_utc": utc(), "elapsed_seconds": time.perf_counter() - clock,
              "script_sha256": sha(Path(__file__).read_bytes()), "protocol_sha256": protocol_sha(),
              "finnish_source_sha256": sha(data), **fields}
    path.write_text(json.dumps(output, separators=(",", ":")) + "\n")


def reference():
    start = utc()
    clock = time.perf_counter()
    source = FINNISH.read_bytes()
    verses = poem(source)
    cells = {}
    for period in PERIODS:
        for band, runes in enumerate(BANDS):
            digest = hashlib.sha256()
            maxima, caps = [], []
            namespace = f"W062-Finnish-reference-band-{band}"
            for number in range(1, REFERENCE_COUNT + 1):
                packet, plain, record = build_pair(verses, period, number, namespace, runes)
                if len(packet["phase"]) != BODY_COUNT:
                    caps.append({"number": number, "bodies": record["phase"]["bodies"]})
                    continue
                try:
                    _, values = phase_scores(packet["phase"], plain["phase"])
                except Unavailable as issue:
                    caps.append({"number": number, "reason": str(issue)})
                    continue
                digest.update(b"".join(packet["phase"]))
                maxima.append(str(max(values.values())))
            cell = cell_name(period, band)
            cells[cell] = {"maxima": maxima, "caps": caps, "cipher_stream_sha256": digest.hexdigest()}
            print("Finnish reference", cell, len(maxima), flush=True)
    write(REFERENCE, {"cells": cells, "rune_lengths": {r: len(x) for r, x in verses.items()}},
          source, start, clock)


def classify(threshold, correct, pools):
    excluded = [sum(x < threshold for x in pool) for pool in pools]
    lower = max(len(pool) - n for pool, n in zip(pools, excluded))
    upper = REFERENCE_COUNT - min(excluded)
    return {
        "tail_exceedances": [lower, upper],
        "definite": correct and upper <= 9,
        "possible": correct and lower <= 9,
    }


def score_trials(verses, references):
    cells = {}
    for period in PERIODS:
        for band, runes in enumerate(BANDS):
            namespace = f"W062-Finnish-evaluation-band-{band}"
            rows = []
            totals = {model: {arm: {"definite": 0, "possible": 0, "missing": 0} for arm in ARMS}
                      for model in references}
            for number in range(1, CASES + 1):
                encoded, plain, records = build_pair(verses, period, number, namespace, runes)
                row = {"number": number}
                for arm in ARMS:
                    try:
                        if len(encoded[arm]) != BODY_COUNT:
                            raise Unavailable("Encoder body cap")
                        if arm == "phase":
                            _, values = phase_scores(encoded[arm], plain[arm])
                        else:
                            _, values = audited_menu(encoded[arm], MODULUS)
                    except Unavailable as issue:
                        row[arm] = {"issue": str(issue)}
                        for model in references:
                            totals[model][arm]["possible"] += 1
                            totals[model][arm]["missing"] += 1
                        continue
                    maximum = max(values.values())
                    winners = [d for d, s in values.items() if s == maximum]
                    threshold = values[period] if arm == "feedback" else maximum
                    correct = arm == "phase" or winners == [period]
                    row[arm] = {"top": winners, "threshold": str(threshold)}
                    for model, pool in references.items():
                        decision = classify(threshold, correct, pool)
                        row[arm][model] = decision
                        for bound in ("definite", "possible"):
                            totals[model][arm][bound] += decision[bound]
                rows.append(row)
            cell = cell_name(period, band)
            cells[cell] = {"rows": rows, "totals": totals}
            print("Finnish evaluation", cell, totals, flush=True)
    return cells


def summary(cells, model, quota, phase_cutoff, overall):
    cells = list(cells)
    total = {arm: {bound: sum(cell[model][arm][bound] for cell in cells)
                   for bound in ("definite", "possible", "missing")} for arm in ARMS}
    passed = total["phase"]["possible"] <= overall and all(
        cell[model]["feedback"]["definite"] >= quota and cell[model]["phase"]["possible"] <= phase_cutoff
        for cell in cells
    )
    failed = total["phase"]["definite"] > overall or any(
        cell[model]["feedback"]["possible"] < quota or cell[model]["phase"]["definite"] > phase_cutoff
        for cell in cells
    )
    return {"decision": "passed" if passed else ("failed" if failed else "incomplete"), "totals": total}


def english_transfer(receipt, finnish):
    counts = {}
    for cell, data in receipt["cells"].items():
        period = int(cell.split("/")[0])
        outcome = {arm: {"definite": 0, "possible": 0, "missing": 0} for arm in ARMS}
        for row in data["rows"]:
            for arm in ARMS:
                rec = row[arm]
                if "threshold" not in rec:
                    outcome[arm]["possible"] += 1
                    outcome[arm]["missing"] += 1
                    continue
                result = classify(Fraction(rec["threshold"]), arm == "phase" or rec["top_lags"] == [period],
                                  finnish)
                for bound in ("definite", "possible"):
                    outcome[arm][bound] += result[bound]
        counts[cell] = {"finnish": outcome}
    return {"cells": counts, **summary(counts.values(), "finnish", 9, 1, 5)}


def evaluate():
    start = utc()
    clock = time.perf_counter()
    source = FINNISH.read_bytes()
    raw_fin = REFERENCE.read_bytes()
    raw_en, raw_en_eval = ENGLISH_REF.read_bytes(), ENGLISH_EVAL.read_bytes()
    fin, en, trials = map(json.loads, (raw_fin, raw_en, raw_en_eval))
    assert fin["protocol_sha256"] == protocol_sha() and fin["finnish_source_sha256"] == sha(source)
    assert fin["script_sha256"] == sha(Path(__file__).read_bytes())
    assert trials["reference_sha256"] == sha(raw_en)
    references = {
        label: [list(map(Fraction, group["maxima"])) for group in receipt["cells"].values()]
        for label, receipt in (("english", en), ("finnish", fin))
    }
    cells = score_trials(poem(source), references)
    verdict = {label: summary((cell["totals"] for cell in cells.values()), label, 48, 5, 26)
               for label in references}
    secondary = english_transfer(trials, references["finnish"])
    write(EVALUATION, {
        "finnish_reference_sha256": sha(raw_fin), "english_reference_sha256": sha(raw_en),
        "english_evaluation_sha256": sha(raw_en_eval), "verdict": verdict,
        "cells": cells, "finnish_null_english_observations": secondary,
    }, source, start, clock)
    print(json.dumps({"finnish_observations": verdict, "english_observations": secondary}), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("reference", "evaluate"))
    args = parser.parse_args()
    {"reference": reference, "evaluate": evaluate}[args.stage]()
