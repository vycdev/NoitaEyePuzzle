"""Exact fixed-source compatibility with a saved aligned selector profile."""

import argparse
from collections import Counter, defaultdict
import hashlib
import itertools
import json
from pathlib import Path
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/aligned_finnish_source_v1"
PAIRS = ((0, 1), (0, 2), (1, 2))


class Capped(RuntimeError):
    pass


def normalize(text):
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") | {chr(197), chr(196), chr(214)}
    return "".join(c for c in text.upper() if c in allowed)


def relations(words):
    return [[a, b, [x == y for x, y in zip(words[a], words[b])]] for a, b in PAIRS]


def first_failure(text, offsets, masks, start=0):
    for pair_index, (a, b, mask) in enumerate(masks):
        for t in range(start, len(mask)):
            if (text[offsets[a] + t] == text[offsets[b] + t]) != mask[t]:
                return pair_index, t
    return None


def match(text, lengths, masks, deadline, cap):
    assert len(lengths) == 3 and min(lengths) > 0
    assert [(a, b) for a, b, _ in masks] == list(PAIRS)
    assert all(len(mask) == min(lengths[a], lengths[b]) for a, b, mask in masks)
    k = 0
    while k < min(lengths) and all(mask[k] for _, _, mask in masks):
        k += 1

    def check():
        if time.monotonic() > deadline:
            raise Capped("TIME_CAP")

    available = max(0, len(text) - min(lengths) + 1)
    counts = Counter()
    for offset in range(available):
        counts[text[offset:offset + k]] += 1
        if offset % 8192 == 0:
            check()
    needs_multiple = any(k < len(mask) and not mask[k] for _, _, mask in masks)
    selected = {prefix for prefix, count in counts.items() if count >= (2 if needs_multiple else 1)}
    del counts
    by_prefix = defaultdict(list)
    for offset in range(available):
        prefix = text[offset:offset + k]
        if prefix in selected:
            by_prefix[prefix].append(offset)
        if offset % 8192 == 0:
            check()
    candidates = survivors = buckets_tested = 0
    witness = None
    failures = Counter()
    for prefix in sorted(by_prefix):
        groups = []
        for length in lengths:
            grouped = defaultdict(list)
            for offset in by_prefix[prefix]:
                if offset + length <= len(text):
                    grouped[text[offset + k] if k < length else None].append(offset)
            groups.append(grouped)
        for chars in itertools.product(*(list(g) for g in groups)):
            if any(k < len(mask) and (chars[a] == chars[b]) != mask[k]
                   for a, b, mask in masks):
                continue
            check()
            sizes = [len(groups[i][chars[i]]) for i in range(3)]
            block = sizes[0] * sizes[1] * sizes[2]
            if candidates + block > cap:
                raise Capped("CANDIDATE_CAP")
            candidates += block
            buckets_tested += 1
            for number, offsets in enumerate(itertools.product(*(groups[i][chars[i]] for i in range(3)))):
                failed = first_failure(text, offsets, masks, k + 1)
                if failed is None:
                    survivors += 1
                    if witness is None:
                        witness = list(offsets)
                else:
                    failures[failed] += 1
                if number % 1024 == 0:
                    check()
    check()
    assert sum(failures.values()) + survivors == candidates
    return {"common_prefix_length": k, "eligible_shortest_offsets": available,
            "indexed_prefixes": len(by_prefix), "admissible_bucket_triples": buckets_tested,
            "prefix_branch_candidate_triples": candidates, "profile_compatible_triples": survivors,
            "first_witness_offsets": witness,
            "first_failure_pair_index_column_count": [[a, t, n] for (a, t), n in sorted(failures.items())]}


def literal_count(text, lengths, masks):
    total = 0
    for offsets in itertools.product(*(range(max(0, len(text) - length + 1)) for length in lengths)):
        if first_failure(text, offsets, masks) is None:
            total += 1
    return total


