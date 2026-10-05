"""Independent literal witness check for the frozen whole-source calibration.

This script does not import or execute the solver. It requires STARTED.json,
which must be written before any listed input is read or hashed.
"""
import hashlib
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
WRAPPER = "scripts/variable_unit_on_demand_calibrate.py"
EXPECTED_WRAPPER_SHA = None  # Bound literally in STARTED.json after freeze.
CASES = {
    "EN": {
        "corpus": "data/reference_texts/kalevala_english_pg5186.txt",
        "corpus_sha256": "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017",
        "fixture": "scratch/variable_unit_natural_calibration_v2/EN_result.json",
        "fixture_sha256": "b77f2d575704e075f6cb50ded6622c8ee994f27e707ab7ac31252d30c4ad9880",
        "result": "results/variable_unit_on_demand_fullsource_v1/EN_result.json",
        "result_sha256": "4839279ae2762b5a720b5c048f2f6518f9a1151f67e2a7d1f916b554aab5cce4",
        "alphabet": "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
        "window_start": 417966,
    },
    "FI": {
        "corpus": "data/reference_texts/kalevala_finnish_pg7000.txt",
        "corpus_sha256": "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631",
        "fixture": "scratch/variable_unit_natural_calibration_v2/FI_result.json",
        "fixture_sha256": "feb44a1535a77001b996fc41d251da72c5a0db4004501cb25749ec0c3a0a7b35",
        "result": "results/variable_unit_on_demand_fullsource_v1/FI_result.json",
        "result_sha256": "4e8542e882f6adbfbeff4bebe0016bc82ec84fb2c3339e66d7bddf577b58c7a6",
        "alphabet": "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6",
        "window_start": 294434,
    },
}
MENU = ["EN_UNKNOWN_CAP", "FI_MATCHED_WITNESS"]
NORMALIZATION = "PG start/end envelope; NFC; uppercase; NFC; retain exact declared alphabet"
BODY_LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_bound(relative, expected_sha):
    raw = (ROOT / relative).read_bytes()
    if sha(raw) != expected_sha:
        raise ValueError("input SHA256 mismatch: " + relative)
    return raw


def normalize_public_book(raw, alphabet):
    decoded = raw.decode("utf-8")
    lines = decoded.splitlines(keepends=True)
    start_re = re.compile(r"\*\*\* START OF THE PROJECT GUTENBERG EBOOK .*\*\*\*\s*")
    end_re = re.compile(r"\*\*\* END OF THE PROJECT GUTENBERG EBOOK .*\*\*\*\s*")
    starts = [i for i, line in enumerate(lines) if start_re.fullmatch(line)]
    ends = [i for i, line in enumerate(lines) if end_re.fullmatch(line)]
    if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
        raise ValueError("Gutenberg envelope invalid")
    body = "".join(lines[starts[0] + 1:ends[0]])
    upper = unicodedata.normalize("NFC", unicodedata.normalize("NFC", body).upper())
    return "".join(char for char in upper if char in alphabet)


def load_json_bound(relative, expected_sha):
    return json.loads(read_bound(relative, expected_sha).decode("utf-8-sig"))


def int_key(mapping):
    if not isinstance(mapping, dict):
        raise ValueError("solver key is not a JSON object")
    converted = {int(k): v for k, v in mapping.items()}
    if len(converted) != len(mapping):
        raise ValueError("solver key label collision after integer normalization")
    return converted


def dictionary_value(dictionary, label):
    if isinstance(dictionary, dict):
        return dictionary[str(label)]
    if isinstance(dictionary, list):
        return dictionary[label]
    raise ValueError("unknown planted dictionary representation")


def verify_en(case, record):
    solver = record.get("solver_result")
    if record.get("status") != "UNKNOWN_NODE_CAP" or not isinstance(solver, dict):
        raise ValueError("EN calibration is not the expected UNKNOWN cap")
    if solver.get("status") != "UNKNOWN_NODE_CAP" or solver.get("nodes") != 200000:
        raise ValueError("EN solver cap metadata mismatch")
    if solver.get("key") is not None or solver.get("placements") is not None:
        raise ValueError("EN cap unexpectedly contains a witness")
    if record.get("decoded_plaintexts") is not None or record.get("spans") is not None:
        raise ValueError("EN wrapper record unexpectedly contains a witness")
    return {"language": "EN", "status": "UNKNOWN_NO_WITNESS", "nodes": 200000,
            "null_key_and_spans": True, "result_sha256": case["result_sha256"]}


