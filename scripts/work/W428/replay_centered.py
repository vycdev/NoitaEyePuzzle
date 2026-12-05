"""Audit the prospective selector comparison and regenerated sparse cohort."""

import argparse
import hashlib
import json
import time
from collections import Counter
from fractions import Fraction

import replay
import replay_followups as independent
import screen


NAMES = ("raw", "centered", "balanced")


def pick(counts, compare):
    scores = tuple(zip(*(tuple(compare[g][r][row[r]] for r in range(3)) for g, row in enumerate(counts))))
    raw = max(range(3), key=counts[0].__getitem__)
    train = max(range(3), key=lambda r: scores[r][0])
    joint = max(range(3), key=lambda r: min(scores[r]))
    return (raw, counts[1][raw]), (train, scores[train][1]), (joint, min(scores[joint]))


def verify(graph, tags, receipt, seed, n, comparator):
    adj = replay.prepare_adj(graph, len(tags))
    assert receipt["seed"] == seed and receipt["draws"] == n
    obs = replay.count_agreements(adj, tags)
    assert list(obs) == receipt["counts"]
    target = pick(obs, comparator)
    for k, (role, test) in enumerate(target):
        expected = receipt["metrics"][NAMES[k]]
        assert role == expected["selected"]
        assert test == expected["score"] if k == 0 else test[1] == Fraction(expected["score"])
        chosen_positive = all(comparator[g][role][obs[g][role]][0] > 0 for g in range(2))
        assert (chosen_positive and Fraction(expected["tail_numerator"], n+1) <= Fraction(1, 20)) == expected["called"]

    exceed = [1] * 3
    frequencies = [Counter() for _ in NAMES]
    digest = hashlib.sha256()
    for assignment in independent.assignment_stream(tags, seed, n, None):
        trial = replay.count_agreements(adj, assignment)
        for k, (role, score) in enumerate(pick(trial, comparator)):
            exceed[k] += score >= target[k][1]
            frequencies[k][role] += 1
        digest.update(("%d,%d,%d,%d,%d,%d\n" % tuple(trial[0]+trial[1])).encode())
    assert digest.hexdigest() == receipt["all_draw_score_sha256"]
    for k, method in enumerate(NAMES):
        m = receipt["metrics"][method]
        assert exceed[k] == m["tail_numerator"]
        assert [frequencies[k][r] for r in range(3)] == m["role_frequencies"]
    return n


def run(utc):
    start = time.perf_counter()
    _, graph, _, _, tags, _, _ = replay.recover_graph()
    primary = json.loads((screen.RESULTS / "eye.json").read_bytes())
    replay.verify_moments(graph, tags, primary)
    comparator = independent.build_comparator(primary["moments"], graph)
    source = screen.RESULTS / "centered.json"
    rec = json.loads(source.read_bytes())
    draws = verify(graph, tags, rec["eye"], 42813001, 9999, comparator)
    summary = Counter()
    regenerated = 0
    detailed = []
    for i, case in enumerate(rec["cases"]):
        r = case["plant_role"]
        assert r == i % 3 and i == case["index"]
        for a in range(128):
            locked, pos, null = independent.regenerate(graph, tags, r, 16, 42820000 + 1000*i + a)
            if pos is not None:
                break
        if pos is None:
            assert "positive" not in case
            continue
        regenerated += 1
        assert case["attempts"] == a+1
        assert locked == case["locked"]
        assert pos == case["positive_naming"] and null == case["null_naming"]
        for arm, mapping, seed in (("positive", pos, 42871000), ("null", null, 42872000)):
            sample = case[arm]
            mapped = tuple(tuple((mapping[x], mapping[y]) for x, y in half) for half in graph)
            observed = replay.count_agreements(replay.prepare_adj(mapped, len(tags)), tags)
            assert list(observed) == sample["counts"]
            for method, (selected, _) in zip(NAMES, pick(observed, comparator)):
                metric = sample["metrics"][method]
                assert metric["selected"] == selected
                summary[method, arm, r] += metric["called"]
                if arm == "positive":
                    summary[method, "correct", r] += (selected == r)
            if i < 3 or i >= 45:
                draws += verify(mapped, tags, sample, seed+i, 3999, comparator)
        if i < 3 or i >= 45:
            detailed.append(i)
    assert regenerated == rec["eligible"]
    for name in NAMES:
        s = rec["summary"][name]
        for kind, field in (("positive", "positive_by_plant_role"), ("null", "null_by_plant_role"),
                            ("correct", "selected_plant_role")):
            assert [summary[name, kind, r] for r in range(3)] == s[field]
        assert s["qualified"] == (regenerated == 48 and sum(s["positive_by_plant_role"]) >= 36 and
                                  sum(s["null_by_plant_role"]) <= 3)
        assert s["all_roles_at_least_twelve"] == (min(s["positive_by_plant_role"]) >= 12)
    screen.write_receipt("replay_centered", {
        "utc_start": utc, "checked_draws": draws, "regenerated_twin_cases": regenerated,
        "detailed_twin_cases": detailed, "input_sha256": screen.sha(source),
    }, start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="timestamp from date -u")
    run(parser.parse_args().utc)
