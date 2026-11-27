"""Frozen known-key reset plants and step 1961's two non-reset controls."""

from collections import defaultdict
from itertools import product
from pathlib import Path
from random import Random
import re
import unicodedata

from cz1759_model import prefix_lengths, signature_hits
from mk1961_practice import SPACE, build_bank, build_template, canonical, decrypt, panel
from nc1957_model import audit
from nc1957_run import digest, read
from sr1964_model import Key, Rules, physical
from sr1964_toys import key_witness


CORPORA = {'EN': 'data/reference_texts/kalevala_english_pg5186.txt',
           'FI': 'data/reference_texts/kalevala_finnish_pg7000.txt'}
ARMS = ('reset', 'Separator16', 'W4')
RULES = Rules()
PREFIX = 28
PERIOD = 4


def dictionary(path):
    source = Path(path).read_text(encoding='utf-8').lower()
    normalized = unicodedata.normalize('NFKD', source)
    text = ''.join(c for c in normalized if not unicodedata.combining(c))
    words = sorted(set(re.findall(r'[a-z]+', text)))
    return {n: [word for word in words if len(word) == n] for n in range(1, 13)}


def clusters(indices, related):
    groups = []
    for i in indices:
        for group in groups:
            if related(group[0], i):
                group.append(i)
                break
        else:
            groups.append([i])
    return groups


def split_words(pool, same, count, rng):
    families = defaultdict(lambda: defaultdict(list))
    for word in pool:
        families[word[:same]][word[same]].append(word)
    chosen = rng.choice([group for group in families.values() if len(group) >= count])
    return [rng.choice(chosen[c]) for c in rng.sample(list(chosen), count)]


def opening(frame, words, rng):
    """Plant the exact opening tree within standard four-cell word blocks."""
    result = [''] * len(frame.lengths)
    depths = {(i, j): t for i, j, t in frame.forks}
    for t in range(0, PREFIX, PERIOD):
        for members in clusters(range(len(result)), lambda i, j: depths[i, j] >= t):
            groups = clusters(members, lambda i, j: depths[i, j] >= t + PERIOD)
            shared = (depths[groups[0][0], groups[1][0]] - t) if len(groups) > 1 else 0
            assert 0 <= shared < PERIOD - 1
            chosen = (split_words(words[3], shared, len(groups), rng) if len(groups) > 1
                      else [rng.choice(words[3])])
            for group, word in zip(groups, chosen, strict=True):
                for i in group:
                    result[i] += word + ' '
    return result


def copy_regions(frame, indices):
    """Try to align literal-copy blocks and their word starts at the given locations."""
    intervals = defaultdict(list)
    for k in indices:
        i, s, j, t, n = frame.windows[k]
        intervals[i].append((s, s + n))
        intervals[j].append((t, t + n))
    regions = []
    for i, spans in sorted(intervals.items()):
        for lo, hi in sorted(spans):
            if regions and regions[-1][0] == i and lo - regions[-1][2] <= 2 * (PERIOD - 1) + 1:
                old_i, old_lo, old_hi = regions.pop()
                regions.append((old_i, old_lo, max(hi, old_hi)))
            else:
                regions.append((i, lo, hi))

    def find(body, t):
        return next(r for r, (i, lo, hi) in enumerate(regions) if i == body and lo <= t < hi)

    edges = defaultdict(list)
    for k in indices:
        i, s, j, t, _ = frame.windows[k]
        a, b = find(i, s), find(j, t)
        edges[a].append((b, s - t))
        edges[b].append((a, t - s))

    offsets = {}
    components = []
    for r in range(len(regions)):
        if r in offsets:
            continue
        offsets[r] = 0
        todo = [r]
        for a in todo:
            for b, delta in edges[a]:
                proposed = offsets[a] + delta
                if b not in offsets:
                    offsets[b] = proposed
                    todo.append(b)
                elif offsets[b] != proposed:
                    return None
        components.append(todo)

    for phases in product(range(PERIOD), repeat=len(components)):
        rows = [[] for _ in frame.lengths]
        for group, (component, phase) in enumerate(zip(components, phases, strict=True)):
            for r in component:
                i, lo, hi = regions[r]
                offset = offsets[r] - phase
                lo -= (lo + offset) % PERIOD
                hi += (-hi - offset) % PERIOD
                rows[i].append((lo, hi, group, offset))
        good = True
        for i, row in enumerate(rows):
            row.sort()
            end = PREFIX
            for lo, hi, _, _ in row:
                if lo - end < 0 or lo - end == 1:
                    good = False
                    break
                end = hi
            if end >= frame.lengths[i]:
                good = False
        if good:
            return rows
    return None


