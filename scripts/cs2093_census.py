"""Count recorded opening neighbours using step 2089's tree-cell mutations."""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import ceil, comb
from random import Random

from cs2093_run import OLD, OUT, ROOT, WORK, archived, begin, checkpoint, environment, pin, read, verify, write
from cd2089_banks import DEPTH, GEOMETRY, SPACE, digest, pattern, tree_ok


def groups(geometry):
    from wl2011_cases import source_parts
    return source_parts({**geometry, "lengths": [DEPTH] * 9, "windows": []})[0]


def cells(rows, tree_groups):
    values = [rows[group[0][0]][group[0][1]] for group in tree_groups]
    assert all(rows[b][p] == a for a, group in zip(values, tree_groups, strict=True) for b, p in group)
    return values


def canonical(values):
    names = {SPACE: SPACE}
    return bytes(names.setdefault(a, len(names) - 1) for a in values)


def spell(values, tree_groups, geometry):
    rows = [[None] * DEPTH for _ in range(9)]
    for a, group in zip(values, tree_groups, strict=True):
        for b, p in group:
            rows[b][p] = a
    return pattern(rows) if tree_ok(rows, geometry) else None


def distance(source, target, check=None):
    """Minimum simultaneous 2089 edits in this direction, or None if impossible."""
    import numpy as np
    from scipy.optimize import linear_sum_assignment

    if ((target == SPACE) & (source != SPACE)).any():
        return None
    source_counts = np.bincount(source, minlength=SPACE + 1)
    target_counts = np.bincount(target, minlength=SPACE + 1)
    old = np.flatnonzero(source_counts[:SPACE])
    new = np.flatnonzero(target_counts[:SPACE])
    pair_counts = np.bincount((SPACE + 1) * target + source, minlength=(SPACE + 1) ** 2)
    pairs = pair_counts.reshape(SPACE + 1, SPACE + 1)
    # Target ordinary names may use an old ordinary name. An unmatched target
    # name can only come from one new singleton, minted at a repeated non-space.
    possible_splits = (target_counts[target] == 1) & (target != SPACE) & (source != SPACE) & (
        source_counts[source] > 1)
    fresh = set(map(int, target[possible_splits]))
    weights = np.full((len(new), len(old) + len(fresh)), -len(source) - 1, dtype=int)
    weights[:, :len(old)] = pairs[np.ix_(new, old)]
    for column, name in enumerate(sorted(fresh), len(old)):
        weights[np.searchsorted(new, name), column] = 0
    if weights.shape[1] < weights.shape[0]:
        return None
    i, j = linear_sum_assignment(weights, maximize=True)
    if (weights[i, j] < 0).any():
        return None
    edits = len(source) - pairs[SPACE, SPACE] - weights[i, j].sum()
    if check is not None and edits <= 3:
        names = {SPACE: SPACE}
        names.update({int(new[a]): int(old[b]) if b < len(old) else SPACE + 1 + int(b)
                      for a, b in zip(i, j, strict=True)})
        mutated = [names[int(a)] for a in target]
        assert sum(a != b for a, b in zip(source, mutated, strict=True)) == edits
        assert check(mutated)
    return int(edits)


def audit_distance():
    """Compare the optimizer against exhaustive applications of the archived mutation law."""
    import numpy as np

    rng = Random(2093)
    checked = 0
    for _ in range(36):
        source = np.asarray(list(canonical([rng.choice([0, 1, 2, 3, SPACE]) for _ in range(7)])))
        old = list(map(int, source))
        ordinary = set(old) - {SPACE}
        expected = {canonical(old): 0}
        for edits in (1, 2, 3):
            for positions in combinations(range(len(old)), edits):
                menus = []
                for pos in positions:
                    before = old[pos]
                    options = sorted(ordinary - {before})
                    if before != SPACE and old.count(before) > 1:
                        options.append(SPACE + 1 + pos)
                    menus.append(options)
                for replacements in product(*menus):
                    mutated = old[:]
                    for pos, replacement in zip(positions, replacements, strict=True):
                        mutated[pos] = replacement
                    expected.setdefault(canonical(mutated), edits)
        for target, wanted in expected.items():
            assert distance(source, np.asarray(list(target))) == wanted
            checked += 1
        for _ in range(40):
            target = canonical([rng.choice([0, 1, 2, 3, SPACE]) for _ in range(7)])
            observed = distance(source, np.asarray(list(target)))
            assert (observed if observed is not None and observed <= 3 else None) == expected.get(target)
            checked += 1
    return checked


