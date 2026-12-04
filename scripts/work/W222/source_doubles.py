"""Count source windows compatible with W222's no-double physical output."""

import argparse
import json
import random
import re
import signal
import time
import unicodedata
from functools import lru_cache
from itertools import product

import replay
import trial

SOURCES = {'EN': trial.ROOT / 'data/reference_texts/kalevala_english_pg5186.txt',
           'FI': trial.ROOT / 'data/reference_texts/kalevala_finnish_pg7000.txt'}
NORMALIZATIONS = ('letters', 'spaces')
PLACEMENTS = (('body', 'original'), ('row', 'original'), ('body', 'zero'),
              ('body', 'complement'), ('row', 'complement'))
ARMS = ('internal_pairs', *(f'{mask}/{reset}' for reset, mask in PLACEMENTS), 'free')
NULL_COUNT = 12
NULL_SEED = 20261203227
PLANT_SEED = 20261203228
WALL_LIMIT = 900
LETTERS = trial.HEAD.rstrip()


def load_runes(language):
    lines = SOURCES[language].read_text(encoding='utf-8-sig').splitlines()
    if language == 'EN':
        start = lines.index('RUNE I.')
        end = lines.index('THE END', start)
        heading = re.compile(r'^RUNE [IVXLCDM]+\.$')
    else:
        start = next(i for i, line in enumerate(lines) if line.strip() == 'Ensimmäinen runo')
        end = next(i for i in range(start, len(lines)) if lines[i].startswith('*** END OF THE PROJECT GUTENBERG'))
        heading = re.compile(r'^[A-ZÅÄÖ][a-zåäö]+ runo$')
    runes, titles, ignore_subtitle = [], [], False
    for line in lines[start:end]:
        line = line.strip()
        if heading.fullmatch(line):
            runes.append([])
            titles.append(line)
            ignore_subtitle = language == 'EN'
        elif line and ignore_subtitle:
            ignore_subtitle = False
        elif line:
            runes[-1].append(line)
    assert len(runes) == 50 and all(runes)
    return titles, ['\n'.join(rune) for rune in runes]


def normalize(text, mode):
    text = unicodedata.normalize('NFC', text).upper()
    if mode == 'spaces':
        return re.sub(f'[^{LETTERS}]+', ' ', text).strip()
    return ''.join(letter for letter in text if letter in LETTERS)


def shape(length, pairs):
    first = {a: b for a, b, _, _ in pairs}
    second = set(first.values())
    blocks = [(t, first[t]) if t in first else (t,) for t in range(length) if t not in second]
    assert [t for block in blocks for t in block] == list(range(length))
    states = [tuple((a, b) for a, b in (block, block[::-1])) if len(block) == 2 else ((block[0], block[0]),)
              for block in blocks]
    fixed = [tuple(replay.destinations(pairs, length, reset, mask)) for reset, mask in PLACEMENTS]
    reference = [tuple(trial.undo_swaps(range(length), pairs, reset, mask)) for reset, mask in PLACEMENTS]
    assert fixed == reference
    return length, states, fixed


