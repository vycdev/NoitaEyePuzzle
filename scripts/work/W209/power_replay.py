"""Rebuild fixed grid samples from explicit transition rows and exact forecasts."""

import bisect
import itertools
import json
import math
import time
from collections import Counter

import replay


Q = (1 / 82, .05, .125, .35)
ETA = (.65, 1)


def kernel(ordinary, arms, digits, q, eta):
    rows = {
        cur: [(83 + arms[cur], q), *((nxt, (1 - q) / 81) for nxt in ordinary if nxt != cur)]
        for cur in ordinary
    }
    for role, d in enumerate(digits):
        favored = [label for label in ordinary if replay.base5(label)[0] == d]
        rows[83 + role] = (
            [(label, eta / len(favored)) for label in favored]
            + [(label, (1 - eta) / len(ordinary)) for label in ordinary]
        )
    return rows


def equilibrium_by_iteration(rows):
    # Iterate the full latent transition matrix, independently of the
    # primary two-equation closed-form initializer.
    state = {label: 1 / len(rows) for label in rows}
    for count in range(1000):
        updated = dict.fromkeys(state, 0.0)
        for before, choices in rows.items():
            likelihood = state[before]
            for after, weight in choices:
                updated[after] += likelihood * weight
        if max(abs(updated[k] - state[k]) for k in state) < 1e-15:
            assert abs(sum(updated.values()) - 1) < 1e-13
            return updated, count + 1
        state = updated
    raise AssertionError("independent stationary vector did not converge")


def distribution(entries):
    labels, weights = zip(*entries)
    ends = list(itertools.accumulate(weights))
    assert abs(ends[-1] - 1) < 1e-13
    ends[-1] = 1.0
    return labels, ends


def step(cumulative, u):
    labels, ends = cumulative
    return labels[bisect.bisect_right(ends, u)]


def independent_path(tape, cumulative, transition):
    path = [step(cumulative, tape[0])]
    for u in tape[1:]:
        path.append(step(transition[path[-1]], u))
    return path


