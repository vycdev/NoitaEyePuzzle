"""Rebuild literal 83-card reset candidates from explicitly named sweep inputs."""

from collections import Counter
import csv
from functools import partial
from hashlib import sha256
from itertools import cycle, permutations, product
import json
from random import Random
import re
from time import process_time
from zlib import crc32

from card_trick_key_sweep import mixed
from kd2086_run import (ROOT, OUT, WORK, N, IDENTITY, awake, check, checkpoint,
                        environment, natural, pin, rank_map, read, scan, seed, stage_clock)
from tier1_game_seeded_keyword_autokey import A, P, crc_bzip2, draw, shuffled_alphabet
from tier1_game_seeded_xgak import removal_shuffle
from tier1_keyword_deck import initial_deck, normalized_keyword
from tier1_rc4_hold_deck import ksa
from tier1_solitaire83_cyclic import Solitaire
from kd2086_words import AZ, LOCAL

HISTORICAL = ROOT / 'results'
MENU = OUT / 'MENU.jsonl'
FROZEN = OUT / 'MENU_FREEZE.json'
CARD = HISTORICAL / 'card_trick_key_sweep_20261023/PROTOCOL.json'
DEV = HISTORICAL / 'developer_passphrases_20261024/KEYS.json'
OCT = HISTORICAL / 'tier1_keyword_rank_deck_20261010/KEY_TRIAL_ROWS.md'
ART = HISTORICAL / 'environmental_keys_20261025'
GAME = {'A': A, 'P': P, 'draw': draw}
DIRECT = ('numericmix', 'columnar')
SCHEDULE = ('rc4-utf8', 'solitaire-AZ')
WORD_SEEDS = tuple(f'{deck}-crc{variant}'
                   for deck, variant in product(('fisher-yates', 'removal'), range(4)))


