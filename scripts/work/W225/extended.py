"""Late-first-event constructions and the N6 transposition-fork census."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations
from pathlib import Path
import resource
from time import process_time

from census import forward_horizon
from horizons import (
    backward_depth, backward_tables, first_by_sites, graph_terminal, horizon_certificate, initial_mask,
    move_tables, site_distances, verify_certificate,
)
from predict import compose, predict
from replay import destinations, move_decks, physical_histograms, validate_legal_key
from run import LAWS, NOTE, OUT, READERS, ROOT, digest, load, swap, write_new


FORK = (0, 1)


def protocol_fields():
    text = NOTE.read_text().split("## Follow-up 3", 1)[1].split("\n## Limits\n", 1)[0]
    dependencies = [Path(__file__).with_name(name) for name in (
        "extended.py", "census.py", "horizons.py", "predict.py", "replay.py", "run.py",
    )]
    dependencies += [OUT / name for name in ("FOLLOWUPS_FREEZE.json", "HORIZONS.json", "CENSUS_N5.json")]
    return {
        "protocol_sha256": sha256(text.encode()).hexdigest(),
        "files_sha256": {str(path.relative_to(ROOT)): digest(path) for path in dependencies},
        "cpu_seconds": {"late": 60, "transpositions": 420},
    }


def late_actions(n):
    outside = [i for i in range(n) if i not in READERS]
    first, second = outside[:2]
    moves = [list(range(n)) for _ in READERS]
    for action, images in zip(moves, ((first, 2, 4), (4, 0, first), (2, first, 0))):
        for site, image in zip(READERS, images):
            action[site] = image
    moves[0][first], moves[1][first] = 0, 2
    for site, following in zip(outside[1:-2], outside[2:-1]):
        moves[0][site] = following
    moves[0][outside[-2]] = second
    for site, following in zip(outside, outside[1:]):
        moves[2][site] = following
    moves[2][outside[-1]] = 4
    actions = tuple(map(tuple, moves))
    assert all(sorted(action) == list(range(n)) for action in actions)
    return actions


def late_first_panel():
    cases = {}
    for n in (7, 8, 9):
        actions = late_actions(n)
        validate_legal_key(actions, READERS)
        initial = initial_mask(actions, FORK)
        assert initial == 1 << (n - 1)
        distance = first_by_sites(initial, site_distances(actions, READERS))
        cert = horizon_certificate(initial, move_tables(actions, READERS))
        assert distance == len(cert["first_word"]) == n - 2
        assert cert["last_depth"] == backward_depth(initial, backward_tables(actions, READERS), n) is None
        verify_certificate(actions, READERS, FORK, cert)

        outcome, words = physical_histograms(actions, READERS, FORK, LAWS)
        assert outcome == predict(actions, READERS, FORK, LAWS)["laws"]
        for row in outcome:
            assert row["first"][:n - 3] == [0] * (n - 3) and row["first"][n - 3] > 0
            assert row["H_undefined"] == ["early_events"] and row["pooled"][3] > 0
            assert all(row["risk"])
        cases[n] = {"actions": actions, "laws": outcome, "certificate": cert, "full_words": words}
    return cases


def legal_row(action, reader):
    return all(action[site] != reader for site in READERS)


def transposition_orbits(n):
    outside = tuple(site for site in range(n) if site not in READERS)
    return sorted([
        *((pair, 1) for pair in combinations(READERS, 2)),
        *((tuple(sorted((site, outside[0]))), len(outside)) for site in READERS),
        (outside[:2], len(tuple(combinations(outside, 2)))),
    ])


def physical_extinction(actions, cap):
    """Follow every still-at-risk physical prefix and count its return children."""
    routing = destinations(actions)
    live = [(actions[0], actions[1])]
    live_counts = []
    event_counts = []
    for lag in range(1, cap + 1):
        following = []
        terminal = Counter()
        live_counts.append(len(live) * len(READERS))
        for left, right in live:
            for letter, site in enumerate(READERS):
                if left[site] == right[site]:
                    delta = tuple(left.index(card) for card in right)
                    terminal[delta, site] += 1
                else:
                    new_left, new_right = move_decks(left, right, routing[letter])
                    following.append((new_left, new_right))
        event_counts.append(sum(terminal.values()))
        if not following:
            return lag, terminal, live_counts, event_counts
        live = following
    raise AssertionError("physical live path exceeds the graph bound")


def verify_maximum(actions, lag, n):
    assert lag <= 3 * n - 5
    validate_legal_key(actions, READERS)
    actual, counts, risk, events = physical_extinction(actions, 3 * n - 5)
    assert actual == lag
    terminal = graph_terminal(actions, READERS, FORK, lag)
    expected = {(tuple(row["delta"]), row["reader"]): row["count"] for row in terminal["classes"]}
    assert counts == expected
    outcomes, paths = physical_histograms(actions, READERS, FORK, LAWS)
    assert outcomes == predict(actions, READERS, FORK, LAWS)["laws"]
    uniform = outcomes[0]
    for index, (risk_count, events_count) in enumerate(zip(risk[:8], events[:8])):
        scale = 3 ** (7 - index)
        assert uniform["risk"][index] == risk_count * scale
        assert uniform["first"][index] == events_count * scale
    return {
        "actions": actions, "last_lag": lag, "terminal": terminal, "laws": outcomes, "full_words": paths,
        "physical_prefix_risk": risk, "physical_prefix_events": events,
    }


def transposition_census():
    n = 6
    permutations6 = tuple(permutations(range(n)))
    bank_0 = [action for action in permutations6 if legal_row(action, READERS[0])]
    bank_2 = [action for action in permutations6 if legal_row(action, READERS[2])]
    assert len(bank_0) == len(bank_2) == 360
    summary = Counter()
    audited = Counter()
    maximum_lag = 0
    maximum_key = None
    for pair, multiplicity in transposition_orbits(n):
        transposition = swap(n, *pair)
        expected_mask = ((1 << n) - 1) ^ sum(1 << site for site in pair)
        for first in bank_0:
            second = compose(first, transposition)
            if not legal_row(second, READERS[1]):
                continue
            assert initial_mask((first, second), FORK) == expected_mask
            for third in bank_2:
                actions = (first, second, third)
                tables = move_tables(actions, READERS)
                backwards = backward_tables(actions, READERS)
                earliest, depth = forward_horizon(expected_mask, tables)
                assert earliest == first_by_sites(expected_mask, site_distances(actions, READERS))
                assert depth == backward_depth(expected_mask, backwards, n)
                lag = depth + 1 if depth is not None else None
                summary[f"{earliest or 'never'}/{lag or 'unbounded'}"] += multiplicity
                audited["canonical_keys"] += 1
                audited["labelled_keys"] += multiplicity
                if lag is not None and (lag > maximum_lag or (lag == maximum_lag and actions < maximum_key)):
                    maximum_lag, maximum_key = lag, actions

    all_pairs = tuple(combinations(range(n), 2))
    # Check orbit arithmetic by testing all labelled transpositions before U_2 is introduced.
    labelled_pairs = sum(legal_row(compose(first, swap(n, *pair)), READERS[1])
                         for first in bank_0 for pair in all_pairs)
    assert audited["labelled_keys"] == labelled_pairs * len(bank_2) == sum(summary.values())
    return {
        "counts": audited, "first_last_distribution": summary,
        "latest_return": verify_maximum(maximum_key, maximum_lag, n),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "late", "transpositions"))
    parser.add_argument("utc", help="UTC start from date -u")
    args = parser.parse_args()
    started = process_time()
    protocol = protocol_fields()
    freeze_path = OUT / "EXTENSION_FREEZE.json"
    if args.stage == "freeze":
        print("extension freeze", write_new(freeze_path.name, {"utc": args.utc, "protocol": protocol}), flush=True)
        return

    assert load(freeze_path)["protocol"] == protocol
    limit = protocol["cpu_seconds"][args.stage]
    resource.setrlimit(resource.RLIMIT_CPU, (limit, limit))
    result = late_first_panel() if args.stage == "late" else transposition_census()
    receipt = {"late": "LATE_FIRST.json", "transpositions": "CENSUS_N6_TRANSPOSITIONS.json"}[args.stage]
    data = {"data": result, "utc": args.utc, "cpu_seconds": process_time() - started,
            "freeze_sha256": digest(freeze_path)}
    print(args.stage, write_new(receipt, data), data["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
