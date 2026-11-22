"""Guarded return clauses and synthetic novelty checks for the Eye puzzle."""

import argparse
from collections import Counter, defaultdict, deque
import ctypes
from dataclasses import asdict, dataclass
from itertools import combinations, permutations, product
import json
from pathlib import Path
import time


LENGTHS = range(2, 9)
Cell = tuple[int, int]
GlyphNode = tuple[Cell, int]


@dataclass(frozen=True, order=True)
class Tie:
    left: Cell
    right: Cell
    guard: str


@dataclass(frozen=True, order=True)
class Clause:
    terminal: tuple[Cell, Cell]
    guards: tuple[str, ...]
    relation: str
    starts: tuple[Cell, Cell]
    returns: tuple[bool, bool]
    paths: tuple[tuple[Tie, ...], ...]


def advance(cell, offset):
    return (cell[0], cell[1] + offset)


def glyph(messages, cell):
    return messages[cell[0]][cell[1]]


def terminal_relation(left_returns, right_returns):
    if left_returns and right_returns:
        return "eq"
    if left_returns or right_returns:
        return "ne"
    return None


def components(nodes, adjacency):
    labels = {}
    for start in nodes:
        if start in labels:
            continue
        labels[start] = start
        queue = deque([start])
        while queue:
            for target in adjacency.get(queue.popleft(), ()):
                if target not in labels:
                    labels[target] = start
                    queue.append(target)
    return labels


def cells_of(messages):
    return [(body, clock) for body, message in enumerate(messages) for clock in range(len(message))]


def tie_path(left, right, incident):
    previous = {left: None}
    queue = deque([left])
    while right not in previous:
        cell = queue.popleft()
        for target, tie in incident[cell]:
            if target not in previous:
                previous[target] = (cell, tie)
                queue.append(target)
    path = []
    while right != left:
        right, tie = previous[right]
        path.append(tie)
    return tuple(reversed(path))


def extract(messages, ties):
    """Group source-class words, retaining only original, active guard IDs."""
    cells = cells_of(messages)
    incident = defaultdict(list)
    for tie in sorted(ties):
        incident[tie.left].append((tie.right, tie))
        incident[tie.right].append((tie.left, tie))
    labels = components(cells, {cell: [target for target, _ in edges] for cell, edges in incident.items()})
    counts = Counter()
    unique = defaultdict(dict)
    for length in LENGTHS:
        words = defaultdict(list)
        for start in cells:
            if advance(start, length) in labels:
                signature = tuple(labels[advance(start, k)] for k in range(length))
                words[signature].append(start)
        for left, right in (pair for starts in words.values() for pair in combinations(starts, 2)):
            counts["eligible_word_pairs"] += 1
            terminal = (advance(left, length), advance(right, length))
            returns = (glyph(messages, left) == glyph(messages, terminal[0]),
                       glyph(messages, right) == glyph(messages, terminal[1]))
            relation = terminal_relation(*returns)
            if relation is None:
                counts["two_nonreturns_no_clause"] += 1
                continue
            paths = tuple(tie_path(advance(left, k), advance(right, k), incident) for k in range(length))
            guards = tuple(sorted({tie.guard for path in paths for tie in path}))
            clause = Clause(terminal, guards, relation, (left, right), returns, paths)
            # First proof per endpoint pair, guard and sign. Opposite signs under
            # one guard stay in one bucket as a scoped contradiction.
            unique[terminal, guards].setdefault(relation, clause)
            counts["raw_informative_word_pairs"] += 1
    counts["unique_terminal_pair_guard_buckets"] = len(unique)
    counts["opposed_sign_buckets"] = sum(len(signs) == 2 for signs in unique.values())
    return sorted(clause for signs in unique.values() for clause in signs.values()), dict(counts)