def read_table(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def parse_registry():
    pattern = re.compile(r'^\| rank-mask insertion / (K\d+) \| ("(?:[^"\\]|\\.)*") \|')
    rows = []
    for line in OCT.read_text().splitlines():
        if match := pattern.match(line):
            rows.append((match[1], normalized_keyword(json.loads(match[2]))))
    assert len(rows) == len({key for _, key in rows}) == 1176
    return rows


def deck_from_values(values, mode):
    if mode == 'numeric-values-mix':
        prefix = tuple(dict.fromkeys(value % N for value in values))
        return bytes(prefix + tuple(label for label in range(N) if label not in prefix))
    assert mode == 'numeric-values-columnar'
    return bytes(sorted(range(N), key=lambda i: (values[i % len(values)], i)))


def recast(word, mode):
    if mode in DIRECT:
        return bytes(initial_deck(word, mode))
    if mode.startswith('alphabet-key-'):
        return bytes(initial_deck(mixed(word, AZ), mode.removeprefix('alphabet-key-')))
    if mode == 'rc4-utf8':
        return bytes(ksa(word.encode('utf-8')))
    if mode == 'solitaire-AZ':
        if set(word) <= set(AZ):
            return bytes(value-1 for value in Solitaire(N).key(word).deck)
        return None
    mode, variant = mode.split('-crc')
    variant = int(variant)
    value = (word if variant % 2 else word.lower()).encode('utf-8')
    key = 1 + (crc32(value) if variant < 2 else crc_bzip2(value)) % (P-1)
    if mode == 'fisher-yates':
        return bytes(shuffled_alphabet(key))
    assert mode == 'removal'
    return bytes(removal_shuffle(range(N), key, GAME)[0])


def candidate_rows():
    rows = {}
    for path in (ART/'CANDIDATES.csv', ART/'material_addendum/CANDIDATES.csv'):
        for row in read_table(path):
            radix = int(row['radix'] or 0)
            values = tuple(map(int, row['values'] if radix else row['values'].split()))
            record = radix, values
            assert rows.setdefault(row['candidate'], record) == record
    assert len(rows) == 973
    return rows


def art_forms():
    words = {}
    candidates = []
    for identifier, (radix, raw) in candidate_rows().items():
        for reverse in (False, True):
            values = raw[::-1] if reverse else raw
            maps = permutations(range(radix)) if radix else (None,)
            for mapping in maps:
                numeric = tuple(mapping[value] for value in values) if mapping else values
                origin = [identifier, 'reverse' if reverse else 'forward', mapping]
                candidates.append((numeric, origin))
                if radix:
                    spellings = [''.join(map(str, numeric)), ''.join(chr(65+x) for x in numeric)]
                else:
                    spellings = [' '.join(map(str, numeric))]
                    if max(numeric) <= 9:
                        spellings.append(''.join(map(str, numeric)))
                    if max(numeric) <= 25:
                        spellings.append(''.join(chr(65+x) for x in numeric))
                for word in spellings:
                    words.setdefault(word, origin)
    assert len(words) == 7630
    return words, candidates


def affine_orbit(rank):
    inverse = pow((rank[1]-rank[0]) % N, -1, N)
    return bytes(((x-rank[0])*inverse) % N for x in rank)


def choose_from_list(name, items):
    items = list(items)
    Random(seed('menu', name)).shuffle(items)
    return iter(items)


def dictionary_draws(words, modes, group, languages):
    rng = Random(seed('menu', group))
    modes = list(modes)
    rng.shuffle(modes)
    for mode, lang in cycle(product(modes, languages)):
        label = rng.randrange(len(words[lang]))
        word = words[lang][label]
        yield [group, lang, label, mode, word], recast(word, mode)


def pair_draws(frequent):
    rng = Random(seed('menu', 'dictionary-pairs'))
    for lang in cycle(('en', 'fi')):
        a, b = (rng.randrange(5000) for _ in range(2))
        word = frequent[lang][a] + frequent[lang][b]
        yield ['dictionary-pairs', lang, [a, b], 'numericmix', word], recast(word, 'numericmix')


def candidate_groups():
    rank_words = parse_registry()
    developer = [(row['id'], row['key']) for row in read(DEV)['keys']]
    assert len(developer) == 177
    card = read(CARD)
    anchors = []
    for label, word in card['candidates'].items():
        for mode in (*DIRECT, 'alphabet-key-numericmix', 'alphabet-key-columnar',
                     'solitaire-AZ'):
            anchors.append((['altar-card-trick', label, mode, word], recast(word, mode)))
        alpha = card['keyed_alphabets'][label]
        anchors.append((['altar-card-trick', label+'-keyed-alphabet', 'solitaire-AZ', alpha],
                        recast(alpha, 'solitaire-AZ')))
    for name, literals in (('developer-procedures', developer),
                           ('oct10-rank-mask', rank_words[:8])):
        for (identifier, word), mode in product(literals, DIRECT):
            anchors.append(([name, identifier, mode, word], recast(word, mode)))

    arts, counts = art_forms()
    groups = {}
    groups['oct10-rank-mask'] = choose_from_list('oct10-rank-mask',
        ((['oct10-rank-mask', identifier, mode, word], recast(word, mode))
         for (identifier, word), mode in product(rank_words[8:], DIRECT)))
    groups['developer-sweeps'] = choose_from_list('developer-sweeps',
        ((['developer-sweeps', identifier, mode, word], recast(word, mode))
         for (identifier, word), mode in product(developer,
            (*SCHEDULE, *WORD_SEEDS[1:], 'alphabet-key-numericmix', 'alphabet-key-columnar'))
         if not mode.endswith('crc0')))
    art_decks = [
        (['environmental-ASCII', origin, mode, word], recast(word, mode))
        for (word, origin), mode in product(arts.items(), DIRECT)
    ]
    for values, origin in counts:
        for mode in ('numeric-values-mix', 'numeric-values-columnar'):
            art_decks.append((['environmental-numeric', origin, mode], deck_from_values(values, mode)))
    groups['environmental-literals'] = choose_from_list('environmental-literals', art_decks)
    # Legacy word-to-CRC constructors are fixed spellings, not seed searches.
    # The separate all-RNG integer-seed banks were never keyword-mixed resets.
    art_words = list(arts)
    rng = Random(seed('menu', 'environmental-word-schedules'))
    def art_schedules():
        for mode in cycle((*SCHEDULE, *tuple(m for m in WORD_SEEDS if not m.endswith('crc0')))):
            word = art_words[rng.randrange(len(art_words))]
            yield ['environmental-word-schedules', arts[word], mode, word], recast(word, mode)
    groups['environmental-word-schedules'] = art_schedules()

    coverage = read(LOCAL/'provenance.json')
    singles = {}
    frequencies = {}
    for lang in ('en', 'fi'):
        names = [f'wordfreq_{lang}', f'kalevala_{lang}',
                 'english_dwyl' if lang == 'en' else 'finnish_kotus']
        words = set()
        for name in names:
            if spec := coverage['restored'].get(name):
                path = ROOT/spec['path']
                assert pin(path) == {k: spec[k] for k in ('path', 'bytes', 'sha256')}
                words.update(path.read_text(encoding='utf-8').splitlines())
        singles[lang] = sorted(words)
        frequencies[lang] = read(LOCAL/f'frequent_{lang}.json')
    groups['dictionary-one-word'] = dictionary_draws(singles,
        (*DIRECT, 'alphabet-key-numericmix', 'alphabet-key-columnar', *SCHEDULE, *WORD_SEEDS),
        'dictionary-one-word', ('en', 'fi'))
    groups['dictionary-pairs'] = pair_draws(frequencies)
    # Registry entries were among the raw supplemental spellings. Their recorded
    # per-word rows are available even where the supplemental union is absent.
    groups['dictionary-game-registry'] = choose_from_list('dictionary-game-registry',
        ((['dictionary-game-registry', identifier, mode, word], recast(word, mode))
         for (identifier, word), mode in product(rank_words,
            ('rc4-utf8', 'solitaire-AZ', *WORD_SEEDS,
             'alphabet-key-numericmix', 'alphabet-key-columnar'))))
    return anchors, groups, coverage, {
        'oct10_registry_words': len(rank_words), 'developer_spellings': len(developer),
        'altar_candidates': len(card['candidates']), 'art_profiles': 973,
        'art_literal_spellings': len(arts), 'art_numeric_views': len(counts),
        'available_dictionary_words_by_language': {key: len(value) for key, value in singles.items()},
        'recorded_ordered_pair_declarations': 50_000_000,
    }


def archive_natural_orbits():
    f2 = natural('F2')
    return {affine_orbit(f2[k:k+N]) for k in range(0, len(f2), N)}


def sample_menu():
    deadline = stage_clock(2)
    anchors, groups, restored, source_counts = candidate_groups()
    forbidden = archive_natural_orbits()
    entries = {}
    skipped = Counter()

    def add(candidate):
        origin, deck = candidate
        if deck is None:
            skipped['unsupported'] += 1
            return False
        assert sorted(deck) == list(range(N))
        rank = rank_map(deck)
        if affine_orbit(rank) in forbidden:
            skipped['natural_orbit'] += 1
            return False
        if rank in entries:
            skipped['exact_duplicate'] += 1
            return False
        entries[rank] = origin
        return True

    for row in anchors:
        add(row)
    order = tuple(groups)
    while len(entries) < 3000:
        for group in order:
            check(deadline)
            while not add(next(groups[group])):
                check(deadline)
            if len(entries) == 3000:
                break
    return entries, restored, source_counts, skipped, order


def time_scan(entries, window, deadline):
    timing = Random(seed('synthetic-timing-only', window))
    glyphs = bytes(timing.randrange(N) for _ in range(323))
    ranks = b''.join(entries)
    ndraws = 16
    renames = b''.join(bytes(timing.sample(range(N), N)) for _ in range(ndraws))
    start_wall, start_cpu = awake(), process_time()
    scan(glyphs, ranks, (window,), renames, deadline=deadline)
    wall, cpu = awake()-start_wall, process_time()-start_cpu
    return dict(wall_seconds=wall, cpu_seconds=cpu, relabellings=ndraws, decks=len(entries),
                timing_data='Independent uniform glyph bytes, synthetic timing only')


def freeze(window):
    deadline = stage_clock(2)
    assert not MENU.exists() and not FROZEN.exists()
    entries, restored, source_counts, skipped, order = sample_menu()
    timing = time_scan(entries, window, deadline)
    budget = deadline - awake() - 100
    extrapolated = timing['wall_seconds'] * (120*201 / timing['relabellings'])
    cap = min(3000, int(3000 * (2 * budget) / (1.15 * extrapolated)))
    if cap < 1:
        raise TimeoutError('Stage 2 has no awake time for a timed keyword panel')
    selected = list(entries.items())[:cap]
    with MENU.open('x', encoding='utf-8') as stream:
        for index, (rank, origin) in enumerate(selected):
            stream.write(json.dumps(dict(index=index, rank=rank.hex(), source=origin),
                                    separators=(',', ':'), ensure_ascii=False)+'\n')
    checkpoint('MENU_FREEZE', cutoff=window, status='FROZEN', decks=len(selected),
               settings=len(selected)*82, advances=list(range(1, 83)), eye_reads=0,
               menu=pin(MENU), packed_rank_sha256=sha256(b''.join(rank for rank, _ in selected)).hexdigest(),
               benchmark=timing, estimated_one_worker_seconds_at_3000=extrapolated,
               selection=('Keep exact card-trick and direct developer decks and first eight rank-mask '
                          'keywords first, then round-robin across named source groups. Within finite '
                          'groups use a frozen seeded shuffle; sample the large dictionary draws by '
                          'seeded word or pair index and constructor. Reject exact duplicates and '
                          'the whole affine orbit of F/F2 ranks. Truncate at the benchmark budget.'),
               selection_order=order, selected_sources=dict(Counter(row[0] for _, row in selected)),
               skipped_during_selection=dict(skipped), inputs=restored, source_counts=source_counts,
               unavailable_or_outside_scope=[
                   'Exact October/current game dictionary components and complete Noita supplemental union '
                   'require game assets absent here. The tracked 1,176-key registry contributes its documented spellings.',
                   'Altar A–Z transcription candidates without a recorded 83-card construction; '
                   'the linked card-trick recipes provide the tested lifts.',
                   'Integer artwork seed searches and action banks are separate historical settings. '
                   'Only recorded literal rank/reset recipes and direct word-to-CRC resets enter this menu.',
               ],
               source_pins=[pin(path) for path in (CARD, DEV, OCT, ART/'CANDIDATES.csv',
                   ART/'material_addendum/CANDIDATES.csv', ROOT/'scripts/kd2086_words.py',
                   ROOT/'scripts/kd2086_menu.py', ROOT/'scripts/kd2086_score.cpp',
                   ROOT/'scripts/tier1_keyword_deck.py', ROOT/'scripts/tier1_rc4_hold_deck.py',
                   ROOT/'scripts/tier1_solitaire83_cyclic.py',
                   ROOT/'scripts/tier1_game_seeded_keyword_autokey.py',
                   ROOT/'scripts/tier1_game_seeded_xgak.py')])


def open_menu():
    frozen = read(FROZEN)
    assert pin(MENU) == frozen['menu']
    rows = [json.loads(line) for line in MENU.read_text().splitlines()]
    ranks = b''.join(bytes.fromhex(row['rank']) for row in rows)
    assert len(rows) == frozen['decks'] and sha256(ranks).hexdigest() == frozen['packed_rank_sha256']
    return ranks, rows


if __name__ == '__main__':
    environment(WORK/'tmp')
    freeze(32)
