"""Check whether the replayed opening split predicts agreement beyond one pair."""

from collections import Counter
import json
from random import Random
from time import perf_counter

import screen
from replay import clock_counts


SEED = 452011
EARLY = screen.WINDOW
LATE = range(48, 96)
PLANTED = screen.TRANSFER_CLOCKS + (51, 59, 67, 75, 83, 91)
REJOIN = (0, 1)


def from_header(bodies):
    for column in zip(*bodies):
        groups = Counter(column)
        if len(groups) > 1:
            break
    assert sorted(groups.values()) == [3, 6]
    return tuple(i for i, label in enumerate(column) if groups[label] == 3)


def same_coast_count(assignment, observed):
    return sum(screen.PANELS[i].startswith("E") for i in assignment) == sum(
        screen.PANELS[i].startswith("E") for i in observed)


def within(pair, assignment):
    a, b = pair
    return (a in assignment) == (b in assignment)


def delete_pair(score, hits, n):
    return screen.Score(score.within_hits - hits, score.within_n - n,
                        score.across_hits, score.across_n)


def deletion_scores(totals, scores, observed):
    minima = {}
    ineligible = set()
    observed_deletions = []
    for assignment, score in scores.items():
        deletions = []
        for pair, (hits, n) in zip(screen.PAIRS, totals):
            if within(pair, assignment):
                deletions.append((delete_pair(score, hits, n), pair))
        assert len(deletions) == 18
        if any(min(cell.within_n, cell.across_n) < 12 for cell, _ in deletions):
            ineligible.add(assignment)
            continue
        smallest = min(deletions, key=lambda deletion: deletion[0].contrast())
        minima[assignment] = smallest
        if assignment == observed:
            observed_deletions = [{"omitted_pair": screen.to_panels(pair), **cell.record()}
                                  for cell, pair in deletions]
    return minima, observed_deletions, ineligible


def independent_deletions(bodies, intervals, clocks, minima, ineligible):
    for assignment in screen.ASSIGNMENTS:
        direct = clock_counts(bodies, intervals, clocks, set(assignment))
        # Also recompute the minimum from all possible omissions by scanning the
        # directly exposed clock coordinates of each same-side pair.
        eligible = True
        deletions = []
        for i, j in screen.PAIRS:
            if (i in assignment) != (j in assignment):
                continue
            clocks_present = [t for t in clocks
                              if t < len(bodies[i]) and t < len(bodies[j])
                              and not any((lo <= t < hi) for p in (i, j) for lo, hi in intervals[p])]
            count = sum(bodies[i][t] == bodies[j][t] for t in clocks_present)
            omitted = screen.Score(direct[0] - count, direct[1] - len(clocks_present), direct[2], direct[3])
            eligible &= min(omitted.within_n, omitted.across_n) >= 12
            deletions.append((i, j, omitted))
        assert eligible == (assignment not in ineligible)
        if eligible:
            a, b, best = min(deletions, key=lambda deletion: deletion[2].contrast())
            assert (best, (a, b)) == minima[assignment]


def assess_window(rows, intervals, masks, clocks, observed, full):
    totals = screen.pair_counts(rows, masks, clocks)
    scores = screen.score_assignments(totals)
    minima, deletions, ineligible = deletion_scores(totals, scores, observed)
    if full:
        independent_deletions(rows, intervals, clocks, minima, ineligible)
        assert scores[observed] == clock_counts(rows, intervals, clocks, set(observed))
    if observed in ineligible:
        return {"window": (clocks.start, clocks.stop), "ordinary": screen.transfer_call(scores, observed),
                "pair_deleted": {"eligible": False, "flag": False}}
    minimum, pair = minima[observed]
    actual = minimum.contrast()
    ge = {a for a, (score, _) in minima.items() if score.contrast() >= actual}
    restricted = {a for a in scores if same_coast_count(a, observed)}
    assert len(restricted) == 40
    rank = len(ge | ineligible)
    restricted_rank = len((ge | ineligible) & restricted)
    details = {"window": (clocks.start, clocks.stop), "ordinary": screen.transfer_call(scores, observed),
               "pair_deleted": {"eligible": True, "omitted_pair": screen.to_panels(pair), "upper_rank_84": rank,
                                "upper_rank_40": restricted_rank, **minimum.record(),
                                "eligible_rank_84": len(ge), "eligible_rank_40": len(ge & restricted),
                                "flag": actual > 0 and rank <= 4 and restricted_rank <= 2}}
    if full:
        details["ineligible_assignments"] = [screen.to_panels(a) for a in sorted(ineligible)]
        details["actual_assignment_deletions"] = deletions
        details["all_assignment_minima"] = [
            {"minority": screen.to_panels(a), "omitted_pair": screen.to_panels(p), **s.record()}
            for a, (s, p) in minima.items()]
        details["pair_counts"] = [{"panels": screen.to_panels(p), "hits": h, "n": n}
                                  for p, (h, n) in zip(screen.PAIRS, totals)]
    return details