def window_plan(frame, rng):
    """Greedily retain copy windows with a consistent four-cell word layout."""
    order = list(range(len(frame.windows)))
    rng.shuffle(order)
    picked = []
    for k in order:
        if copy_regions(frame, [*picked, k]) is not None:
            picked.append(k)
    return sorted(picked), copy_regions(frame, picked)


def gap_words(n, words, rng):
    """Make n cells ending in a space, using mostly three-letter words."""
    if n == 0:
        return ''
    sizes = [l for l in words if l + 1 <= n and (n - l - 1) % PERIOD == 0]
    length = min(sizes) if rng.randrange(5) else rng.choice(sizes)
    lengths = [3] * ((n - length - 1) // PERIOD)
    lengths.insert(rng.randrange(len(lengths) + 1), length)
    return ''.join(rng.choice(words[k]) + ' ' for k in lengths)


def fill(frame, regions, words, rng):
    rows = opening(frame, words, rng)
    linked = {}
    whole_tails = []
    for i, row in enumerate(rows):
        for lo, hi, group, offset in regions[i]:
            row += gap_words(lo - len(row), words, rng)
            for t in range(lo, hi, PERIOD):
                label = group, t + offset
                if label not in linked:
                    linked[label] = rng.choice(words[3])
                row += linked[label] + ' '
        rest = frame.lengths[i] - len(row)
        choices = [l for l in range(1, min(rest, 12) + 1) if rest - l != 1]
        last = min(choices, key=lambda l: ((rest - l) % PERIOD != 0, abs(l - 3), l))
        if rng.randrange(3) == 0:
            last = rng.choice(choices)
        row += gap_words(rest - last, words, rng)
        possible = [last]
        if last < 12 and rng.randrange(2) == 0:
            possible.extend(range(last + 1, 13))
        word = rng.choice(words[rng.choice(possible)])
        whole_tails.append(word)
        rows[i] = row + word[:last]
    return rows, whole_tails


def plant(frame, words, seed, tick):
    rng = Random(seed)
    picked, regions = window_plan(frame, rng)
    plain, tails = fill(frame, regions, words, rng)
    text = [[0 if c == ' ' else ord(c) - 96 for c in row] for row in plain]
    assert prefix_lengths(text) == list(frame.forks)
    for attempt in range(1, 501):
        tick()
        bank = build_bank(rng)
        shift = bank[0]
        readers = tuple((site - shift) % RULES.cards for site in bank)
        key = Key(tuple(rng.sample(range(RULES.cards), RULES.cards)), readers)
        cipher = [physical(row, key) for row in text]
        if all(a != b for row in cipher for a, b in zip(row, row[1:])):
            break
    else:
        raise RuntimeError('Frozen reset plant exhausted its zero-double key redraws')
    audit(cipher, frame, False)
    literal = []
    patterns = []
    for k, (i, s, j, t, n) in enumerate(frame.windows):
        a, b = cipher[i][s:s + n], cipher[j][t:t + n]
        if a == b:
            literal.append(k + 1)
        if canonical(a) == canonical(b):
            patterns.append(k + 1)
    assert set(k + 1 for k in picked) <= set(literal) <= set(patterns)
    detected = set(signature_hits(cipher))
    witness = key_witness(cipher, text, key, RULES)
    info = dict(key_attempts=attempt, intended_copy_windows=[k + 1 for k in picked],
                literal_windows=literal, pairwise_isomorphic_windows=patterns,
                exact_detector_windows=[i + 1 for i, window in enumerate(frame.windows) if window in detected],
                word_lengths=sorted({len(word) for row in plain for word in row.split()}),
                spaces=sum(row.count(' ') for row in plain),
                truncated_final_words=sum(len(word) > len(row.split()[-1])
                                          for row, word in zip(plain, tails, strict=True)))
    return cipher, dict(ranks=text, known=witness), info


def control(frame, arm, template, seed, tick):
    rng = Random(seed)
    for attempt in range(1, 201):
        tick()
        trial = rng.getrandbits(64)
        cipher, key, info = panel(arm, frame, template, trial, replay=True)
        text = [decrypt(row, key) for row in cipher]
        if all(row[-1] != SPACE for row in text):
            break
    else:
        raise RuntimeError(f'Frozen {arm} control exhausted its terminal filter')
    signatures = template[2]
    for (i, s, j, t, n), target in zip(frame.windows, signatures, strict=True):
        assert canonical(cipher[i][s:s + n]) == canonical(cipher[j][t:t + n]) == target
    return cipher, dict(ranks=text), dict(generator_seed=trial, terminal_attempts=attempt,
                                          pattern_matches=len(signatures), **info)


def load_template(cache, expected, frame, tick):
    if cache.is_file():
        text, readers, signatures = read(cache)
        template = text, readers, list(map(tuple, signatures))
    else:
        template = build_template(frame, tick)
    assert digest(template) == expected
    return template
