"""Training-prefix counts for within-body XXX windows; no target inputs."""
from __future__ import annotations

from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
PREPARE = ROOT / "results/contextual_fresh_recovery_v1/prepare.py"
PLANT = ROOT / "results/recency_natural_plant_v1/recency_natural_plant_v1.py"
LENGTHS_EXPECTED = [98, 102, 117, 101, 136, 123, 118, 119]
WINDOW_N = sum(LENGTHS_EXPECTED)
TRAINING_FRACTION_NUMERATOR = 3
TRAINING_FRACTION_DENOMINATOR = 5


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def import_source(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def literal_scan(text: str, lengths: list[int]) -> tuple[list[int], list[dict[str, int]]]:
    total = sum(lengths)
    nstarts = len(text) - total + 1
    if nstarts < 1:
        raise ValueError("source is shorter than one full window")
    all_counts = []
    all_by_letter = []
    for start in range(nstarts):
        pos = start
        count = 0
        letters = Counter()
        for length in lengths:
            body = text[pos:pos + length]
            for i in range(len(body) - 2):
                if body[i] == body[i + 1] == body[i + 2]:
                    count += 1
                    letters[body[i]] += 1
            pos += length
        all_counts.append(count)
        all_by_letter.append(dict(letters))
    return all_counts, all_by_letter


def optimized_scan(text: str, lengths: list[int]) -> tuple[list[int], list[dict[str, int]]]:
    """Range-add each absolute triple to all windows where it is internal."""
    total = sum(lengths)
    max_start = len(text) - total
    if max_start < 0:
        raise ValueError("source is shorter than one full window")
    nstarts = max_start + 1
    diff = [0] * (nstarts + 1)
    per_letter_diff: dict[str, list[int]] = {}
    boundaries = []
    offset = 0
    for length in lengths:
        boundaries.append((offset, length))
        offset += length

    for p in range(len(text) - 2):
        letter = text[p]
        if text[p + 1] != letter or text[p + 2] != letter:
            continue
        letter_diff = per_letter_diff.setdefault(letter, [0] * (nstarts + 1))
        for body_start, body_length in boundaries:
            low = max(0, p - (body_start + body_length - 3))
            high = min(max_start, p - body_start)
            if low <= high:
                diff[low] += 1
                diff[high + 1] -= 1
                letter_diff[low] += 1
                letter_diff[high + 1] -= 1

    counts = []
    running = 0
    for i in range(nstarts):
        running += diff[i]
        counts.append(running)
    letter_counts: dict[str, list[int]] = {}
    for letter, changes in per_letter_diff.items():
        values = []
        running = 0
        for i in range(nstarts):
            running += changes[i]
            values.append(running)
        letter_counts[letter] = values
    per_window = [
        {letter: values[i] for letter, values in letter_counts.items() if values[i]}
        for i in range(nstarts)
    ]
    return counts, per_window


def toy_validation() -> dict:
    lengths = LENGTHS_EXPECTED
    # Repeating three-letter runs exercise overlapping windows. A distinct
    # AAA run placed across the first body edge must not count for start zero.
    chars = list("B" * (WINDOW_N + 23))
    chars[97:100] = list("AAA")
    toy = "".join(chars)
    literal, literal_letters = literal_scan(toy, lengths)
    optimized, optimized_letters = optimized_scan(toy, lengths)
    assert optimized == literal
    assert optimized_letters == literal_letters
    assert literal[0] > 0
    assert literal_letters[0].get("A", 0) == 0
    return {
        "status": "PASS",
        "toy_source_characters": len(toy),
        "toy_windows": len(literal),
        "optimized_matches_literal_all_windows": True,
        "optimized_matches_literal_by_letter": True,
        "body_boundary_crossing_AAA_excluded_at_start_zero": True,
        "start_zero_internal_triples": literal[0],
    }


def summarize(language: str, alphabet: str, prefix: str, lengths: list[int],
              source_meta: dict, raw_hash: str) -> dict:
    counts, by_letter = optimized_scan(prefix, lengths)
    histogram = Counter(counts)
    qualifying = [i for i, n in enumerate(counts) if n >= 5]
    n_windows = len(counts)
    all_letter_totals = Counter()
    high_letter_totals = Counter()
    high_letter_windows = Counter()
    for i, row in enumerate(by_letter):
        all_letter_totals.update(row)
        if counts[i] >= 5:
            high_letter_totals.update(row)
            high_letter_windows.update(row.keys())
    # All within-body triple starts are accounted for exactly once by letter.
    assert sum(all_letter_totals.values()) == sum(counts)
    assert all(c in alphabet for c in all_letter_totals)
    return {
        "language": language,
        "alphabet": alphabet,
        "source_reference_sha256": raw_hash,
        "normalized_source_characters": len(source_meta["normalized"]),
        "training_prefix_characters": len(prefix),
        "training_prefix_end_exclusive": len(prefix),
        "training_prefix_sha256_utf8": sha(prefix.encode("utf-8")),
        "window_length": WINDOW_N,
        "body_lengths": lengths,
        "window_count": n_windows,
        "xxx_count_histogram": {str(k): histogram[k] for k in sorted(histogram)},
        "windows_with_at_least_5_xxx": len(qualifying),
        "fraction_windows_with_at_least_5_xxx": len(qualifying) / n_windows,
        "maximum_xxx_count": max(counts),
        "mean_xxx_count_per_window": sum(counts) / n_windows,
        "all_window_xxx_occurrences_by_letter": [
            {"letter": c, "count": all_letter_totals[c]}
            for c in alphabet if all_letter_totals[c]
        ],
        "threshold_window_xxx_occurrences_by_letter": [
            {"letter": c, "count": high_letter_totals[c],
             "threshold_windows_containing_letter": high_letter_windows[c]}
            for c in alphabet if high_letter_totals[c]
        ],
        "source_normalization": source_meta["normalization"],
        "normalized_body_codepoints_before_filter": source_meta["pg_body_codepoints"],
        "interpretation": "Descriptive overlapping-window frequency only; not independent observations or a language p-value.",
    }


def main() -> dict:
    # This is the first computation and uses only a hand-built toy source.
    toy = toy_validation()
    freeze = json.loads((OUT / "SOURCE_FREEZE.json").read_bytes())
    own_pins = {
        "PROTOCOL.md": freeze["protocol_sha256"],
        "scan.py": freeze["scanner_sha256"],
    }
    for name, expected in own_pins.items():
        if sha((OUT / name).read_bytes()).lower() != expected.lower():
            raise ValueError(f"frozen diagnostic source changed: {name}")
    for rel, expected in freeze["source_code_pins"].items():
        if sha((ROOT / rel).read_bytes()).lower() != expected.lower():
            raise ValueError(f"normalization/protocol source changed: {rel}")
    for rel, expected in freeze["reference_source_pins"].items():
        if sha((ROOT / rel).read_bytes()).lower() != expected.lower():
            raise ValueError(f"reference source changed: {rel}")

    plant = import_source("recency_natural_plant", PLANT)
    prepare = import_source("contextual_fresh_prepare", PREPARE)
    if list(prepare.LENGTHS) != LENGTHS_EXPECTED or list(plant.LENGTHS) != LENGTHS_EXPECTED:
        raise ValueError("body-length definitions differ from frozen protocol")
    definitions = {row[1]: row for row in prepare.CASES}
    plant_definitions = {row[0]: row for row in plant.REFS}
    languages = {}
    for code in ("EN", "FI"):
        prep = definitions[code]
        ref = plant_definitions[code]
        _, _, language, _, _, path, source_hash, alphabet = prep
        _, _, plant_path, plant_hash, plant_alphabet = ref
        if (path, source_hash, alphabet) != (plant_path, plant_hash, plant_alphabet):
            raise ValueError(f"prepare/plant source definitions differ for {code}")
        if source_hash.lower() != freeze["reference_source_pins"][path].lower():
            raise ValueError(f"pinned source hash mismatch for {code}")
        raw = (ROOT / path).read_bytes()
        normalized, normalization = plant.normalize_pg(raw, alphabet)
        cut = (TRAINING_FRACTION_NUMERATOR * len(normalized)) // TRAINING_FRACTION_DENOMINATOR
        prefix = normalized[:cut]
        if len(prefix) < WINDOW_N:
            raise ValueError(f"training prefix is too short for {code}")
        source_meta = {
            "normalized": normalized,
            "normalization": normalization["normalization"],
            "pg_body_codepoints": normalization["pg_body_codepoints"],
        }
        languages[code.lower()] = summarize(
            language, alphabet, prefix, LENGTHS_EXPECTED, source_meta, sha(raw)
        )
    result = {
        "status": "TRAINING_PREFIX_RUN_DIAGNOSTIC_COMPLETE",
        "toy_validation": toy,
        "training_fraction": "first floor(3N/5) normalized source codepoints",
        "required_run_threshold": 5,
        "event_definition": "Within-body, overlapping XXX start positions in each 914-codepoint source window split by the fixed eight body lengths; boundary-straddling positions excluded.",
        "source_selected_scope": "These Kalevala sources have already been used in related language/model and control work; this is descriptive source-selected calibration only.",
        "languages": languages,
        "limits": [
            "Overlapping windows are strongly dependent; the fraction is not a binomial sample proportion or language p-value.",
            "This does not measure independent plaintext likelihood, exclude other languages, or establish evidence about the actual representation.",
            "No candidate, truth, fresh recovery, Eye/raw/private/ninth, scratch, or target artifacts were read.",
        ],
    }
    with (OUT / "RESULT.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")
    print(json.dumps({
        "status": result["status"],
        "toy_validation": toy,
        "summary": {key: {
            "training_prefix_characters": row["training_prefix_characters"],
            "window_count": row["window_count"],
            "fraction_windows_with_at_least_5_xxx": row["fraction_windows_with_at_least_5_xxx"],
            "maximum_xxx_count": row["maximum_xxx_count"],
            "top_letters": sorted(row["threshold_window_xxx_occurrences_by_letter"],
                                   key=lambda x: (-x["count"], x["letter"]))[:5],
        } for key, row in languages.items()},
    }, ensure_ascii=False))
    return result


if __name__ == "__main__":
    main()