def bit_collisions(progress):
    """Store equality with a later source position at distance one to three."""
    n = len(progress)
    equal = {}
    for difference in (1, 2, 3):
        buf = bytearray((n + 7) // 8)
        for i, (a, b) in enumerate(zip(progress, progress[difference:])):
            if a == b:
                buf[i // 8] |= 1 << (i % 8)
        equal[difference] = int.from_bytes(buf, 'little')
    return equal


def bit_census(equal, window_count, geometry):
    _, blocks, fixed = geometry
    if window_count <= 0:
        return (0,) * len(ARMS)

    def compatible(first, second):
        lo, hi = sorted((first, second))
        return ~(equal[hi - lo] >> lo)

    inside = (1 << window_count) - 1
    for block in blocks:
        a, b = block[0]
        if a != b:
            inside &= compatible(a, b)
    if not inside:
        return (0,) * len(ARMS)
    candidates = [inside]
    for positions in fixed:
        mask = inside
        for a, b in zip(positions, positions[1:]):
            mask &= compatible(a, b)
            if not mask:
                break
        candidates.append(mask)
    previous = [inside] * len(blocks[0])
    for before, after in zip(blocks, blocks[1:]):
        next_states = []
        for next_start, _ in after:
            good = 0
            for (_, prev_end), reachable in zip(before, previous):
                good |= reachable & compatible(prev_end, next_start)
            next_states.append(good)
        previous = next_states
        if not any(previous):
            break
    free = 0
    for mask in previous:
        free |= mask
    assert not free & ~inside and all(not mask & ~free for mask in candidates[1:])
    return (*candidates, free)


def scalar_free(progress, index, blocks):
    ends = []
    for block in blocks:
        next_ends = []
        for first, last in block:
            if first != last and progress[index + first] == progress[index + last]:
                continue
            if not ends or any(progress[index + last_slot] != progress[index + first] for last_slot in ends):
                next_ends.append(last)
        if not next_ends:
            return False
        ends = next_ends
    return True


def scalar_census(progress, count, geometry):
    _, blocks, fixed = geometry
    masks = [bytearray((count + 7) // 8) for _ in ARMS]
    pairs = tuple(block[0] for block in blocks if len(block) == 2)
    adjacency = [list(zip(order, order[1:])) for order in fixed]
    for index in range(count):
        if any(progress[index + a] == progress[index + b] for a, b in pairs):
            continue
        byte, bit = divmod(index, 8)
        bit = 1 << bit
        masks[0][byte] |= bit
        for arm, physical in enumerate(adjacency, 1):
            if all(progress[index + a] != progress[index + b] for a, b in physical):
                masks[arm][byte] |= bit
        if scalar_free(progress, index, blocks):
            masks[-1][byte] |= bit
    return tuple(int.from_bytes(buf, 'little') for buf in masks)


def shifted_conflicts(ranks, field):
    conflicts = {distance: tuple(i for i, (left, right) in enumerate(zip(ranks, ranks[distance:]))
                                 if right == (left - distance) % field)
                 for distance in (1, 2, 3)}

    @lru_cache(maxsize=None)
    def at(first, second):
        lo, hi = min(first, second), max(first, second)
        return {position - lo for position in conflicts[hi - lo] if position >= lo}

    return at


def set_census(conflicts, count, geometry):
    """Independent route applying each conflict to an explicit set of source starts."""
    _, blocks, fixed = geometry
    within = set(range(count))
    for block in blocks:
        a, b = block[0]
        if a != b:
            within.difference_update(conflicts(a, b))
    fixed_results = []
    for order in fixed:
        survivors = within.copy()
        for a, b in zip(order, order[1:]):
            survivors.difference_update(conflicts(a, b))
            if not survivors:
                break
        fixed_results.append(survivors)
    reachable = {last: within for _, last in blocks[0]}
    for block in blocks[1:]:
        next_states = {}
        for a, b in block:
            survivors = set()
            for prior, starts in reachable.items():
                survivors.update(starts - conflicts(prior, a))
            if survivors:
                next_states[b] = survivors
        reachable = next_states
        if not reachable:
            break
    results = [within, *fixed_results, set().union(*reachable.values())]
    packed = []
    for positions in results:
        row = bytearray((count + 7) // 8)
        for at in positions:
            row[at // 8] |= 1 << (at % 8)
        packed.append(int.from_bytes(row, 'little'))
    return tuple(packed)


def is_free_exhaustive(progress, blocks):
    for selected in product(*blocks):
        indices = [position for a, b in selected for position in ((a, b) if a != b else (a,))]
        if all(progress[a] != progress[b] for a, b in zip(indices, indices[1:])):
            return True
    return False


def qualification(eyes):
    rng = random.Random(PLANT_SEED)
    tiny = {'cases': 0, 'unrepairable_with_clean_internal_pairs': 0, 'free_only': 0}
    for i in range(192):
        length = rng.randrange(4, 10)
        field = rng.choice((3, 5, 7))
        widths = [rng.randrange(1, length), 0]
        widths[1] = length - widths[0]
        row_ids = [r for r, width in enumerate(widths) for _ in range(width)]
        pairs, _ = trial.physical_plan(row_ids)
        spec = shape(length, pairs)
        ranks = [rng.randrange(field) for j in range(length)]
        progress = [(rank + j) % field for j, rank in enumerate(ranks)]
        masks = bit_census(bit_collisions(progress), 1, spec)
        assert masks == scalar_census(progress, 1, spec) == set_census(shifted_conflicts(ranks, field), 1, spec)
        assert masks[-1] == is_free_exhaustive(progress, spec[1])
        tiny['cases'] += 1
        tiny['unrepairable_with_clean_internal_pairs'] += bool(masks[0] and not masks[-1])
        tiny['free_only'] += bool(masks[-1] and not any(masks[1:-1]))
    assert tiny['unrepairable_with_clean_internal_pairs'] and tiny['free_only']

    full = []
    for i in range(24):
        name, details = list(eyes.items())[i % len(eyes)]
        length = len(details['body'])
        spec = shape(length, details['pairs'])
        law = i % len(PLACEMENTS)
        chart = rng.sample(range(trial.SIZE), trial.SIZE)
        ranks = [None] * length
        last = None
        for t in spec[-1][law]:
            possible = [p for p in range(len(trial.HEAD)) if (p + t) % trial.SIZE != last]
            ranks[t] = rng.choice(possible)
            last = (ranks[t] + t) % trial.SIZE
        original = ranks.copy()
        a, b, _, _ = details['pairs'][0]
        ranks[a], ranks[b] = 1, 0
        for candidate, healthy in ((original, True), (ranks, False)):
            progress = [(rank + t) % trial.SIZE for t, rank in enumerate(candidate)]
            masks = bit_census(bit_collisions(progress), 1, spec)
            assert masks == scalar_census(progress, 1, spec)
            assert masks == set_census(shifted_conflicts(candidate, trial.SIZE), 1, spec)
            physical = [chart[progress[t]] for t in spec[-1][law]]
            rows = replay.scatter([details['frame']] + physical, details['stencil'])
            rendered = [slot.value for slot in replay.reconstruct(rows)][1:]
            assert physical == rendered
            assert all(x != y for x, y in zip(rendered, rendered[1:])) == healthy
            assert masks[law + 1] == masks[-1] == healthy
            if not healthy:
                assert masks[0] == 0
        full.append({'plant': i + 1, 'shape': name, 'law': ARMS[law + 1], 'forced_pair': [a, b]})
    return {'tiny': tiny, 'full': full}


def counts(mask):
    return bin(mask).count('1')


def census(runes, specs, chart, verifier):
    output = []
    for text in runes:
        ranks = bytes(chart[char] for char in text)
        progress = bytes((rank + i) % trial.SIZE for i, rank in enumerate(ranks))
        matches = bit_collisions(progress)
        conflicts = shifted_conflicts(ranks, trial.SIZE) if verifier == 'sets' else None
        sizes = []
        for length, blocks, fixed in specs:
            starts = max(0, len(text) - length + 1)
            masks = bit_census(matches, starts, (length, blocks, fixed))
            if verifier == 'scalar':
                assert masks == scalar_census(progress, starts, (length, blocks, fixed))
            elif verifier == 'sets':
                assert masks == set_census(conflicts, starts, (length, blocks, fixed))
            sizes.append([starts, *map(counts, masks)])
        output.append(sizes)
    return output


def summarize(detailed):
    return [[sum(row) for row in zip(*same_shape)] for same_shape in zip(*detailed)]


def singleton_criterion(values, layout):
    fixed_color, paired_since = None, []
    for cell in layout:
        if len(cell) == 1:
            color = values[cell[0]]
            if color == fixed_color and all(color in pair for pair in paired_since):
                return False
            fixed_color, paired_since = color, []
        else:
            a, b = map(values.__getitem__, cell)
            if a == b:
                return False
            paired_since.append((a, b))
    return True


def layouts(length, start=0):
    if start == length:
        yield ()
    for width in (1, 2):
        if start + width <= length:
            for tail in layouts(length, start + width):
                yield (tuple(range(start, start + width)), *tail)


def geometry_theorem():
    start = time.monotonic()
    verified = []
    for length in range(1, 9):
        counts = {'length': length, 'layouts': 0, 'cases': 0, 'interiors_clear': 0, 'feasible': 0}
        for layout in layouts(length):
            choices = tuple((block, block[::-1]) if len(block) == 2 else (block,) for block in layout)
            orders = [tuple(t for part in oriented for t in part) for oriented in product(*choices)]
            neighbors = [tuple(zip(order, order[1:])) for order in orders]
            counted_pairs = [block for block in layout if len(block) == 2]
            counts['layouts'] += 1
            for labels in product(range(3), repeat=length):
                exhaustive = any(all(labels[a] != labels[b] for a, b in edges) for edges in neighbors)
                assert singleton_criterion(labels, layout) == exhaustive
                counts['cases'] += 1
                counts['interiors_clear'] += all(labels[a] != labels[b] for a, b in counted_pairs)
                counts['feasible'] += exhaustive
        verified.append(counts)
    receipt = {'command': 'python3 -B scripts/work/W222/source_doubles.py --geometry-theorem',
               'label_count': 3, 'verified': verified, 'wall_seconds': round(time.monotonic() - start, 6)}
    trial.write_json(trial.RECEIPTS / 'swap_geometry.json', receipt)
    print(sum(row['cases'] for row in verified), 'finite cases agree with the singleton criterion')


class WallLimitReached(Exception):
    pass


def stop_at_cap(signum, frame):
    raise WallLimitReached()


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--verify-with-sets', action='store_true')
    args.add_argument('--geometry-theorem', action='store_true')
    options = args.parse_args()
    if options.geometry_theorem:
        geometry_theorem()
        return
    verifier = 'sets' if options.verify_with_sets else 'scalar'
    suffix = '_sets' if options.verify_with_sets else ''
    started = time.monotonic()
    signal.signal(signal.SIGALRM, stop_at_cap)
    signal.alarm(WALL_LIMIT)
    detailed, primary, control_rows, qualification_results = {}, {}, [], {}
    normal = {c: rank for rank, c in enumerate(trial.HEAD)}
    try:
        eyes = trial.read_eyes()
        specs = [shape(len(details['body']), details['pairs']) for details in eyes.values()]
        qualification_results = qualification(eyes)
        runes = {}
        for language in SOURCES:
            titles, raw = load_runes(language)
            for mode in NORMALIZATIONS:
                key = f'{language}/{mode}'
                runes[key] = [normalize(text, mode) for text in raw]
                cells = census(runes[key], specs, normal, verifier=verifier)
                detailed[key] = [{'rune': title, 'chars': len(text), 'counts': row}
                                 for title, text, row in zip(titles, runes[key], cells)]
                primary[key] = summarize(cells)
        rng = random.Random(NULL_SEED)
        for _ in range(NULL_COUNT):
            ranks = list(range(len(LETTERS)))
            rng.shuffle(ranks)
            chart = dict(zip(LETTERS, ranks)) | {' ': normal[' ']}
            control_rows.append({'rank_order': ranks, 'counts': {key: summarize(census(text, specs, chart, None))
                                                                  for key, text in runes.items()}})
    except WallLimitReached:
        capped = True
    else:
        capped = False
    finally:
        signal.alarm(0)
    previous_scope_agreement = None
    if options.verify_with_sets:
        previous = json.loads((trial.RECEIPTS / 'source_windows.json').read_text(encoding='utf-8'))
        previous_scope_agreement = sum(primary[key] == row for key, row in previous['primary'].items() if key in primary)
        assert all(primary[key] == row for key, row in previous['primary'].items() if key in primary)
    bulk = trial.OUT / f'source_windows_by_rune{suffix}.json'
    trial.write_json(bulk, detailed)
    command = 'python3 -B scripts/work/W222/source_doubles.py'
    if options.verify_with_sets:
        command += ' --verify-with-sets'
    receipt = {'command': command, 'body_order': trial.SHORT_NAMES, 'verifier': verifier,
               'sources': {language: trial.manifest(path) for language, path in SOURCES.items()},
               'normalizations': NORMALIZATIONS, 'arms': ('starts', *ARMS), 'wall_seconds': round(time.monotonic() - started, 6),
               'primary': primary, 'qualification': qualification_results, 'capped': capped,
               'control_seed': NULL_SEED, 'plant_seed': PLANT_SEED, 'controls': control_rows,
               'previous_scope_agreement': previous_scope_agreement, 'details': trial.manifest(bulk)}
    trial.write_json(trial.RECEIPTS / f'source_windows{suffix}.json', receipt)
    print(f'{len(primary)} complete source scopes, {len(control_rows)} full control draws, cap: {capped}')


if __name__ == '__main__':
    main()
