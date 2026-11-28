"""Exhaustively audit the joint lazy clauses on small Separator puzzle sheets."""

from itertools import combinations, pairwise, permutations
from random import Random

from pysat.solvers import Solver

from jx2032_model import encrypt, inverse, random_key, seed
from jx2032_v1 import BACKEND, Formula, checked_proposal


def toy_packet(n, readers, m, separated, label, control):
    rng = Random(seed(f"toy/{label}"))
    for _ in range(1000):
        key = random_key(rng, n, readers, m, separated)
        root = [rng.randrange(readers)] + [rng.randrange(readers-1)]
        a, b = rng.sample(range(readers), 2)
        text = [root+[token]+[rng.randrange(readers) for _ in range(length)]
                for token, length in ((a,4), (b,5))]
        if any((readers-1, readers-1) in pairwise(row) or
               max(len(word) for word in bytes(row).split(bytes([readers-1]))) > 4 for row in text):
            continue
        cipher = encrypt(text, **key)
        if any(x == y for row in cipher for x,y in pairwise(row)):
            continue
        if control:
            b, k = 1, len(cipher[1])-1
            options = sorted(set(range(n)) - {cipher[b][k], cipher[b][k-1]})
            cipher[b][k] = rng.choice(options)
        packet = dict(n=n, readers=readers, separated=separated, word_cap=4, ciphertext=cipher)
        if label % 3 == 0:
            packet["flags"] = [[int(x == readers-1) if j < 2 else -1 for j,x in enumerate(row)]
                               for row in text]
        if label % 7 == 0 and not control:
            packet["row"] = key["row"]
        return packet
    raise AssertionError("No toy sheet under the declared draw")


def complete_physical_keys(packet, widths, check):
    """Enumerate all canonical reset, move, and reader-bank combinations.

    Naming permutations that differ only on the 2–4 reader names have identical
    values on every SAT variable ever used in a learned clause.
    """
    n, a = packet["n"], packet["readers"]
    full = tuple(range(n))
    banks = []
    for extra in combinations(range(1,n), a-1):
        bank = {0, *extra}
        if packet["separated"] and any((p+1) % n in bank for p in bank):
            continue
        banks.append(sum(1 << p for p in bank))
    moves = []
    for width in widths:
        for support in combinations(full, width):
            for targets in permutations(support):
                if any(p == q for p,q in zip(support, targets)):
                    continue
                row = list(full)
                for p,q in zip(support, targets):
                    row[p] = q
                if "row" not in packet or row == packet["row"]:
                    moves.append(tuple(row))
    if "flags" not in packet:
        packet = packet | dict(flags=[[-1]*len(row) for row in packet["ciphertext"]])
    bodies = [tuple(zip(left,right,strict=True))
              for left,right in zip(packet["ciphertext"], packet["flags"], strict=True)]
    checked = 0
    for row in moves:
        check()
        available = [bank for bank in banks
                     if not packet["separated"] or not (bank >> row[-1]) & 1]
        pull = tuple((p+1) % n for p in row)
        push = inverse(row)
        if not available:
            continue
        for deck in permutations(full):
            checked += 1
            need, traces = 1, []
            for body in bodies:
                state, letters, prior_space = deck, 0, False
                trace = []
                for glyph, flag in body:
                    pos = state.index(glyph)
                    space = pos == 0
                    if (flag >= 0 and space != flag) or (space and prior_space):
                        break
                    letters = 0 if space else letters+1
                    if letters > packet["word_cap"]:
                        break
                    need |= 1 << pos
                    if need.bit_count() > a:
                        break
                    trace.append(pos)
                    prior_space = space
                    state = tuple(state[p] for p in pull) if space else state[1:]+state[:1]
                else:
                    traces.append(trace)
                    continue
                break
            if len(traces) == len(bodies):
                possible = [bank for bank in available if (need & bank) == need]
                if possible:
                    yield push, inverse(deck), traces, possible, checked
                    checked = 0
    yield None, None, None, [], checked


def audit(check):
    results = []
    # Small cases include disjoint/non-disjoint banks, spaces supplied/withheld,
    # moves supplied/withheld, and the union-size branch.
    for label, (n,a,m,separated) in enumerate(
            [(5,2,2,True), (5,3,2,False), (6,3,3,True), (6,4,3,False),
             (7,3,2,True), (7,4,2,False), (8,4,2,True), (8,4,2,False)]*2, start=20321):
        check()
        control = label % 4 == 0
        widths = (2,3) if n < 7 and label % 3 == 1 else (m,)
        packet = toy_packet(n,a,m,separated,label,control)
        with Solver(name=BACKEND) as solver:
            formula = Formula(solver, packet, widths)
            masks, canonical, orders, checked = {}, 0, 0, 0
            placements = []
            for push, reset, traces, banks, count in complete_physical_keys(packet,widths,check):
                checked += count
                if push is None:
                    continue
                positive = formula.projection(push, reset, traces)
                if len(placements) < 10:
                    found = [lit if bank & (1 << p) else -lit for p,lit in enumerate(formula.bank)
                             for bank in banks[:1]]
                    placements.append([*positive, *found])
                bit = 1 << canonical
                for var in positive:
                    masks[var] = masks.get(var, 0) | bit
                canonical += 1
                count_names = 1
                for i in range(2,a):
                    count_names *= i
                orders += len(banks)*count_names
            for projection in placements:
                assert solver.solve(assumptions=projection)
            universe = (1 << canonical)-1
            clauses_checked = proposals = physical_keys = 0
            lengths = set()
            while proposals < 64 and solver.solve():
                check()
                model = solver.get_model()
                push, reset, phases = formula.values(model)
                proposals += 1
                clauses = sorted(set(formula.links(push,reset,phases)))
                if not clauses:
                    assert checked_proposal(packet,push,reset)
                    assert canonical > 0
                    physical_keys += 1
                    block = {-formula.move[p][q] for p,q in enumerate(push)}
                    block.update(-row[p] for p,row in zip(reset,formula.reset,strict=True))
                    # Only this oracle continues after a checked key.
                    formula.add(sorted(block))
                for clause in clauses:
                    satisfy = 0
                    for lit in clause:
                        matched = masks.get(abs(lit),0)
                        satisfy |= matched if lit > 0 else (universe ^ matched)
                    assert satisfy == universe, (label, clause)
                    assert not any(model[abs(lit)-1] == lit for lit in clause), (label, clause)
                    formula.add(clause)
                    clauses_checked += 1
                    lengths.add(len(clause))
            assert clauses_checked, label
            results.append(dict(seed_label=label,n=n,readers=a,widths=widths,separated=separated,
                                control=control,reset_move_pairs=checked,legal_projections=canonical,
                                legal_named_keys=orders,initial_witnesses=len(placements),
                                learn_clauses=clauses_checked,clause_lengths=sorted(lengths),
                                proposals=proposals,coherent_proposals=physical_keys))
    return results
