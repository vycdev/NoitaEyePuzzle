"""An independent finite first-return evaluator on marked-position switches."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import resource
from time import process_time

from bounds import inverse
from loops import probe_pair_word
from physical import READERS, forward_ranks, graph_from_decks, trace
from run import OUT, fixed_partner, freeze, key_order, payload, save


HEADER = "Follow-up 9 — Cross-check with a graph of switches between three marked positions"
LETTERS = {reader: letter for letter, reader in enumerate(READERS)}


def solve(root, moves):
    exits = tuple(move[reader] for reader, move in zip(READERS, moves))
    reached_switches = set()
    visiting = {}
    complete = {}

    def segment(config):
        previous, last, idle = config
        word = ""
        offers = []
        seen_pairs = {}
        while True:
            older = moves[last][exits[previous]]
            newest = exits[last]
            pair = (1 << older) | (1 << newest)
            if pair in seen_pairs:
                start = seen_pairs[pair]
                return offers, word, (word[:start], word[start:], pair)
            seen_pairs[pair] = len(word)
            idle_letter = LETTERS.get(idle)
            if idle_letter is not None:
                offers.append(((previous, last, idle_letter), word))
            older_letter = LETTERS.get(older)
            if older_letter is None:
                return offers, word, None
            word += str(older_letter)
            previous, last, idle = last, older_letter, moves[older_letter][idle]

    def compare_word(current, new):
        return new if len(new) > len(current) else current

    def expand(config, prefix, live):
        choices, stop, pair_cycle = segment(config)
        if pair_cycle is not None:
            before, loop, pair = pair_cycle
            return "", {"stem": prefix + live + before, "loop": loop, "pair": pair}
        best = live + stop
        for node, letters in choices:
            tail, recurrent = consume(node, prefix + live + letters)
            if recurrent is not None:
                return "", recurrent
            best = compare_word(best, live + letters + tail)
        return best, None

    def consume(node, prefix):
        if node in visiting:
            stem = visiting[node]
            return "", {"stem": stem, "loop": prefix[len(stem):], "pair": None}
        if node in complete:
            return complete[node], None
        visiting[node] = prefix
        reached_switches.add(node)
        previous, last, next_letter = node
        older = moves[last][exits[previous]]
        config = last, next_letter, moves[next_letter][older]
        best, recurrence = expand(config, prefix, str(next_letter))
        del visiting[node]
        if recurrence is None:
            complete[node] = best
        return best, recurrence

    best = ""
    for first in range(3):
        if READERS[first] not in root:
            continue
        best = compare_word(best, str(first))
        first_image = tuple(moves[first][site] for site in root)
        for last in range(3):
            if READERS[last] not in first_image:
                continue
            idle, = (site for site in first_image if site not in (exits[first], READERS[last]))
            live = f"{first}{last}"
            stop, recurrence = expand((first, last, moves[last][idle]), "", live)
            if recurrence is not None:
                return {"lag": 0, "switch_vertices": len(reached_switches), **recurrence}
            best = compare_word(best, stop)
    return {"lag": len(best) + 1, "switch_vertices": len(reached_switches), "longest_live": best}


def replay(root, actions, outcome):
    initial, graph = graph_from_decks(actions, cycle=root)
    lag, _, _, _ = forward_ranks(initial, graph)
    assert lag == outcome["lag"]
    assert 0 <= outcome["switch_vertices"] <= 27
    if lag:
        word = outcome["longest_live"]
        assert len(word) + 1 == lag
        trials = [trace(actions, word + str(letter)) for letter in range(3)]
        assert all([a == b for a, b in row["emissions"]] == [False] * (lag - 1) + [True] for row in trials)
    else:
        stem, loop = outcome["stem"], outcome["loop"]
        assert loop
        check = trace(actions, stem + 2 * loop)
        assert all(a != b for a, b in check["emissions"])
        pair = outcome["pair"]
        if pair is not None:
            assert check["supports"][len(stem)] & pair == pair
            states, _ = probe_pair_word(actions, pair, 2 * loop)
            assert states[0] == states[len(loop)] == states[-1]
        else:
            assert check["supports"][len(stem)] == check["supports"][len(stem + loop)] == check["supports"][-1]
        trials = [check]
    return {"cycle": root, "actions": actions, **outcome, "physical": trials}


def census(n):
    starts = payload(OUT / f"N{n}.json")["representatives"]
    inverted = {row: inverse(row) for row in permutations(range(n))}
    histograms = {}
    traces = {}
    largest_switch_count = 0
    for label, saved in sorted(starts.items()):
        root = tuple(map(int, label))
        rows0, rows2 = key_order(n, root)
        counts = Counter()
        selected = {}
        highest = 0
        for row0 in rows0:
            row1 = fixed_partner(row0, root)
            first, second = inverted[row0], inverted[row1]
            for row2 in rows2:
                result = solve(root, (first, second, inverted[row2]))
                lag = result["lag"]
                counts[str(lag)] += 1
                largest_switch_count = max(largest_switch_count, result["switch_vertices"])
                if lag > highest or not lag and "0" not in selected:
                    selected[str(lag)] = replay(root, (row0, row1, row2), result)
                    highest = max(highest, lag)
        assert counts == saved["lag_counts"]
        histograms[label] = counts
        traces[label] = {lag: row for lag, row in selected.items() if lag in ("0", str(highest))}
    return {"orbits": histograms, "selected": traces, "largest_explored_switch_set": largest_switch_count,
            "keys_checked": sum(sum(row.values()) for row in histograms.values())}


def later_witnesses():
    checked = {}
    for n in (7, 8):
        for label, cases in payload(OUT / f"N{n}.json")["witnesses"].items():
            for lag, row in cases.items():
                checked[f"N{n}:{label}:{lag}"] = (tuple(map(int, label)), row)
    for label, row in payload(OUT / "HIGH_N9.json")["maximum_certificates"].items():
        checked[f"N9:{label}"] = (tuple(map(int, label)), row)
    for n in (5, 6):
        for label, row in payload(OUT / f"LOOPS_N{n}.json")["results"]["witnesses"].items():
            checked[f"N{n}:{label}"] = (tuple(row["cycle"]), row)
    constructed = payload(OUT / "CONSTRUCT.json")["results"]
    for n, stages in constructed["sizes"].items():
        row = stages["witness"]
        checked[f"construct:{n}"] = (tuple(row["cycle"]), row)
    cycle, first, third = constructed["connected_extension"]["final_key"]
    cycle = tuple(cycle)
    undo = dict(zip(cycle, cycle[-1:] + cycle[:-1]))
    moves = first, tuple(undo.get(site, site) for site in first), third
    checked["connected:N48"] = cycle, {"actions": [inverse(row) for row in moves], "lag": 46}
    result = {}
    for key, (root, row) in checked.items():
        moves = tuple(inverse(action) for action in row["actions"])
        outcome = solve(root, moves)
        assert row["lag"] == outcome["lag"]
        result[key] = replay(root, row["actions"], outcome)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "N5", "N6", "larger"))
    parser.add_argument("utc")
    args = parser.parse_args()
    protocol = freeze(HEADER, 240)
    paths = [Path(__file__), Path(__file__).with_name("bounds.py"), Path(__file__).with_name("loops.py")]
    protocol["followup_code"] = {path.name: sha256(path.read_bytes()).hexdigest() for path in paths}
    if args.stage == "freeze":
        save("SWITCH_FREEZE.json", {"utc": args.utc, "protocol": protocol})
        return
    assert payload(OUT / "SWITCH_FREEZE.json")["protocol"] == protocol
    cap = {"N5": 15, "N6": 195, "larger": 30}[args.stage]
    resource.setrlimit(resource.RLIMIT_CPU, (cap, cap))
    start = process_time()
    result = later_witnesses() if args.stage == "larger" else census(int(args.stage[1:]))
    save(f"SWITCH_{args.stage.upper()}.json", {"utc_start": args.utc, "results": result,
                                              "cpu_seconds": process_time() - start})


if __name__ == "__main__":
    main()
