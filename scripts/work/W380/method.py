"""Frozen packet inputs and truth-free selectors for W380."""

from collections import Counter, defaultdict
from itertools import accumulate
from math import comb
from pathlib import Path
import random
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W358'))

import design
import anchor
from coverage import block_fingerprint, chart_fingerprint
from experiment import read_tales, split_chapters
from replay import grimm
from common import TicketCap, cap

from design import (
    ALPHABET, FRAME, KALEVALA, LENGTHS, OFFSETS, RETOOL, SIZE, WIDTH, WINDOWS,
    BookDraws, Cap, book_runes, catalogue, check, cpu, disclose, encode_source, epic,
    fingerprint, framing, hidden_names, historical, load, pack, physical, pin, sha, unpack, utc,
)

HERE = Path(__file__).resolve().parent
BULK = ROOT / 'generated/work_W380'
RESULTS = ROOT / 'results/work/W380'
NOTE = ROOT / 'notes/work/WORK_W380.md'
PROSE = ROOT / 'data/raw/gutenberg_45046_finnish.txt'
PRIOR = [ROOT / f'results/work/W305/{name}.json' for name in ('primary', 'interaction', 'orders')]
CASE_CPU = 180.0
SEED = 'W380:20261205'
PACKETS = 16
GENRE = 'prose'


def rng(tag, genre, packet):
    return random.Random(f'{SEED}:{tag}:{genre}:{packet}')


# Reuse W358's tie-breaking and group order with this experiment's seed namespace.
design.rng = rng
anchor.rng = rng
design.BULK = BULK


def native_tools():
    return design.prepare_native()


def reserved():
    return sorted({tuple(position) for path in PRIOR for row in load(path)['tickets']
                   for position in row.get('positions', {}).get(GENRE, [])})


