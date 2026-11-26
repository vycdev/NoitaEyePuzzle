"""Exhaustive tiny-deck checks independent of native domain propagation."""

from itertools import combinations, permutations, product
from random import Random

from ds1484_packets import encrypt
from sc1823_core import CAPPED, REFUTED, PrefixGraph, Prover, Scope, shrink


def possible(packet, options, guesses, cells, pins):
    # Split at withdrawn reads independently of the graph builder. A full
    # reset exists for a segment exactly when its partial naming is injective.
    n, sites = packet["n"], packet["sites"]
    identity = tuple(range(n))
    rows = [((guesses[x],) if x in pins else choices) for x, choices in enumerate(options)]
    for moves in product(*rows):
        reset_slots, reset_glyphs = {}, {}
        cell = 0
        consistent = True
        for crib, body in zip(packet["crib"], packet["ciphertext"], strict=True):
            state = identity
            slots, glyphs = reset_slots, reset_glyphs
            for letter, glyph in zip(crib, body, strict=True):
                keep = cell in cells
                cell += 1
                if not keep:
                    state, slots, glyphs = identity, {}, {}
                    continue
                slot = state[sites[letter]]
                if slots.get(slot, glyph) != glyph or glyphs.get(glyph, slot) != slot:
                    consistent = False
                    break
                slots[slot], glyphs[glyph] = glyph, slot
                state = tuple(state[(old + 1) % n] for old in moves[letter])
            if not consistent:
                break
        if consistent:
            return True
    return False


def subsets(values):
    for size in range(len(values) + 1):
        yield from map(frozenset, combinations(sorted(values), size))


def tiny_checks(library, end):
    rng = Random(18230027)
    records, checks = [], 0
    for index in range(24):
        n = 5 if index % 3 else 6
        a = 3 if n == 6 else 2
        sites = [2 * x for x in range(a)]
        identity = tuple(range(n))
        legal = [row for row in permutations(range(n)) if
                 sum(x != old for x, old in enumerate(row)) <= 4]
        options = [(identity,)] + [legal] * (a - 1)
        pins = frozenset(range(1, a))
        for _ in range(300):
            truth = [rng.choice(rows) for rows in options]
            plaintext = [[rng.randrange(a) for _ in range(4)] for _ in range(2)]
            reset = rng.sample(range(n), n)
            packet = dict(n=n, a=a, sites=sites, moves=[[0, identity]], names=[],
                          crib=plaintext, ciphertext=encrypt(plaintext, reset, truth, sites))
            wrong = rng.choice(sorted(pins))
            proposed = truth.copy()
            proposed[wrong] = rng.choice(legal)
            graph = PrefixGraph(packet, proposed)
            if proposed[wrong] != truth[wrong] and not possible(packet, options, proposed, graph.cells, pins):
                break
        else:
            raise AssertionError("could not inject an observable wrong move")
        native = Prover(library, graph, end)
        original = Scope(graph.cells, pins)
        status, core, deletions = shrink(native, original)
        assert status == REFUTED and CAPPED not in deletions.values()
        assert not possible(packet, options, proposed, core.cells, core.pins)
        for keep_cells in subsets(core.cells):
            for keep_pins in subsets(core.pins):
                if Scope(keep_cells, keep_pins) == core:
                    continue
                assert native(Scope(keep_cells, keep_pins)) != REFUTED
                assert possible(packet, options, proposed, keep_cells, keep_pins)
                checks += 1
        assert native(Scope(graph.cells, pins - {wrong})) != REFUTED
        smallest = None
        # Count the actual minimum size independently across all assumptions.
        assumptions = [(True, x) for x in sorted(graph.cells)] + [(False, x) for x in sorted(pins)]
        for size in range(1, len(core.cells) + len(core.pins) + 1):
            for chosen in combinations(assumptions, size):
                keep_cells = frozenset(x for cell, x in chosen if cell)
                keep_pins = frozenset(x for cell, x in chosen if not cell)
                if not possible(packet, options, proposed, keep_cells, keep_pins):
                    smallest = (keep_cells, keep_pins)
                    break
            if smallest is not None:
                break
        assert smallest is not None and wrong in smallest[1]
        records.append(dict(index=index, cards=n, planted_wrong_row=wrong, core_cells=sorted(core.cells),
                            core_pins=sorted(core.pins), smallest_cells=sorted(smallest[0]),
                            smallest_pins=sorted(smallest[1]), native_queries=dict(native.counts)))
    return dict(seed=18230027, decks=len(records), proper_subsets=checks,
                wrong_in_smallest=sum(x["planted_wrong_row"] in x["smallest_pins"] for x in records),
                returned_cardinality_minimum=sum(len(x["core_cells"]) + len(x["core_pins"]) ==
                                                 len(x["smallest_cells"]) + len(x["smallest_pins"])
                                                 for x in records), cases=records)


def tail_checks(library, end):
    rng = Random(18230042)
    n, sites = 5, [0, 2]
    identity = tuple(range(n))
    legal = [row for row in permutations(range(n)) if sum(x != old for x, old in enumerate(row)) <= 4]
    rejected = 0
    for index in range(40):
        moves = [identity, rng.choice(legal)]
        plaintext = [[rng.randrange(2) for _ in range(9)] for _ in range(2)]
        reset = rng.sample(range(n), n)
        actual = encrypt(plaintext, reset, moves, sites)
        cipher = [list(body) for body in actual]
        if index % 2:
            part = cipher[0][4:]
            rng.shuffle(part)
            cipher[0][4:] = part
        packet = dict(n=n, a=2, sites=sites, moves=[[0, identity]], names=[], ciphertext=cipher,
                      crib=[line[:4] + [None] * 5 for line in plaintext])
        graph = PrefixGraph(packet, moves)
        native = Prover(library, graph, end)
        verdict = native(Scope(graph.cells, frozenset({1})))
        feasible = False
        for q in permutations(range(n)):
            possible_q = True
            for known, body in zip(packet["crib"], cipher, strict=True):
                deck = q
                for letter, glyph in zip(known, body, strict=True):
                    reader = next((x for x, slot in enumerate(sites) if deck[slot] == glyph), None)
                    if reader is None or (letter is not None and reader != letter):
                        possible_q = False
                        break
                    deck = tuple(deck[(old + 1) % n] for old in moves[reader])
                if not possible_q:
                    break
            if possible_q:
                feasible = True
                break
        assert not feasible or verdict != REFUTED
        rejected += verdict == REFUTED
        if cipher == actual:
            assert feasible
            # Force detached runs that reach the suffix, exercising fresh local
            # states while the planted physical key is still a valid witness.
            kept = graph.cells - {rng.randrange(3), 4 + rng.randrange(3)}
            assert native(Scope(kept, frozenset({1}))) != REFUTED
    return dict(seed=18230042, exact_reset_censuses=40, native_refutations=rejected)
