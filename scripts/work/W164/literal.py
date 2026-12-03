"""W164's fixed eight-setting Sampo-title ring and matched controls."""

from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path
import random
import re
import sys
import time

import physical

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
from corpus import NAMES, load, triangles
from work.W055.sampo_trial import HEAD, TITLES

RING = 83
READERS = 30
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
PANELS = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
KEYWORDS = ('KANTELE', 'KOLMISILMÄ')
MASKS = {
    'all': (True,) * READERS,
    'even': tuple(reader % 2 == 0 for reader in range(READERS)),
}
MENU = tuple(product(KEYWORDS, MASKS, ('zero', 'frame')))
RANKS = {symbol: rank for rank, symbol in enumerate(HEAD)}
TITLE_SUMS = tuple(sum(RANKS[char] for char in re.sub('[^A-Z]', '', title.upper()))
                   for title in TITLES)
PARTNERS = tuple((i + 1 + TITLE_SUMS[i % len(TITLES)] % 29) % READERS
                 for i in range(READERS))
REPLAY_PARTNERS = physical.partners(TITLES, HEAD)
BODY_START = 24
N_CONTROLS = 39
SEED = 20261203164


def no_doubles(body):
    return all(a != b for a, b in zip(body, body[1:]))


def read_sites(clock):
    return {(clock + 2 * i) % RING: i for i in range(READERS)}


def initial_ranks(keyword):
    return tuple(dict.fromkeys([RANKS[char] for char in keyword] + list(range(RING))))


def move_card_locations(positions, cards, clock, reader, active):
    if active:
        emit_site = (clock + 2 * reader) % RING
        partner_site = (clock + 2 * PARTNERS[reader]) % RING
        emit_card, partner_card = cards[emit_site], cards[partner_site]
        positions[emit_card], positions[partner_card] = partner_site, emit_site
        cards[emit_site], cards[partner_site] = partner_card, emit_card


def decode(body, deck, start, mask):
    positions = {card: site for site, card in enumerate(deck)}
    cards = list(deck)
    text = []
    for index, card in enumerate(body):
        clock = (start + index) % RING
        site = positions[card]
        reader = read_sites(clock).get(site)
        if reader is None:
            return ''.join(text), (index, card, clock, site)
        text.append(HEAD[reader])
        move_card_locations(positions, cards, clock, reader, mask[reader])
    return ''.join(text), None


def decks(keyword, chart):
    decoder_deck = [chart[rank] for rank in initial_ranks(keyword)]
    encoder_deck = physical.placement(keyword, HEAD, chart)
    assert decoder_deck == encoder_deck and sorted(decoder_deck) == list(chart)
    return decoder_deck, encoder_deck


def replay(text, stop, raw, deck, clock, mask):
    """Check the complete raw sequence, or certify precisely the first bad site."""
    prefix, relative = physical.encode(text, deck, clock, HEAD, REPLAY_PARTNERS, mask)
    assert (raw[0],) + prefix == tuple(raw[:1 + len(text)])
    if stop is None:
        assert len(text) + 1 == len(raw)
        return
    index, card, phase, site = stop
    assert index == len(text) and raw[index + 1] == card
    relative_site = relative.index(card)
    assert relative_site not in range(0, 60, 2)
    assert phase == (clock + index) % RING
    assert site == (phase + relative_site) % RING


def transitions():
    assert HEAD == 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ' and len(TITLES) == 14
    assert PARTNERS == tuple(REPLAY_PARTNERS)
    assert all(i != j for i, j in enumerate(PARTNERS))
    checked = 0
    for mask in MASKS.values():
        for clock in range(RING):
            following = (clock + 1) % RING
            bank, next_bank = read_sites(clock), read_sites(following)
            assert len(bank) == len(next_bank) == READERS
            assert not bank.keys() & next_bank.keys()
            for site, reader in bank.items():
                cards = list(range(RING))
                positions = dict(enumerate(cards))
                move_card_locations(positions, cards, clock, reader, mask[reader])
                relative = physical.advance(
                    list(range(clock, RING)) + list(range(clock)),
                    reader, REPLAY_PARTNERS[reader], mask[reader],
                )
                assert cards[following:] + cards[:following] == relative
                assert all(positions[card] == location for location, card in enumerate(cards))
                assert positions[site] in bank
                for next_site, next_reader in next_bank.items():
                    assert cards[next_site] == relative[2 * next_reader]
                    assert cards[next_site] != site
                    checked += 1
    assert checked == 2 * RING * READERS ** 2
    return checked


