"""Exhaust short shuffle spaces and replay the dual-equality null."""
from __future__ import annotations

from collections import Counter
from itertools import permutations, product
import json
from time import perf_counter

import numpy as np

from dual_equality import plan_row
from replay import PANELS, RESULTS, TOLERANCE, independent_layout, match_generator
from replay_extensions import (
    audit_scores, audited_histograms, checked_bulk, compare_dict, picked_stats,
    split_widths, views,
)


def exhaustive() -> dict:
    checked = Counter()
    for n in range(3, 8):
        for tape in product(range(3), repeat=n):
            if any(a == b for a, b in zip(tape, tape[1:])):
                continue
            for first in (False, True):
                up = [i for i in range(n) if i % 2 == int(first)]
                down = [i for i in range(n) if i % 2 != int(first)]
                order = up + down[::-1]
                observed = tuple(tape[a] == tape[b] for a, b in zip(order, order[1:]))

                def fits(word: list[int]) -> bool:
                    return all(a != b for a, b in zip(word, word[1:])) and all(
                        bool(word[a] == word[b]) == match
                        for a, b, match in zip(order, order[1:], observed))

                for locked in (set(), {0}, {1, n - 1}):
                    masked = [i in locked for i in range(n)]
                    open_sites = [[i for i in track if i not in locked] for track in (up, down)]
                    brute = set()
                    for left, right in product(*[
                            set(permutations([tape[i] for i in track])) for track in open_sites]):
                        word = list(tape)
                        for i, value in zip(open_sites[0] + open_sites[1], left + right):
                            word[i] = value
                        if fits(word):
                            brute.add(tuple(word))
                    decomposition = plan_row(list(tape), masked, first)
                    assert decomposition.order == order
                    assert decomposition.expected == observed
                    enumerated = Counter()
                    for state in decomposition.assignments:
                        options = [set(permutations(labels)) for labels in state.labels]
                        assert len(options[0]) * len(options[1]) == state.multiplicity
                        for left, right in product(*options):
                            word = list(state.fixed)
                            for i, value in zip(decomposition.singletons[0] + decomposition.singletons[1],
                                                left + right):
                                word[i] = value
                            if fits(word):
                                enumerated[tuple(word)] += 1
                    assert set(enumerated) == brute and set(enumerated.values()) == {1}
                    checked["short_fixtures"] += 1
                    checked["legal_words"] += len(brute)
                    checked["with_equal_edges"] += any(observed)
                    checked["with_multiple_assignments"] += len(decomposition.assignments) > 1
    return dict(checked)


def verify() -> None:
    start = perf_counter()
    fixtures = exhaustive()
    physical, glyphs = independent_layout()
    frame = views(physical, "common_successors")
    cuts = split_widths(physical)
    data = json.loads((RESULTS / "dual_equality.json").read_text())
    cache = checked_bulk(data)
    packets = cache["dual_equality_packets.npy"]
    measures = cache["dual_equality_scores.npy"]
    n_rescored = n_indicators = n_histograms = 0
    max_error = 0.
    totals = Counter()
    eye_equalities = {}
    eye = None
    for i, sample in enumerate(data["cases"]):
        arm = sample["arm"]
        is_eye = arm == "eye"
        j = 0 if is_eye else i + 1
        batch = packets[j]
        bodies = np.split(batch, cuts, axis=1)
        if is_eye:
            rank = {v: i for i, v in enumerate(glyphs)}
            assert all(data[0].tolist() == [rank[v] for v in panel.values]
                       for panel, data in zip(physical, bodies))
        else:
            match_generator(sample, physical, [b[0].tolist() for b in bodies], arm)
        n_histograms += audited_histograms(batch, physical, True)
        for label, panel, words in zip(PANELS, physical, bodies):
            sites = []
            for up, down in zip(panel.tracks[::2], panel.tracks[1::2], strict=True):
                walk = up + down[::-1]
                pairs = list(zip(walk, walk[1:]))
                first, second = zip(*pairs)
                same = words[:, first] == words[:, second]
                assert np.all(same == same[:1])
                n_indicators += int(same[1:].size)
                sites.extend([list(pair) for pair, equal in zip(pairs, same[0]) if equal])
            if is_eye:
                eye_equalities[label] = sites
        scores = audit_scores(batch, frame, cuts)
        n_rescored += len(batch)
        max_error = max(max_error, float(np.nanmax(np.abs(scores - measures[j]))))
        assert max_error < TOLERANCE
        verified = picked_stats(scores, frame)
        compare_dict(verified, sample["comparison"])
        if is_eye:
            eye = verified
            compare_dict(verified, data["eye"])
        else:
            candidate = verified["winner"]
            called = verified["hits"]["gap"] is not None and verified["hits"]["gap"] <= 9
            totals[arm, "calls"] += called
            totals[arm, "target_calls"] += called and candidate == sample["target"]
            totals[arm, "same_worst"] += candidate is not None
            totals[arm, "target_worst"] += candidate == sample["target"]
    for arm, scores in data["calibration"].items():
        for key, n in scores.items():
            assert totals[arm, key] == n
    if data["qualified"]:
        assert eye is not None and data["p"] == (1 + eye["hits"]["gap"]) / packets.shape[1]
    result = {"exhaustive": fixtures, "row_adjacency_indicators_checked": n_indicators,
              "histograms_checked": n_histograms, "max_score_delta": max_error,
              "packets_rescored": n_rescored, "eye_row_local_equalities": eye_equalities,
              "seconds": perf_counter() - start}
    text = json.dumps(result, sort_keys=True) + "\n"
    (RESULTS / "equality_replay.json").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    verify()
