"""Independently reproduce finite header-group, BWT and landmark claims.

These are structural decodings and conditional hypothesis checks, NOT a
decryption of the message bodies. Uses no third-party researcher code.
"""
from __future__ import annotations

from collections import Counter, deque
from itertools import permutations
from math import factorial
import json

from corpus import ROOT, NAMES, load
from structure import equality_pattern


def unrank(rank: int, size: int = 6) -> tuple[int, ...]:
    if not 0 <= rank < factorial(size):
        raise ValueError("permutation rank out of range")
    remaining = list(range(size))
    result = []
    for n in range(size, 0, -1):
        q, rank = divmod(rank, factorial(n - 1))
        result.append(remaining.pop(q))
    return tuple(result)


def compose(a: tuple[int, ...], b: tuple[int, ...]) -> tuple[int, ...]:
    """a after b, as functions on inputs."""
    return tuple(a[b[i]] for i in range(len(a)))


def inverse(p: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(p.index(i) for i in range(len(p)))


def group(generators: list[tuple[int, ...]]) -> set[tuple[int, ...]]:
    identity = tuple(range(len(generators[0])))
    seen = {identity}
    pending = deque([identity])
    while pending:
        old = pending.popleft()
        for g in generators:
            new = compose(old, g)
            if new not in seen:
                seen.add(new)
                pending.append(new)
    return seen


def order(p: tuple[int, ...]) -> int:
    old = tuple(range(len(p)))
    for n in range(1, factorial(len(p)) + 1):
        old = compose(old, p)
        if old == tuple(range(len(p))):
            return n
    raise AssertionError("permutation order not found")


def multiset_orders(values: list[int]):
    counts = Counter(values)
    keys = sorted(counts)
    prefix = []
    def visit():
        if len(prefix) == len(values):
            yield tuple(prefix)
            return
        for key in keys:
            if counts[key]:
                counts[key] -= 1
                prefix.append(key)
                yield from visit()
                prefix.pop()
                counts[key] += 1
    yield from visit()


def header_predicate(ranks: list[int]) -> bool:
    ps = [unrank(v) for v in ranks]
    if [p.index(5) for p in ps] != [5, 5, 5, 3, 4, 3, 4, 3, 4]:
        return False
    r, s, ri = ps[:3]
    if inverse(r) != ri or order(r) != 4 or order(s) != 2:
        return False
    if compose(compose(s, r), s) != ri:
        return False
    h = group(ps[:3])
    if len(h) != 8:
        return False
    if any([i for i, v in enumerate(p) if i == v] != [0] for p in ps[3:]):
        return False
    if len(group(ps[3:])) != 120:
        return False
    # Right cosets H*g. Conventional composition order is explicit above.
    cosets = [frozenset(compose(x, p) for x in h) for p in ps]
    return len({cosets[i] for i in [4, 6, 8]}) == 3 and len({cosets[i] for i in [3, 5, 7]}) == 1


def inverse_cyclic_bwt(last: list[int], primary: int = 0) -> tuple[list[int], list[int], int]:
    """LF-based inversion; keep cycle count to detect ambiguous cyclic BWT."""
    pairs = sorted(range(len(last)), key=lambda i: (last[i], i))
    lf = [0] * len(last)
    for first_index, last_index in enumerate(pairs):
        lf[last_index] = first_index
    seen = set()
    cycles = 0
    for i in range(len(last)):
        if i not in seen:
            cycles += 1
            j = i
            while j not in seen:
                seen.add(j)
                j = lf[j]
    row = primary
    output = []
    for _ in last:
        output.append(last[row])
        row = lf[row]
    return output[::-1], lf, cycles


def forward_cyclic_bwt(text: list[int]) -> tuple[list[int], int]:
    """Independent quadratic positive control, used only for small fixtures."""
    rotations = [(text[i:] + text[:i], i) for i in range(len(text))]
    rotations.sort()
    return [r[-1] for r, i in rotations], next(j for j, (r, i) in enumerate(rotations) if i == 0)


def prefix_clusters(bodies: list[list[int]]) -> list[list[int]]:
    clusters = set()
    for width in range(1, max(map(len, bodies)) + 1):
        groups = {}
        for i, body in enumerate(bodies):
            if len(body) >= width:
                groups.setdefault(tuple(body[:width]), []).append(i)
        for ids in groups.values():
            if len(ids) > 1:
                clusters.add(tuple(ids))
    return [list(c) for c in sorted(clusters)]


def cluster_compatible(indices: list[int], clusters: list[list[int]]) -> bool:
    positions = {v: i for i, v in enumerate(indices)}
    return all(max(positions[i] for i in c) - min(positions[i] for i in c) + 1 == len(c) for c in clusters)


def landmarks(data: dict) -> dict:
    names = ["east4", "west4", "east5"]
    records = {}
    for name in names:
        full = data[name]["values"]
        body = full[21:]
        counts = Counter(body)
        pairs = [{"global_start": i + 21, "trimmed_start": i, "anchor": v,
                  "body_occurrences": counts[v], "first_occurrence": body.index(v) == i,
                  "simple_loop": len(set(body[i:i + 11])) == 11}
                 for i, v in enumerate(body[:-11]) if v == body[i + 11]]
        records[name] = {"trim": 21, "all_gap11_pairs": pairs,
                         "exactly_two_occurrences": [p for p in pairs if p["body_occurrences"] == 2],
                         "simple_loops": [p for p in pairs if p["simple_loop"]]}
    clean = [records[n]["simple_loops"] for n in names]
    unique = all(len(rows) == 1 for rows in clean)
    result = {"records": records, "one_clean_record_each": unique}
    if unique:
        anchors = [rows[0]["anchor"] for rows in clean]
        starts = [rows[0]["trimmed_start"] for rows in clean]
        h = [data[n]["values"][0] for n in names]
        result.update(anchors=anchors, starts=starts, headers=h,
                      differences=[(anchors[0] - anchors[2]) % 83,
                                   (anchors[0] - anchors[1]) % 83,
                                   (anchors[1] - anchors[2]) % 83],
                      limitations="Clean=11 distinct values followed by a repeat of the first. Exactly two occurrences in the whole body is NOT required and fails E4. Gap11 and trim21 were learned retrospectively; W4 has another nonsimple gap11 pair.")
    starts = [68, 71, 69]  # Published phase2 locations, not fitted by this script.
    phase2 = [data[n]["values"][s:] for n, s in zip(names, starts)]
    phase1_starts = [r[0]["global_start"] + 11 for r in clean] if unique else []
    phase1 = [data[n]["values"][s:e] for n, s, e in zip(names, phase1_starts, starts)]
    result["phase_signatures"] = {"phase2_starts": dict(zip(names, starts)),
                                   "phase2_first30_equal": len({equality_pattern(s[:30]) for s in phase2}) == 1,
                                   "phase1_starts": dict(zip(names, phase1_starts)),
                                   "phase1_lengths": list(map(len, phase1)),
                                   "phase1_first17_equal": len({equality_pattern(s[:17]) for s in phase1}) == 1}
    return result


def main() -> None:
    data = load()
    ranks = [data[n]["values"][0] for n in NAMES]
    digits = [(v // 25, v // 5 % 5, v % 5) for v in ranks]
    offsets = [25 * a + 5 * b for a, b, c in digits]
    counts = Counter()
    survivors = []
    for assignment in multiset_orders([c for a, b, c in digits]):
        counts["multiset_assignments"] += 1
        trial = [v + c for v, c in zip(offsets, assignment)]
        if max(trial) > 82:
            continue
        counts["in_range"] += 1
        if len(set(trial)) != 9:
            continue
        counts["distinct"] += 1
        if header_predicate(trial):
            survivors.append({"third_digits": assignment, "ranks": trial})
    trail = [8] + list(range(8))
    edges = [(b, a - 1) for a, b, c in digits]
    cyclic_starts = [i for i in range(9) if all(edges[(i + j) % 9][1] == edges[(i + j + 1) % 9][0] for j in range(8))]
    last = [digits[i][2] for i in trail]
    restored, lf, cycle_count = inverse_cyclic_bwt(last)
    triples = [25 * restored[i] + 5 * restored[i + 1] + restored[i + 2] for i in range(0, 9, 3)]
    bwt_counts = Counter()
    for variant in multiset_orders(last):
        bwt_counts["orderings"] += 1
        recovered, mapping, cycles = inverse_cyclic_bwt(list(variant))
        if cycles != 1:
            continue
        bwt_counts["one_cycle"] += 1
        nums = [25 * recovered[i] + 5 * recovered[i + 1] + recovered[i + 2] for i in range(0, 9, 3)]
        if max(nums) <= 82:
            bwt_counts["values_in_range"] += 1
        if nums == [1, 38, 73]:
            bwt_counts["exact_chosen_text"] += 1
    sort_order = sorted(range(9), key=lambda i: (digits[i][2], digits[i][0]))
    clusters = prefix_clusters([data[n]["values"][1:] for n in NAMES])
    result = {"status": "STRUCTURAL HEADER AUDIT; bodies remain undecoded",
              "hypothesis_source": "data/raw/mvelzel_factoradic_headers.md; new independent implementation",
              "headers": {n: {"rank": v, "digits": d, "permutation": unrank(v),
                               "order": order(unrank(v)), "newline_preimage": unrank(v).index(5)}
                          for n, v, d in zip(NAMES, ranks, digits)},
              "conditional_universe": dict(counts), "factoradic_survivors": survivors,
              "observed_factoradic_predicate": header_predicate(ranks),
              "graph": {"edge_definition": "middle -> first-1", "edges": edges,
                        "perfect_linear_trail_cyclic_starts": [NAMES[i] for i in cyclic_starts],
                        "selected_trail": [NAMES[i] for i in trail]},
              "bwt": {"last": last, "lf": lf, "lf_cycle_count": cycle_count, "restored": restored,
                      "base5_triplets": triples, "ascii_plus32": "".join(chr(v + 32) for v in triples),
                      "conditional_ordering_counts": dict(bwt_counts)},
              "prefix_tree": {"clusters": [[NAMES[i] for i in c] for c in clusters],
                              "third_first_sort": [NAMES[i] for i in sort_order],
                              "all_clusters_contiguous": cluster_compatible(sort_order, clusters)},
              "final_landmarks": landmarks(data),
              "interpretation_limits": ["The centre-fixed property is automatic for ranks below120.",
                                        "Enumeration is conditional on known first-two-digit graph and observed third-digit multiset.",
                                        "Graph convention, representation, BWT serialization, ASCII+32 and semantic country reading were selected retrospectively.",
                                        "Exact finite counts do not measure discovery probability and do not establish author intent.",
                                        "No generating body update or plaintext follows from these fields."]}
    (ROOT / "results/headers.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"factoradic_counts": counts, "survivors": survivors, "bwt_text": result["bwt"]["ascii_plus32"],
                      "bwt_counts": bwt_counts, "clean_landmarks": result["final_landmarks"]["one_clean_record_each"]}, indent=2))


if __name__ == "__main__":
    main()