def controls(protocol):
    deadline = time.monotonic() + protocol["control_budget_seconds"]
    counts, compatible = [], 0
    for alphabet, source_max, record_max in (("AB", 5, 2), ("ABC", 4, 1)):
        words = ["".join(w) for n in range(1, record_max + 1)
                 for w in itertools.product(alphabet, repeat=n)]
        cases = 0
        for length in range(source_max + 1):
            for source in itertools.product(alphabet, repeat=length):
                text = "".join(source)
                for triple in itertools.product(words, repeat=3):
                    sizes, masks = list(map(len, triple)), relations(triple)
                    expected = literal_count(text, sizes, masks)
                    result = match(text, sizes, masks, deadline, protocol["candidate_cap"])
                    assert expected == result["profile_compatible_triples"]
                    if result["first_witness_offsets"] is not None:
                        assert first_failure(text, result["first_witness_offsets"], masks) is None
                    cases += 1
                    compatible += bool(expected)
        counts.append(cases)
    assert counts == [13608, 3267]
    assert normalize("a-\u00e4 \u00e5/\u00f6!\u00df 123") == "A\u00c4\u00c5\u00d6SS"
    return {"status": "PASS_EXACT_SOURCE_CONTROLS", "binary_cases": counts[0],
            "ternary_cases": counts[1], "compatible_cases": compatible,
            "source_or_profile_input_reads": 0, "normalization_control": "PASS"}


def screen(protocol):
    prior = json.loads((OUT / "CONTROLS.json").read_bytes())
    assert prior["status"] == "PASS_EXACT_SOURCE_CONTROLS"
    assert prior["protocol_sha256"] == hashlib.sha256((OUT / "PROTOCOL.json").read_bytes()).hexdigest()
    deadline = time.monotonic() + protocol["screen_budget_seconds"]
    profile_raw = (ROOT / protocol["profile"]).read_bytes()
    assert hashlib.sha256(profile_raw).hexdigest() == protocol["profile_sha256"]
    profile = json.loads(profile_raw)
    assert profile["names"][:3] == protocol["names"]
    assert profile["lengths"][:3] == protocol["lengths"]
    columns = []
    for start, stop, present, partition in profile["column_runs_start_stop_present_indices_partition"]:
        assert len(columns) == start
        columns.extend([dict(zip(present, partition)) for _ in range(stop - start)])
    masks = [[a, b, [columns[t][a] == columns[t][b] for t in range(min(protocol["lengths"][a], protocol["lengths"][b]))]]
             for a, b in PAIRS]
    raw = (ROOT / protocol["source"]).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == protocol["source_sha256"]
    text = normalize(raw.decode("utf-8"))
    normalized_hash = hashlib.sha256(text.encode()).hexdigest()
    assert normalized_hash == protocol["normalized_sha256"]
    try:
        result = match(text, protocol["lengths"], masks, deadline, protocol["candidate_cap"])
    except Capped as exc:
        return {"status": "UNKNOWN_CAP", "reason": str(exc), "no_exclusion": True}
    result["status"] = "SOURCE_PROFILE_COMPATIBLE" if result["profile_compatible_triples"] else "SOURCE_PROFILE_INCOMPATIBLE"
    result["normalized_units"] = len(text)
    result["normalized_sha256"] = normalized_hash
    if result["first_witness_offsets"] is not None:
        result["witness_window_sha256"] = [hashlib.sha256(text[s:s + n].encode()).hexdigest()
                                           for s, n in zip(result["first_witness_offsets"], protocol["lengths"])]
    result["limits"] = "One archive, one normalization, complete contiguous windows and the stated fixed-hold family. Not a language exclusion, cipher identification or recovered plaintext/key."
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["controls", "screen"])
    args = parser.parse_args()
    raw = (OUT / "PROTOCOL.json").read_bytes()
    protocol = json.loads(raw)
    for path, expected in protocol["frozen_files"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == expected, path
    result = controls(protocol) if args.mode == "controls" else screen(protocol)
    result["protocol_sha256"] = hashlib.sha256(raw).hexdigest()
    name = "CONTROLS.json" if args.mode == "controls" else "RESULT.json"
    with (OUT / name).open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
