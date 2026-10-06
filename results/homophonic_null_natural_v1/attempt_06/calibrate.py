"""Known-answer calibration for one shared stationary null symbol."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import random
import re
import sys
import time
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next((p for p in Path(__file__).resolve().parents if (p / 'data/reference_texts/kalevala_manifest.json').is_file()), None)
if ROOT is None or ROOT.resolve() != Path.cwd().resolve():
    raise RuntimeError('Cannot bind exact repository root from public reference manifest')
HELPER_PATH = ROOT / "results/homophonic_null_design_v1/run_controls.py"
CONTROL_PATH = ROOT / "results/homophonic_null_corrected_controls_v1/check.py"
SOURCE_PROBE = ROOT / "scripts/homophonic_source_screen.py"
SOURCE_SPECS = {
    "english": {
        "path": ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
        "sha256": "e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017",
        "seed": 2026100601,
    },
    "finnish": {
        "path": ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
        "sha256": "23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631",
        "seed": 2026100602,
    },
}
HELPER_SHA = "56b9f31bfd5bda159e0eb9ae19863ae0d131040a8f4017d1e2c937abe7e34fd5"
CONTROL_SHA = "44ff675051e16ff5ef80778579da738e25114e65e7dd437f11f0922dbfe25234"
PROBE_SHA = "741d8fd10ddacc81ae6f2608509ceabafc81b8d7fc54c6c45adf1ae63aa55b74"
BODY_LENGTHS = (115, 115, 114, 114, 114, 114, 114, 114)
PLAIN_LENGTHS = (103, 103, 102, 102, 102, 102, 102, 102)
INSERT_AFTER = tuple(range(7, 96, 8))
NULL_LABEL = 82
LABEL_COUNT = 83
MAX_SECONDS = 60.0
MAX_LOCAL_MATCHES = 5000
MAX_JOIN_NODES = 2_000_000
MAX_WITNESSES = 1000


class BudgetUnknown(RuntimeError):
    pass


def sha256(blob: bytes) -> str:
    return hashlib.sha256(blob).hexdigest()


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def check_frozen_inputs() -> dict:
    started = load_json(HERE / "STARTED.json")
    own_sha = sha256(Path(__file__).read_bytes())
    helper_sha = sha256(HELPER_PATH.read_bytes())
    control_sha = sha256(CONTROL_PATH.read_bytes())
    probe_sha = sha256(SOURCE_PROBE.read_bytes())
    required = {
        "driver_sha256": own_sha,
        "helper_sha256": helper_sha,
        "tiny_control_source_sha256": control_sha,
        "source_probe_sha256": probe_sha,
    }
    for key, value in required.items():
        if started.get(key) != value:
            raise ValueError(f"STARTED pin mismatch: {key}")
    if helper_sha != HELPER_SHA or control_sha != CONTROL_SHA or probe_sha != PROBE_SHA:
        raise ValueError("Pinned source dependency changed")
    if started.get("actual_input_access") is not False:
        raise ValueError("This calibration cannot use Eye input")
    expected_sources = {
        name: {"path": spec["path"].relative_to(ROOT).as_posix(),
              "sha256": spec["sha256"], "seed": spec["seed"]}
        for name, spec in SOURCE_SPECS.items()
    }
    if started.get("source_inputs") != expected_sources:
        raise ValueError("STARTED source path/hash/seed menu mismatch")
    expected_recipe = {
        "normalization": "inner PG envelope; NFC, uppercase, NFC; alphabetic Unicode codepoints only",
        "body_lengths": list(BODY_LENGTHS),
        "plaintext_lengths": list(PLAIN_LENGTHS),
        "offset_rule": "fixed Python random.Random(seed); sequentially sample offsets uniformly from eligible range and reject overlap; do not reseed or choose from matcher outcomes",
        "key_rule": "shared 82-label key per plant; initialize one slot per observed plaintext character, then allocate remaining slots by greatest residual occurrence capacity with lexical tie break; assign labels by sorted character pools; global per-character round robin",
        "null": {"label": NULL_LABEL, "insert_after_plaintext_indices": list(INSERT_AFTER), "count_per_body": 12},
        "matcher": "one bit per source offset E_d built by per-character position masks E_d=OR_c(mask_c AND (mask_c >> d)); repeated-label constraints intersect shifted E_d masks; full shared-key joins; all starts/all q candidates; no truth-guided pruning",
        "caps": {"seconds_per_process": 60, "local_matches_per_body_per_q": MAX_LOCAL_MATCHES,
                 "join_nodes": MAX_JOIN_NODES, "complete_witnesses": MAX_WITNESSES},
    }
    if started.get("fixed_recipe") != expected_recipe:
        raise ValueError("STARTED fixed recipe/caps mismatch")
    return started


def pg_inner(text: str) -> str:
    starts = list(re.finditer(r"^\*\*\* START OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$", text, re.M))
    ends = list(re.finditer(r"^\*\*\* END OF THE PROJECT GUTENBERG EBOOK [^\r\n]*\*\*\*[ \t]*\r?$", text, re.M))
    if len(starts) != 1 or len(ends) != 1 or starts[0].end() >= ends[0].start():
        raise ValueError("Expected one ordered Project Gutenberg envelope")
    return text[starts[0].end():ends[0].start()]


def normalize_source(raw: bytes) -> str:
    text = raw.decode("utf-8-sig")
    text = pg_inner(text)
    text = unicodedata.normalize("NFC", unicodedata.normalize("NFC", text).upper())
    return "".join(char for char in text if char.isalpha())


def choose_windows(source: str, seed: int) -> tuple[list[int], list[str]]:
    rng = random.Random(seed)
    starts: list[int] = []
    windows: list[str] = []
    for length in PLAIN_LENGTHS:
        for _ in range(1_000_000):
            start = rng.randrange(len(source) - length + 1)
            if all(start + length <= old or old + len(w) <= start for old, w in zip(starts, windows)):
                starts.append(start)
                windows.append(source[start:start + length])
                break
        else:
            raise BudgetUnknown("Could not select eight non-overlapping windows")
    return starts, windows


def make_key(windows: list[str]) -> tuple[dict[str, list[int]], dict[int, str], dict[str, int]]:
    counts: dict[str, int] = {}
    for window in windows:
        for char in window:
            counts[char] = counts.get(char, 0) + 1
    if not counts or len(counts) > 82:
        raise ValueError("INFEASIBLE alphabet size for 82 non-null labels")
    slots = {char: 1 for char in counts}
    while sum(slots.values()) < 82:
        eligible = [char for char in counts if slots[char] < counts[char]]
        if not eligible:
            raise ValueError("INFEASIBLE: fewer than 82 occurrence-supported label slots")
        char = min(eligible, key=lambda c: (-(counts[c] - slots[c]), c))
        slots[char] += 1
    pools: dict[str, list[int]] = {}
    decoder: dict[int, str] = {}
    next_label = 0
    for char in sorted(counts):
        pool = list(range(next_label, next_label + slots[char]))
        pools[char] = pool
        for label in pool:
            decoder[label] = char
        next_label += len(pool)
    if set(decoder) != set(range(82)):
        raise AssertionError("Key allocation did not use exactly labels 0..81")
    return pools, decoder, counts


def encode(windows: list[str], pools: dict[str, list[int]]) -> list[list[int]]:
    counters = {char: 0 for char in pools}
    bodies: list[list[int]] = []
    for body_index, window in enumerate(windows):
        body: list[int] = []
        for i, char in enumerate(window):
            pool = pools[char]
            body.append(pool[counters[char] % len(pool)])
            counters[char] += 1
            if i in INSERT_AFTER:
                body.append(NULL_LABEL)
        if len(body) != BODY_LENGTHS[body_index]:
            raise AssertionError("Fixed null insertion count changed body length")
        bodies.append(body)
    flattened = [label for body in bodies for label in body]
    if len(flattened) != 914 or set(flattened) != set(range(LABEL_COUNT)):
        raise AssertionError("Full-label coverage/event count failed")
    if flattened.count(NULL_LABEL) != 96:
        raise AssertionError("Expected exactly 12 null insertions in each of eight bodies")
    for char, pool in pools.items():
        used = {label for label in flattened if label in pool}
        if used != set(pool) or len(pool) > sum(w.count(char) for w in windows):
            raise AssertionError("Cyclic homophone pool failed full-coverage proof")
    return bodies


def build_equal_gap_bits(source: str, max_gap: int, deadline: float) -> list[int | None]:
    chars = list(source)
    result: list[int | None] = [None] * (max_gap + 1)
    width = (len(chars) + 7) // 8
    packed_by_char: dict[str, bytearray] = {}
    for index, char in enumerate(chars):
        bits = packed_by_char.get(char)
        if bits is None:
            bits = bytearray(width)
            packed_by_char[char] = bits
        bits[index >> 3] |= 1 << (index & 7)
    masks = [int.from_bytes(bits, "little") for _, bits in sorted(packed_by_char.items())]
    for gap in range(1, max_gap + 1):
        if time.monotonic() > deadline:
            raise BudgetUnknown("60-second process cap during equality-index construction")
        equal = 0
        for mask in masks:
            equal |= mask & (mask >> gap)
        result[gap] = equal
    return result


def local_matches(cipher: list[int], source: str, gaps: list[int | None], deadline: float):
    length = len(cipher)
    if length <= 0 or length > len(source):
        return []
    positions: dict[int, list[int]] = {}
    for i, label in enumerate(cipher):
        positions.setdefault(label, []).append(i)
    constraints = []
    for locs in positions.values():
        for pos in locs[1:]:
            constraints.append((locs[0], pos - locs[0]))
    candidate = (1 << (len(source) - length + 1)) - 1
    for offset, gap in constraints:
        bits = gaps[gap]
        if bits is None:
            raise AssertionError("Missing equality gap index")
        candidate &= bits >> offset
        if not candidate:
            return []
    options = []
    while candidate:
        if time.monotonic() > deadline:
            raise BudgetUnknown("60-second process cap during local window enumeration")
        low = candidate & -candidate
        start = low.bit_length() - 1
        candidate ^= low
        mapping = tuple(sorted((label, source[start + locs[0]]) for label, locs in positions.items()))
        options.append((start, mapping))
        if len(options) > MAX_LOCAL_MATCHES:
            raise BudgetUnknown("Local match cap exceeded")
    return options


def match_all(cipher_bodies: list[list[int]], source: str, deadline: float):
    max_gap = max(BODY_LENGTHS) - 1
    gaps = build_equal_gap_bits(source, max_gap, deadline)
    labels = sorted({label for body in cipher_bodies for label in body})
    all_witnesses = []
    join_nodes = 0
    local_count_by_null = {}
    for null_label in labels:
        by_body = []
        for body in cipher_bodies:
            projected = [label for label in body if label != null_label]
            opts = local_matches(projected, source, gaps, deadline)
            if not opts:
                by_body = []
                break
            by_body.append(opts)
        if len(by_body) != len(cipher_bodies):
            continue
        local_count_by_null[str(null_label)] = [len(x) for x in by_body]
        order = sorted(range(len(by_body)), key=lambda i: len(by_body[i]))

        def join(level: int, shared: dict[int, str], starts: list[int]):
            nonlocal join_nodes
            if time.monotonic() > deadline:
                raise BudgetUnknown("60-second process cap during shared-key joins")
            if level == len(order):
                if len(set(shared.values())) >= 2:
                    canonical = [None] * len(cipher_bodies)
                    for body_index, start in zip(order, starts):
                        canonical[body_index] = start
                    all_witnesses.append((null_label, tuple(canonical), tuple(sorted(shared.items()))))
                    if len(all_witnesses) > MAX_WITNESSES:
                        raise BudgetUnknown("Shared-key witness cap exceeded")
                return
            body_index = order[level]
            for start, local_key in by_body[body_index]:
                join_nodes += 1
                if join_nodes > MAX_JOIN_NODES:
                    raise BudgetUnknown("Shared-key join-node cap exceeded")
                if all(label not in shared or shared[label] == char for label, char in local_key):
                    merged = dict(shared)
                    merged.update(local_key)
                    join(level + 1, merged, starts + [start])

        join(0, {}, [])
    return sorted(set(all_witnesses)), local_count_by_null, join_nodes


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def tiny_controls(deadline: float) -> dict:
    helper = load_module("pinned_original_null_helper", HELPER_PATH)
    controls = load_module("pinned_corrected_null_controls", CONTROL_PATH)
    source, bodies, planted = controls.encoded_fixture()
    fast = helper.fast_witnesses(bodies, source)
    gaps = build_equal_gap_bits(source, max(map(len, bodies)), deadline)
    indexed = []
    for null in sorted({v for body in bodies for v in body}):
        by_body = [local_matches([v for v in b if v != null], source, gaps, deadline) for b in bodies]
        if any(not opts for opts in by_body):
            continue
        def join(i, mapping, starts):
            if i == len(by_body):
                if len(set(mapping.values())) >= 2:
                    indexed.append((null, tuple(starts), tuple(sorted(mapping.items()))))
                return
            for start, local in by_body[i]:
                if all(k not in mapping or mapping[k] == value for k, value in local):
                    merged = dict(mapping); merged.update(local)
                    join(i + 1, merged, starts + [start])
        join(0, {}, [])
    if sorted(set(indexed)) != fast or planted not in fast:
        raise AssertionError("Indexed source-window matcher disagrees with pinned tiny matcher")
    if helper.oracle_witnesses(bodies, source) != fast:
        raise AssertionError("Pinned direct positional oracle mismatch")
    return {"status": "PASS", "tiny_known_answer_witnesses": len(fast),
            "planted_witness_found": True, "indexed_matches_original_and_oracle": True}


def run(language: str) -> dict:
    begun = time.monotonic()
    deadline = begun + MAX_SECONDS
    started = check_frozen_inputs()
    if language not in SOURCE_SPECS:
        raise ValueError("language must be english or finnish")
    expected = SOURCE_SPECS[language]
    if started.get("source_inputs", {}).get(language, {}).get("sha256") != expected["sha256"]:
        raise ValueError("STARTED source identity mismatch")
    tiny = tiny_controls(deadline)
    raw = expected["path"].read_bytes()
    observed_hash = sha256(raw)
    if observed_hash != expected["sha256"]:
        raise ValueError("Public reference bytes differ from frozen source hash")
    source = normalize_source(raw)
    offsets, windows = choose_windows(source, expected["seed"])
    pools, planted_key, frequencies = make_key(windows)
    bodies = encode(windows, pools)
    witnesses, local_counts, join_nodes = match_all(bodies, source, deadline)
    planted = (NULL_LABEL, tuple(offsets), tuple(sorted(planted_key.items())))
    if planted not in witnesses:
        status = "FAIL_PLANTED_WITNESS_NOT_FOUND"
    else:
        status = "PASS_SYNTHETIC_CAPABILITY"
    if time.monotonic() > deadline:
        raise BudgetUnknown("60-second process cap exceeded")
    candidate_nulls = sorted({w[0] for w in witnesses})
    result = {
        "status": status, "language": language, "public_source_sha256": observed_hash,
        "normalized_source_length": len(source), "seed": expected["seed"],
        "body_lengths": [len(b) for b in bodies], "plaintext_lengths": [len(w) for w in windows],
        "source_offsets": offsets, "source_windows": windows,
        "ciphertexts": bodies, "planted_null_label": NULL_LABEL,
        "planted_key": {str(k): v for k, v in sorted(planted_key.items())},
        "label_coverage": sorted({v for b in bodies for v in b}),
        "null_occurrences": sum(b.count(NULL_LABEL) for b in bodies),
        "character_pool_sizes": {c: len(p) for c, p in sorted(pools.items())},
        "character_occurrence_counts": frequencies,
        "tiny_controls": tiny, "candidate_null_labels": candidate_nulls,
        "complete_witness_count": len(witnesses),
        "all_complete_witnesses": [
            {"null_label": q, "source_offsets": starts,
             "key": {str(k): v for k, v in key}}
            for q, starts, key in witnesses
        ],
        "planted_witness_found": planted in witnesses,
        "null_uniquely_identified": candidate_nulls == [NULL_LABEL],
        "local_match_counts_by_candidate_null": local_counts,
        "join_nodes": join_nodes,
        "elapsed_seconds": time.monotonic() - begun,
        "actual_input_access": False, "natural_source_screen": False,
    }
    out = HERE / f"{language}_result.json"
    with out.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    return result


if __name__ == "__main__":
    language = sys.argv[1] if len(sys.argv) > 1 else "unknown"
    try:
        record = run(language)
        print(json.dumps({"status": record["status"], "language": record["language"],
                          "planted_witness_found": record["planted_witness_found"],
                          "candidate_null_labels": record["candidate_null_labels"],
                          "elapsed_seconds": record["elapsed_seconds"]}))
    except BudgetUnknown as exc:
        unknown = {"status": "UNKNOWN_CAP", "language": language,
                   "reason": str(exc), "actual_input_access": False,
                   "natural_source_screen": False}
        out = HERE / f"{language}_result.json"
        if language in SOURCE_SPECS:
            with out.open("x", encoding="utf-8", newline="\n") as stream:
                json.dump(unknown, stream, indent=2)
                stream.write("\n")
        print(json.dumps(unknown))
        raise SystemExit(3)