def candidates(values):
    """Any pair at distance <=3 agrees after renaming on one block of every partition."""
    import numpy as np

    rng = Random(2093)
    size, width = values.shape
    partitions = []
    for _ in range(8):
        order = list(range(width))
        rng.shuffle(order)
        partition = []
        for offset in range(4):
            block = values[:, order[offset::4]]
            seen = {}
            partition.append([seen.setdefault(canonical(row), len(seen)) for row in block])
        partitions.append(np.asarray(partition).T.copy())
    for i in range(size):
        others = np.arange(i + 1, size)
        for signatures in partitions:
            others = others[np.any(signatures[others] == signatures[i], axis=1)]
            if not len(others):
                break
        yield i, others


def components(indices, edges):
    parents = dict.fromkeys(indices)

    def root(a):
        if parents[a] is None:
            return a
        parents[a] = root(parents[a])
        return parents[a]

    for i, j in edges:
        if i in parents and j in parents:
            a, b = sorted((root(i), root(j)))
            if a != b:
                parents[b] = a
    sizes = Counter(root(a) for a in parents).values()
    return dict(all=len(sizes), nonsingleton=sum(s > 1 for s in sizes), largest=max(sizes),
                size_histogram=dict(sorted(Counter(sizes).items())))


def stats(values):
    from statistics import median

    ordered = sorted(values)
    return dict(median=median(ordered), p90=ordered[ceil(.9 * len(ordered)) - 1], max=ordered[-1],
                mean=sum(ordered) / len(ordered))


def projection(counts, rates):
    """Include the true opening and model the wrong survivors as independent Bernoulli trials."""
    from functools import cache
    import numpy as np

    @cache
    def distribution(counts_by_distance):
        mass = np.array([1.])
        for n, p in zip(counts_by_distance, rates, strict=True):
            if n:
                from scipy.stats import binom
                mass = np.convolve(mass, binom.pmf(np.arange(n + 1), n, p))
        return mass

    histogram = Counter(tuple(row) for row in counts)
    total = np.zeros(1 + max(map(sum, histogram)))
    for count, weight in histogram.items():
        mass = distribution(count)
        total[:len(mass)] += weight / len(counts) * mass
    assert abs(total.sum() - 1) < 1e-9
    expected = 1 + sum(i * mass for i, mass in enumerate(total))
    p90 = 1 + int(np.searchsorted(np.cumsum(total), .9))
    means = [1 + sum(n * p for n, p in zip(row, rates, strict=True)) for row in counts]
    return dict(expected_survivors=expected, p90_survivors=p90, p90_conditional_mean=stats(means)["p90"],
                expected_cpu_s=1800 * expected, p90_cpu_s=1800 * p90)


def calibration(tree_groups, geometry):
    _, packets, rows = archived()
    labels = packets["labels"]
    true = {m["sheet"]: tag for tag, m in labels.items() if m["kind"] == "true" and m["target"] == "plant"}
    by_edit = {d: Counter() for d in (1, 2, 3)}
    truths = {sheet: cells(read(ROOT / verify(packets["packets"][tag])["path"])["pattern"], tree_groups)
              for sheet, tag in true.items()}
    for row in rows:
        meta = labels[row["tag"]]
        if (meta["kind"], meta["target"]) != ("near", "plant"):
            continue
        operations = meta["detail"]["tree_cell_edits"]
        old = truths[meta["sheet"]]
        changed = old[:]
        for index, previous, new in operations:
            assert old[index] == previous and previous != new and new != SPACE
            assert new in old or (new == SPACE + 1 + index and previous != SPACE and old.count(previous) > 1)
            changed[index] = new
        assert digest(spell(changed, tree_groups, geometry)) == meta["pattern_sha256"]
        by_edit[len(operations)][row["status"]] += 1
    assert sum(c["CAPPED"] for c in by_edit.values()) == 104
    assert sum(c["KEYLESS"] for c in by_edit.values()) == 56
    return by_edit