def replay_clause(clause, messages, active_ties):
    """Replay edge-by-edge, independently of grouping and BFS path selection."""
    length = len(clause.paths)
    assert length in LENGTHS
    assert tuple(advance(start, length) for start in clause.starts) == clause.terminal
    used_guards = set()
    for offset, path in enumerate(clause.paths):
        cursor, target = (advance(start, offset) for start in clause.starts)
        for edge in path:
            assert edge in active_ties and cursor in (edge.left, edge.right)
            cursor = edge.right if cursor == edge.left else edge.left
            used_guards.add(edge.guard)
        assert cursor == target
    assert tuple(sorted(used_guards)) == clause.guards
    returns = tuple(glyph(messages, start) == glyph(messages, end)
                    for start, end in zip(clause.starts, clause.terminal))
    assert returns == clause.returns and sum(returns) in (1, 2)
    assert clause.relation == ("eq" if sum(returns) == 2 else "ne")


def chart_baseline(messages, ties, n):
    """Flood-fill the 1267 mode-zero graph, with arrows through both boundaries."""
    cells = cells_of(messages)
    source = defaultdict(set)
    for tie in ties:
        source[tie.left].add(tie.right)
        source[tie.right].add(tie.left)
    labels = components(cells, source)

    # The charts associate an observed glyph and state with a common site.
    graph = defaultdict(set)

    def link(left, right):
        graph[left].add(right)
        graph[right].add(left)

    for body in range(1, len(messages)):
        for symbol in range(n):
            link(((0, 0), symbol), ((body, 0), symbol))
    for left, right in combinations(cells, 2):
        if labels[left] != labels[right]:
            continue
        if left[1] and right[1] and labels[advance(left, -1)] == labels[advance(right, -1)]:
            continue
        length = 0
        while advance(left, length) in labels and advance(right, length) in labels:
            if labels[advance(left, length)] != labels[advance(right, length)]:
                break
            length += 1
        for offset in range(length):
            pair = (glyph(messages, advance(left, offset)), glyph(messages, advance(right, offset)))
            for boundary in range(length + 1):
                link((advance(left, boundary), pair[0]), (advance(right, boundary), pair[1]))
    chart = components(graph, graph)
    return chart


def baseline_relation(chart, messages, terminal):
    observed = tuple((cell, glyph(messages, cell)) for cell in terminal)
    left, right = (chart.get(node, node) for node in observed)
    if left == right:
        return "eq", [observed[0], observed[1]]
    # A forced inequality can use either end. An unlinked observed node is a
    # singleton and still differs from another glyph at its own state.
    left_nodes = [node for node, label in chart.items() if label == left] + [observed[0]]
    right_nodes = [node for node, label in chart.items() if label == right] + [observed[1]]
    for a, b in product(sorted(set(left_nodes)), sorted(set(right_nodes))):
        if a[0] == b[0] and a[1] != b[1]:
            return "ne", [a, b]
    return None, []


def exhaustive_tiny(deadline):
    """All 3-card permutations, 2 letters, injective reads and length 2–8 words."""
    n = 3
    decks = list(permutations(range(n)))
    distinct_decks = [(i, j) for i, j in product(range(len(decks)), repeat=2) if i != j]
    counts = Counter()
    by_length = Counter()
    for readers in permutations(range(n), 2):
        for pulls in product(decks, repeat=2):
            assert uptime() < deadline
            pushes = [tuple(row.index(site) for site in range(n)) for row in pulls]
            for length in LENGTHS:
                for word in product(range(2), repeat=length):
                    # Analytical reference by composing pull maps on a terminal reader.
                    expected = []
                    for reader in readers:
                        site = reader
                        for letter in reversed(word):
                            site = pulls[letter][site]
                        expected.append(site == readers[word[0]])
                    # Independent physical playback by scattering each card to its
                    # destination on each clock, then comparing actual glyphs.
                    observed = []
                    for entrance in decks:
                        state = entrance
                        first = state[readers[word[0]]]
                        for letter in word:
                            next_state = [None] * n
                            for site, card in enumerate(state):
                                next_state[pushes[letter][site]] = card
                            state = next_state
                        returns = tuple(state[reader] == first for reader in readers)
                        assert returns == tuple(expected)
                        observed.append(returns)
                    for i, j in distinct_decks:
                        for a, b in product(range(2), repeat=2):
                            flags = (observed[i][a], observed[j][b])
                            relation = terminal_relation(*flags)
                            assert relation is None or (relation == "eq") == (a == b)
                            counts[relation or ("nonreturn_eq" if a == b else "nonreturn_ne")] += 1
                            counts["repeated_letter_comparisons"] += len(set(word)) < length
                            by_length[length] += 1
    return {"by_length": dict(by_length), "counts": dict(counts), "comparisons": sum(by_length.values()),
            "wrong_enabled": 0, "ordered_distinct_entrances_per_case": len(distinct_decks)}


