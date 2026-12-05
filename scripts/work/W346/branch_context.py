"""Localize the pooled trie excess under stronger published-context masks."""

from collections import Counter, defaultdict
from itertools import combinations
import json
from math import prod
from random import Random
from statistics import mean, median
from time import monotonic

from controls import (ATLAS_JSON, ATLAS_TABLE, CUT, PANELS, EulerReference, ProtectionReplay,
                      equality_kernel, load_atlas, load_corpus, protected_positions)
from pooled_assay import scoring, upper_rank
from run import EYE_DRAWS, EYE_SEEDS, OUT, hash_packet, store

SEED = 3462026121200
CLASSES = ("both_free", "registered_alignment", "both_protected", "overlap")


def published_reset_lengths():
    raw = json.loads(ATLAS_JSON.read_text())
    lengths = {row["id"]: (row["left"]["reset"]["length"], row["right"]["reset"]["length"])
               for row in raw["rows"]}
    replay = {}
    for line in ATLAS_TABLE.read_text().splitlines():
        cells = [field.strip() for field in line.strip("|").split("|")]
        if len(cells) == 9 and cells[0] in lengths and ") / " in cells[1]:
            replay[cells[0]] = tuple(map(int, cells[7].split("/")))
    assert replay == lengths and len(replay) == 18
    return lengths, replay


def replay_reset_flanks(bodies, atlas, lengths):
    checked = 0
    for pid, ((a, lo, hi), (b, lb, hb)) in atlas.items():
        left, right = lengths[pid]
        for x, y, width, reverse in ((lo, lb, left, True), (hi, hb, right, False)):
            available = min(x, y) if reverse else min(len(bodies[a]) - x, len(bodies[b]) - y)
            assert 0 <= width <= available
            if reverse:
                ax, bx = bodies[a][x - width:x], bodies[b][y - width:y]
            else:
                ax, bx = bodies[a][x:x + width], bodies[b][y:y + width]
            assert equality_kernel(ax) == equality_kernel(bx)
            if width < available:
                if reverse:
                    ax, bx = bodies[a][x - width - 1:x], bodies[b][y - width - 1:y]
                else:
                    ax, bx = bodies[a][x:x + width + 1], bodies[b][y:y + width + 1]
                assert equality_kernel(ax) != equality_kernel(bx)
            checked += 1
    return checked


def expand(bodies, atlas, widths):
    expanded = {}
    for pid, legs in atlas.items():
        left, right = widths[pid]
        expanded[pid] = tuple((p, max(0, lo - left - 1), min(len(bodies[p]), hi + right + 1))
                              for p, lo, hi in legs)
    return expanded


def registered_pairs(atlas):
    result = defaultdict(list)
    for pid, legs in atlas.items():
        left, right = sorted(legs)
        result[left[0], right[0]].append((pid, left[1], left[2], right[1], right[2]))
    return result


def classify(branches, masks, fixed_with_endpoints, registry):
    counts = Counter({category: 0 for category in CLASSES})
    fixed_next_count = 0
    by_pair = defaultdict(Counter)
    width_ranges = defaultdict(list)
    for label, (pooled_only, occurrences) in branches.items():
        if not pooled_only:
            continue
        depth = len(label)
        best = len(CLASSES)
        fixed_next = False
        for (a, lo, next_a), (b, hi, next_b) in combinations(occurrences, 2):
            if a == b or next_a == next_b:
                continue
            x, y = lo + CUT, hi + CUT
            left = set(range(x, x + depth))
            right = set(range(y, y + depth))
            pair = (a, b)
            ids = [pid for pid, ca, cb, da, db in registry[pair]
                   if x - ca == y - da and ca <= x and da <= y and x + depth <= cb and y + depth <= db]
            if ids:
                assert left <= masks[a] and right <= masks[b]
            if masks[a].isdisjoint(left) and masks[b].isdisjoint(right):
                case = 0
            elif ids:
                case = 1
            elif left <= masks[a] and right <= masks[b]:
                case = 2
            else:
                case = 3
            minimum_left = left if next_a < 0 else left | {x + depth}
            minimum_right = right if next_b < 0 else right | {y + depth}
            fixed_next |= minimum_left <= fixed_with_endpoints[a] and minimum_right <= fixed_with_endpoints[b]
            by_pair[f"{PANELS[a]}–{PANELS[b]}"][CLASSES[case]] += 1
            best = min(best, case)
        assert best < len(CLASSES)
        category = CLASSES[best]
        counts[category] += 1
        width_ranges[category].append(depth)
        fixed_next_count += fixed_next
    return {"counts": counts, "fixed_next": fixed_next_count, "pair_witnesses": by_pair,
            "width_ranges": {key: [min(v), max(v)] for key, v in width_ranges.items()}}


