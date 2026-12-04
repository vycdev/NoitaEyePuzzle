"""Frozen W210 observations and an independent physical replay."""
from itertools import combinations

from model import E4, W4, SLOTS, STARTS, WIDTH, inverse

GAPS = tuple(range(2, 13))
METRICS = ("rejoins", "donor_gap", "outside_gap")


def rejoin_proxy(plain, ciphertext, starts=STARTS):
    a, b = starts
    earlier_difference = False
    hits = opportunities = 0
    for offset in range(-min(starts), WIDTH):
        i, j = a + offset, b + offset
        if offset >= 0 and earlier_difference:
            opportunities += 1
            hits += ciphertext[E4][i] == ciphertext[W4][j]
        earlier_difference |= plain[E4][i] != plain[W4][j]
    return (hits if opportunities else None), opportunities


def gap_details(a, b):
    """First and all returns in each of two equal-length windows."""
    assert len(a) == len(b)
    windows = (a, b)
    all_returns = [
        [[gap for gap in GAPS if t + gap < len(row) and row[t] == row[t + gap]]
         for t in range(len(row))]
        for row in windows
    ]
    first = tuple(tuple(gaps[0] if gaps else 0 for gaps in leg) for leg in all_returns)
    lags = tuple(tuple(sum(gap in gaps for gaps in leg) for gap in GAPS) for leg in all_returns)
    discordant = sum(x != y for x, y in zip(*first) if x and y)
    return discordant, first, lags


def observe(plain, ciphertext, starts=STARTS):
    a, b = starts
    donor = gap_details(ciphertext[E4][a:a + WIDTH], ciphertext[W4][b:b + WIDTH])
    outside = gap_details(ciphertext[E4][a - WIDTH:a], ciphertext[W4][b - WIDTH:b])
    return rejoin_proxy(plain, ciphertext, starts), donor, outside


def validate_key(base, swaps_by_letter, count):
    assert set(base.deck) == set(base.shuffle) == set(SLOTS)
    readers = set(base.readers)
    assert len(readers) == len(base.readers)
    assert not (readers & {base.shuffle[slot] for slot in readers})
    checks = 0
    for reader, swaps in zip(base.readers, swaps_by_letter):
        assert len(swaps) == count and len({p for pair in swaps for p in pair}) == 2 * count
        move = {}
        for left, right in swaps:
            move[left], move[right] = right, left
        for slot in base.readers:
            assert reader != base.shuffle[move.get(slot, slot)]
            checks += 1
    return checks


def physical_check(base, swaps_by_letter, plain, ciphertext, power_check=False):
    """Track where a glyph is. Check encoding and invert the observed path."""
    cards = inverse(base.deck)
    move_by_shuffle = inverse(base.shuffle)
    read_letter = {slot: letter for letter, slot in enumerate(base.readers)}
    plain_power = base.deck
    for letter, glyph in zip(plain, ciphertext):
        assert cards.index(base.readers[letter]) == glyph
        decoded = read_letter[cards[glyph]]
        assert letter == decoded
        if power_check:
            assert plain_power[base.readers[decoded]] == glyph
            plain_power = tuple(plain_power[p] for p in base.shuffle)
        after_shuffle = [move_by_shuffle[location] for location in cards]
        for left, right in swaps_by_letter[decoded]:
            left_card = after_shuffle.index(left)
            right_card = after_shuffle.index(right)
            after_shuffle[left_card], after_shuffle[right_card] = right, left
        cards = after_shuffle
    assert len(plain) == len(ciphertext)
    assert all(x != y for x, y in zip(ciphertext, ciphertext[1:]))


def replay_observations(plain, ciphertext, starts=STARTS):
    def grouped(row):
        seen = {}
        for t, glyph in enumerate(row):
            seen.setdefault(glyph, []).append(t)
        minima = [0] * len(row)
        counts = [0] * len(GAPS)
        for positions in seen.values():
            for i, j in combinations(positions, 2):
                distance = j - i
                if distance in GAPS:
                    counts[distance - 2] += 1
                    if not minima[i] or distance < minima[i]:
                        minima[i] = distance
        return tuple(minima), tuple(counts)

    outputs = []
    for offset in (0, -WIDTH):
        legs = [
            grouped(ciphertext[carrier][start + offset:start + offset + WIDTH])
            for carrier, start in zip((E4, W4), starts)
        ]
        first, counts = zip(*legs)
        neither = {i for i, value in enumerate(first[0]) if not value}
        neither.update(i for i, value in enumerate(first[1]) if not value)
        discordant = sum(first[0][i] != first[1][i] for i in set(range(WIDTH)) - neither)
        outputs.append((discordant, first, counts))

    a, b = starts
    n = min(starts)
    source_pairs = zip(plain[E4][a - n:a + WIDTH], plain[W4][b - n:b + WIDTH])
    first_difference = next((t - n for t, (x, y) in enumerate(source_pairs) if x != y), WIDTH)
    first_eligible = min(WIDTH, max(0, first_difference + 1))
    candidates = set(range(first_eligible, WIDTH))
    equal = {t for t in range(WIDTH) if ciphertext[E4][a + t] == ciphertext[W4][b + t]}
    rejoin = (len(candidates & equal) if candidates else None, len(candidates))
    return rejoin, *outputs


def hand_checks():
    # The repeated 3 is outside the observation menu in both legs.
    a = [0, 3, 0, *range(10, 22), 3]
    b = [0, 3, 9, 0, *range(10, 21), 3]
    score, first, counts = gap_details(a, b)
    assert score == 1 and (first[0][0], first[1][0]) == (2, 3)
    assert all(row[-1] == 0 and row[1] == 0 for row in first)
    assert sum(counts[0]) == sum(counts[1]) == 1
    plain = [()] * 9
    plain[E4] = plain[W4] = (1,) * 100
    assert rejoin_proxy(plain, plain) == (None, 0)
    # First difference at homologous donor offset 0. Only later cells count.
    changed = list(plain)
    changed[E4] = (*plain[E4][:40], 2, *plain[E4][41:])
    assert rejoin_proxy(changed, plain) == (29, 29)
    assert observe(changed, plain) == replay_observations(changed, plain)
