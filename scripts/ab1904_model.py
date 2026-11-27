"""One shared arc under the emit, advance, then pull convention."""

from functools import cache
from itertools import combinations, permutations, product
from math import factorial, log2, perm

from el1774_model import universal_no_double
from fm1577_common import decrypt, encrypt
from nj1775_model import bank, bank_count

CARDS = 83
ARC = 6
WIDTH = 4


def sites(n, anchor, width):
    """List arc sites in the direction traveled by the common advance."""
    return tuple((anchor - offset) % n for offset in range(width))


@cache
def local_menu(width):
    return tuple(row for row in permutations(range(width))
                 if sum(i != old for i, old in enumerate(row)) <= WIDTH)


def lift_row(n, arc, local):
    row = list(range(n))
    for dst, old in enumerate(local):
        row[arc[dst]] = arc[old]
    return row


def arc_key(generator, alphabet_size):
    reset = generator.sample(range(CARDS), CARDS)
    anchor = generator.randrange(CARDS)
    arc = sites(CARDS, anchor, ARC)
    readers = bank("no-adjacent", generator.getrandbits(64), k=alphabet_size)
    available = [lift_row(CARDS, arc, local) for local in local_menu(ARC)]
    moves = []
    for letter in range(alphabet_size):
        row = generator.choice([row for row in available
                                if universal_no_double(row, letter, readers)])
        moves.append(row)
        available.remove(row)
    return (reset, moves, readers), anchor


def key_budget():
    sizes = {}
    menu = len(local_menu(ARC))
    assert menu == 191
    for alphabet in (27, 30):
        # Rotate the named arc anchor to zero. This absorbs its choice exactly
        # once, and counts an upper bound if a key has several legal arcs.
        base = factorial(CARDS) * bank_count(CARDS, alphabet) * factorial(alphabet)
        sizes[alphabet] = dict(all_readers=log2(base * menu**alphabet),
                               distinct_rows=log2(base * perm(menu, alphabet)))
    return dict(local_row_count=menu, withheld_site_bit_bounds=sizes)


def toy_dwell(check):
    """Compare exact arc-delay reachability to physical toy pushes."""
    cells = transitions = 0
    for n, width in product(range(6, 13), (2, 3)):
        for anchor in range(n):
            check()
            arc = sites(n, anchor, width)
            track = {slot: i for i, slot in enumerate(sites(n, anchor, n))}
            menu = [lift_row(n, arc, local) for local in local_menu(width)]
            exit_site = (arc[-1] - 1) % n
            horizon = 2 * n + 1
            active = {(anchor + 1) % n}
            exits = set()
            for tick in range(1, horizon + 1):
                following = set()
                for start, row in product(active, menu):
                    advanced = (start - 1) % n
                    end = row.index(advanced)
                    if advanced not in arc:
                        assert end == advanced
                    else:
                        assert end in arc
                    if end == exit_site:
                        exits.add(tick - 1)
                    else:
                        following.add(end)
                    transitions += 1
                active = following
                assert active <= set(arc)
            assert exits == set(range(1, horizon))

            # Every complete set of two-row histories of length five.
            # Compare physical moves to the phase-lift identity at every tick.
            for pair in combinations(menu, 2):
                for history in product(range(2), repeat=5):
                    deck = list(range(n))
                    lifted = [track[glyph] for glyph in range(n)]
                    for letter in history:
                        row = pair[letter]
                        pushed = [deck[(old + 1) % n] for old in row]
                        for dest, glyph in enumerate(pushed):
                            pre = (deck.index(glyph) - 1) % n
                            lifted[glyph] += 1
                            if pre in arc:
                                lifted[glyph] += track[dest] - track[pre]
                            assert lifted[glyph] % n == track[dest]
                            cells += 1
                        deck = pushed
            # The same two legal letter rows emit the same card at one reader
            # after any chosen number of holds, in two different reset bodies.
            reader = [(anchor - 2) % n, (anchor - 4) % n]
            swap_local = (1, 0, *range(2, width))
            rows = [list(range(n)), lift_row(n, arc, swap_local)]
            assert all(universal_no_double(row, i, reader) for i, row in enumerate(rows))
            for holds in range(3 * n + 1):
                left = [0] * 4
                right = [0] + [1] * holds + [0] * 3
                key = (list(range(n)), rows, reader)
                ciphertext = encrypt([left, right], *key)
                assert decrypt(ciphertext, *key) == [left, right]
                assert ciphertext[0][3] == ciphertext[1][3 + holds] == (anchor + 1) % n
    return dict(arc_sizes=126, physical_phase_cells=cells, single_card_transitions=transitions,
                legal_same_reader_lags="all 0..3*n checked, formula arbitrary",
                toy_cards=list(range(6, 13)), toy_widths=[2, 3])
