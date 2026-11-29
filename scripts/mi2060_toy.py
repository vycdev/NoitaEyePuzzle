"""Check the first-space SAT relaxation and learned clauses by physical replay."""

from itertools import combinations, permutations
from random import Random

from pysat.solvers import Solver

from mi2060_infer import FirstSpace, SOLVER, inverse


def moves(n):
    for width in (2, 3):
        for support in combinations(range(n), width):
            for targets in permutations(support):
                if any(s == d for s, d in zip(support, targets, strict=True)):
                    continue
                push = list(range(n))
                for s, d in zip(support, targets, strict=True):
                    push[s] = d
                yield push


def physical_required(deck, rows, space, push, lookahead):
    n = len(deck)
    pull = inverse(push)
    bank = {space}
    for row in rows:
        state = deck
        spaces, first = 0, -1
        for t, glyph in enumerate(row):
            if lookahead is not None and first >= 0 and t > first + lookahead:
                break
            site = state.index(glyph)
            bank.add(site)
            state = state[1:] + state[:1]
            if site == space:
                spaces += 1
                if spaces == 1:
                    first = t
                if spaces == 2 and lookahead is not None:
                    break
                state = [state[p] for p in pull]
    return bank


def toy(n, h, seed):
    rng = Random(seed)
    space, lookahead, readers = rng.randrange(n), 2 + seed % 5, n // 3
    banks = [set(b) for b in combinations(range(n), readers) if space in b
             and all((p + 1) % n not in b for p in b)]
    bank = rng.choice(banks)
    push = rng.choice([p for p in moves(n) if p[(space - 1) % n] not in bank])
    reset = rng.sample(range(n), n)
    hidden = rng.sample(range(n), h)
    masked = [g if i not in hidden else -1 for i, g in enumerate(reset)]
    unfilled = set(reset[i] for i in hidden)
    shared = [rng.choice(sorted(bank)), space, rng.choice(sorted(bank))]
    rows = []
    for length in (11, 13, 12):
        state, body, prev = reset, [], -1
        plain = shared + [rng.choice(sorted(bank)) for _ in range(length - len(shared))]
        for site in plain:
            if prev == site == space:
                site = min(bank - {space})
            body.append(state[site])
            state = state[1:] + state[:1]
            if site == space:
                state = [state[p] for p in inverse(push)]
            prev = site
        rows.append(body)
    masks = [sum(1 << p for p in bank) for bank in banks]
    fills = []
    for order in permutations(sorted(unfilled)):
        deck = masked[:]
        for i, g in zip(hidden, order, strict=True):
            deck[i] = g
        fills.append(deck)

    model = FirstSpace(masked, rows, space, readers, 3, lookahead)
    truth_rows, tested, exact_ok, checked_fills = [], 0, 0, 0
    learned = set()
    with Solver(name=SOLVER, bootstrap_with=model.cnf.clauses) as sat:
        for proposal in moves(n):
            width_here = sum(i != d for i, d in enumerate(proposal))
            forced = [model.push[i][d] for i, d in enumerate(proposal)]
            forbidden = 1 << proposal[(space - 1) % n]
            relaxed, full = False, False
            for deck in fills:
                checked_fills += 1
                sites = physical_required(deck, rows, space, proposal, lookahead)
                sites_mask = sum(1 << p for p in sites)
                if any(not (m & forbidden) and m & sites_mask == sites_mask for m in masks):
                    relaxed = True
                    sites = physical_required(deck, rows, space, proposal, None)
                    sites_mask = sum(1 << p for p in sites)
                    full |= any(not (m & forbidden) and m & sites_mask == sites_mask for m in masks)
            assert sat.solve(assumptions=forced + model.width(width_here)) == relaxed, (n, h, proposal)
            assert not sat.solve(assumptions=forced + model.width(5 - width_here))
            exact_ok += relaxed
            tested += 1
            if full:
                truth_rows.append((proposal, forced))
            if relaxed:
                assert sat.solve(assumptions=forced)
                _, position, bank = model.unpack(sat.get_model())
                _, cuts, _ = model.score(proposal, position, bank)
                learned.update(cuts)
        assert any(row == push for row, _ in truth_rows)
        for cut in learned:
            sat.add_clause(cut)
        for row, forced in truth_rows:
            assert sat.solve(assumptions=forced), (n, h, row)
    return dict(cards=n, holes=h, lookahead=lookahead, moves=tested, physical_fills=checked_fills,
                first_space_consistent=exact_ok, full_consistent=len(truth_rows), cuts=len(learned))


def run():
    return [toy(n, h, seed) for seed, (n, h) in enumerate(
        ((13, 0), (13, 2), (13, 4), (14, 1), (14, 3), (15, 0), (15, 3),
         (16, 1), (16, 4), (17, 2), (17, 3)), start=1)]