def native_oracle(path):
    call = ctypes.CDLL(str(path.resolve())).ec1267_oracle
    pointer = ctypes.POINTER(ctypes.c_int)
    call.argtypes = [pointer, pointer, ctypes.c_int, ctypes.c_int, pointer, ctypes.c_int,
                     pointer, ctypes.c_int, pointer, ctypes.c_int]
    call.restype = ctypes.c_char_p

    def check(messages, ties, n):
        ids = {cell: i for i, cell in enumerate(cells_of(messages))}
        copy = [x for x in ties if x.guard.startswith("copy:")]
        fixed = [x for x in ties if x.guard.startswith("opening:")]

        def array(values):
            values = list(values)
            return (ctypes.c_int * len(values))(*values)

        def flatten(edges):
            return array(ids[cell] for tie in edges for cell in (tie.left, tie.right))

        assert len(copy) + len(fixed) == len(ties)
        return json.loads(call(array(g for message in messages for g in message), array(map(len, messages)),
                               len(messages), n, flatten(copy), len(copy), flatten(fixed), len(fixed),
                               array([1] * len(copy)), 0))

    return check


def sparse_fixture(native):
    n = 83
    readers = tuple(range(0, 81, 3))
    rows = [list(range(n)) for _ in readers]
    for letter in range(1, len(rows)):
        swaps = ((0, 1), (5, 7)) if letter == 1 else ((1, 2), (4, 5))
        for left, right in swaps:
            rows[letter][left], rows[letter][right] = right, left
    for letter, row in enumerate(rows):
        assert sorted(row) == list(range(n))
        assert sum(site != source for site, source in enumerate(row)) == (4 if letter else 0)
        assert all((row[reader] + 1) % n != readers[letter] for reader in readers)
    moves = [[(source + 1) % n for source in row] for row in rows]

    def encrypt(words):
        output = []
        for word in words:
            deck = list(range(n))
            emissions = []
            for letter in word:
                emissions.append(deck[readers[letter]])
                deck = [deck[source] for source in moves[letter]]
            output.append(emissions)
        return output

    ties = [Tie((0, 0), (1, 0), "opening:O0"), Tie((1, 0), (2, 2), "copy:C10"),
            Tie((1, 1), (2, 3), "copy:C10"), Tie((0, 1), (1, 1), "copy:C11")]
    terminal = ((0, 2), (2, 4))
    assert set(terminal).isdisjoint({cell for tie in ties for cell in (tie.left, tie.right)})
    retained = [tie for tie in ties if tie.guard != "copy:C10"]
    terminal_probe = Tie(*terminal, "copy:probe-terminal-equal")
    cases = []
    for name, third, expected, false_guard in [
        ("both_return", [2, 3, 1, 1, 0], "eq", False),
        ("left_only", [2, 3, 1, 1, 1], "ne", False),
        ("right_only", [2, 3, 1, 1, 0], "ne", False),
        ("false_guard", [2, 3, 1, 2, 0], "ne", True),
    ]:
        words = [[1, 1, int(name == "right_only")], [1, 1, 5], third]
        messages = encrypt(words)
        active = set(ties)
        false_ids = sorted({tie.guard for tie in active if glyph(words, tie.left) != glyph(words, tie.right)})
        assert false_ids == (["copy:C10"] if false_guard else [])
        clauses, counts = extract(messages, ties)
        for clause in clauses:
            replay_clause(clause, messages, active)
            if not false_guard:
                a, b = (glyph(words, cell) for cell in clause.terminal)
                assert (a == b) == (clause.relation == "eq")
        matches = [clause for clause in clauses if clause.terminal == terminal]
        assert len(matches) == 1 and matches[0].relation == expected
        clause = matches[0]
        assert set(clause.guards) == {"opening:O0", "copy:C10", "copy:C11"}
        before = chart_baseline(messages, ties, n)
        baseline, evidence = baseline_relation(before, messages, terminal)
        baseline_with_proof_guards, _ = baseline_relation(
            chart_baseline(messages, [tie for tie in ties if tie.guard in clause.guards], n), messages, terminal)
        assert (baseline, baseline_with_proof_guards) == (expected, expected)
        mode0 = native(messages, ties, n)
        assert mode0["close"]
        run = next(row for row in mode0["maps"] if (row["i"], row["s"], row["j"], row["t"], row["n"]) == (0, 0, 2, 2, 2))
        assert [messages[0][0], messages[2][2]] in run["arrows"]
        query = native(messages, [*ties, terminal_probe], n)
        assert query["close"] == (expected == "eq")
        if expected == "ne":
            assert any(len(ties) - 1 in support for support in query["cores"])
        after, _ = extract(messages, retained)
        assert all(result.terminal != terminal for result in after)
        retracted_relation, _ = baseline_relation(chart_baseline(messages, retained, n), messages, terminal)
        assert retracted_relation is None
        retracted_query = native(messages, [*retained, terminal_probe], n)
        assert retracted_query["close"]
        true_conclusion = (glyph(words, terminal[0]) == glyph(words, terminal[1])) == (expected == "eq")
        assert true_conclusion != false_guard
        cases.append({"case": name, "words": words, "glyphs": messages, "false_ids": false_ids,
                      "raw_counts": counts, "distinct_clauses": len(clauses),
                      "target_proof": asdict(clause), "true_conclusion": true_conclusion,
                      "baseline_relation": baseline, "baseline_glyph_nodes": evidence,
                      "native_mode_zero_run": run, "native_mode_zero_equality_probe_closed": query["close"],
                      "native_mode_zero_equality_probe_cores_copy_indices": query["cores"],
                      "after_retracting_C10": {"target_clauses": 0, "baseline_relation": retracted_relation,
                                               "native_equality_probe_closed": retracted_query["close"]}})
    return {"cards": n, "reader_count": len(readers), "nonidentity_rows_of_support_four": len(rows) - 1,
            "adjacent_no_double_row_reader_checks": len(readers) ** 2,
            "primitive_ties": [asdict(tie) for tie in ties], "query_only_tie": asdict(terminal_probe),
            "target_endpoints_outside_all_ties": True, "cases": cases,
            "qualified_novelty_witnesses": 0}


def uptime():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--oracle", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--deadline-uptime", type=float, required=True)
    args = parser.parse_args()
    before = uptime()
    cpu_before = time.process_time()
    assert before < args.deadline_uptime
    result = {"tiny": exhaustive_tiny(args.deadline_uptime), "sparse_fixture": sparse_fixture(native_oracle(args.oracle))}
    assert uptime() < args.deadline_uptime
    result.update(worker_awake_s=uptime() - before, worker_cpu_s=time.process_time() - cpu_before,
                  disposition="STOP_BASELINE_ENTAILS_EVERY_RETURN_CLAUSE")
    with args.output.open("x") as file:
        json.dump(result, file, indent=2, sort_keys=True)
        file.write("\n")


if __name__ == "__main__":
    main()
