"""Count and replay charts with identical per-triplet class profiles."""

from collections import Counter, defaultdict
from itertools import islice, permutations, product
from math import factorial, prod

from common import ANCHOR, LABELS, RESULTS, check_witness, cpu, load, reference, save, sha
from frontier import direct


def assignments(group, chart):
    return tuple(sorted(set(permutations(chart[g] for g in group))))


def main():
    start = cpu()
    packet, physical, _ = reference()
    accepted = load(RESULTS / "frontier.json")["accepted_upper"]
    path = RESULTS / accepted["path"]
    assert sha(path) == accepted["sha256"]
    witness = load(path)
    chart = {int(g): c for g, c in witness["chart"].items()}
    witness["chart"] = chart
    cutoff, phase = witness["cutoff"], witness["phase"]
    rows = direct(physical, phase, cutoff)
    occurrence = [Counter(triple) for row in rows.values() for _, triple in row]
    groups = defaultdict(list)
    for g in LABELS:
        if g != ANCHOR:
            groups[tuple(count[g] for count in occurrence)].append(g)
    unseen = groups.pop((0,) * len(occurrence), [])
    active_classes = {chart[g] for count in occurrence for g in count}
    assert active_classes == {0, 1, 2}
    variable_groups = []
    for group in groups.values():
        sizes = Counter(chart[g] for g in group)
        n = factorial(len(group)) // prod(factorial(k) for k in sizes.values())
        if n > 1:
            variable_groups.append((group, n))
    total = 3 ** len(unseen) * prod(n for _, n in variable_groups)
    choices = [assignments(group, chart) for group, _ in variable_groups]
    assert all(len(options) == n for options, (_, n) in zip(choices, variable_groups, strict=True))
    choices.extend([((0,), (1,), (2,))] * len(unseen))
    movable = [group for group, _ in variable_groups] + [[g] for g in unseen]
    count = 0
    for changes in islice(product(*choices), total if total <= 4096 else 128):
        changed = chart.copy()
        for glyphs, colors in zip(movable, changes, strict=True):
            changed.update(zip(glyphs, colors, strict=True))
        check_witness(packet, physical, phase, cutoff, {**witness, "chart": changed})
        count += 1
    assert count == (total if total <= 4096 else 128)
    result = {"phase": phase, "cutoff": cutoff, "witness_sha256": sha(path),
              "unseen_nonanchor_glyphs": unseen,
              "variable_equal_occurrence_groups": [{"glyphs": g, "arrangements": n}
                                                    for g, n in variable_groups],
              "distinct_certified_charts": total, "replayed": count, "cpu_seconds": cpu() - start}
    save(RESULTS / "witness_orbit.json", result)
    print(result, flush=True)


if __name__ == "__main__":
    main()
