"""Count crib reach using committed position coordinates only."""

from collections import defaultdict
from itertools import combinations
import csv

from ft1578_runtime import ROOT, pin, read

GEOMETRY = "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
REPAIRS = "results/editcells_1267_20261110/EYE_S3.json"
CORE = "results/tiecore_1310_20261111/TIE_CORE.json"
TIERS = ("P0", "P1", "P2")
GOALS = (720, 840, 960)
DEPTHS = (2, 5, 9, 20, 24)


def positions(lengths):
    return [(body, t) for body, length in enumerate(lengths) for t in range(length)]


def opening_edges(pairs):
    return [((a, t), (b, t)) for a, b, depth in pairs for t in range(depth)]


def window_edges(windows, holes=()):
    edges = []
    for a, u, b, v, width in windows:
        for k in range(width):
            left, right = (a, u + k), (b, v + k)
            if left not in holes and right not in holes:
                edges.append((left, right))
    return edges


def partition(cells, edges):
    index = {cell: i for i, cell in enumerate(cells)}
    parent = list(range(len(cells)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for a, b in edges:
        i, j = root(index[tuple(a)]), root(index[tuple(b)])
        parent[max(i, j)] = min(i, j)
    return [root(i) for i in range(len(cells))]


def archive_labels(cells, classes):
    index = {cell: i for i, cell in enumerate(cells)}
    labels = {}
    for group in classes:
        ids = [index[tuple(cell)] for cell in group]
        for i in ids:
            assert i not in labels
            labels[i] = min(ids)
    assert len(labels) == len(cells)
    return [labels[i] for i in range(len(cells))]


def geometry(tick):
    geo, archive, core = [read(ROOT / name) for name in (GEOMETRY, REPAIRS, CORE)]
    cells = positions(geo["lengths"])
    assert len(cells) == 1027 and len(geo["body_order"]) == 9
    assert core["lengths"] == geo["lengths"] and core["body_order"] == geo["body_order"]
    assert [(a, b) for a, b, _ in geo["opening_pairs"]] == list(combinations(range(9), 2))
    openings = opening_edges(geo["opening_pairs"])
    p0 = partition(cells, openings)

    s3 = geo["S3"]
    windows = [tuple(row[k] for k in ("i", "s", "j", "t", "n")) for row in s3["windows"]]
    background = [tuple(map(tuple, edge)) for edge in s3["fixed_background"]]
    edits = set(map(tuple, s3["edit_cells"]))
    repaired = window_edges(windows, edits)
    # Overlapping windows may list the same edge more than once.
    assert set(repaired) == {tuple(map(tuple, edge)) for edge in s3["retained_copy_equalities"]}
    p1 = partition(cells, openings + background + repaired)
    assert p1 == archive_labels(cells, s3["classes"])
    assert len(set(partition(cells, openings + background))) == 901

    assert archive["enumeration"] == "COMPLETE" and archive["minimum"] == 2
    repairs = [frozenset(map(tuple, branch)) for branch in archive["optimal_sets"]]
    assert len(repairs) == len(set(repairs)) == 940 and edits in repairs
    # Refine the running intersection by the class ID in each next repair.
    # A pair stays together exactly when it stayed together in every repair.
    intersection = [0] * len(cells)
    for holes in repairs:
        tick()
        assert len(holes) == 2
        branch = partition(cells, openings + background + window_edges(windows, holes))
        assert len(set(branch)) == 651
        first = {}
        intersection = [first.setdefault(pair, i)
                        for i, pair in enumerate(zip(intersection, branch, strict=True))]
    p2 = partition(cells, openings + core["tie_set"])
    assert p2 == intersection == archive_labels(cells, core["classes"])
    counts = dict(zip(TIERS, (len(set(p)) for p in (p0, p1, p2)), strict=True))
    assert counts == {"P0": 918, "P1": 651, "P2": 724}, counts
    assert geo["counts"]["S3"]["opening_classes"] == counts["P0"]
    assert geo["counts"]["S3"]["free_hidden_letter_classes"] == counts["P1"]
    assert core["free_classes"] == counts["P2"]
    return geo, cells, dict(zip(TIERS, (p0, p1, p2), strict=True)), dict(
        classes=counts, positions=len(cells), background_classes=901,
        background_extra_ties=17, copy_windows=len(windows), s3_repairs=len(repairs),
        selected_punctures=s3["edit_cells"], published_memberships_match=True,
        inputs=[pin(ROOT / p) for p in (GEOMETRY, REPAIRS, CORE)],
    )


def bits(indices):
    mask = 0
    for i in indices:
        mask |= 1 << i
    return mask


def members(mask):
    while mask:
        lowest = mask & -mask
        yield lowest.bit_length() - 1
        mask ^= lowest


def closure(labels, seeds):
    anchor_classes = {labels[i] for i in seeds}
    return {i for i, label in enumerate(labels) if label in anchor_classes}


def opening_profiles(geo):
    """Use one representative per exact shared string, across all named depths."""
    by_depth = {}
    for depth in DEPTHS:
        forks = [(a, b) for a, b, n in geo["opening_pairs"] if n == depth]
        first = min(forks)[0]
        group = {first}
        for a, b, n in geo["opening_pairs"]:
            if n >= depth and first in (a, b):
                group.update((a, b))
        # Deeper groups elsewhere share this many characters too, but a fork
        # at this exact depth identifies the requested named opening.
        assert all(a in group and b in group for a, b in forks)
        by_depth[depth] = [(first, depth)]
    return {"none": [], **{str(d): v for d, v in by_depth.items()},
            "all": [item for group in by_depth.values() for item in group]}


def seed_indices(shape, cells, p0):
    """Count whole texts literally and add only previously unset opening cells."""
    whole = set(shape["whole"])
    extra = tuple(shape["extra_prefix"]) if shape["extra_prefix"] else (-1, 0)
    seeds = {i for i, (body, t) in enumerate(cells)
             if body in whole or (body == extra[0] and t < extra[1])}
    reps = {p0[i] for i in seeds}
    index = {cell: i for i, cell in enumerate(cells)}
    for body, depth in shape["shared_openings"]:
        for t in range(depth):
            i = index[body, t]
            if p0[i] not in reps:
                seeds.add(i)
                reps.add(p0[i])
    return seeds


def reach(geo, cells, labels, tick, out):
    lengths = geo["lengths"]
    offsets = [sum(lengths[:b]) for b in range(9)]
    profiles = opening_profiles(geo)
    full = (1 << len(cells)) - 1
    position_masks = [((1 << length) - 1) << offset
                      for offset, length in zip(offsets, lengths, strict=True)]
    reps = {tier: bits(set(ids)) for tier, ids in labels.items()}
    component_masks, supports = {}, {}
    for tier, ids in labels.items():
        groups = defaultdict(int)
        bodies = defaultdict(set)
        for i, group in enumerate(ids):
            groups[group] |= 1 << i
            bodies[group].add(cells[i][0])
        component_masks[tier] = [groups[group] for group in ids]
        supports[tier] = [(bits(bodies[group]), mask.bit_count()) for group, mask in groups.items()]
    # Build all message prefix closures once. Whole messages reuse their final prefix.
    prefix = []
    for b, length in enumerate(lengths):
        row = [(0,) * len(TIERS)]
        for i in range(offsets[b], offsets[b] + length):
            row.append(tuple(old | component_masks[tier][i]
                             for old, tier in zip(row[-1], TIERS, strict=True)))
        prefix.append(row)
    openings = {}
    for name, spans in profiles.items():
        union = [0] * len(TIERS)
        for b, length in spans:
            for j, mask in enumerate(prefix[b][length]):
                union[j] |= mask
        openings[name] = union

    def scores(tier, cover):
        return dict(fixed=cover.bit_count(), free_classes=(reps[tier] & (full ^ cover)).bit_count())

    champions, distinct_champions = {}, {}
    best_by_size = {profile: {tier: {} for tier in TIERS} for profile in profiles}
    whole_rows = []
    for msgmask in range(1 << len(lengths)):
        tick()
        whole = tuple(members(msgmask))
        direct = sum(position_masks[b].bit_count() for b in whole)
        full_covers = [0] * len(TIERS)
        for b in whole:
            for j, cover in enumerate(prefix[b][-1]):
                full_covers[j] |= cover
        for profile, opening in openings.items():
            raw_cost = direct + (opening[0] & reps["P0"] & ~full_covers[0]).bit_count()
            for tier, cover, own in zip(TIERS, full_covers, opening, strict=True):
                item = dict(whole=whole, guessed=raw_cost, **scores(tier, cover | own))
                if whole and profile == "none":
                    chosen = [size for support, size in supports[tier] if support & msgmask]
                    assert item["fixed"] == sum(chosen)
                    assert item["free_classes"] == len(supports[tier]) - len(chosen)
                    whole_rows.append(dict(tier=tier, message_mask=msgmask, **item))
                previous = best_by_size[profile][tier].get(len(whole))
                rank = (-item["fixed"], raw_cost, whole)
                if previous is None or rank < (
                        -previous["fixed"], previous["guessed"], tuple(previous["whole"])):
                    best_by_size[profile][tier][len(whole)] = item

        choices = [(None, 0, full_covers)]
        for b in range(len(lengths)):
            if not msgmask & (1 << b):
                choices.extend((b, n, tuple(a | v for a, v in zip(full_covers, cover, strict=True)))
                               for n, cover in enumerate(prefix[b][1:-1], 1))
        for b, n, covers in choices:
            for profile, opening in openings.items():
                raw_cost = direct + n + (opening[0] & reps["P0"] & ~covers[0]).bit_count()
                distinct_cost = ((opening[0] | covers[0]) & reps["P0"]).bit_count()
                for tier, cover, own in zip(TIERS, covers, opening, strict=True):
                    fixed = (cover | own).bit_count()
                    if fixed < GOALS[0]:
                        continue
                    for goal in GOALS:
                        if goal > fixed:
                            break
                        modes = ("whole_only", "whole_plus_prefix") if b is None else ("whole_plus_prefix",)
                        for mode in modes:
                            key = tier, profile, mode, goal
                            for store, cost, alternate in ((champions, raw_cost, distinct_cost),
                                                           (distinct_champions, distinct_cost, raw_cost)):
                                rank = (cost, -fixed, alternate, n > 0, whole, b or 0, n)
                                if key not in store or rank < store[key][0]:
                                    store[key] = rank, dict(
                                        tier=tier, profile=profile, mode=mode, goal=goal,
                                        whole=whole, extra_prefix=[b, n] if b is not None else None,
                                        shared_openings=profiles[profile], guessed=raw_cost,
                                        distinct_opening_aware_guesses=distinct_cost,
                                        **scores(tier, cover | own))

    for rank, item in (*champions.values(), *distinct_champions.values()):
        seeds = seed_indices(item, cells, labels["P0"])
        assert len(seeds) == item["guessed"]
        assert len({labels["P0"][i] for i in seeds}) == item["distinct_opening_aware_guesses"]
        ids = labels[item["tier"]]
        assert len(closure(ids, seeds)) == item["fixed"]
        assert len(set(ids) - {ids[i] for i in seeds}) == item["free_classes"]

    longest = [max(n for a, b, n in geo["opening_pairs"] if i in (a, b))
               for i in range(len(lengths))]
    passages, passage_rows = {}, []
    for tier in TIERS:
        rows = []
        for b, length in enumerate(lengths):
            for start in range(length - 39):
                lo = offsets[b] + start
                cover = 0
                for i in range(lo, lo + 40):
                    cover |= component_masks[tier][i]
                item = dict(body=b, start=start, stop=start + 40, **scores(tier, cover))
                assert item["fixed"] == len(closure(labels[tier], range(lo, lo + 40)))
                rows.append(item)
                passage_rows.append(dict(tier=tier, **item))
        rank = lambda row: (-row["fixed"], row["body"], row["start"])
        passages[tier] = dict(any_start=min(rows, key=rank),
                              post_opening=min((r for r in rows if r["start"] >= longest[r["body"]]), key=rank))
    for name, rows in (("WHOLE_SUBSETS", whole_rows), ("PASSAGES", passage_rows)):
        with (out / f"{name}.csv").open("w", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
    return dict(
        body_order=geo["body_order"], lengths=lengths,
        subset_rows=len(whole_rows), passage_rows=len(passage_rows),
        best_by_size=best_by_size, passages=passages, shared_openings=profiles,
        targets=[value for _, value in sorted(champions.values(), key=lambda item: (
            item[1]["tier"], item[1]["profile"], item[1]["mode"], item[1]["goal"]))],
        distinct_cost_targets=[value for _, value in sorted(distinct_champions.values(), key=lambda item: (
            item[1]["tier"], item[1]["profile"], item[1]["mode"], item[1]["goal"]))],
    )