def prose_splits(independent=False):
    chapters = grimm() if independent else read_tales()[0]
    if not independent:
        return split_chapters(chapters)
    positions = tuple(accumulate(map(len, chapters), initial=0))
    size = positions[-1]
    splits = {}
    for tag, start, end in (('train', 0, size // 3), ('cal', size // 3, 2 * size // 3)):
        splits[tag] = [(i, max(0, start - lo), text[max(0, start - lo):end-lo])
                       for i, (text, lo, hi) in enumerate(zip(chapters, positions, positions[1:]), 1)
                       if hi > start and lo < end]
    return splits


def samplers(independent=False):
    parts = prose_splits(independent)
    prior = reserved()
    result = []
    for label in ('cal', 'train'):
        rows = parts[label]
        intervals = {section: (start, start + len(piece)) for section, start, piece in rows}
        overlaps = []
        for section, at, width in prior:
            if section in intervals:
                start, end = intervals[section]
                lo, hi = max(at, start), min(at + width, end)
                if lo < hi:
                    overlaps.append((section, lo, hi - lo))
        # BookDraws uses a full chapter and a left origin. Pad the unobservable
        # prefix only, since a split's eligible right edge may fall inside a chapter.
        full = [(s, start, ' ' * start + piece) for s, start, piece in rows]
        result.append(BookDraws(full, overlaps, GENRE, independent=independent))
    return result


def training_text(independent=False):
    rows = (epic() if independent else book_runes('FI')[0])[:16]
    assert sum(len(row) - 3 for row in rows) == 153_436
    return rows


def undertake(row, phase, work):
    """Share one combined CPU budget between all phases of an individual packet."""
    started = cpu()
    remaining = CASE_CPU - sum(row.get('cpu', {}).values())
    try:
        with cap(remaining):
            value = work(started + remaining)
            check(started + remaining)
    except (Cap, TicketCap):
        row['status'] = f'{phase}-cpu-cap'
        value = None
    row.setdefault('cpu', {})[phase] = cpu() - started
    return value


def selection(vectors, hidden, packet, deadline, independent=False):
    unordered = frozenset(vectors)
    if not independent:
        center, distances = anchor.center(unordered)
        choice = anchor.anchored_crop(unordered, center, hidden, deadline)
        reps = anchor.representatives(choice, center, GENRE, packet)[:SIZE]
        (_, body, offset, _), groups = choice
        start = OFFSETS[body] + offset
        patterns = [fingerprint(v[start:start + WIDTH]) for v in reps]
    else:
        center, distances = anchor.packed_center(unordered, deadline)
        choice = anchor.anchored_crop(unordered, center, hidden, deadline, independent=True)
        (_, body, offset, _), groups = choice
        start = OFFSETS[body] + offset
        anchor_group = block_fingerprint(center[start:start + WIDTH])
        representatives = rng('anchor-representatives', GENRE, packet)
        entries = []
        for pattern, group in sorted(groups.items()):
            if pattern != anchor_group:
                ordered = sorted(group)
                entries.append((pattern, ordered[representatives.randrange(len(ordered))]))
        rng('anchor-order', GENRE, packet).shuffle(entries)
        retained = [(anchor_group, center), *entries[:SIZE - 1]]
        rng('anchor-display', GENRE, packet).shuffle(retained)
        patterns, reps = map(list, zip(*retained))
    return dict(anchor=center, center_count=sum(v == distances[center] for v in distances.values()),
                rank=choice[0], start=start, groups=[tuple(sorted(groups[g])) for g in patterns],
                representatives=reps)


def second_crop(first, hidden, deadline, independent=False, match=True):
    """Maximize new within-group separations at a disjoint second position."""
    groups = first['groups']
    first_start = first['start']
    cache = {}
    current = None
    possible = sum(comb(len(group), 2) for group in groups)
    eligible = 0
    for body, offset, start in WINDOWS:
        if offset == 0:
            check(deadline)
        if start < first_start + WIDTH and first_start < start + WIDTH:
            continue
        profiles = set()
        collisions = 0
        for group in groups:
            counts = Counter()
            for vector in group:
                crop = vector[start:start + WIDTH]
                if crop not in cache:
                    if independent:
                        tally = Counter(crop)
                        profile = tuple(sorted(tally[s] for s in hidden))
                        pattern = block_fingerprint(crop, hidden)
                    else:
                        profile = tuple(sorted(crop.count(s) for s in hidden))
                        pattern = chart_fingerprint(crop, hidden)
                    cache[crop] = profile, pattern
                profile, pattern = cache[crop]
                profiles.add(profile)
                if match and len(profiles) > 1:
                    break
                if independent:
                    collisions += counts[pattern]
                counts[pattern] += 1
            if match and len(profiles) > 1:
                break
            if not independent:
                collisions += sum(comb(n, 2) for n in counts.values())
        else:
            eligible += 1
            split = possible - collisions
            if current is None or split > current['split_pairs']:
                current = dict(body=body, offset=offset, start=start, profiles=sorted(profiles),
                               split_pairs=split, possible_pairs=possible)
    if current is not None:
        current['eligible_starts'] = eligible
    return current


def controls(vectors, starts, mapping, hidden, names, donor_sampler, packet):
    by_name = {name: site for site, name in enumerate(mapping) if name >= 0}
    order = names[:]
    rng('unrelated-chart', GENRE, packet).shuffle(order)
    by_name.update(zip(order, hidden))
    unrelated, shuffles, positions = [], [], []
    for crop_index, start in enumerate(starts):
        raws = sorted({v[start:start + WIDTH] for v in vectors})
        pos, text = donor_sampler.draw([WIDTH] * len(raws), rng(f'unrelated-{crop_index}', GENRE, packet))
        positions.extend(pos)
        if text is None:
            return positions, None
        unrelated.append({v.hex(): encode_source([s], ALPHABET, by_name).hex() for v, s in zip(raws, text)})
        permutation = list(range(WIDTH))
        rng(f'shuffled-donor-{crop_index}', GENRE, packet).shuffle(permutation)
        shuffles.append(permutation)
    return positions, dict(unrelated=unrelated, shuffles=shuffles)


def ordered_vectors(first):
    return sorted(v for group in first['groups'] for v in group)


def draw(encoder, body_sampler, names, packet, deadline, executable):
    positions, text = body_sampler.draw(LENGTHS, rng('windows', GENRE, packet))
    row = dict(positions=positions, status='source-cap')
    if text is None:
        return row, None
    key, ring, truth, cipher, hidden = design.plant(encoder, text, names, GENRE, packet)
    row.update(status='frame-reject', framing=framing(cipher))
    if any(row['framing'].values()):
        return row, None
    counts, witnesses = catalogue(executable, key, ring, cipher, truth, hidden, names, encoder, deadline)
    first = selection(witnesses, hidden, packet, deadline)
    vectors = ordered_vectors(first)
    first_rank = first['rank']
    row.update(status='underfilled', catalogue=counts, catalogue_size=len(witnesses),
               catalogue_digest=sha(b''.join(sorted(witnesses))),
               first=dict(body=first_rank[1], offset=first_rank[2], profile=first_rank[3],
                          available_groups=-first_rank[0], group_sizes=list(map(len, first['groups'])),
                          anchor_multiplicity=first['center_count'], retained_vectors=len(vectors)))
    if len(first['groups']) == SIZE:
        row['second'] = second_crop(first, frozenset(hidden), deadline)
        row['status'] = 'ready' if row['second'] else 'no-matched-crop'
    answer = dict(key=key, ring=ring, cipher=cipher, truth=truth.hex(), anchor=first['anchor'].hex(),
                  retained_witnesses=[witnesses[v] for v in vectors])
    disclosed = dict(language='FI', sites=[site for site, used in enumerate(ring['bank']) if used],
                     mapping=disclose(ring, names), hidden_names=names, starts=[first['start']],
                     vectors=[v.hex() for v in vectors],
                     representatives=[vectors.index(v) for v in first['representatives']])
    if row.get('second') is not None:
        disclosed['starts'].append(row['second']['start'])
    return row, (answer, disclosed)
