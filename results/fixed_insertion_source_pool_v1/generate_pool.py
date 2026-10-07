"""Enumerate Finnish archive offset triples under the frozen prefix premise.

Source-only: never reads Eye inputs, registered cases, or source-test outputs.
"""
from __future__ import annotations

from collections import defaultdict
from itertools import product
from pathlib import Path
import hashlib
import json
import random

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
SOURCE = ROOT / "data/raw/gutenberg_45046_finnish.txt"
EXPECTED_BYTES = 539923
EXPECTED_SHA = "b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2"
POLICIES = ("finnish_letters", "finnish_spaces", "folded_ascii_letters", "folded_ascii_spaces")
FINNISH = tuple(map(chr, (197, 196, 214)))
FOLD = dict(zip(FINNISH, "AAO"))
LENGTHS = {"E1": 98, "W1": 102, "E2": 117}
PREFIX = 24
CAP = 1_000_000


def digest(value: bytes | str) -> str:
    if isinstance(value, str):
        value = value.encode("utf-8")
    return hashlib.sha256(value).hexdigest()


def normalize(text: str, policy: str) -> str:
    assert policy in POLICIES
    upper = text.upper()
    folded, spaces = policy.startswith("folded"), policy.endswith("spaces")
    if folded:
        upper = upper.translate(str.maketrans(FOLD))
    allowed = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") | (set() if folded else set(FINNISH))
    if not spaces:
        return "".join(ch for ch in upper if ch in allowed)
    out = []
    for ch in upper:
        if ch in allowed:
            out.append(ch)
        elif out and out[-1] != " ":
            out.append(" ")
    if out and out[-1] == " ":
        out.pop()
    return "".join(out)


def indexed(texts: dict[str, str], prefix: int = PREFIX):
    """Return prefix -> role -> next-char -> starts, preserving start multiplicity."""
    grouped = {}
    for name, length in LENGTHS.items():
        by_prefix = defaultdict(lambda: defaultdict(list))
        text = texts[name]
        for start in range(max(0, len(text) - length + 1)):
            by_prefix[text[start:start + prefix]][text[start + prefix]].append(start)
        grouped[name] = by_prefix
    common = set(grouped["E1"]) & set(grouped["W1"]) & set(grouped["E2"])
    return grouped, common


def triple_count(groups, common) -> int:
    total = 0
    for p in common:
        a, b, c = (groups[n][p] for n in ("E1", "W1", "E2"))
        for ca, aa in a.items():
            for cb, bb in b.items():
                if cb == ca:
                    continue
                total += len(aa) * len(bb) * sum(len(starts) for cc, starts in c.items()
                                                  if cc not in (ca, cb))
    return total


def enumerate_triples(groups, common):
    for p in sorted(common):
        a, b, c = (groups[n][p] for n in ("E1", "W1", "E2"))
        for ca in sorted(a):
            for cb in sorted(b):
                if cb == ca:
                    continue
                for cc in sorted(c):
                    if cc in (ca, cb):
                        continue
                    for x, y, z in product(a[ca], b[cb], c[cc]):
                        yield [x, y, z]


def naive_triples(texts, lengths=LENGTHS, prefix=PREFIX):
    domains = {}
    for name, length in lengths.items():
        text = texts[name]
        domains[name] = [(i, text[i:i + length]) for i in range(max(0, len(text) - length + 1))]
    result = []
    for (x, a), (y, b), (z, c) in product(domains["E1"], domains["W1"], domains["E2"]):
        if a[:prefix] == b[:prefix] == c[:prefix] and len({a[prefix], b[prefix], c[prefix]}) == 3:
            result.append([x, y, z])
    return result


