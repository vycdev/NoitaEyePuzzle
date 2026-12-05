#!/usr/bin/env python3
"""Verify compact receipts and record byte and content commitments for this item."""

import ast
from collections import Counter
import gzip
import hashlib
import json

from screen import GEN, RESULTS, ROOT, digest, utc, write


def receipt(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def gzip_content(path):
    checksum = hashlib.sha256()
    with gzip.open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            checksum.update(block)
    return checksum.hexdigest()


def rank(rows, observation, score):
    return 1 + sum(score(row) >= score(observation) for row in rows), 1 + len(rows)


def forecast_envelope():
    from framing import reference_catalogue
    from power import reference_hint, shared_inventory
    from screen import TITLE
    from unframed import projected_catalogue

    with gzip.open(GEN / "unframed_title_seal.jsonl.gz", "rt", encoding="utf-8") as handle:
        rows = next(rows for label, rows in map(json.loads, handle) if label == "eye")
    with gzip.open(GEN / "frame_catalogue.json.gz", "rt", encoding="utf-8") as handle:
        catalogue = {tuple(key): list(map(tuple, values)) for key, values in map(json.loads, handle)}
    project = projected_catalogue(catalogue)
    audit = projected_catalogue(reference_catalogue(TITLE), independent=True)
    shared = shared_inventory()
    peaks = Counter()
    eligible = []
    maximum = {}
    for panel, start, prefix in rows:
        trained = project(prefix)
        assert trained == audit(prefix)
        for model, widths, forced in trained:
            units = frozenset(unit for unit, _ in forced) & shared
            if units not in maximum:
                maximum[units] = max(reference_hint(units), default=0)
            peak = maximum[units]
            peaks[peak] += 1
            if peak >= 4:
                eligible.append(dict(panel=panel, start=start, model=model, widths=widths, peak=peak))
    return dict(peak_counts=peaks, potentially_eligible=eligible)


def run():
    main, frame, unframed = [receipt(name) for name in ("main", "frame", "unframed")]
    assert rank(main["rows"][1:], main["rows"][0], lambda row: row["score"]) == (
        main["inclusive_numerator"], main["inclusive_denominator"])
    for data, rows, evaluate in (
            (frame, frame["cases_scored"], lambda row: row["totals"]["both"].get("score", 0)),
            (unframed, unframed["rows"], lambda row: row["totals"].get("score", 0))):
        eye = next(row for row in rows if row["id"] == "eye")
        nulls = [row for row in rows if row["id"].startswith("null:")]
        assert rank(nulls, eye, evaluate) == (data["numerator"], data["denominator"])
    exact_bulk = {
        "plants_title_seal.jsonl.gz": receipt("plants")["sha256"],
        "main_title_seal.jsonl.gz": main["sha256"],
        "frame_title_seal.jsonl.gz": frame["sha256"],
        "frame_catalogue.json.gz": frame["catalogue_sha256"],
        "unframed_title_seal.jsonl.gz": unframed["sha256"],
    }
    assert unframed["title_catalogue_sha256"] == frame["catalogue_sha256"]
    for name in ("plants", "main", "frame"):
        assert receipt(name)["sha256"] == receipt(f"{name}_replay")["seal_sha256"]
    assert receipt("unframed_replay")["cases"] == len(unframed["rows"])
    bulk = {}
    for basename, expected in exact_bulk.items():
        path = GEN / basename
        assert digest(path) == expected
        bulk[str(path.relative_to(ROOT))] = dict(bytes=path.stat().st_size, sha256=expected,
                                                  content_sha256=gzip_content(path))
    scripts = {}
    for path in sorted((ROOT / "scripts/work/W386").glob("*.py")):
        ast.parse(path.read_text())
        scripts[str(path.relative_to(ROOT))] = digest(path)
    compact = {path.name: dict(bytes=path.stat().st_size, sha256=digest(path))
               for path in sorted(RESULTS.glob("*.json")) if path.name != "manifest.json"}
    assert all(value["bytes"] < (1 << 20) for value in compact.values())
    inputs = {path: digest(ROOT / path) for path in ("data/derived/messages.json", "data/derived/trigrams.csv")}
    output = RESULTS / "manifest.json"
    write(output, dict(time=utc(), scripts=scripts, inputs=inputs, results=compact, bulk=bulk,
                       eye_title_forecast_envelope=forecast_envelope()))
    assert sum(value["bytes"] for value in compact.values()) + output.stat().st_size < 5 * (1 << 20)
    print(f"{len(compact) + 1} compact receipts, {sum(value['bytes'] for value in compact.values()) + output.stat().st_size:,} bytes")


if __name__ == "__main__":
    run()