def strata_on_original(bodies, atlas, independently_parsed, observed, branches):
    then = monotonic()
    masks = protected_positions(bodies, atlas)
    check = ProtectionReplay(bodies, independently_parsed)
    fixed_cells = list(map(set, check.fixed))
    registry = registered_pairs(atlas)
    assert registry == registered_pairs(independently_parsed)
    actual = classify(branches, masks, fixed_cells, registry)
    assert sum(actual["counts"].values()) == observed
    reference = EulerReference(bodies, masks, support=True)
    rng = Random(EYE_SEEDS["atlas"])
    earlier = json.loads((OUT / "primary.json").read_text())["arms"]["atlas"]["hashes"]
    scores = json.loads((OUT / "pooled_eye.json").read_text())["arms"]["atlas"]["draws"]
    draws = []
    fixable = []
    for identity, expected in zip(earlier, scores):
        trial = reference.draw(rng)
        check.verify(trial)
        assert hash_packet(trial) == identity
        k, nodes = scoring(trial)
        assert k == expected
        strata = classify(nodes, masks, fixed_cells, registry)
        assert sum(strata["counts"].values()) == k
        draws.append(strata["counts"])
        fixable.append(strata["fixed_next"])
    averages = {c: mean(row[c] for row in draws) for c in CLASSES}
    return {"seconds": monotonic() - then, "observed": actual, "atlas_means": averages,
            "excess": {c: actual["counts"][c] - averages[c] for c in CLASSES},
            "atlas_fixed_next_mean": mean(fixable), "atlas_draw_counts": draws}


def expanded_null(bodies, augmented, independent, seed, observed):
    then = monotonic()
    masks = protected_positions(bodies, augmented)
    reference = EulerReference(bodies, masks, support=True)
    check = ProtectionReplay(bodies, independent)
    exact_support = prod(i["distinct_trails"] for row in reference.inventory for i in row["intervals"])
    rng = Random(seed)
    scores = []
    moved = []
    fixed_checks = 0
    for _ in range(EYE_DRAWS):
        trial = reference.draw(rng)
        fixed_checks += check.verify(trial)
        moved.append(sum(a != b for old, new in zip(bodies, trial) for a, b in zip(old, new)))
        scores.append(scoring(trial)[0])
    return {"seconds": monotonic() - then, "rank": upper_rank(observed, scores), "scores": scores,
            "median_move": median(moved), "identity_draws": moved.count(0), "support": exact_support,
            "constant_score": len(set(scores)) <= 1, "fixed_cell_checks": fixed_checks,
            "protected_by_panel": list(map(len, masks)), "inventory": reference.inventory}


def main():
    then = monotonic()
    bodies = load_corpus()
    atlas, independently_parsed = load_atlas()
    widths, widths_replay = published_reset_lengths()
    checks = replay_reset_flanks(bodies, atlas, widths)
    observed, branches = scoring(bodies)
    baseline = strata_on_original(bodies, atlas, independently_parsed, observed, branches)
    print("Follow-up H atlas excess", baseline["observed"]["counts"], baseline["excess"], flush=True)
    unit = {pid: (0, 0) for pid in atlas}
    menus = (("neighbors", unit, unit), ("reset_and_mismatch", widths, widths_replay))
    variants = {}
    for i, (name, sizes, sources) in enumerate(menus):
        variants[name] = expanded_null(bodies, expand(bodies, atlas, sizes),
                                       expand(bodies, independently_parsed, sources), SEED + i, observed)
        print("Follow-up H", name, variants[name]["rank"], flush=True)
    store(OUT / "branch_context.json", {"seconds": monotonic() - then, "observed": observed, "reset_flanks_checked": checks,
                                       "baseline": baseline, "expanded": variants}, compact=True)


if __name__ == "__main__":
    main()
