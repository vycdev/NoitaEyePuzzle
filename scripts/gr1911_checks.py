"""Independent physical and exhaustive checks of the copy constraints."""

from itertools import combinations, permutations, product
from random import Random

from gr1911_exact import solve
from gr1911_model import (Key, advance_push, bijective_prefix, emitted_sites, encode, inverse,
                          key_draw, support)


def relative_check():
    count = mismatch_kept = mismatch_broke = quiet_kept = 0
    for n, width in ((4, 2), (5, 3), (6, 3), (7, 4)):
        for index in range(512):
            generator = Random(f"gr1911/v1/toy/{n}/{index}")
            key = key_draw(f"gr1911/v1/toy/{n}/{index}/key", index % (n + 1), n, width, n // 2)
            # Check two complementary assignments for each independently
            # generated arbitrary observed glyph packet.
            packet = [generator.choices(range(n), k=8) for _ in range(2)]
            starts = (generator.randrange(4), generator.randrange(4))
            for bits in (key.bits, tuple(1 - b for b in key.bits)):
                candidate = Key(key.reset, key.rows, bits, key.readers)
                positions = emitted_sites(packet, candidate)
                decks = []
                for body in packet:
                    deck = key.reset
                    history = []
                    for glyph in body:
                        history.append(deck)
                        shifted = deck[1:] + deck[:1]
                        residual = key.rows[bits[glyph]]
                        updated = [None] * n
                        for p, g in enumerate(shifted):
                            updated[residual[p]] = g
                        deck = tuple(updated)
                    decks.append(history)
                x, y = starts
                left, right = decks[0][x], decks[1][y]
                initial = {g: h for g, h in zip(left, right, strict=True)}
                arrows = [row[start:start + 5] for row, start in zip(packet, starts, strict=True)]
                observed = bijective_prefix(*arrows)
                assert 0 <= observed <= 5
                previous_mismatch = False
                for k, (g, h) in enumerate(zip(*arrows, strict=True)):
                    ref = right[left.index(g)]
                    assert (ref == h) == (positions[0][x+k] == positions[1][y+k])
                    assert ref == decks[1][y+k][decks[0][x+k].index(g)]
                    if previous_mismatch:
                        if ref == initial[g]:
                            mismatch_kept += 1
                        else:
                            mismatch_broke += 1
                    elif ref == initial[g]:
                        quiet_kept += 1
                    else:
                        raise AssertionError("Equal move histories changed the entrance chart")

                    # M at the next clock differs from M at this clock by
                    # P_B (U_b U_a^-1) P_B^-1, expressed in push notation.
                    a, b = bits[g], bits[h]
                    push_a, push_b = (advance_push(key.rows[v]) for v in (a, b))
                    back_b = inverse(push_b)
                    pulled = tuple(right[back_b[push_a[p]]] for p in range(n))
                    next_left = tuple(left[p] for p in inverse(push_a))
                    next_right = tuple(right[p] for p in back_b)
                    composed = {glyph: image for glyph, image in zip(left, pulled, strict=True)}
                    assert composed == dict(zip(next_left, next_right, strict=True))
                    distance = sum(i != j for i, j in zip(right, pulled, strict=True))
                    assert distance <= len(set(support(key.rows[a])) | set(support(key.rows[b])))
                    if a == b:
                        assert distance == 0
                    left, right = next_left, next_right
                    previous_mismatch |= a != b
                count += 1
    assert min(mismatch_kept, mismatch_broke, quiet_kept) > 0
    return dict(toy_wire_packets=count // 2, toy_packet_label_checks=count,
                mismatched_history_entrance_arrow_survived=mismatch_kept,
                mismatched_history_entrance_arrow_changed=mismatch_broke,
                matched_history_entrance_arrow_survived=quiet_kept)


def exhaustive_bits():
    """Compare the full admitted bit-set to a physical brute-force oracle."""
    bit_assignments = legal_assignments = 0
    packets_with_witness = 0
    for n, width in ((4, 2), (5, 3), (6, 3), (7, 4)):
        for index in range(512):
            seed = f"gr1911/v1/bit-census/{n}/{index}"
            generator = Random(seed)
            key = key_draw(seed, n // 2, n, width, n // 2)
            starts = (1, generator.choice((1, 2)))
            if index % 2:
                word = generator.choices(range(n // 2), k=4)
                letters = [generator.choices(range(n // 2), k=start) + word for start in starts]
                packet = encode(letters, key)
            else:
                packet = [generator.choices(range(n), k=start + 4) for start in starts]
            accepted = 0
            for bits in product((0, 1), repeat=n):
                traces = []
                for body in packet:
                    deck = list(key.reset)
                    sites = []
                    for glyph in body:
                        sites.append(deck.index(glyph))
                        old = deck[:]
                        residual = key.rows[bits[glyph]]
                        for pos, card in enumerate(old):
                            deck[residual[(pos - 1) % n]] = card
                    traces.append(sites)
                raw = (traces[0][starts[0]:] == traces[1][starts[1]:]
                       and all(site in key.readers for sites in traces for site in sites))
                predicted = emitted_sites(packet, Key(key.reset, key.rows, bits, key.readers))
                model = (predicted[0][starts[0]:] == predicted[1][starts[1]:]
                         and all(site in key.readers for sites in predicted for site in sites))
                assert predicted == traces and model == raw
                accepted += raw
                bit_assignments += 1
            assert not index % 2 or accepted
            legal_assignments += accepted
            packets_with_witness += bool(accepted)
    return dict(bit_census_packets=2048, bit_census_assignments=bit_assignments,
                bit_census_admitted_assignments=legal_assignments,
                bit_census_packets_with_witness=packets_with_witness)


def brute_catalog():
    """Enumerate physically generated two-body packets with every tiny legal key."""
    n = 4
    banks = [(0, 2), (1, 3)]
    residuals = []
    for i, j in combinations(range(n), 2):
        row = list(range(n))
        row[i], row[j] = j, i
        residuals.append(tuple(row))
    equal = [((0, 0), (1, 0)), ((0, 2), (1, 2)), ((0, 3), (1, 3))]
    forks = [((0, 1), (1, 1))]
    words = tuple((a0, a1, b1, a2, a3) for a0, a1, b1, a2, a3 in product(range(2), repeat=5)
                  if a1 != b1)
    packets = set()
    keys = 0
    for reset, rows, suffix, bank in product(permutations(range(n)),
                                            product(residuals, repeat=2),
                                            product(range(2), repeat=n - 1), banks):
        bits = (0, *suffix)
        # Independent physical table built by direct forward writes.
        transitions = tuple(advance_push(row) for row in rows)
        by_word = {}
        for word in product(range(2), repeat=4):
            deck = reset
            result = []
            for a in word:
                g = deck[bank[a]]
                result.append(g)
                next_deck = [None] * n
                for p, dest in enumerate(transitions[bits[g]]):
                    next_deck[dest] = deck[p]
                deck = next_deck
            by_word[word] = tuple(result)
        for a0, a1, b1, a2, a3 in words:
            packets.add((by_word[a0, a1, a2, a3], by_word[a0, b1, a2, a3]))
        keys += 1
    generator = Random("gr1911/v1/toy-existential")
    included = generator.sample(sorted(packets), 24)
    excluded = set()
    while len(excluded) < 24:
        first = tuple(generator.choices(range(n), k=4))
        second = (first[0], generator.choice([g for g in range(n) if g != first[1]]),
                  *generator.choices(range(n), k=2))
        if (first, second) not in packets:
            excluded.add((first, second))
    for status, cases in (("ACCEPTED", included), ("REFUTED", sorted(excluded))):
        for packet in cases:
            result = solve(packet, equal, forks, n=4, width=2, bank_size=2, seconds=3.)
            assert result["status"] == status, result
    return dict(exhaustive_keys=keys, exhaustively_attainable_packets=len(packets),
                solver_packets=48, solver_accepts=24, solver_refutations=24)
