"""Certify pair-state merging and persistence when both clear ranks are restricted."""

import hashlib
import time
from collections import defaultdict, deque
from dataclasses import asdict, replace

from dynamics import INVENTORY, PERIOD, SIZE, clock_updates, difference_table, rotated
from followup import CALIBRATION
from replay import Rotation
from trial import ALPHABET, NOTE, RESULTS, dated, write_json


ALPHABETS = {
    "A30": ALPHABET[:30],
    "A30_with_punctuation": ALPHABET[:30] + ".,?!:'-",
}


def allowed_moves(ranks, updates, differences):
    return {
        (phase, d): tuple(
            (p, differences[phase][d][p], (p - updates[phase][p]) % SIZE)
            for p in ranks if (p - d) % SIZE in ranks
        )
        for phase in range(PERIOD) for d in INVENTORY
    }


def validate_moves(setting, moves, ranks):
    checked = 0
    for keyword in ("MWYAESA", "ESAMWYA"):
        reference = Rotation(replace(setting, keyword=keyword), INVENTORY)
        positions = {glyph: idx for idx, glyph in enumerate(reference.initial_chart)}
        for phase, d in moves:
            for q in (0, 82):
                chart0 = rotated(reference, q)
                chart1 = rotated(reference, (q + d) % SIZE)
                literal = []
                for p in ranks:
                    emitted = chart0[p]
                    other_p = chart1.index(emitted)
                    if other_p not in ranks:
                        continue
                    next0, next1 = chart0.copy(), chart1.copy()
                    reference.advance(next0, phase, ALPHABET[p])
                    reference.advance(next1, phase, ALPHABET[other_p])
                    next_d = (positions[next1[0]] - positions[next0[0]]) % SIZE
                    literal.append((p, next_d, next0.index(emitted)))
                assert tuple(literal) == moves[phase, d]
                checked += len(ranks)
    return checked


def build_graph(ranks, updates, moves, no_double):
    graph, incoming = {}, defaultdict(set)
    previous_ranks = {
        phase: (-1,) + tuple(sorted({
            (p - updates[(phase - 1) % PERIOD][p]) % SIZE for p in ranks
        })) if no_double else (-1,)
        for phase in range(PERIOD)
    }
    for phase in range(PERIOD):
        next_phase = (phase + 1) % PERIOD
        for d in INVENTORY:
            for u in previous_ranks[phase]:
                start = (phase, d, u)
                targets = tuple(
                    (p, (next_phase, next_d, next_u if no_double else -1))
                    for p, next_d, next_u in moves[phase, d] if p != u
                )
                assert len(targets) + int(any(p == u for p, _, _ in moves[phase, d])) == len(moves[phase, d])
                graph[start] = targets
                for _, target in targets:
                    incoming[target].add(start)
    assert incoming.keys() <= graph.keys()
    return graph, incoming


def graph_certificates(graph, incoming):
    joined = {node: 0 for node in graph if node[1] == 0}
    frontier = deque(joined)
    while frontier:
        target = frontier.popleft()
        for start in incoming[target]:
            if start not in joined:
                joined[start] = joined[target] + 1
                frontier.append(start)

    distinct_successors = {
        node: {target for _, target in moves if target[1] != 0}
        for node, moves in graph.items() if node[1] != 0
    }
    remaining = {node: len(targets) for node, targets in distinct_successors.items()}
    bound = {node: 0 for node, degree in remaining.items() if degree == 0}
    frontier = deque(bound)
    while frontier:
        target = frontier.popleft()
        for start in incoming[target]:
            if start[1] != 0:
                remaining[start] -= 1
                if remaining[start] == 0:
                    bound[start] = 1 + max(bound[following] for following in distinct_successors[start])
                    frontier.append(start)
    indefinite = set(distinct_successors) - bound.keys()

    known = {node for node in graph if node[1] == 0}
    depth = 1
    while True:
        layer = {node for node, moves in graph.items() if node not in known
                 and any(target in known for _, target in moves)}
        if not layer:
            break
        assert all(joined[node] == depth for node in layer)
        known.update(layer)
        depth += 1
    assert known == joined.keys()

    live = set(distinct_successors)
    length = 0
    while True:
        reduced = {node for node, targets in distinct_successors.items() if targets & live}
        removed = live - reduced
        if not removed:
            break
        assert all(bound[node] == length for node in removed)
        live = reduced
        length += 1
    assert live == indefinite
    return joined, bound, indefinite


def witness_path(graph, start, length, continues):
    node = start
    path = []
    for remaining in range(length, 0, -1):
        p, target = next(
            (p, target) for p, target in graph[node] if continues(target, remaining)
        )
        path.append((p, target))
        node = target
    return path


