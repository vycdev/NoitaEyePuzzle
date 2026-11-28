"""Compare the move model with independent finite deck and reader enumeration."""
from collections import defaultdict
from itertools import combinations, permutations, product
from random import Random
from time import process_time

from mw1977_model import MoveModel


def steps(n, row, move, spaces):
    deck = row[:]
    result = [deck]
    for flag in spaces:
        before = deck[1:] + deck[:1]
        deck = [before[x] for x in move] if flag else before
        result.append(deck)
    return result


def decks_for(n, width):
    for support in combinations(range(n), width):
        for targets in permutations(support):
            if all(a != b for a, b in zip(support, targets, strict=True)):
                row = list(range(n))
                for a, b in zip(support, targets, strict=True):
                    row[a] = b
                yield tuple(row)


def groups_for(windows):
    links = {}
    for i, s, j, t, size in windows:
        for d in range(size):
            a, b = (i, s + d), (j, t + d)
            linked = links.setdefault(a, {a}) | links.setdefault(b, {b})
            for cell in linked:
                links[cell] = linked
    return sorted(set(map(frozenset, links.values())), key=lambda group: (-len(group), sorted(group)))


def brute(packet, windows):
    n, width, readers = (packet[k] for k in ("n", "width", "readers"))
    groups = groups_for(windows)
    if not groups:
        return set(decks_for(n, width))
    banks = [(0, *other) for other in combinations(range(2, n - 1), readers - 1)
             if all(y - x > 1 for x, y in zip(other, other[1:]))]
    horizons = defaultdict(int)
    for group in groups:
        for m, t in group:
            horizons[m] = max(horizons[m], t + 1)
    free, masks = [], []
    used = {cell for group in groups for cell in group}
    for m, row in enumerate(packet["spaces"]):
        masks.append(list(row[:horizons[m]]))
        free.extend([(m, t)] for t, x in enumerate(masks[-1]) if x is None and (m, t) not in used)
    for group in groups:
        known = {masks[m][t] for m, t in group if masks[m][t] is not None}
        if len(known) == 2:
            return set()
        if known:
            for m, t in group:
                masks[m][t] = next(iter(known))
        else:
            free.append(sorted(group))
    schedules = []
    for bits in product((0, 1), repeat=len(free)):
        schedule = [row[:] for row in masks]
        for cells, bit in zip(free, bits, strict=True):
            for m, t in cells:
                schedule[m][t] = bit
        schedules.append(schedule)

    def fits_stack(stack, path, partial, inverse, depth=0):
        if depth == len(path):
            return True
        for option in path[depth]:
            added, occupied = {}, {}
            for (m, t, glyph), site in zip(stack[depth], option, strict=True):
                position = stack[-1][m][t][site]
                if (partial.get(glyph, added.get(glyph, position)) != position
                    or inverse.get(position, occupied.get(position, glyph)) != glyph):
                    break
                added[glyph] = position
                occupied[position] = glyph
            else:
                if fits_stack(stack, path, partial | added, inverse | occupied, depth + 1):
                    return True
        return False

    observations = [[(m, t, packet["ciphertext"][m][t]) for m, t in sorted(group)] for group in groups]
    result = set()
    for move in decks_for(n, width):
        for schedule in schedules:
            stack = observations + [[steps(n, list(range(n)), move, row) for row in schedule]]
            for bank in banks:
                path = [[(p,) * len(group) for p in bank
                         if (p == 0) == bool(schedule[group[0][0]][group[0][1]])]
                        for group in observations]
                if fits_stack(stack, path, {}, {}):
                    result.add(move)
                    break
            if move in result:
                break
    return result


def draw(seed, n, width):
    rng = Random(seed)
    windows = [(0, 0, 1, 1, 3), (0, 2, 1, 3, 3), (0, 4, 1, 4, 3)]
    plain = [[rng.randrange(3) for _ in range(7)] for _ in range(2)]
    for group in groups_for(windows):
        m, t = min(group)
        for j, s in group:
            plain[j][s] = plain[m][t]
    bank = [0, 2, 4]
    move = rng.choice(list(decks_for(n, width)))
    reset = rng.sample(range(n), n)
    spaces = [[int(a == 0) for a in row] for row in plain]
    cipher = [[deck[bank[a]] for deck, a in zip(steps(n, reset, move, mask), row)]
              for mask, row in zip(spaces, plain, strict=True)]
    return dict(n=n, width=width, readers=len(bank), ciphertext=cipher, spaces=spaces,
                windows=windows, soft=False), move


def exact(packet, replay):
    model = MoveModel(packet)
    found = []
    try:
        run = model.enumerate(process_time() + 90, 1000, replay, found.append)
    finally:
        model.solver.delete()
    assert run["status"] == "EXHAUSTED", run
    assert run["classes"] == len(found) == len({tuple(x["move"]) for x in found})
    return run, {tuple(x["move"]) for x in found}


def exercise(replay, binary, end, emit):
    from ft1578_runtime import awake
    from mw1977_diagnostic import KnownMove

    rows, renamings, soft_rows, native_checks = [], [], [], 0
    for i in range(24):
        assert awake() < end
        n, width = ((7, 2), (8, 3), (8, 4), (10, 3), (13, 2), (13, 3))[i % 6]
        packet, planted = draw(197700 + i, n, width)
        for withheld, count in product((False, True), (0, 1, 3)):
            test = packet | {"windows": packet["windows"][:count]}
            if withheld:
                test["spaces"] = [[None] * len(row) for row in packet["spaces"]]
            want = brute(test, test["windows"])
            run, got = exact(test, replay)
            assert want == got and planted in got, (i, withheld, count, len(want), run)
            if not withheld:
                fixed = KnownMove(binary, test)
                for move in decks_for(n, width):
                    checked = fixed.witness(move)
                    assert bool(checked) == (move in want), (i, count, move)
                    if checked:
                        replay.verify(test, checked)
                    native_checks += 1
            rows.append(dict(seed=197700 + i, n=n, width=width, withheld=withheld,
                             windows=count, classes=len(got)))
            if i < 8 and withheld and count == 3:
                naming = Random(197710 + i).sample(range(n), n)
                renamed = test | {"ciphertext": [[naming[x] for x in row] for row in test["ciphertext"]]}
                again, renamed_moves = exact(renamed, replay)
                assert got == renamed_moves, (i, run, again)
                renamings.append(dict(seed=197700 + i, classes=len(got)))
        if i < 8:
            # A true three-cell hint with a conflicting same-diagonal hint.
            test = packet | {"windows": [packet["windows"][0], (0, 0, 1, 2, 3)],
                             "soft": True}
            all_windows = test["windows"]
            for keep in range(len(all_windows), -1, -1):
                want = set().union(*(brute(test, allowed) for allowed in combinations(all_windows, keep)))
                if want:
                    break
            run, got = exact(test, replay)
            assert want == got and run["minimum_drops"] == len(all_windows) - keep
            soft_rows.append(dict(seed=197700 + i, classes=len(got), min_drop=run["minimum_drops"]))
        emit(dict(toys=i + 1, comparisons=rows, renamings=renamings, soft=soft_rows))
    return dict(toys=24, comparisons=rows, renamings=renamings, soft=soft_rows,
                independent_native_known_move_checks=native_checks)
