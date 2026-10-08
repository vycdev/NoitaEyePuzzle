"""A synthetic, reversible joint-pattern construction; not a recovered Eye cipher.

Nine externally bounded records: marker, encrypted characters, two check labels.
The checksum layer is deliberately engineered from already-known observations.
No corpus, solver answer, or reserved message is an input to this program.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

SIZE = 83
MODULUS = 101
HOLD = 82
PARK = 41
ALPHABET = "abcdefghijklmnopqrstuvwxyz "
DIAGONAL = {0, 4, 8}
MARKER_SLOTS = tuple(range(30, 39))
KEY_SEED = "joint-deck-construction-v1-key"
TRAILER_SEED = "joint-deck-construction-v1-trailers"
TRIAL_BUDGET = 10_000
TEXTS = [
    "beyond the northern gate the river turns toward a silent forest where the oldest stones remember every passing winter",
    "beyond the northern gate the river carries fallen leaves past an empty house and out beneath the pale morning sky",
    "beyond the northern gate the river divides around an island where a small lantern burns through the longest night",
    "under the mountain a narrow stair leads down to a room of copper mirrors and a door that opens only from within",
    "under the mountain a narrow stair leads down to a garden where no sunlight falls and every flower has a silver stem",
    "under the mountain a narrow stair leads down to a quiet shore where the waves repeat the names of distant towns",
    "follow the eastern road until the last tall pine then count the white birds resting beside the water before you cross",
    "follow the eastern road until the last tall pine then leave a stone beside the bridge and wait for the rain to end",
    "follow the eastern road until the last tall pine then turn toward the hills where the evening bells can still be heard",
]
HEADERS = [
    (tuple(range(0, 3)), "beyond the northern gate the river "),
    (tuple(range(3, 6)), "under the mountain a narrow stair leads down to a "),
    (tuple(range(6, 9)), "follow the eastern road until the last tall pine then "),
]


def digest_int(text: str) -> int:
    return int.from_bytes(hashlib.sha256(text.encode("ascii")).digest(), "big")


def key(seed: str = KEY_SEED) -> dict:
    """Specify deterministic key generation without a platform PRNG dependency."""
    deck = sorted(range(SIZE), key=lambda i: digest_int(f"{seed}:deck:{i}"))
    shuffle = sorted(range(SIZE), key=lambda i: digest_int(f"{seed}:shuffle:{i}"))
    j = shuffle.index(HOLD)
    shuffle[PARK], shuffle[j] = shuffle[j], shuffle[PARK]
    return {"deck": deck, "shuffle": shuffle, "alphabet": ALPHABET}


def validate_key(k: dict) -> None:
    if sorted(k["deck"]) != list(range(SIZE)) or sorted(k["shuffle"]) != list(range(SIZE)):
        raise ValueError("deck and shuffle must each be permutations of 0..82")
    if k["alphabet"] != ALPHABET or k["shuffle"][PARK] != HOLD:
        raise ValueError("wrong alphabet or shuffle parking constraint")


def step(deck: list[int], rank: int, shuffle: list[int]) -> list[int]:
    work = deck.copy()
    work[rank], work[HOLD] = work[HOLD], work[rank]
    return [work[i] for i in shuffle]


def encrypt_core(text: str, k: dict) -> list[int]:
    validate_key(k)
    deck = k["deck"].copy()
    output = []
    for char in text:
        rank = ALPHABET.index(char)
        output.append(deck[rank])
        deck = step(deck, rank, k["shuffle"])
    return output


def decrypt_core(labels: list[int], k: dict) -> str:
    validate_key(k)
    deck = k["deck"].copy()
    text = []
    for value in labels:
        rank = deck.index(value)
        if rank >= len(ALPHABET):
            raise ValueError("ciphertext is not an available plaintext rank")
        text.append(ALPHABET[rank])
        deck = step(deck, rank, k["shuffle"])
    return "".join(text)


def trie_stats(records: list[list[int]]) -> dict:
    """Union of prefixes after stripping each leading marker; trailers included."""
    nodes = {}
    edge_sum = edge_count = 0
    for record in records:
        node = nodes
        for value in record[1:]:
            if value not in node:
                node[value] = {}
                edge_sum += value
                edge_count += 1
            node = node[value]
    return {"edges": edge_count, "sum": edge_sum, "residue": edge_sum % MODULUS}


def pair_pool(prefix: list[int], diagonal: bool) -> list[tuple[int, int]]:
    total = sum(prefix)
    return [(x, y) for x in range(SIZE) for y in range(SIZE)
            if x != prefix[-1] and y != x
            and ((total + x + y) % MODULUS == 0) == diagonal]


def encrypt(texts: list[str], k: dict, budget: int = TRIAL_BUDGET) -> tuple[list[list[int]], dict]:
    """Common body reset; record identity selects a distinct out-of-alphabet marker."""
    validate_key(k)
    if len(texts) != 9 or any(not t for t in texts):
        raise ValueError("exactly nine nonempty plaintext records required")
    prefixes = [[k["deck"][MARKER_SLOTS[i]], *encrypt_core(t, k)] for i, t in enumerate(texts)]
    pools = [pair_pool(p, i in DIAGONAL) for i, p in enumerate(prefixes)]
    if any(not pool for pool in pools):
        raise ValueError("a record has no legal checksum pair")
    for trial in range(budget):
        records = [p + list(pool[digest_int(f"{TRAILER_SEED}:{trial}:{i}") % len(pool)])
                   for i, (p, pool) in enumerate(zip(prefixes, pools))]
        stats = trie_stats(records)
        if stats["residue"] == 0:
            return records, {"trial_zero_based": trial, "batches_tested": trial + 1,
                             "pair_pool_sizes": [len(p) for p in pools], "trie": stats}
    raise RuntimeError(f"construction cap reached: {budget} batches; no family exclusion")


def decrypt(records: list[list[int]], k: dict) -> list[str]:
    """Known-key decryption; validate framing and checks, then strip marker/trailer."""
    validate_key(k)
    if len(records) != 9:
        raise ValueError("nine externally bounded records required")
    for i, record in enumerate(records):
        if len(record) < 4 or any(type(x) is not int or not 0 <= x < SIZE for x in record):
            raise ValueError("invalid label or record length")
        if record[0] != k["deck"][MARKER_SLOTS[i]]:
            raise ValueError("marker/order mismatch")
        if any(a == b for a, b in zip(record, record[1:])):
            raise ValueError("adjacent repeat inside a record")
        if (sum(record) % MODULUS == 0) != (i in DIAGONAL):
            raise ValueError("wrong full-record checksum class")
    if trie_stats(records)["residue"] != 0:
        raise ValueError("wrong batch prefix-trie checksum")
    return [decrypt_core(r[1:-2], k) for r in records]


def histogram(labels: list[int]) -> dict:
    counts = Counter(labels)
    n = len(labels)
    ioc = sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))
    return {"size": n, "coverage": len(counts), "min_count": min(counts.get(i, 0) for i in range(SIZE)),
            "max_count": max(counts.values()), "ioc": ioc,
            "max_to_uniform_mean": max(counts.values()) * SIZE / n,
            "counts": [counts.get(i, 0) for i in range(SIZE)]}


def run() -> dict:
    k = key()
    records, receipt = encrypt(TEXTS, k)
    decoded = decrypt(records, k)
    hist = histogram([v for r in records for v in r])
    core_hist = histogram([v for r in records for v in r[1:-2]])
    headers = []
    for indices, header in HEADERS:
        width = len(header)
        headers.append({"records": list(indices), "length": width,
                        "plaintext_shared": all(TEXTS[i].startswith(header) for i in indices),
                        "ciphertext_shared": all(records[i][1:width + 1] == records[indices[0]][1:width + 1]
                                                 for i in indices)})
    checks = {
        "exact_roundtrips": sum(a == b for a, b in zip(TEXTS, decoded)) == 9,
        "all_labels_in_83_symbol_range": all(0 <= x < SIZE for r in records for x in r),
        "no_within_record_adjacent_repeat": all(a != b for r in records for a, b in zip(r, r[1:])),
        "all_declared_headers_preserved": all(x["plaintext_shared"] and x["ciphertext_shared"] for x in headers),
        "exactly_diagonal_full_sums_zero": [i for i, r in enumerate(records) if sum(r) % MODULUS == 0] == sorted(DIAGONAL),
        "marker_omitted_trie_closes": receipt["trie"]["residue"] == 0,
        "markers_disjoint_from_all_first_core_labels": not ({r[0] for r in records} & {r[1] for r in records}),
        "rough_flatness_frozen_descriptive_gate": hist["coverage"] >= 75 and hist["ioc"] <= 0.020 and hist["max_to_uniform_mean"] <= 3,
    }
    return {"status": "SYNTHETIC_CONSTRUCTION_PASS" if all(checks.values()) else "SYNTHETIC_CONSTRUCTION_FAIL",
            "scope": "Engineered construction on authored known texts; no Eye recovery, blind calibration, or statistical validation.",
            "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "key": k, "plaintexts": TEXTS, "ciphertexts": records, "lengths": [len(r) for r in records],
            "checks": checks, "checksum_search": receipt, "headers": headers,
            "full_sums": [sum(r) for r in records], "residues": [sum(r) % MODULUS for r in records],
            "histogram": hist, "core_histogram": core_hist,
            "limits": ["Checksums and shared plaintext prefixes were imposed, not independently predicted.",
                       "Only one frozen key and authored batch; no key selection or rerun after observed flatness.",
                       "Flatness thresholds are descriptive and broad; no p value or match to all Eye statistics.",
                       "Trailer checks are not authentication; multiple trailers may decode to the same plaintext.",
                       "Externally supplied panel boundaries and order are required; no cross-panel adjacency claim.",
                       "This fixed marker policy predicts markers disjoint from first core outputs across records.",
                       "All original message content and keys remain unknown."]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    result = run()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": result["status"], "checks": result["checks"], "checksum_search": result["checksum_search"],
                      "histogram": {k: v for k, v in result["histogram"].items() if k != "counts"}}, indent=2))
