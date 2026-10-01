"""Test storage packing, a reported CRC clue, and numerical checksum structure.

Checksum nulls relabel SYMBOLS with one common random permutation: they
preserve message equality structure, frequencies as an unlabeled collection,
headers and forbidden successors. Shuffling positions would preserve sums
and cannot test a checksum hypothesis.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import zlib
from collections import Counter

from corpus import ROOT, NAMES, load, parse_constants


def greedy_pack(stream: str) -> list[tuple[int, int]]:
    limit = (1 << 64) - 1
    packed = []
    n = 0
    for char in stream:
        candidate = 7 * n + int(char) + 1
        if candidate * 7 > limit:
            padded = n * 7
            packed.append((padded & 0xffffffff, padded >> 32))
            n = int(char) + 1
        else:
            n = candidate
    if n:
        padded = n * 7
        packed.append((padded & 0xffffffff, padded >> 32))
    return packed


def crc32_bzip2(data: bytes) -> int:
    crc = 0xffffffff
    for byte in data:
        crc ^= byte << 24
        for _ in range(8):
            crc = ((crc << 1) ^ (0x04c11db7 if crc & 0x80000000 else 0)) & 0xffffffff
    return crc ^ 0xffffffff


def prefix_trie_counts(sequences: list[list[int]]) -> Counter:
    root = {}
    counts = Counter()
    for seq in sequences:
        node = root
        for v in seq:
            if v not in node:
                node[v] = {}
                counts[v] += 1
            node = node[v]
    return counts


def primes_up_to(limit: int) -> list[int]:
    return [n for n in range(3, limit + 1) if all(n % d for d in range(2, math.isqrt(n) + 1))]


def checksum_score(totals: list[int], tree_sum: int, primes: list[int]) -> tuple[float, dict]:
    best = (0.0, {})
    for p in primes:
        zero = [i for i, total in enumerate(totals) if total % p == 0]
        if len(zero) < 3:
            continue
        tree_zero = tree_sum % p == 0
        score = (len(zero) + tree_zero) * math.log(p)
        if score > best[0]:
            best = (score, {"prime": p, "message_indices": zero, "trie_closes": tree_zero})
    return best


def matrix_rank(rows: list[list[int]], prime: int) -> int:
    m = [row.copy() for row in rows]
    rank = 0
    for col in range(len(m[0])):
        pivot = next((i for i in range(rank, len(m)) if m[i][col] % prime), None)
        if pivot is None:
            continue
        m[rank], m[pivot] = m[pivot], m[rank]
        scale = pow(m[rank][col] % prime, -1, prime)
        m[rank] = [v * scale % prime for v in m[rank]]
        for i in range(rank + 1, len(m)):
            factor = m[i][col] % prime
            m[i] = [(a - factor * b) % prime for a, b in zip(m[i], m[rank])]
        rank += 1
        if rank == len(m):
            break
    return rank


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trials", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=101202610)
    args = parser.parse_args()
    messages = load()
    constants = parse_constants((ROOT / "data/raw/xkeeper_noita_eyes.php").read_text("utf-8"))
    packing = {name: greedy_pack(m["rendered_stream"]) == pairs for (name, m), pairs in zip(messages.items(), constants)}
    assert all(packing.values()), "greedy storage hypothesis does not match every published word"
    assert crc32_bzip2(b"123456789") == 0xfc891918
    crc_results = []
    for word in ("lumikki", "Lumikki", "LUMIKKI"):
        for variant, value in (("CRC-32/ISO-HDLC (zlib)", zlib.crc32(word.encode("utf-8"))),
                               ("CRC-32/BZIP2 (unreflected)", crc32_bzip2(word.encode("utf-8")))):
            hits = [{"message": NAMES[g], "chunk": c, "half": "low" if h == 0 else "high"}
                    for g, pairs in enumerate(constants) for c, pair in enumerate(pairs) for h, x in enumerate(pair) if x == value]
            swapped = int.from_bytes(value.to_bytes(4, "big"), "little")
            byte_hits = [{"message": NAMES[g], "chunk": c, "half": "low" if h == 0 else "high"}
                         for g, pairs in enumerate(constants) for c, pair in enumerate(pairs) for h, x in enumerate(pair) if x == swapped]
            crc_results.append({"word": word, "variant": variant, "hex": f"0x{value:08x}", "hits": hits,
                                "byte_swapped_hex": f"0x{swapped:08x}", "big_endian_digest_matches_little_endian_storage": byte_hits})
    seqs = [m["values"] for m in messages.values()]
    hist = [Counter(s) for s in seqs]
    tree = prefix_trie_counts([s[1:] for s in seqs])
    tree_variants = []
    for reverse, offset in itertools.product((False, True), range(7)):
        counts_variant = prefix_trie_counts([(s[::-1] if reverse else s)[offset:] for s in seqs])
        tree_variants.append({"reverse": reverse, "offset": offset, "counts": counts_variant,
                              "edges": sum(counts_variant.values()),
                              "sum": sum(v * n for v, n in counts_variant.items())})
    totals = [sum(s) for s in seqs]
    tree_sum = sum(v * n for v, n in tree.items())
    primes = primes_up_to(257)
    observed_score, best_setting = checksum_score(totals, tree_sum, primes)
    rng = random.Random(args.seed)
    counts = {"fixed_diagonal_101": 0, "fixed_diagonal_and_trie_101": 0, "searched_family_max": 0,
              "searched_family_14_trie_variants": 0}
    marker_fixed_counts = {key: 0 for key in counts}
    markers = {s[0] for s in seqs}
    movable = [v for v in range(83) if v not in markers]
    for t in range(args.trials):
        if t % 5000 == 0:
            print(f"Checksum relabeling null: {t}/{args.trials}", flush=True)
        for fixed, tally in ((False, counts), (True, marker_fixed_counts)):
            labels = list(range(83))
            if fixed:
                permuted = movable.copy()
                rng.shuffle(permuted)
                for v, mapped in zip(movable, permuted):
                    labels[v] = mapped
            else:
                rng.shuffle(labels)
            sums = [sum(labels[v] * n for v, n in h.items()) for h in hist]
            trie_sum = sum(labels[v] * n for v, n in tree.items())
            diag = all(sums[i] % 101 == 0 for i in (0, 4, 8))
            tally["fixed_diagonal_101"] += diag
            tally["fixed_diagonal_and_trie_101"] += diag and trie_sum % 101 == 0
            score, _ = checksum_score(sums, trie_sum, primes)
            tally["searched_family_max"] += score >= observed_score
            trie_sums = [sum(labels[v] * n for v, n in t["counts"].items()) for t in tree_variants]
            broader_score = 0.0
            for p in primes:
                zero_count = sum(total % p == 0 for total in sums)
                if zero_count >= 3:
                    broader_score = max(broader_score, (zero_count + any(s % p == 0 for s in trie_sums)) * math.log(p))
            tally["searched_family_14_trie_variants"] += broader_score >= observed_score
    results = {"parameters": vars(args), "greedy_storage": {"all_messages_exact": packing, "constants_matched": sum(map(len, constants)),
               "scope": "Maximal unsigned64 base7 chunks of digit+1, with a zero low padding digit, reproduce every published constant. Packing boundaries need no extra metadata channel; authorship intent remains unknown."},
               "crc_clue": {"check_vector": {"input": "123456789", "CRC-32/BZIP2": "0xfc891918"}, "variants": crc_results,
                            "caveat": "A match verifies arithmetic only. The unreported original reverse-dictionary search and variant/case selection make a naive 2^-32 significance claim invalid. No game runtime or author intent is proved."},
               "checksums": {"message_sums": dict(zip(messages, totals)), "modulus_tested": 101,
                             "marker_stripped_prefix_trie_edges": sum(tree.values()), "trie_label_sum": tree_sum,
                             "trie_histogram": dict(sorted(tree.items())), "observed_search_score": observed_score,
                             "offset_direction_sensitivity": [{k: v for k, v in t.items() if k != "counts"} for t in tree_variants],
                             "equation_ranks_mod101": {
                                 "nine_message_histograms": matrix_rank([[h[v] for v in range(83)] for h in hist], 101),
                                 "plus_trie_histogram": matrix_rank([[h[v] for v in range(83)] for h in hist] + [[tree[v] for v in range(83)]], 101),
                                 "three_diagonal_histograms": matrix_rank([[hist[i][v] for v in range(83)] for i in (0, 4, 8)], 101),
                                 "diagonals_plus_trie": matrix_rank([[hist[i][v] for v in range(83)] for i in (0, 4, 8)] + [[tree[v] for v in range(83)]], 101)},
                             "observed_best_setting": best_setting, "search_primes": primes,
                             "null_hits": counts, "marker_fixed_null_hits": marker_fixed_counts,
                             "p_add_one": {k: (n + 1) / (args.trials + 1) for k, n in counts.items()},
                             "marker_fixed_p_add_one": {k: (n + 1) / (args.trials + 1) for k, n in marker_fixed_counts.items()},
                             "selection_scope": "search primes 3..257, ANY message subset containing >=3 zero residues, with/without one trie closure; additional broader family uses ALL 14 forward/reverse offset0..6 tries; statistic=(count+any_trie_closure)*log(prime)",
                             "caveat": "Conditional on 0..82 labeling and chosen reading. DOES NOT correct for every historical checksum, normalization, modulus>257, alternative trie, or statistic ever tried. No checksum decoding rule or placement of hidden 83..100 labels is established."}}
    (ROOT / "results/construction.json").write_text(json.dumps(results, indent=2) + "\n", "utf-8", newline="\n")
    print(json.dumps({"packed_constants_verified": sum(map(len, constants)), "crc_matches": [r for r in crc_results if r["hits"] or r["big_endian_digest_matches_little_endian_storage"]],
                      "trie_edges": sum(tree.values()), "trie_sum": tree_sum,
                      "checksum_null": counts, "checksum_marker_fixed_null": marker_fixed_counts}, indent=2))


if __name__ == "__main__":
    main()
