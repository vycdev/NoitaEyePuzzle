"""Certify impossible near-clock openings without constructing bank actions."""

from collections import Counter
from itertools import product
import resource
import time

from literal import (HEAD, KEYWORDS, LENGTHS, MASKS, MENU, PANELS, RING,
                     REPLAY_PARTNERS, decks, eye_inputs, no_doubles, physical,
                     plant_texts, write_result)

HORIZONS = (1, 2, 4, 8, 12, 24)
STEPS = (1, -1)


def bank_tables(size, width):
    points = [{(start + 2 * letter) % size for letter in range(width)}
              for start in range(size)]
    masks = [sum(1 << site for site in bank) for bank in points]
    for phase in range(size):
        assert all(not points[phase] & points[(phase + step) % size] for step in STEPS)
    return points, masks


def advance_support(support, bank):
    if support & bank:
        return support | bank
    return support


def all_observations(prefix, positions, phase, step, banks):
    """Simultaneous forward reachability, one independent trajectory per card."""
    possible = {glyph: 1 << positions[glyph] for glyph in set(prefix)}
    for index, glyph in enumerate(prefix):
        bank = banks[(phase + step * index) % len(banks)]
        before = possible[glyph]
        possible[glyph] &= bank
        if not possible[glyph]:
            return index, glyph, before
        for card in possible:
            possible[card] = advance_support(possible[card], bank)
    return None


def backward_viable(card, prefix, phase, step, banks):
    """Invert each permutation relation using sets and start from any final site."""
    viable = set(range(len(banks)))
    for clock in range(len(prefix) - 1, -1, -1):
        bank = banks[(phase + step * clock) % len(banks)]
        inside = bool(viable.intersection(bank))
        if inside:
            viable.update(bank)
        if prefix[clock] == card:
            viable.intersection_update(bank)
    return viable


def check_small():
    size, width, length = 5, 2, 6
    bank_sets, bank_masks = bank_tables(size, width)
    checks = 0
    for phase, step, tracked_site in product(range(size), STEPS, range(size)):
        for bits in product((False, True), repeat=length):
            physical_decks = {tuple(range(size))}
            possible = 1 << tracked_site
            for clock, observed in enumerate(bits):
                current = (phase + step * clock) % size
                a, b = current, (current + 2) % size
                legal_moves = set()
                for deck in physical_decks:
                    if observed and tracked_site not in (deck[a], deck[b]):
                        continue
                    legal_moves.add(deck)
                    moved = list(deck)
                    moved[a], moved[b] = moved[b], moved[a]
                    legal_moves.add(tuple(moved))
                physical_decks = legal_moves
                mask = bank_masks[current]
                if observed:
                    possible &= mask
                possible = advance_support(possible, mask)
                sites = {deck.index(tracked_site) for deck in physical_decks}
                assert possible == sum(1 << site for site in sites)
            prefix = tuple(tracked_site if marked else None for marked in bits)
            backward = backward_viable(tracked_site, prefix, phase, step, bank_sets)
            assert bool(physical_decks) == (tracked_site in backward)
            checks += 1
    return checks


def check_plants(bank_masks):
    chart = sorted((37 * rank) % 125 for rank in range(RING))
    literal_checks = 0
    for keyword, mask_name, reset in MENU:
        deck, independent = decks(keyword, chart)
        positions = {card: site for site, card in enumerate(deck)}
        for number, text in enumerate(plant_texts()):
            phase = (7 + 13 * number) % RING if reset == 'frame' else 0
            glyphs, _ = physical.encode(text, independent, phase, HEAD, REPLAY_PARTNERS, MASKS[mask_name])
            assert all_observations(glyphs[:24], positions, phase, 1, bank_masks) is None
            literal_checks += 1

    synthetic_checks = 0
    deck, _ = decks(KEYWORDS[0], chart)
    positions = {card: site for site, card in enumerate(deck)}
    for phase, step in product(range(RING), STEPS):
        cards, output = deck.copy(), []
        for index in range(max(LENGTHS)):
            clock = (phase + step * index) % RING
            sites = [(clock + 2 * i) % RING for i in range(len(HEAD))]
            output.append(cards[sites[(3 + 17 * index) % len(HEAD)]])
            old = [cards[site] for site in sites]
            new = old[1:] + old[:1] if index % 2 == 0 else old[::-1]
            for site, glyph in zip(sites, new):
                cards[site] = glyph
        assert no_doubles(output)
        assert all_observations(output, positions, phase, step, bank_masks) is None
        synthetic_checks += 1
    return {'literal_openings': literal_checks, 'free_full_bank_plants': synthetic_checks}


def score_layout(positions, bodies, bank_sets, bank_masks, step):
    summaries = {horizon: [0] * len(PANELS) for horizon in HORIZONS}
    common = Counter()
    failures = []
    parallel_checks = 0
    max_horizon = max(HORIZONS)
    for phase in range(RING):
        first_stops = []
        for b, raw_body in enumerate(bodies):
            body = raw_body[:max_horizon]
            stop = all_observations(body, positions, phase, step, bank_masks)
            if stop is not None:
                index, card, support = stop
                assert positions[card] not in backward_viable(card, body[:index + 1], phase, step, bank_sets)
                if index:
                    assert all(positions[prior] in backward_viable(prior, body[:index], phase, step, bank_sets)
                               for prior in set(body[:index]))
                failures.append((phase, PANELS[b], index, card,
                                 [site for site in range(RING) if support & (1 << site)]))
            end = max_horizon if stop is None else stop[0]
            first_stops.append(end)
            for horizon in HORIZONS:
                prefix = body[:horizon]
                viable = all(positions[glyph] in backward_viable(glyph, prefix, phase, step, bank_sets)
                             for glyph in set(prefix))
                assert viable == (end >= horizon)
                summaries[horizon][b] += viable
                parallel_checks += 1
        for horizon in HORIZONS:
            common[horizon] += min(first_stops) >= horizon
    return {'per_body': summaries, 'shared_phase': common, 'failures': failures,
            'max_horizon_comparisons': RING * len(PANELS), 'backward_checks': parallel_checks}


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 300))
    began = time.perf_counter()
    tiny = check_small()
    bank_sets, bank_masks = bank_tables(RING, len(HEAD))
    plants = check_plants(bank_masks)
    _, raw_physical, chart, _ = eye_inputs()
    bodies = tuple(panel[1:] for panel in raw_physical)
    output = {'horizons': HORIZONS, 'panels': PANELS, 'tiny_checks': tiny, 'plants': plants, 'layouts': []}
    for keyword in KEYWORDS:
        deck, _ = decks(keyword, chart)
        positions = {card: site for site, card in enumerate(deck)}
        for step in STEPS:
            summary = score_layout(positions, bodies, bank_sets, bank_masks, step)
            output['layouts'].append({'keyword': keyword, 'clock_step': step, **summary})
            print(keyword, step, 'per-body', summary['per_body'], 'shared', dict(summary['shared_phase']), flush=True)
    output['wall_seconds'] = time.perf_counter() - began
    write_result('phase_certificate.json', output)
    print('Wall seconds:', output['wall_seconds'])


if __name__ == '__main__':
    main()
