"""Open synthetic controls for the Noita touch-bound calculation."""
from collections import Counter, defaultdict
from itertools import combinations

from fm1612_filter import audit, layout, partition
from fm1612_practice import analyze, check_true, encode_arm, mask_record, replay_support
from tb1614_bound import exact_bound, group_paths, true_counts, verify
from tr1611_clauses import edge_ids, export, scan
from tr1611_packets import CUTOFF, READERS, encrypt, read, shuffle

LINE_RECEIPT = "results/triplereturn83_1611_20261122/TOYS.json"
FORK_RECEIPT = "results/forkmask83_1612_20261122/TOYS.json"


def raw_sets(families):
    return {g: {frozenset(edge_ids(p)) for p in paths} for g, paths in families.items()}


def calculate(result, check):
    families = group_paths(result["pairs"])
    records, search_nodes = exact_bound(families, check)
    stats = verify(records, raw_sets(families), check)
    stats.update(search_nodes=search_nodes, glyphs=len(records),
                 multi_touch_glyphs=sum(len(r["witness"]) > 1 for r in records),
                 reduced_paths=sum(len(r["paths"]) for r in records),
                 distinct_edges=len({e for r in records for path in r["paths"] for e in path}),
                 contributing_literals=sum(len({e for path in r["paths"] for e in path}) for r in records))
    return stats, records


def check_physical(cipher, text, reset, pulls, readers, tree, result, filters, records):
    support = replay_support(cipher, text, reset, pulls, readers, tree)
    checked = check_true(cipher, text, reset, pulls, readers, result, filters, support)
    assert len(support) == len(tree.parents) - 1
    assert all(any(glyph in support[e] for e in edge_ids(path)) for glyph, _, path, _ in result["pairs"])
    counts = dict(true_clauses_checked=checked, **true_counts(records, support))
    return counts, mask_record(support)


def packet(arm, text, reset, seed, parent, check):
    if arm == "SHUFFLE":
        cipher, draws = shuffle(parent, seed)
    else:
        cipher, pulls, draws = encode_arm(text, reset, seed, arm)
    tree = layout(cipher)
    result, filters, counts = analyze(cipher, tree)
    bounds, records = calculate(result, check)
    stats = dict(**counts, **bounds, draws=draws)
    support = None
    if arm != "SHUFFLE":
        truth, support = check_physical(cipher, text, reset, pulls, READERS, tree, result, filters, records)
        stats.update(truth)
    return cipher, support, stats, records


def check_exhaustive(check):
    """Every family of nonempty paths on four abstract edges, including no paths."""
    options = [frozenset(e for e in range(1, 5) if mask & (1 << (e - 1))) for mask in range(16)]
    hit_flags = [sum(1 << (i - 1) for i, path in enumerate(options[1:], 1) if path & chosen)
                 for chosen in options]
    path_masks = [sum(1 << e for e in path) for path in options[1:]]
    tally = Counter()
    for mask in range(1 << len(path_masks)):
        check()
        paths = [p for i, p in enumerate(path_masks) if mask & (1 << i)]
        if paths:
            paths.append(paths[0])
        families = {0: paths[::-1]}
        records, _ = exact_bound(families, check)
        replay = verify(records, raw_sets(families), check)
        expected = min(len(chosen) for chosen, flags in zip(options, hit_flags, strict=True)
                       if flags & mask == mask)
        assert replay["bound"] == expected
        tally[str(expected)] += 1
    return dict(families=sum(tally.values()), candidate_masks_per_family=len(options), minima=tally)


def physical_toy(name, text, reset, pulls, readers, check, expected=None, pinned_cipher=None):
    n = len(reset)
    assert all(sorted(row) == sorted(reset) for row in pulls)
    assert all(row[r] != readers[a] for a, row in enumerate(pulls) for r in readers)
    cipher = encrypt(text, reset, pulls, readers)
    assert all(a != b for row in cipher for a, b in zip(row, row[1:]))
    if pinned_cipher is not None:
        assert cipher == pinned_cipher
    tree = layout(cipher)
    result = scan(cipher, n, readers, CUTOFF)
    filters = partition(result)
    audit(cipher, n, readers, CUTOFF, result, tree, filters)
    bounds, records = calculate(result, check)
    truth, support = check_physical(cipher, text, reset, pulls, readers, tree, result, filters, records)
    if expected is not None:
        assert {r["glyph"]: len(r["witness"]) for r in records} == expected
    return dict(name=name, readers=readers, reset=reset, pulls=pulls, letters=text, ciphertext=cipher,
                true_mask=support, **truth, **bounds, proof=records,
                pairs=[export(result, p) for p in result["pairs"]],
                triples_checked=len(result["triples"]), strict_fork_paths=len(filters.fork))


def check_toys(check):
    exhaustive = check_exhaustive(check)
    # Triangle: a greedy disjoint packing has size one, but two edges are necessary.
    triangle, _ = exact_bound({0: [0b110, 0b1010, 0b1100]}, check)
    assert verify(triangle)["bound"] == 2 and verify(triangle)["branch_nodes"] > 0
    bad_proofs = [
        [dict(triangle[0], witness=[1])],
        [dict(triangle[0], lower={"pack": [0, 1]})],
        [dict(triangle[0], lower=dict(triangle[0]["lower"], children=[]))],
    ]
    rejected = 0
    for bad in bad_proofs:
        try:
            verify(bad)
        except (AssertionError, ValueError):
            rejected += 1
    assert rejected == len(bad_proofs)
    try:
        exact_bound({0: [0]}, check)
    except ValueError:
        rejected += 1
    assert rejected == 4

    line = read(LINE_RECEIPT)["witnesses"]["within"]
    fork = read(FORK_RECEIPT)["witness"]
    cases = [
        physical_toy("1611 line", line["plaintext"], line["reset"], line["pulls"],
                     line["readers"], check, pinned_cipher=line["ciphertext"]),
        physical_toy("1612 fork", fork["synthetic_letters"], fork["reset"], fork["pulls"],
                     fork["readers"], check, {1: 1, 2: 1, 3: 1}, fork["ciphertext"]),
        physical_toy("mixed glyph and repeated obligations", [[1] * 9], list(range(6)),
                     [[1, 2, 3, 4, 5, 0], [0, 3, 4, 1, 2, 5]], [0, 3], check, {1: 3, 3: 4}),
        physical_toy("empty pure fork", [[0] * 7, [0, 1, 0, 1, 0, 1, 0]], list(range(6)),
                     [[1, 2, 3, 4, 5, 0]] * 2, [0, 3], check, {}),
    ]
    assert cases[1]["strict_fork_paths"] > 0
    assert cases[1]["true_mask"] == fork["true_mask"]
    assert cases[0]["triples_checked"] > 0
    assert cases[-1]["true_total_touches"] == 0
    return dict(exhaustive=exhaustive, branch_example=triangle, tamper_rejections=rejected, cases=cases)