def order_two_cycle():
    """Euler tour of the complete directed reader graph, including loops."""
    unused = [list(reversed(range(READERS))) for _ in range(READERS)]
    stack, reverse_tour = [0], []
    while stack:
        if unused[stack[-1]]:
            stack.append(unused[stack[-1]].pop())
        else:
            reverse_tour.append(stack.pop())
    assert reverse_tour[0] == reverse_tour[-1]
    return ''.join(HEAD[reader] for reader in reversed(reverse_tour[1:]))


def plant_texts():
    cycle = order_two_cycle()
    assert len(cycle) == READERS ** 2
    cursor, texts = 0, []
    for size in LENGTHS:
        texts.append((cycle * 2)[cursor:cursor + size])
        cursor += size - 1
    pairs = {(a, b) for text in texts for a, b in zip(text, text[1:])}
    assert pairs == set(product(HEAD, repeat=2))
    return texts


def plants():
    chart = sorted((37 * rank) % 125 for rank in range(RING))
    sizes, counts = Counter(), Counter()
    frame_ranks = [(7 + 13 * idx) % RING for idx in range(len(PANELS))]
    texts = plant_texts()
    for keyword, mask_name, reset in MENU:
        deck, independent = decks(keyword, chart)
        mask = MASKS[mask_name]
        for text, frame_rank in zip(texts, frame_ranks):
            start = frame_rank if reset == 'frame' else 0
            body, _ = physical.encode(text, independent, start, HEAD, REPLAY_PARTNERS, mask)
            assert no_doubles(body)
            frame = chart[frame_rank]
            decoded, stop = decode(body, deck, start, mask)
            assert decoded == text and stop is None
            replay(decoded, stop, (frame,) + body, independent, start, mask)
            counts['bodies'] += 1
            sizes['chars'] += len(body)
            for bad_index in (0, len(body) - 2):
                _, relative = physical.encode(text[:bad_index], independent, start, HEAD,
                                             REPLAY_PARTNERS, mask)
                adjacent = body[max(0, bad_index - 1):bad_index] + body[bad_index + 1:bad_index + 2]
                blocked = next(card for pos, card in enumerate(relative)
                               if pos not in range(0, 60, 2) and card not in adjacent)
                mutated = body[:bad_index] + (blocked,) + body[bad_index + 1:]
                assert no_doubles(mutated)
                decoded, stop = decode(mutated, deck, start, mask)
                assert decoded == text[:bad_index] and stop[:2] == (bad_index, blocked)
                replay(decoded, stop, (frame,) + mutated, independent, start, mask)
                counts['injected_faults'] += 1
    return {'packets': len(MENU), **counts, **sizes, 'ordered_reader_pairs_per_packet': 900}


def eye_inputs():
    csv_raw = {name: [] for name in NAMES}
    with (ROOT / 'data/derived/trigrams.csv').open(encoding='utf-8', newline='') as handle:
        for row in csv.DictReader(handle):
            records = csv_raw[row['message']]
            index = int(row['index'])
            digits = row['digits_base5']
            value = int(row['value'])
            assert index == len(records) and len(digits) == 3 and int(digits, 5) == value
            records.append((index, int(row['row_pair']), row['type'], digits, value))
    messages = load()
    assert set(messages) == set(NAMES)
    raw_csv, raw_physical, geometry = [], [], []
    for name in NAMES:
        packet = messages[name]
        cells = triangles(packet['rows'])
        assert cells == packet['trigrams']
        values = tuple(item['value'] for item in cells)
        assert list(values) == packet['values']
        assert [(cell['index'], cell['row_pair'], cell['type'],
                 ''.join(map(str, cell['digits'])), cell['value'])
                for cell in cells] == csv_raw[name]
        raw_csv.append(tuple(row[-1] for row in csv_raw[name]))
        raw_physical.append(values)
        geometry.append(cells)
    bodies = tuple(raw[1:] for raw in raw_csv)
    chart = sorted({cell for body in bodies for cell in body})
    assert len(chart) == RING and tuple(map(len, bodies)) == LENGTHS
    assert all(body[0] == 66 and no_doubles(body) for body in bodies)
    assert all(raw[0] in chart for raw in raw_csv)
    return bodies, raw_physical, chart, geometry