def verify_fi(case, fixture, record, normalized):
    plant = fixture["plant"]
    bodies = plant["bodies"]
    if len(bodies) != 8 or [len(row) for row in bodies] != BODY_LENGTHS:
        raise ValueError("FI plant shape mismatch")
    solver = record.get("solver_result")
    if record.get("status") != "MATCHED_FINITE_SOURCE" or not isinstance(solver, dict):
        raise ValueError("FI wrapper status is not MATCHED_FINITE_SOURCE")
    if solver.get("status") != "MATCHED_FINITE_SOURCE":
        raise ValueError("FI solver status mismatch")

    key = int_key(solver.get("key"))
    used = {label for row in bodies for label in row}
    if set(key) != used:
        raise ValueError("FI key labels do not exactly equal labels used by plant")
    for label in used:
        if key[label] != dictionary_value(fixture["dictionary"], label):
            raise ValueError("FI key differs from unchanged planted mapping")

    decoded = ["".join(key[label] for label in row) for row in bodies]
    if decoded != plant["plaintexts"] or decoded != record.get("decoded_plaintexts"):
        raise ValueError("FI full plaintexts differ from planted/wrapper text")
    placements = solver.get("placements")
    if not isinstance(placements, dict) or len(placements) != 8:
        raise ValueError("FI placements missing or incomplete")
    spans = []
    for i, plaintext in enumerate(decoded):
        pair = placements.get(str(i), placements.get(i))
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError("FI placement malformed")
        lo, hi = pair
        expected = [plant["starts"][i] + case["window_start"],
                    plant["ends"][i] + case["window_start"]]
        if [lo, hi] != expected:
            raise ValueError("FI absolute span differs from planted location")
        if not (0 <= lo < hi <= len(normalized)) or normalized[lo:hi] != plaintext:
            raise ValueError("FI complete source slice does not equal plaintext")
        spans.append([lo, hi])
    if spans != record.get("spans"):
        raise ValueError("FI wrapper span list differs from solver witness")
    checks = record.get("checks", {})
    if not all(checks.get(name) is True for name in (
            "all_used_keys_exact", "all_plaintexts_exact", "all_spans_exact",
            "all_source_slices_exact")):
        raise ValueError("FI wrapper's own checks are not all true")
    return {"language": "FI", "status": "PASS_INDEPENDENT_LITERAL_WITNESS",
            "used_key_labels": len(used), "all8_full_plaintexts_keys_and_absolute_spans_exact": True,
            "all8_literal_whole_book_slices_exact": True, "result_sha256": case["result_sha256"]}


def main():
    marker_path = OUT / "STARTED.json"
    marker_raw = marker_path.read_bytes()
    marker = json.loads(marker_raw.decode("utf-8-sig"))
    settings = marker.get("settings", {})
    if settings.get("menu") != MENU or settings.get("normalization") != NORMALIZATION:
        raise ValueError("STARTED protocol mismatch")
    if settings.get("cases") != CASES or settings.get("body_lengths") != BODY_LENGTHS:
        raise ValueError("STARTED case contract mismatch")
    if settings.get("eye_input") is not False or settings.get("solver_import") is not False:
        raise ValueError("audit scope mismatch")
    sources = marker.get("sources", {})
    expected_sources = {
        Path(__file__).resolve().relative_to(ROOT).as_posix(): sha(Path(__file__).read_bytes()),
        WRAPPER: sha((ROOT / WRAPPER).read_bytes()),
    }
    if sources != expected_sources:
        raise ValueError("source binding mismatch")

    # Only after validating STARTED and source bindings do input reads/hashes begin.
    fixtures, results, normalized = {}, {}, {}
    for language in ("EN", "FI"):
        case = CASES[language]
        fixtures[language] = load_json_bound(case["fixture"], case["fixture_sha256"])
        results[language] = load_json_bound(case["result"], case["result_sha256"])
        corpus_raw = read_bound(case["corpus"], case["corpus_sha256"])
        normalized[language] = normalize_public_book(corpus_raw, case["alphabet"])
    if len(normalized["FI"]) != 452976 or len(normalized["EN"]) != 643025:
        raise ValueError("whole-book normalized length mismatch")
    if fixtures["FI"]["window_start"] != CASES["FI"]["window_start"]:
        raise ValueError("FI source window start differs from frozen natural plant")
    if fixtures["EN"]["window_start"] != CASES["EN"]["window_start"]:
        raise ValueError("EN source window start differs from frozen natural plant")

    rows = [verify_en(CASES["EN"], results["EN"]),
            verify_fi(CASES["FI"], fixtures["FI"], results["FI"], normalized["FI"])]
    output = {"schema": "variable-unit-on-demand-independent-witness-audit-v1",
              "status": "PASS", "rows": rows,
              "scope": "EN cap metadata plus FI known-answer synthetic natural-source witness only; no Eye input and no solver import.",
              "source_review": "independent parser and literal source-slice verification"}
    result_path = OUT / "result.json"
    with result_path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(output, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps(output, ensure_ascii=False))


if __name__ == "__main__":
    main()
