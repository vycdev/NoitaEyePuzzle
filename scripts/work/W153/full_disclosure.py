"""Classify repair alternatives that survive a complete right window."""

import argparse
from time import perf_counter

from screen import ANSWERS, AUDIT, RESULTS, Problem, cpu_seconds, digest, dump, load, physical_replay
from sensitivity import RECOUNT, SENSITIVITY, STRESS, check_cpu, physical_certificate, remaining_cpu, run_engine


LEFT_CUTOFFS = (20, 24, 28, 32)
RECEIPT = RESULTS / "full_disclosure.json"


def chart_transport(original, alternative, q):
    transport = {}
    inverse = {}
    for source, target in zip(original, alternative):
        if transport.get(source, target) != target or inverse.get(target, source) != source:
            return None
        transport[source] = target
        inverse[target] = source
    transport.update(zip(sorted(set(range(q)) - transport.keys()),
                         sorted(set(range(q)) - inverse.keys())))
    return transport


def forward_action(actions, cutoff, slopes, selectors, q):
    pair = [0, 1]
    for action in actions[:cutoff]:
        pair = [slopes[action] * (x - selectors[action]) % q for x in pair]
    return pair


def classify(entry, actions, planted):
    q, slopes = entry["q"], entry["slopes"]
    selectors, resets = planted["selectors"], planted["resets"]
    left, right = planted["actions"]
    true_left = physical_replay(q, slopes, selectors, list(range(q)), left, resets[0])
    true_right = physical_replay(q, slopes, selectors, list(range(q)), right, resets[1])
    alternate_right = physical_replay(q, slopes, selectors, list(range(q)), actions, resets[1])
    swap = chart_transport(true_left + true_right, true_left + alternate_right, q)
    repaired_chart = None
    if swap is not None:
        repaired_chart = [swap[coordinate] for coordinate in planted["chart"]]
        for i, sequence in enumerate((left, actions)):
            replay = physical_replay(q, slopes, selectors, repaired_chart, sequence, resets[i])
            assert replay == planted["emissions"][i]
    edits = [[i, a, b] for i, (a, b) in enumerate(zip(right, actions)) if a != b]
    last = edits[-1][0] + 1
    same_position_map = (forward_action(right, last, slopes, selectors, q) ==
                         forward_action(actions, last, slopes, selectors, q))
    return {
        "edits": edits, "same_selectors_and_resets_chart_exists": repaired_chart is not None,
        "repaired_chart": repaired_chart,
        "same_position_map_after_last_edit": same_position_map,
        "changed_planted_key_coordinates": [i for i, (a, b) in enumerate(zip(true_right, alternate_right))
                                           if a != b],
    }


def expound():
    original_audit = load(AUDIT)
    prior = [RECOUNT, SENSITIVITY]
    allocation = RESULTS / "allocation.json"
    if allocation.exists():
        prior.append(allocation)
    budget = remaining_cpu(original_audit, *prior)
    first_cpu, first_wall = cpu_seconds(), perf_counter()
    sensitivity = load(SENSITIVITY)
    assert digest(STRESS) == sensitivity["bulk"]["sha256"]
    cases, answers = load(STRESS), load(ANSWERS)
    tasks, packets = [], []
    for case, row in cases.items():
        entry = row["entry"]
        if entry["q"] != 83:
            continue
        left, right = entry["windows"]
        assert right["seen"] == answers[case]["emissions"][1]
        baseline = {tuple(map(int, key)): fit for key, fit in row["fits"].items() if fit["counts"][-1]}
        for length in LEFT_CUTOFFS:
            revised = {**entry, "windows": [{**left, "seen": answers[case]["emissions"][0][:length]}, right]}
            tasks.append((case, length, revised, baseline))
            if length != 20:
                packets.append((revised, 5))
    computed = iter(list(run_engine(packets, budget, anchor=True)))
    rows = {length: {} for length in LEFT_CUTOFFS}
    checks = 0
    for case, length, entry, baseline in tasks:
        fits = baseline if length == 20 else next(computed)
        support = {actions for actions, fit in fits.items() if fit["counts"][-1]}
        assert support <= baseline.keys()
        observed = set()
        for actions in baseline:
            candidate = {**entry, "windows": [
                entry["windows"][0], {**entry["windows"][1], "actions": actions},
            ]}
            model = Problem(candidate, (0, 1))
            if model.parameters is not None and next(model.space.points(), None) is not None:
                observed.add(actions)
            checks += 1
        assert support == observed, (case, length)
        expected = tuple(answers[case]["actions"][1])
        assert expected in support
        for actions in support:
            assert physical_certificate(entry, actions, fits[actions]) == 32
        rows[length][case] = {
            "wrong_distances": sorted(sum(a != b for a, b in zip(expected, actions))
                                      for actions in support if actions != expected),
            "surviving_alternatives": [
                classify(entry, actions, answers[case]) for actions in sorted(support) if actions != expected
            ] if length == 32 else [],
        }
        check_cpu(first_cpu, budget)
    assert next(computed, None) is None
    dump(RECEIPT, {"rows": rows, "checks": checks, "cpu_seconds": check_cpu(first_cpu, budget),
                   "wall_seconds": perf_counter() - first_wall})


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    expound()
