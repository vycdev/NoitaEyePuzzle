"""Independent physical replay and literal finite checks for W6 prefix windows."""

from itertools import combinations, permutations
from random import Random

from p61851_checks import literal
from p61851_solver import Replay, order_of
from pf1855_checks import literal_matches
from pf1855_solver import Arcs
from pr1857_solver import menu
from wd1806_oracle import inverse


def move_menu(n):
    identity = tuple(range(n))
    yield identity
    for size in range(2, 7):
        for support in combinations(range(n), size):
            for target in permutations(support):
                if any(x == y for x, y in zip(support, target, strict=True)):
                    continue
                result = list(identity)
                for x, y in zip(support, target, strict=True):
                    result[x] = y
                yield tuple(result)


def matches(packet, reset, cuts, table):
    return all(literal_matches(text, glyph, reset, packet["sites"], table, cut)
               for text, glyph, cut in zip(packet["crib"], packet["ciphertext"], cuts, strict=True))


def unpack(arcs, n):
    group = Arcs(n, 6)
    for src, dst in arcs:
        group = group.extend(src, dst)
        assert group is not None
    return group


def finite_checks(stop, *, projected_first=False):
    rng = Random(18570001)
    results = []
    for n in range(6, 11):
        moves = tuple(move_menu(n))
        for case in range(8):
            size = 2 + case % 2
            hidden = list(range(1, size + 2))
            window = hidden[:size]
            reset = rng.sample(range(n), n)
            sites = [0, *rng.sample(range(n), len(hidden)), *range(n)]
            truth = {row: tuple(range(n)) for row in range(len(sites))}
            for row in hidden:
                truth[row] = rng.choice(moves)
            probes = {}
            texts = [[row, len(hidden) + 1] for row in window]
            for row in window:
                free = 4 if row == 1 and case < 4 else 3 if row == size and case == 5 else 1
                start = len(texts)
                texts.extend([row, len(hidden) + 1 + dst] for dst in range(1, n - free))
                probes[row] = [row - 1, *range(start, len(texts))]
            texts.append(window + [hidden[-1]] + window[::-1])
            if case >= 4:
                routes = [[rng.choice(window) for _ in range(2 * n)] for _ in range(2)]
                texts.extend([sorted(route) for route in routes] if projected_first else routes)
            cipher = [literal(t, reset, sites, truth) for t in texts]
            if case == 7:
                cipher[0][0] = (cipher[0][0] + 1) % n
            held = {row: list(move) for row, move in truth.items() if row not in hidden}
            packet = dict(n=n, a=len(sites), sites=sites, crib=texts, ciphertext=cipher,
                          moves=list(held.items()))
            assert order_of(texts, hidden)[:size] == window

            # Direct probes give each row's agreement with its solo messages.
            # The cross-message prefix still needs a literal Cartesian test.
            choices = [[move for move in moves
                        if all(literal_matches(texts[i], cipher[i], reset, sites,
                                               held | {row: move}, len(texts[i]))
                               for i in probes[row])]
                       for row in window]
            cuts = [next((i + 1 for i, x in enumerate(text) if x not in {*held, *window}), len(text))
                    for text in texts]
            expected = set()
            literal_keys = 0

            def completions(level, assigned):
                if level == size:
                    if matches(packet, reset, cuts, assigned):
                        yield assigned
                    return
                row = window[level]
                for move in choices[level]:
                    yield from completions(level + 1, assigned | {row: move})

            for table in completions(0, held):
                literal_keys += 1
                expected.add(table[window[0]])
            groups = []
            if projected_first:
                from pr1857_project_first import project_first

                state = project_first(packet, reset, hidden, size, stop, groups.append)
            else:
                state = menu(packet, reset, hidden, size, stop, groups.append, symbolic=case % 4 < 2)
            assert state["status"] == "EXACT_MENU" and state["count"] == len(expected)
            assert state["cuts"] == cuts
            actual = set()
            for record in groups:
                group = unpack(record["arcs"], n)
                later = [unpack(arcs, n) for arcs in record["joint_witness"]]
                representatives = {row: inverse(next(g.completions(lambda: None)))
                                   for row, g in zip(window[1:], later, strict=True)}
                count = 0
                for push in group.completions(lambda: None):
                    move = tuple(inverse(push))
                    assert move not in actual
                    assert matches(packet, reset, cuts, held | representatives | {window[0]: move})
                    count += 1
                    actual.add(move)
                assert count == record["count"]
            assert actual == expected, (n, case, state)
            results.append(dict(cards=n, window=size, case=case, literal_keys=literal_keys,
                                first_moves=len(expected), groups=state["groups"], nodes=state["nodes"]))

    assert sum(row["literal_keys"] > 1 for row in results) >= 4
    assert sum(row["first_moves"] > 1 for row in results) >= 4
    return dict(status="PASS", cases=results, seed=18570001,
                multi_key_cases=sum(row["literal_keys"] > 1 for row in results),
                multi_first_cases=sum(row["first_moves"] > 1 for row in results))


def planted_prefix(packet, reset, state, key):
    physical = Replay(packet, reset)
    for row in state["window"]:
        physical.set_row(row, key["T"][row])
    return not physical.check(state["cuts"])


def four_window_witnesses(inp, solution):
    from pr1857_solver import routes_for

    packet, q = inp["packet"], inp["q"]
    table = dict(solution)
    replay = Replay(packet, q)
    order = order_of(replay.crib, inp["unknown"])
    cuts = replay.cuts(order)
    prefixes = []
    for depth, row in enumerate(order):
        for size in range(2, min(3, len(order) - depth) + 1):
            window = order[depth:depth + size]
            cut = cuts[depth + size]
            active = routes_for(replay, window, cut, packet["a"])
            rows = dict(replay.pull) | {x: table[x] for x in window}
            assert matches(packet, q, cut, rows)
            pushes = [inverse(table[x]) for x in window]
            for path in active:
                src = path.start
                for i, hop in enumerate(path.letters):
                    dst = pushes[hop][src]
                    if i < len(path.transfers):
                        src = path.transfers[i][0][dst]
                assert dst == path.end
            prefixes.append(dict(window=window, messages=len(cut), reads=sum(cut), paths=len(active)))
        replay.set_row(row, table[row])
    return prefixes