def toy_controls():
    # Explicit policy normalization sentinels (same declared rules, no archive).
    literal = " " + "".join(FINNISH) + " A-a! \r\n B "
    expected = ["".join(FINNISH) + "AAB", "".join(FINNISH) + " A A B", "AAOAAB", "AAO A A B"]
    assert [normalize(literal, p) for p in POLICIES] == expected

    rng = random.Random(450460024)
    for _ in range(120):
        # Small adapted lengths make fully naive Cartesian enumeration cheap.
        texts = {name: "".join(rng.choice("ABC") for _ in range(length))
                 for name, length in zip(("E1", "W1", "E2"), (9, 10, 11))}
        small_lengths = {"E1": 5, "W1": 6, "E2": 7}
        domains = {}
        for name, length in small_lengths.items():
            by_prefix = defaultdict(lambda: defaultdict(list))
            for i in range(len(texts[name]) - length + 1):
                by_prefix[texts[name][i:i + 2]][texts[name][i + 2]].append(i)
            domains[name] = by_prefix
        shared = set(domains["E1"]) & set(domains["W1"]) & set(domains["E2"])
        fast = list(enumerate_triples(domains, shared))
        slow = []
        # Independent Cartesian reference checks all starts and characters directly.
        for x, y, z in product(range(len(texts["E1"]) - 5 + 1),
                               range(len(texts["W1"]) - 6 + 1),
                               range(len(texts["E2"]) - 7 + 1)):
            a = texts["E1"][x:x + 5]
            b = texts["W1"][y:y + 6]
            c = texts["E2"][z:z + 7]
            if a[:2] == b[:2] == c[:2] and len({a[2], b[2], c[2]}) == 3:
                slow.append([x, y, z])
        assert sorted(fast) == sorted(slow)
        assert triple_count(domains, shared) == len(slow)
    return {"normalization_sentinels": 4, "independent_toy_cases": 120,
            "optimized_matches_naive_cartesian": True}


def main():
    controls = toy_controls()
    source_code_sha = digest(Path(__file__).read_bytes())
    # This record is written before the pinned archive is opened.
    (OUT / "EXECUTION.json").write_text(json.dumps({
        "status": "source_not_yet_read",
        "generator_sha256": source_code_sha,
        "source_sha256_expected": EXPECTED_SHA,
        "toy_controls": controls,
        "eye_input_accessed": False,
        "source_book_read": False
    }, indent=2) + "\n", encoding="utf-8", newline="\n")

    raw = SOURCE.read_bytes()
    actual_sha = digest(raw)
    assert len(raw) == EXPECTED_BYTES and actual_sha == EXPECTED_SHA
    book = raw.decode("utf-8")
    summary = {"status": "COMPLETE", "source": {"bytes": len(raw), "sha256": actual_sha,
                "decoded_characters": len(book), "whole_archive_including_paratext": True},
               "generator_sha256": source_code_sha, "toy_controls": controls,
               "eye_input_accessed": False, "old_E2_repeat_filter_used": False,
               "old_action_window_equalities_used": False, "policies": []}
    for policy in POLICIES:
        text = normalize(book, policy)
        texts = {"E1": text, "W1": text, "E2": text}
        groups, common = indexed(texts)
        count = triple_count(groups, common)
        row = {"policy": policy, "normalized_length": len(text),
               "normalized_sha256": digest(text),
               "valid_excerpt_offset_counts": {name: max(0, len(text) - n + 1)
                                               for name, n in LENGTHS.items()},
               "shared_prefix24_count": len(common), "candidate_triple_count": count,
               "cap": CAP}
        if count <= CAP:
            dest = OUT / f"{policy}_triples.json"
            triples = list(enumerate_triples(groups, common))
            assert len(triples) == count
            dest.write_text(json.dumps(triples, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
            row.update(status="COMPLETE", triples_file=dest.name,
                       triples_sha256=digest(dest.read_bytes()))
        else:
            row.update(status="UNKNOWN_POOL", triples_file=None,
                       reason="Exact count exceeds cap; no partial offset list emitted.")
        summary["policies"].append(row)
    (OUT / "SUMMARY.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8", newline="\n")
    (OUT / "EXECUTION.json").write_text(json.dumps({
        "status": "COMPLETE", "generator_sha256": source_code_sha,
        "source_sha256": actual_sha, "toy_controls": controls,
        "eye_input_accessed": False, "source_book_read": True,
        "policy_statuses": {p["policy"]: p["status"] for p in summary["policies"]}
    }, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"source_sha256": actual_sha, "policies": [
        {"policy": p["policy"], "normalized_length": p["normalized_length"],
         "candidate_triple_count": p["candidate_triple_count"], "status": p["status"]}
        for p in summary["policies"]]}))


if __name__ == "__main__":
    main()