def census():
    import numpy as np

    begin("STAGE1")
    retained = read(OLD / "RETAINED.json")
    order = read(ROOT / verify(retained["bank_order"])["path"])
    rows = read(ROOT / verify(retained["bank_arrays"])["path"])
    ordered = [(bank["bank"], *item) for bank in order["banks"] for item in bank["rows"]]
    assert len(ordered) == len(rows) == 8240
    geometry = read(ROOT / verify(order["geometry"])["path"])
    tree_groups = groups(geometry)
    indices_by_bank = defaultdict(list)
    vectors = []
    for i, (row, entry) in enumerate(zip(rows, ordered, strict=True)):
        assert (row["bank"], row["id"], row["sha256"]) == entry
        assert tree_ok(row["pattern"], geometry) and digest(row["pattern"]) == row["sha256"]
        indices_by_bank[row["bank"].split()[0]].append(i)
        vectors.append(cells(row["pattern"], tree_groups))
    assert len(set(map(tuple, vectors))) == len(rows)
    values = np.asarray(vectors, dtype=np.int16)
    masks = [sum(1 << i for i, name in enumerate(row) if name == SPACE) for row in vectors]
    degrees = [[0, 0, 0] for _ in rows]
    outgoing = [[0, 0, 0] for _ in rows]
    edges = {}
    checked = 0
    for i, others in candidates(values):
        for raw_index in others:
            j = int(raw_index)
            a, b = masks[i], masks[j]
            if (a ^ b).bit_count() > 3 or (a & ~b and b & ~a):
                continue
            checked += 1
            ds = []
            for x, y in ((i, j), (j, i)):
                d = distance(values[x], values[y], check=lambda changed: spell(
                    changed, tree_groups, geometry) == rows[y]["pattern"])
                ds.append(d)
                if d is not None and 1 <= d <= 3:
                    outgoing[x][d - 1] += 1
            legal = [d for d in ds if d is not None and 1 <= d <= 3]
            if legal:
                d = min(legal)
                edges[i, j] = d
                degrees[i][d - 1] += 1
                degrees[j][d - 1] += 1
    audits = audit_distance()
    observed = calibration(tree_groups, geometry)
    rates = [observed[d]["CAPPED"] / sum(observed[d].values()) for d in (1, 2, 3)]
    all_indices = list(range(len(rows)))
    summaries = {}
    for name, indices in {"all": all_indices, **indices_by_bank}.items():
        exact = [degrees[i] for i in indices]
        directional = [outgoing[i] for i in indices]
        summaries[name] = dict(
            entries=len(indices),
            neighbours_within={d: stats([sum(row[:d]) for row in exact]) for d in (1, 2, 3)},
            exact_distance_endpoint_counts={d: sum(row[d - 1] for row in exact) for d in (1, 2, 3)},
            clusters=components(indices, edges),
            conservative_projection=projection(exact, rates),
            outgoing_projection=projection(directional, rates),
        )
    overall = summaries["all"]
    common = max((1, 2, 3), key=lambda d: overall["exact_distance_endpoint_counts"][d])
    affordable = overall["conservative_projection"]["p90_survivors"] <= 8
    census_path = WORK / "CENSUS_ROWS.json"
    write(census_path, dict(order=retained["bank_order"], rows=degrees, outgoing=outgoing,
                            edges=[[i, j, d] for (i, j), d in edges.items()]))
    checkpoint("STAGE1", status="PASS" if affordable else "PRICE_FAIL", tree_cells=len(tree_groups),
               total_pairs=comb(len(rows), 2), exact_assignments_pairs=checked, finite_oracle_checks=audits,
               directions="An undirected edge uses the minimum legal 2089 edit count in either direction. "
                          "The true-centred outgoing calculation preserves the asymmetry.",
               percentile="Nearest rank for counts. Survivor percentile uses the uniform-entry mixture of "
                          "independent distance-specific Bernoulli survivors and includes the true crib.",
               approximation="All non-neighbours refuted, with one true opening surviving. Uses archived "
                             "plant rates and gives no price guarantee for unseen glyphs or shuffles.",
               measured_short_cap_by_edit=observed, bank_summaries=summaries, most_common_distance=common,
               cross_bank_edges=sum(rows[i]["bank"].split()[0] != rows[j]["bank"].split()[0] for i, j in edges),
               first_tier_cpu_s=8240 * 2.196, affordable_rule="Overall conservative 90th percentile <= 8",
               census=pin(census_path))


if __name__ == "__main__":
    environment(WORK / "tmp")
    census()