def replay_witness(setting, start, path, ranks, no_double):
    assert start[2] == -1
    record = None
    for keyword in ("MWYAESA", "ESAMWYA"):
        reference = Rotation(replace(setting, keyword=keyword), INVENTORY)
        first, second = rotated(reference, 0), rotated(reference, start[1])
        first_text, second_text, word = [], [], []
        index = {glyph: slot for slot, glyph in enumerate(reference.initial_chart)}
        for t, (p, (phase, d, u)) in enumerate(path, start[0]):
            glyph = first[p]
            p_second = second.index(glyph)
            assert p in ranks and p_second in ranks
            assert not no_double or not word or word[-1] != glyph
            assert phase == (t + 1) % PERIOD
            word.append(glyph)
            first_text.append(ALPHABET[p])
            second_text.append(ALPHABET[p_second])
            reference.advance(first, t, ALPHABET[p])
            reference.advance(second, t, ALPHABET[p_second])
            assert d == (index[second[0]] - index[first[0]]) % SIZE
            assert u == (first.index(glyph) if no_double else -1)
        if record is None:
            record = {
                "start_phase": start[0], "start_difference": start[1],
                "glyphs": word, "first_text": "".join(first_text), "second_text": "".join(second_text),
            }
    return record


def run_arm(setting, ranks, updates, moves, no_double):
    graph, incoming = build_graph(ranks, updates, moves, no_double)
    joined, bound, indefinite = graph_certificates(graph, incoming)
    starts = [(phase, d, -1) for phase in range(PERIOD) for d in range(1, SIZE)]
    start = (0, 1, -1)
    shortest, long_path = None, None
    if start in joined:
        path = witness_path(graph, start, joined[start],
                            lambda state, remaining: joined.get(state) == remaining - 1)
        shortest = replay_witness(setting, start, path, ranks, no_double)
    candidates = [node for node in starts if node in indefinite or bound[node] >= 48]
    if candidates:
        chosen = start if start in candidates else candidates[0]
        path = witness_path(graph, chosen, 48, lambda state, remaining: (
            state[1] != 0 and (state in indefinite or bound[state] >= remaining - 1)
        ))
        long_path = replay_witness(setting, chosen, path, ranks, no_double)

    per_phase = []
    for phase in range(PERIOD):
        rows = [node for node in starts if node[0] == phase]
        per_phase.append({
            "merge": sum(node in joined for node in rows),
            "indefinite_unmerged": sum(node in indefinite for node in rows),
            "longest_finite_unmerged": max((bound[node] for node in rows if node in bound), default=None),
        })
    receipt = {
        "state_count": len(graph), "edge_count": sum(map(len, graph.values())),
        "per_phase": per_phase,
        "initial_unit_difference": {
            "merge_steps": joined.get(start),
            "indefinite_unmerged": start in indefinite, "max_finite_unmerged": bound.get(start),
        },
        "shortest_unit_merge": shortest, "witness_48_distinct": long_path,
    }
    return receipt, {node: joined[node] for node in starts if node in joined}, {
        node for node in starts if node in indefinite
    }


def main():
    start = dated()
    begin = time.perf_counter()
    protocol = NOTE.read_text().split("### Follow-up 4", 1)[1]
    protocol = protocol.split("### Follow-up 5", 1)[0].split("\n## Results\n", 1)[0].strip()
    menu = []
    for setting in CALIBRATION:
        _, updates = clock_updates(setting)
        differences = difference_table(updates)
        tests = {}
        for label, alphabet in ALPHABETS.items():
            ranks = tuple(sorted(ALPHABET.index(letter) for letter in alphabet))
            moves = allowed_moves(ranks, updates, differences)
            checks = validate_moves(setting, moves, ranks)
            unrestricted, unrestricted_merges, unrestricted_infinite = run_arm(
                setting, ranks, updates, moves, no_double=False
            )
            restricted, restricted_merges, restricted_infinite = run_arm(
                setting, ranks, updates, moves, no_double=True
            )
            assert restricted_infinite <= unrestricted_infinite
            assert restricted_merges.keys() <= unrestricted_merges.keys()
            assert all(unrestricted_merges[node] <= distance for node, distance in restricted_merges.items())
            if label == "A30":
                assert all(((d + 41) % 83 - 41) % 2 == 0 for _, d, _ in unrestricted_merges)
            tests[label] = {
                "alphabet": alphabet, "literal_transition_checks": checks,
                "adjacency_unrestricted": unrestricted, "no_double": restricted,
            }
        menu.append({"setting": asdict(setting), "alphabets": tests})
        print(f"Checked rank restrictions for {setting.clock}, sign {setting.sign:+d}.", flush=True)
    write_json(RESULTS / "support.json", {
        "command": "python3 -B scripts/work/W342/support.py",
        "protocol_sha256": hashlib.sha256(protocol.encode()).hexdigest(),
        "start_utc": start, "end_utc": dated(), "elapsed_seconds": time.perf_counter() - begin,
        "menu": menu,
    })


if __name__ == "__main__":
    main()
