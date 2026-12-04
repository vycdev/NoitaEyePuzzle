"""Complete N5 legal-key support census with a separate backwards replay."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations, product

from horizons import (
    backward_depth, backward_tables, bits, first_by_sites, graph_terminal, initial_mask,
    move_tables, physical_flags, site_distances,
)
from replay import physical_histograms, physical_terminal


def forward_horizon(initial, tables):
    """Advance whole live-support layers until exhaustion or a repeated layer."""
    layer = 1 << initial
    previous_layers = set()
    earliest = None
    depth = 0
    while layer and layer not in previous_layers:
        previous_layers.add(layer)
        following = 0
        for mask in bits(layer):
            for table in tables:
                target = table[mask]
                if target >= 0:
                    following |= 1 << target
                elif earliest is None:
                    earliest = depth + 1
        layer = following
        depth += 1
    return earliest, None if layer else depth - 1


def different_reader_paths(actions, readers, fork, lag):
    for depth in range(1, lag + 1):
        states = {}
        for word in product("012", repeat=depth):
            flags, delta = physical_flags(actions, readers, fork, "".join(word))
            if any(flags[:-1]):
                continue
            reader = readers[int(word[-1])]
            state = (tuple(delta), flags[-1])
            opposite = (tuple(delta), not flags[-1])
            other = states.get(opposite)
            if other:
                assert other["reader"] != reader
                return {
                    "lag": depth, "delta": delta, "paths": [other, {
                        "word": "".join(word), "reader": reader, "return": flags[-1],
                    }],
                }
            states.setdefault(state, {"word": "".join(word), "reader": reader, "return": flags[-1]})
    return None


def replay_representative(actions, readers, fork, lag, laws):
    actual, _ = physical_histograms(actions, readers, fork, laws)
    expected_zeros = list(range(lag + 1, 9))
    assert all(row["zero_risk_lags"] == expected_zeros for row in actual)
    # This enumerates every length-lag word and checks that every surviving
    # prefix ends in a return at this layer, even at lags beyond the fixed H.
    physical = physical_terminal(actions, readers, fork, {"zero_risk_lags": [lag + 1]})
    assert physical == graph_terminal(actions, readers, fork, lag)
    assert physical["classes"]
    return {
        "actions": actions, "fork": fork, "terminal": physical, "laws": actual,
        "different_reader_paths": different_reader_paths(actions, readers, fork, lag),
        "terminal_words_checked": 3**lag,
    }


def census(laws):
    n = 5
    readers = (0, 2, 4)
    forks = tuple(combinations(range(3), 2))
    pool = tuple(permutations(range(n)))
    banks = [tuple(action for action in pool if all(action[site] != reader for site in readers))
             for reader in readers]
    assert tuple(map(len, banks)) == (48, 48, 48)
    distribution = {"all": Counter(), "distinct_fork_actions": Counter()}
    examples = {}
    semantic = sha256()
    keys = 0
    for actions in product(*banks):
        keys += 1
        forward = move_tables(actions, readers)
        backward = backward_tables(actions, readers)
        distances = site_distances(actions, readers)
        for fork in forks:
            initial = initial_mask(actions, fork)
            first, depth = forward_horizon(initial, forward)
            assert (first, depth) == (first_by_sites(initial, distances), backward_depth(initial, backward, n))
            semantic.update(bytes((initial, first or 0, 255 if depth is None else depth)))
            last_return = None if depth is None else depth + 1
            key = f"{first or 'never'}/{last_return or 'unbounded'}"
            distribution["all"][key] += 1
            if actions[fork[0]] != actions[fork[1]]:
                distribution["distinct_fork_actions"][key] += 1
                if last_return is not None:
                    examples.setdefault(last_return, (actions, fork))

    assert keys == 110592 and sum(distribution["all"].values()) == 3 * keys
    return {
        "keys": keys, "forks_per_key": len(forks), "forward_backward_pairs": keys * len(forks),
        "first_last_distribution": distribution, "ordered_support_stream_sha256": semantic.hexdigest(),
        "representatives": {lag: replay_representative(actions, readers, fork, lag, laws)
                            for lag, (actions, fork) in sorted(examples.items())},
    }
