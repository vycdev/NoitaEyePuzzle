"""Count legal completions that retain particular assignments of separator arcs."""
from itertools import chain, permutations
from math import comb, factorial
from random import Random
from time import process_time

from audit import apply_key, shape_legal


def arcs_read(text, slots, move, n):
    touched = set()
    space = len(slots) - 1
    for body in text:
        for at, token in enumerate(body):
            place = slots[token]
            for previous in reversed(body[:at]):
                if previous == space:
                    touched.add(place)
                    place = move[place]
                place = (place+1) % n
    return {d:move[d] for d in touched}


def avoids_diagonal(moving, diagonal):
    return sum((-1)**j * comb(diagonal, j) * factorial(moving-j) for j in range(diagonal+1))


def count_completions(n, sites, fixed, width):
    leftover_dst = set(range(n)) - fixed.keys()
    leftover_src = set(range(n)) - set(fixed.values())
    common = leftover_dst & leftover_src
    must_move = leftover_dst - leftover_src
    selected = width - sum(d != s for d, s in fixed.items()) - len(must_move)
    if not 0 <= selected <= len(common):
        return 0
    forbidden = (sites[-1]-1) % n
    bank = set(sites)
    assert forbidden not in bank
    assert all(fixed.get(d) != forbidden for d in bank)
    m = selected + len(must_move)
    take_bad_options = range(2) if forbidden in common else (0,)
    total = 0
    for take_bad in take_bad_options:
        # Partition selectable common coordinates by whether they are in the read bank.
        common_bank = len(common & bank)
        common_other = len(common - bank - {forbidden})
        for take_bank in range(min(common_bank, selected-take_bad)+1):
            take_other = selected - take_bank - take_bad
            if not 0 <= take_other <= common_other:
                continue
            ways = comb(common_bank, take_bank) * comb(common_other, take_other)
            if forbidden not in leftover_src or (forbidden in common and not take_bad):
                total += ways * avoids_diagonal(m, selected)
                continue
            # Assign the exceptional source first. A destination cannot lie in the
            # bank, and its own diagonal is excluded when that destination is common.
            required = len(must_move - bank)
            remaining_diagonals = selected - take_bad
            if required:
                total += ways * required * avoids_diagonal(m - 1, remaining_diagonals)
            if take_other:
                total += ways * take_other * avoids_diagonal(m - 1, remaining_diagonals - 1)
    return total


def check_small():
    rng = Random(39370261205)
    checked = 0
    for n, sites in ((5,[2,0]),(7,[2,4,0]),(7,[4,2])):
        legal = [move for move in permutations(range(n)) if shape_legal(n, move, sites, range(1,n+1))]
        for _ in range(64):
            row = rng.choice(legal)
            fixed = {d:row[d] for d in rng.sample(range(n), rng.randrange(n+1))}
            brute = dict.fromkeys(range(1,n+1), 0)
            for alternative in legal:
                if all(alternative[d] == s for d,s in fixed.items()):
                    brute[sum(d != p for d,p in enumerate(alternative))] += 1
            for width,count in brute.items():
                assert count == count_completions(n, sites, fixed, width), (n, fixed, width)
                checked += 1
    return checked


def audit_key(key, text, glyphs, widths):
    from cc2123_opening import alternative_moves, make_case

    prov = {}
    row, sites, deck = (key[field] for field in ('row','sites','physical'))
    width = sum(d != p for d,p in enumerate(row))
    space = sites[-1]
    shift = lambda x: (x-space) % len(row)
    norm_sites = [shift(p) for p in sites]
    norm_row = [shift(row[(d+space)%len(row)]) for d in range(len(row))]
    norm_deck = deck[space:] + deck[:space]
    for tag, heads in (('opening', [body[:30] for body in text]), ('complete', text)):
        cipher = [body[:len(head)] for body,head in zip(glyphs, heads, strict=True)]
        assert apply_key(norm_deck, norm_row, norm_sites, heads) == cipher
        fixed = arcs_read(heads, norm_sites, norm_row, len(row))
        spectrum = {w:count_completions(len(row), norm_sites, fixed, w) for w in widths}
        count = spectrum[width]
        assert count >= 1
        prov[tag] = dict(touched=len(fixed), same_size=count, by_width=spectrum)
        if count > 1:
            case = make_case(cipher, heads, len(row), len(sites), width)
            start = process_time()

            def tick():
                if process_time()-start > 2:
                    raise TimeoutError('Alternate witness budget')

            try:
                for alternative in alternative_moves(case, norm_sites, norm_row, tick):
                    if tuple(alternative) == tuple(norm_row):
                        continue
                    assert shape_legal(len(row), alternative, norm_sites, widths)
                    assert all(alternative[d] == s for d,s in fixed.items())
                    assert apply_key(norm_deck, alternative, norm_sites, heads) == cipher
                    prov[tag]['alternate'] = dict(row=list(alternative), different_wires=sum(
                        a != b for a,b in zip(norm_row, alternative, strict=True)))
                    break
                else:
                    raise AssertionError('No witness despite count exceeding one')
            except TimeoutError:
                prov[tag]['witness_cap'] = True
    return prov