def assess(rows, intervals, masks, observed, full=False):
    early = assess_window(rows, intervals, masks, EARLY, observed, full)
    late = assess_window(rows, intervals, masks, LATE, observed, full)
    return {"early": early, "late": late,
            "joint_pass": early["ordinary"]["flag"] and early["pair_deleted"]["flag"] and late["pair_deleted"]["flag"]}


def field_only(rng, templates, minority):
    rows = []
    distinct_successors = set()
    for i, template in enumerate(templates):
        row = list(template[:EARLY.start])
        if i in minority:
            digit = screen.available_label(rng, distinct_successors | {row[-1]})
            distinct_successors.add(digit)
        else:
            digit = screen.available_label(rng, {row[-1]})
        row.append(digit)
        while len(row) < len(template):
            digit = rng.randrange(82)
            row.append(digit + (digit >= row[-1]))
        rows.append(row)
    return rows


def rejoin(rng, field, groups):
    rows = [row.copy() for row in field]
    for clock in PLANTED:
        taken = set()
        for group in groups:
            forbidden = {field[i][t] for i in group for t in (clock - 1, clock + 1)} | taken
            label = screen.available_label(rng, forbidden)
            taken.add(label)
            for i in group:
                rows[i][clock] = label
    return rows


def compact(details):
    return {"joint_pass": details["joint_pass"],
            "ordinary_early": details["early"]["ordinary"],
            "pair_deleted_early": details["early"]["pair_deleted"],
            "pair_deleted_late": details["late"]["pair_deleted"]}


def compare_controls(templates, intervals, masks, minority):
    rng = Random(SEED)
    groups = (minority, tuple(i for i in range(len(templates)) if i not in minority))
    details = {"field_only": [], "persistent": [], "single_pair": []}
    starts = [row[:EARLY.start] for row in templates]
    for iteration in range(screen.PACKETS):
        field = field_only(rng, templates, minority)
        persistent = rejoin(rng, field, groups)
        pair = rejoin(rng, field, (REJOIN,))
        for arm, rows in zip(details, (field, persistent, pair)):
            assert [tuple(row[:EARLY.start]) for row in rows] == starts
            assert [len(row) for row in rows] == [len(row) for row in templates]
            assert all(all(a != b for a, b in screen.pairwise(row)) for row in rows)
            assert len({rows[i][EARLY.start] for i in minority}) == 3
            record = assess(rows, intervals, masks, minority, full=iteration < 8)
            details[arm].append(compact(record))
    joint = {arm: sum(draw["joint_pass"] for draw in draws) for arm, draws in details.items()}
    simple = {arm: sum(draw["ordinary_early"]["flag"] for draw in draws) for arm, draws in details.items()}
    return {"seed": SEED, "n_each": screen.PACKETS, "planted_clocks": PLANTED,
            "joint_flags": joint, "ordinary_early_flags": simple,
            "pass": joint["field_only"] <= 32 and joint["persistent"] >= 230 and joint["single_pair"] <= 32,
            "independently_replayed_assignments_across_windows": 8 * 3 * 2 * len(screen.ASSIGNMENTS),
            "draws": details}


def main():
    start = perf_counter()
    bodies, _ = screen.verified_bodies()
    intervals, masks = screen.atlas_mask(bodies)
    minority = from_header(bodies)
    assert screen.to_panels(minority) == ("E1", "W1", "E2")
    synthetic = compare_controls(bodies, intervals, masks, minority)
    target = assess(bodies, intervals, masks, minority, full=True)
    target["minority"] = screen.to_panels(minority)
    target["controls_pass"] = synthetic["pass"]
    target["independently_replayed_assignments_across_windows"] = 2 * len(screen.ASSIGNMENTS)
    target["seconds"] = perf_counter() - start
    screen.save("verified_split.json", target)
    screen.save("verified_split_controls.json", synthetic, indent=None)
    print(json.dumps({"target": compact(target), "joint_controls": synthetic["joint_flags"],
                      "ordinary_early_controls": synthetic["ordinary_early_flags"],
                      "elapsed_seconds": target["seconds"]}, indent=2))


if __name__ == "__main__":
    main()