def audit_law(cell, case):
    saved = replay.load_json(replay.RAW / f"power_law_{cell}_{case}.json")
    glyph, dim = saved["target"]
    q, eta = Q[cell // 2], ETA[cell % 2]
    ordinary = [i for i in range(83) if i != glyph]
    actual_arms = {label: int(replay.base5(label)[dim] >= 2) for label in ordinary}
    observed = [[], []]
    max_iterations = 0
    kernels = 0
    for i, body in enumerate(saved["bodies"]):
        control_arms = body["switched_arms"]
        if control_arms:
            control_arms = {int(label): arm for label, arm in control_arms.items()}
            assert Counter(actual_arms.values()) == Counter(control_arms.values())
        else:
            assert i < 6
            control_arms = actual_arms
        for arm, (rule, name) in enumerate(((actual_arms, "stable"), (control_arms, "switched"))):
            transition = kernel(ordinary, rule, saved["digits"], q, eta)
            initial, iterations = equilibrium_by_iteration(transition)
            max_iterations = max(max_iterations, iterations)
            assert abs(initial[83] + initial[84] - q / (1 + q)) < 1e-13
            expected = independent_path(
                body["tape"], distribution(sorted(initial.items())),
                {label: distribution(choices) for label, choices in transition.items()},
            )
            assert expected == body[name]
            word = [glyph if x >= 83 else x for x in expected]
            assert all(a != b for a, b in zip(word, word[1:]))
            observed[arm].append(word)
            kernels += 1
    return observed, saved["target"], max_iterations, kernels


def expected_summary(journal, summary):
    for cell_key, record in summary["cells"].items():
        match = [row for row in journal if row["cell"] == int(cell_key)]
        assert len(match) == record["completed"]
        assert sorted(row["case"] for row in match) == list(range(len(match)))
        for arm in ("stable", "switched"):
            trials = [row[arm] for row in match]
            for name in ("target_train", "target_held", "target_eligible", "truth_chosen",
                         "tight_possible_for_target", "relaxed_possible_for_target", "tight_rep", "relaxed_rep"):
                assert sum(row[name] for row in trials) == record[arm][name]
            assert sum(item["hits"] is not None for item in trials) == record[arm]["scored_tails"]
            for rule in ("tight", "relaxed"):
                count = 0
                for item in trials:
                    hits = item["hits"]
                    assert (hits is not None) == item["relaxed_rep"] and item["tight_rep"] <= item["relaxed_rep"]
                    if hits is not None:
                        assert 0 <= hits <= 399
                        count += item[rule + "_rep"] and (1 + hits) / 400 <= .05
                band = wilson_roots(count, len(trials))
                assert count == record[arm][rule]["passed"]
                assert max(abs(x - y) for x, y in zip(band, record[arm][rule]["wilson95"])) < 1e-12


def wilson_roots(successes, n):
    z_sq = 1.959963984540054 ** 2
    rate = successes / n
    a = 1 + z_sq / n
    b = -2 * rate - z_sq / n
    c = rate ** 2
    delta = max(0, b ** 2 - 4 * a * c) ** .5
    return [(-b - delta) / (2 * a), (-b + delta) / (2 * a)]


def audit_scores(record, words, target, arm, walls):
    row = record["stable" if arm == 0 else "switched"]
    stem = f"power_audit_{record['cell']}_{record['case']}_{arm}"
    saved = replay.load_json(replay.RAW / f"{stem}.json")
    data = (replay.RAW / f"{stem}.bin").read_bytes()
    sites = replay.observations(words, walls)
    groups = replay.group_rows(sites)
    menu = replay.catalog(sites, groups)
    result = replay.replay_score(menu, [r[-1] for r in sites], detail=True)
    replay.verify_observed(saved["observed"], result, menu, sites)
    assert (result[0] == target) == row["truth_chosen"] and result[2] == row["tight_rep"]
    assert (tuple(target) in menu) == row["target_eligible"]
    assert sum(site[0] < 6 and site[3] == target[0] for site in sites) == row["target_train"]
    assert sum(site[0] >= 6 and site[3] == target[0] for site in sites) == row["target_held"]
    if result[0] is not None:
        held = result[3]["by_body"][6:]
        pooled = min(sum(sum(panel[arm]) for panel in held) for arm in range(2)) > 0
        relaxed = pooled and sum(v > 1 for v in result[3]["holds"]) >= 2
    else:
        relaxed = False
    assert relaxed == row["relaxed_rep"]
    if not relaxed:
        assert not data and not saved["references"] and row["hits"] is None
        return 0
    assert len(data) == 399 * len(sites)
    assert len(saved["references"]) == 399
    original = [row[-1] for row in sites]
    margins = {glyph: Counter(original[i] for i in group) for glyph, group in groups.items()}
    hits = 0
    for i, ref in enumerate(saved["references"]):
        trial = data[i * len(sites):(i + 1) * len(sites)]
        for glyph, group in groups.items():
            assert Counter(trial[index] for index in group) == margins[glyph]
        choice, ratio, replication, _ = replay.replay_score(menu, trial)
        assert choice == ref[0] and replication == ref[2]
        assert abs(replay.log_ratio(ratio) - ref[1]) < replay.EPS
        hits += ratio >= result[1]
    assert hits == row["hits"]
    return len(saved["references"])


def main():
    time_start = time.monotonic()
    count = vectors = max_iterations = exact_draws = 0
    for shard in range(2):
        path = replay.RAW / f"power_shard_{shard}.jsonl"
        journal = [json.loads(line) for line in path.read_text().splitlines()]
        summary = replay.load_json(replay.OUT / f"power_shard_{shard}.json")
        expected_summary(journal, summary)
        count += len(journal)
        for row in journal:
            if row["case"] % 64:
                continue
            words, target, iterations, checks = audit_law(row["cell"], row["case"])
            max_iterations = max(iterations, max_iterations)
            vectors += checks
            walls = replay.physical_geometry(words[0])
            exact_draws += sum(audit_scores(row, word, target, arm, walls) for arm, word in enumerate(words))
    receipt = {
        "pair_decisions": count, "independent_stationary_vectors_and_body_replays": vectors,
        "max_stationarity_iterations": max_iterations, "exact_shuffle_replays": exact_draws,
        "seconds": time.monotonic() - time_start,
    }
    (replay.OUT / "replay_power.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(receipt)


if __name__ == "__main__":
    main()