def matched_packets(bodies, starts=BODY_START, count=N_CONTROLS):
    rng = random.Random(SEED)
    for number in range(1, count + 1):
        packet, attempts, changes = [], [], []
        for body in bodies:
            fixed = body[:starts]
            for attempt in range(1, 10001):
                suffix = list(body[starts:])
                rng.shuffle(suffix)
                candidate = fixed + tuple(suffix)
                if no_doubles(candidate[max(0, starts - 1):]):
                    break
            else:
                raise RuntimeError(f'shuffle cap in packet {number}, body {len(packet) + 1}')
            assert candidate[:starts] == fixed
            assert len(candidate) == len(body) and Counter(candidate) == Counter(body)
            assert no_doubles(candidate)
            packet.append(candidate)
            attempts.append(attempt)
            changes.append(sum(a != b for a, b in zip(candidate, body)))
        yield {'draw': number, 'attempts': attempts, 'changed_cells': changes}, tuple(packet)


def score(bodies, raw, chart, menu=MENU, geometry=None):
    rows = []
    for keyword, mask_name, reset in menu:
        deck, independent = decks(keyword, chart)
        mask = MASKS[mask_name]
        prefixes, complete_count, details = [], 0, []
        for b, (panel, body, target) in enumerate(zip(PANELS, bodies, raw)):
            start = chart.index(target[0]) if reset == 'frame' else 0
            text, stop = decode(body, deck, start, mask)
            replay(text, stop, target, independent, start, mask)
            prefixes.append(len(text))
            complete_count += stop is None
            if geometry is not None:
                failure = None
                if stop is not None:
                    index, card, clock, site = stop
                    cell = geometry[b][index + 1]
                    failure = {'body_index': index, 'raw_index': index + 1, 'glyph': card,
                               'rank': chart.index(card), 'clock': clock, 'site': site,
                               'triangle': cell}
                    assert cell['value'] == card
                details.append({'panel': panel, 'start': start, 'text': text, 'failure': failure})
        row = {'setting': (keyword, mask_name, reset), 'prefix_lengths': prefixes,
               'total_prefix': sum(prefixes), 'complete': complete_count}
        if geometry is not None:
            row['bodies'] = details
        rows.append(row)
    return rows


def rank(observed, controls):
    return {'greater': sum(x > observed for x in controls),
            'equal': sum(x == observed for x in controls),
            'less': sum(x < observed for x in controls),
            'inclusive': 1 + sum(x >= observed for x in controls),
            'denominator': 1 + len(controls)}


def compare(eye, controls):
    ranks = []
    for index, setting in enumerate(eye):
        rows = [control['scores'][index] for control in controls]
        ranks.append({'setting': setting['setting'], **{
            field: rank(setting[field], [row[field] for row in rows])
            for field in ('total_prefix', 'complete')
        }})
    maxima = {field: rank(max(row[field] for row in eye),
                          [max(row[field] for row in control['scores']) for control in controls])
              for field in ('total_prefix', 'complete')}
    return {'per_setting': ranks, 'menu_maximum': maxima}


def write_result(name, payload):
    path = ROOT / 'results/work/W164' / name
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')


def main():
    started = time.perf_counter()
    transition_count = transitions()
    plant_counts = plants()
    bodies, raw, chart, geometry = eye_inputs()
    eyes = score(bodies, raw, chart, geometry=geometry)
    controls = []
    for record, packet in matched_packets(bodies):
        targets = [(data[0],) + body for data, body in zip(raw, packet)]
        record['scores'] = score(packet, targets, chart)
        controls.append(record)
    payload = {
        'titles': TITLES, 'title_rank_sums': TITLE_SUMS, 'partners': PARTNERS,
        'chart': chart, 'lengths': LENGTHS, 'frames': [body[0] for body in raw],
        'keywords': {word: initial_ranks(word) for word in KEYWORDS},
        'replayed_physical_trigrams': sum(map(len, raw)),
        'transitions': transition_count, 'plants': plant_counts,
        'null_seed': SEED, 'null_fixed_prefix': BODY_START, 'eyes': eyes,
        'controls': controls, 'comparison': compare(eyes, controls),
        'wall_seconds': time.perf_counter() - started,
    }
    write_result('literal.json', payload)
    for row in eyes:
        print(row['setting'], row['prefix_lengths'], row['complete'])
    print('Transitions:', transition_count, 'plants:', plant_counts)
    print('Menu maxima:', payload['comparison']['menu_maximum'])
    print('Wall seconds:', payload['wall_seconds'])


if __name__ == '__main__':
    main()
