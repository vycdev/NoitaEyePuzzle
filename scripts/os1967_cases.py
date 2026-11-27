"""Local public-corpus priors and matched synthetic Noita practice sheets."""

from collections import Counter, defaultdict
from math import log
from pathlib import Path
from random import Random
import re
import unicodedata

from cz1759_model import prefix_lengths, signature_hits
from el1774_model import paired_moves
from fm1577_common import decrypt as inverse_rows, encrypt as forward_rows
from mk1961_practice import SPACE, build_bank, canonical, decrypt, encrypt, make_key, panel
from nc1957_model import audit

CORPORA = {
    'EN': 'data/reference_texts/kalevala_english_pg5186.txt',
    'FI': 'data/reference_texts/kalevala_finnish_pg7000.txt',
}
ARMS = ('EN12', 'FI12', 'FI16')
KS = (12, 18, 24)


def words(path):
    text = Path(path).read_text(encoding='utf-8')
    body = text.split('*** START OF THE PROJECT GUTENBERG EBOOK ', 1)[1]
    body = body.split('\n', 1)[1].split('*** END OF THE PROJECT GUTENBERG EBOOK ', 1)[0]
    normalized = unicodedata.normalize('NFKD', body.lower())
    normalized = ''.join(c for c in normalized if not unicodedata.combining(c))
    return re.findall(r'[a-z]+', normalized)


def prior(tokens, limit):
    raw = Counter(map(len, tokens))
    # Add one occurrence of each admitted length. At age a, condition on L >= a.
    freq = [0] + [raw[a] + 1 for a in range(1, limit + 1)]
    costs = []
    for age in range(limit + 1):
        stay = sum(freq[age + 1:])
        stop = freq[age]
        costs.append([round(log(n / (stay + stop), 0.8)) if n else None for n in (stay, stop)])
    return dict(raw_lengths=[raw[i] for i in range(1, limit + 1)], tokens=len(tokens), costs=costs)


def prefix_options(tokens):
    choices = defaultdict(Counter)
    for token, frequency in Counter(token for token in tokens if len(token) <= 12).items():
        for a, next_letter in enumerate(token + ' '):
            choices[token[:a]][next_letter] += frequency
    return choices


def make_opening(frame, choices, rng, tick):
    """Fill the published prefix tree with distinct corpus-trie continuations at forks."""
    n = len(frame.lengths)
    depth = {(i, j): t for i, j, t in frame.forks}
    horizon = max(depth.values()) + 1
    groups = {}
    for t in range(horizon):
        for i in range(n):
            groups[i, t] = min([i] + [j for j in range(i) if depth[j, i] > t])

    def build(t, bodies, prefix):
        tick()
        if t == horizon:
            return {i: '' for i in bodies}
        buckets = defaultdict(list)
        for i in bodies:
            buckets[groups[i, t]].append(i)
        if len(choices[prefix]) < len(buckets):
            return None
        shuffled = sorted(choices[prefix], key=lambda c: -log(1.0 - rng.random()) / choices[prefix][c])

        def siblings(todo, available):
            if not todo:
                return {}
            head, *tail = todo
            for c in available:
                child = build(t + 1, head, '' if c == ' ' else prefix + c)
                if child is None:
                    continue
                remainder = siblings(tail, [x for x in available if x != c])
                if remainder is not None:
                    return {**remainder, **{i: c + suffix for i, suffix in child.items()}}
            return None

        return siblings(list(buckets.values()), shuffled)

    result = build(0, list(range(n)), '')
    assert result is not None
    return [result[i] for i in range(n)]


def plant(frame, tokens, seed, tick):
    rng = Random(seed)
    choices = prefix_options(tokens)
    opening = make_opening(frame, choices, rng, tick)
    tails = [token for token in tokens if len(token) <= 12]
    ranks = []
    for row, length in zip(opening, frame.lengths, strict=True):
        while len(row) < length:
            available = choices[row.split(' ')[-1]]
            row += rng.choices(tuple(available), weights=tuple(available.values()))[0]
            if row[-1] == ' ':
                row += rng.choice(tails)
        ranks.append([SPACE if c == ' ' else ord(c) - ord('a') for c in row[:length]])
    assert prefix_lengths(ranks) == list(frame.forks)
    for attempt in range(1, 201):
        tick()
        bank = build_bank(rng)
        key = make_key('Separator16', bank, rng)
        cipher = [encrypt(row, key) for row in ranks]
        if all(a != b for row in cipher for a, b in zip(row, row[1:])):
            break
    else:
        raise RuntimeError('Plant could not draw a zero-double key within 200 tries')
    assert all(decrypt(row, key) == true for row, true in zip(cipher, ranks, strict=True))
    audit(cipher, frame, False)
    return cipher, ranks, dict(key_attempts=attempt, spaces=[row.count(SPACE) for row in ranks])


def control(frame, which, template, seed, tick):
    """Use the 1961 protected profiles; independently keyed L1249 replays their source."""
    rng = Random(seed)
    trial = rng.getrandbits(64)
    donor = 'W4' if which == 'W4' else 'Separator16'
    cipher, key, info = panel(donor, frame, template, trial, replay=True)
    ranks = [decrypt(row, key) for row in cipher]
    if which == 'L1249':
        bank = build_bank(rng)
        reset, _, moves, _, _ = paired_moves(which, bank, bank, rng.getrandbits(64), tick)
        cipher = forward_rows(ranks, reset, moves, bank)
        assert inverse_rows(cipher, reset, moves, bank) == ranks
    audit(cipher, frame, which == 'W4' and 'anchors')
    matches = sum(canonical(cipher[i][s:s + w]) == canonical(cipher[j][t:t + w]) == reference
                  for (i, s, j, t, w), reference in zip(frame.windows, template[2], strict=True))
    info = dict(donor_seed=trial, observed_detector_windows=len(signature_hits(cipher)),
                exact_template_windows=matches, **info)
    return cipher, ranks, info


def space_masks(rows, k):
    return [sum(1 << t for t, rank in enumerate(row[:k]) if rank == SPACE) for row in rows]
