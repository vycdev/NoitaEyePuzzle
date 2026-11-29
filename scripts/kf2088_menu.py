"""Enumerate and exactly deduplicate the recorded literal reset candidates."""

from collections import Counter
import csv
from itertools import cycle, permutations, product
import json
from random import Random
import re
import shutil
import struct
import subprocess
from time import process_time

from card_trick_key_sweep import mixed, tail_shuffle
import kd2086_menu as old_menu
from kf2088_run import (ARCHIVE, CELLS, EYE_RENAMES, IDENTITY, MENU, N, OUT, PACKED,
                        PILOT_RENAMES, ROOT, SCORE, WORK, awake, checkpoint, deadline,
                        make_pair, old, pin, read, renames, scan, seed, tick, verify)

POOL = WORK/'pool-work'
NATIVE = ROOT/'scripts/kf2088_pool.cpp'
PURHO = ROOT/'results/purho_card_magic_20261023/DECKS.json'
FARO_NOTES = tuple(ROOT/'notes'/f'{name}_202610{day}.md' for name, day in (
    ('ODD_FARO_PREFLIGHT', 16), ('SPARSE_FARO_LITERAL', 16),
    ('TAIL_FARO_ARBITRARY_BOOK', 16), ('VARIABLE_RIFFLE_DECK', 16),
    ('PURHO_CARD_MAGIC', 23), ('RAPID_FIRE_MARATHON_2', 25)))
BANK_SOURCE = ROOT/'scripts/rapid_fire_marathon_2_20261025.py'
GROUPS = ('faro-packet', 'developer-registry', 'environmental', 'kalevala',
          'frequent', 'dictionary-pairs', 'full-dictionaries')
MODES = (*old_menu.DIRECT, 'alphabet-key-numericmix', 'alphabet-key-columnar',
         *old_menu.SCHEDULE, *old_menu.WORD_SEEDS)
ENV_MODES = (*old_menu.SCHEDULE, *(m for m in old_menu.WORD_SEEDS if not m.endswith('crc0')))
STRIDE = 100_000_000
WORD_STRIDE = 16
RECORD = struct.Struct('<Q83s')
F_BANK_ALPHABETS = ('ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ')
# Allows for actual score distributions and simultaneous background lanes.
TIMING_MULTIPLIER = 1.28
STAGE_RESERVE = 330


def power(p, exponent):
    result = IDENTITY
    for _ in range(exponent):
        result = bytes(result[j] for j in p)
    return result


def riffle(first, second, width=1):
    return bytes(j for i in range(0, max(len(first), len(second)), width)
                 for j in (*first[i:i+width], *second[i:i+width]))


def packet_order(deck, widths):
    packets = []
    i = 0
    for width in cycle(widths):
        packets.append(deck[i:i+width])
        i += width
        if i >= len(deck):
            return b''.join(reversed(packets))


def recorded_shuffles():
    for label, offset in (('odd83-out', 0), ('odd83-in', 1)):
        order = bytes((42*(j-offset)) % N for j in range(N))
        for r in range(N):
            yield [label, 'power', r], power(order, r)

    names = ('faro_out_hold', 'faro_in_hold', 'gilbreath_hold')
    trick = read(old_menu.CARD)
    for name in names:
        order = tail_shuffle(name)
        yield [name, 'gather'], bytes(order)
        for label, raw in trick['candidates'].items():
            for use, spelling in (('phrase', raw), ('alphabet', trick['keyed_alphabets'][label])):
                for exponent in sorted({sum(ord(c)-64 for c in spelling)}
                                       | {ord(c)-64 for c in spelling}):
                    yield [name, label, use, 'power', exponent], power(order, exponent)
    for label, literal in trick['candidates'].items():
        prefix = mixed(literal, old_menu.AZ)[:10]
        for key in (literal, trick['keyed_alphabets'][label]):
            for q_blue in (False, True):
                red = prefix[3:]
                green = ''.join(c for c in old_menu.AZ[:17] if c not in red and
                                (c != 'Q' or not q_blue))
                blue = ''.join(c for c in old_menu.AZ+'0123456789 ÅÄÖ' if c not in red+green)
                for i, (name, members) in enumerate(zip(names, (red, green, blue), strict=True)):
                    exponent = 1+(sum(ord(c)-64 for c in key)+sum(map(ord, members))) % 82
                    p = power(tail_shuffle(name), exponent)
                    yield ['card-trick-named', label, key, q_blue, i], p[i+1:]+p[:i+1]

    for r in range(1, N):
        yield ['variable-held-tail-riffle', r], b'\0'+riffle(IDENTITY[1:r+1], IDENTITY[r+1:])
        yield ['equal-width-held-tail-overhand', r], b'\0'+packet_order(IDENTITY[1:], [r])

    for lang, alphabet in zip(('en', 'fi'), F_BANK_ALPHABETS, strict=True):
        for coding in ('ordinal1', 'ASCII'):
            codes = range(1, len(alphabet)+1) if coding == 'ordinal1' else map(ord, alphabet)
            for code in codes:
                w = 1 + code % 82
                yield ['M03-whole-overhand', lang, coding, code], packet_order(IDENTITY, [w])
                for split in (41, 42):
                    yield ['M05-block-riffle', lang, coding, code, split], riffle(
                        IDENTITY[:split], IDENTITY[split:], w)
                sizes = [int(c) for c in str(code) if c != '0'] or [1]
                yield ['M06-decimal-overhand', lang, coding, code], packet_order(IDENTITY, sizes)

    for name, cards in read(PURHO)['decks'].items():
        yield ['purho-packet-stage', name], bytes(cards)


def fixed_shuffle_rows():
    f = old.historical.family('F')
    assert len(f) == 6 and f[0][2] == tuple(IDENTITY)
    for origin, order in recorded_shuffles():
        assert sorted(order) == list(IDENTITY)
        for i, (digits, _, rank) in enumerate(f):
            deck = old.reset(rank, 1)
            yield ['faro-packet', origin, i, digits], bytes(deck[j] for j in order)


def developer_rows():
    card = read(old_menu.CARD)
    for label, word in card['candidates'].items():
        for mode in (*old_menu.DIRECT, 'alphabet-key-numericmix',
                     'alphabet-key-columnar', 'solitaire-AZ'):
            yield ['altar-card-trick', label, mode, word]
        yield ['altar-card-trick', label+'-keyed-alphabet', 'solitaire-AZ', card['keyed_alphabets'][label]]
    for row in read(old_menu.DEV)['keys']:
        for mode in old_menu.DIRECT:
            yield ['developer-procedures', row['id'], mode, row['key']]
        for mode in (*ENV_MODES, 'alphabet-key-numericmix', 'alphabet-key-columnar'):
            yield ['developer-sweeps', row['id'], mode, row['key']]
    for identifier, word in old_menu.parse_registry():
        for mode in old_menu.DIRECT:
            yield ['oct10-rank-mask', identifier, mode, word]
        for mode in (*old_menu.SCHEDULE, *old_menu.WORD_SEEDS,
                     'alphabet-key-numericmix', 'alphabet-key-columnar'):
            yield ['dictionary-game-registry', identifier, mode, word]


def art_rows():
    # Weight a spelling or numeric sequence by its occurrence count in the
    # recorded candidate views. Retain all numeric declarations, including aliases.
    words, views = old_menu.art_forms()
    spellings = Counter()
    for nums, origin in views:
        if origin[2] is not None:
            forms = [''.join(map(str, nums)), ''.join(chr(65+x) for x in nums)]
        else:
            forms = [' '.join(map(str, nums))]
            if max(nums) <= 9:
                forms.append(''.join(map(str, nums)))
            if max(nums) <= 25:
                forms.append(''.join(chr(65+x) for x in nums))
        spellings.update(set(forms))
    assert set(spellings) == set(words)
    counts = Counter(nums for nums, _ in views)
    rows = []
    numeric_replay = {}
    for word, origin in words.items():
        for mode in (*old_menu.DIRECT, *ENV_MODES):
            tag = 'environmental-ASCII' if mode in old_menu.DIRECT else 'environmental-word-schedules'
            rows.append((spellings[word], [tag, origin, mode, word], None))
    for nums, origin in views:
        for mode in ('numeric-values-mix', 'numeric-values-columnar'):
            src = ['environmental-numeric', origin, mode]
            rank = old.rank_map(old_menu.deck_from_values(nums, mode))
            numeric_replay[json.dumps(src)] = rank
            rows.append((counts[nums], src, nums))
    rows.sort(key=lambda row: -row[0])
    return rows, numeric_replay


def write_words(path, words):
    with path.open('w', encoding='utf-8') as stream:
        for word in words:
            stream.write(f'{word}\t{word.lower()}\n')


def paired_wordlists(specs):
    return [read(ROOT/specs[f'frequent_{lang}']['path']) for lang in ('en', 'fi')]


def word_sources(specs):
    inputs = {name: (ROOT/spec['path']).read_text().splitlines() for name, spec in specs.items()
              if not name.startswith('frequent_')}
    frequent = paired_wordlists(specs)
    by_group = {4: [], 5: [], 7: []}
    for lang, ordered in zip(('en', 'fi'), frequent, strict=True):
        k_words = inputs[f'kalevala_{lang}']
        edition = 'english_pg5186' if lang == 'en' else 'finnish_pg7000'
        book = ROOT/f'data/reference_texts/kalevala_{edition}.txt'
        occurrences = Counter(word.upper() for word in re.findall(
            r'[A-Za-zÅÄÖåäö]+', book.read_text(encoding='utf-8-sig')))
        assert set(k_words) <= occurrences.keys()
        by_group[4].extend((lang, word, occurrences[word]) for word in k_words)
        seen = set(k_words)
        by_group[5].extend((lang, word, i+1) for i, word in enumerate(ordered) if word not in seen)
        seen.update(ordered)
        dictionary = 'english_dwyl' if lang == 'en' else 'finnish_kotus'
        union = set(inputs[f'wordfreq_{lang}']) | set(inputs[dictionary])
        by_group[7].extend((lang, word, None) for word in sorted(union-seen))
        assert sum(len({w for a, w, _ in rows if a == lang}) for rows in by_group.values()) == len(union | seen)
    by_group[4].sort(key=lambda row: (-row[2], row[0], row[1]))
    by_group[5].sort(key=lambda row: (row[2], row[0]))
    return by_group, frequent


def constructor_parity(binary, wordlists, limit):
    rng = Random(seed('constructor-parity'))
    sample = rng.sample(wordlists[7], 120) + [row for row in wordlists[4] if 'Ä' in row[1]][:40]
    words = [row[1] for row in sample] + ['A', 'Z', 'I', 'ABCD', 'KYMMENEN', 'ÅÄÖ']
    path = POOL/'constructor-parity.tsv'
    write_words(path, words)
    raw = subprocess.check_output([binary, 'parity', path], timeout=max(1, limit-awake()))
    offset, comparisons = 0, 0
    for word in words:
        emitted = {}
        while raw[offset] != 255:
            mode = MODES[raw[offset]]
            assert mode not in emitted
            emitted[mode] = raw[offset+1:offset+1+N]
            offset += 1+N
        for mode in MODES:
            deck = old_menu.recast(word, mode)
            assert emitted.get(mode) == (old.rank_map(deck) if deck is not None else None), (word, mode)
        comparisons += len(emitted)
        offset += 1
    assert offset == len(raw)
    return comparisons


def benchmark(limit):
    from kd2086_menu import open_menu

    ranks, _ = open_menu()
    ranks += b''.join(bytes(Random(seed('benchmark-reset', i)).sample(IDENTITY, N)) for i in range(3000))
    receipts = []
    for size, lang in CELLS:
        pair, _ = make_pair(size, lang, size//4, ranks, limit, 'benchmark', 1)
        permutations = renames(64, 'benchmark', size, lang)
        a, c = awake(), process_time()
        maxima, _ = scan(old.observations(pair[0]), ranks, permutations, limit)
        receipts.append(dict(size=size, language=lang, deck_draws=len(ranks)//N*len(maxima),
                             wall=awake()-a, cpu=process_time()-c, workers=2))
    return receipts


def expand_pairs(frequent, max_index):
    i = 0
    for total in range(9999):
        for a in range(max(0, total-4999), min(4999, total)+1):
            b = total-a
            for lang, words in zip(('en', 'fi'), frequent, strict=True):
                yield i, [GROUPS[5], lang, [a, b], 'numericmix', words[a]+words[b]]
                i += 1
                if i > max_index:
                    return


def build(forced_cap=None):
    limit = deadline(0)
    tick(limit)
    assert (OUT/'REGRESSION.json').exists()
    archive = read(ARCHIVE/'MENU_FREEZE.json')
    for item in archive['source_pins']:
        verify(item)
    specs = archive['inputs']['restored']
    for item in specs.values():
        verify(item)
    tick(limit)
    benchmark_rows = benchmark(limit) if forced_cap is None else []
    if forced_cap is None:
        rate = min(row['deck_draws']/row['wall'] for row in benchmark_rows)
        # One null distribution per paired sheet, two observed arms plus the
        # Eye screen and six conditional prefix identity checks per pair.
        per_deck_draws = len(CELLS)*10*(PILOT_RENAMES+2) + EYE_RENAMES+1 + 12*len(CELLS)*10
        cap = int((7200-STAGE_RESERVE)*rate / (TIMING_MULTIPLIER*per_deck_draws))
    else:
        rate, per_deck_draws, cap = None, None, forced_cap
    assert cap > 0
    print('Stage 0 measured cap:', cap, 'two-worker deck-draws/s:', rate, flush=True)
    POOL.mkdir()
    binary = WORK/'pool'
    subprocess.run(['clang++', '-O3', '-std=c++17', '-ffp-contract=off', str(NATIVE), '-o', str(binary)],
                   check=True, timeout=60)
    words, frequent = word_sources(specs)
    constructor_checked = constructor_parity(binary, words, limit)
    fixed_origins = {}
    discarded_unsupported = Counter()
    art, numeric_replay = art_rows()
    _, archived_rows = old_menu.open_menu()
    for row in archived_rows:
        if row['source'][0] == 'environmental-numeric':
            assert numeric_replay[json.dumps(row['source'])] == bytes.fromhex(row['rank'])
    with (POOL/'fixed.bin').open('wb') as stream:
        for index, row in enumerate(archived_rows):
            stream.write(RECORD.pack(index, bytes.fromhex(row['rank'])))
        for index, (origin, deck) in enumerate(fixed_shuffle_rows()):
            order = STRIDE+index
            fixed_origins[order] = origin
            stream.write(RECORD.pack(order, old.rank_map(deck)))
        for index, origin in enumerate(developer_rows()):
            order = 2*STRIDE+index
            if (deck := old_menu.recast(origin[-1], origin[-2])) is None:
                discarded_unsupported[origin[0]] += 1
                continue
            fixed_origins[order] = origin
            stream.write(RECORD.pack(order, old.rank_map(deck)))
        for index, (frequency, origin, nums) in enumerate(art):
            order = 3*STRIDE+index
            deck = (old_menu.deck_from_values(nums, origin[-1]) if nums is not None else
                    old_menu.recast(origin[-1], origin[-2]))
            if deck is None:
                discarded_unsupported[origin[0]] += 1
                continue
            fixed_origins[order] = [*origin, {'recorded_view_frequency': frequency}]
            stream.write(RECORD.pack(order, old.rank_map(deck)))
    for group, entries in words.items():
        write_words(POOL/f'words-{group}.tsv', (entry[1] for entry in entries))
    for index, entries in enumerate(frequent):
        write_words(POOL/f'pair-{index}.tsv', entries)
    tick(limit)
    with (WORK/'pool-stderr.log').open('wb') as log:
        result = subprocess.run([binary, str(POOL), str(cap)], stdout=subprocess.PIPE, stderr=log,
                                check=True, timeout=max(1, limit-awake()))
    tally = {GROUPS[int(row['group'])-1]: {k: int(row[k]) for k in ('before', 'unique', 'overlap')}
             for row in csv.DictReader(result.stdout.decode().splitlines())}
    assert tally['dictionary-pairs']['before'] == 50_000_000
    for group, entries in words.items():
        assert tally[GROUPS[group-1]]['before'] == sum(
            13+int(word.isascii()) for _, word, _ in entries)
    total = {k: sum(row[k] for row in tally.values()) for k in ('before', 'unique', 'overlap')}
    assert total['overlap'] == len(archived_rows)
    unique_new = total['unique']-total['overlap']
    assert unique_new >= 1
    selected = list(RECORD.iter_unpack((POOL/'selected.bin').read_bytes()))
    assert len(selected) == min(cap, unique_new)
    candidate_ids = [order for order, rank in selected]
    assert candidate_ids == sorted(set(candidate_ids))
    assert len({rank for order, rank in selected}) == len(selected)
    assert not ({rank for order, rank in selected} & {bytes.fromhex(r['rank']) for r in archived_rows})
    pair_ids = {v-6*STRIDE for v in candidate_ids if v//STRIDE == 6}
    nearby_pairs = {i: row for i, row in expand_pairs(frequent, max(pair_ids)) if i in pair_ids} if pair_ids else {}
    selected_groups = Counter()
    with MENU.open('x', encoding='utf-8') as out, PACKED.open('xb') as packed:
        for i, (order, rank) in enumerate(selected):
            group, index = divmod(order, STRIDE)
            selected_groups[GROUPS[group-1]] += 1
            if group <= 3:
                source = fixed_origins[order]
            elif group == 6:
                source = nearby_pairs[index]
                assert old.rank_map(old_menu.recast(source[-1], source[-2])) == rank
            else:
                word_index, mode_index = divmod(index, WORD_STRIDE)
                lang, word, frequency = words[group][word_index]
                source = [GROUPS[group-1], lang, MODES[mode_index], word, frequency]
                assert old.rank_map(old_menu.recast(word, MODES[mode_index])) == rank
            out.write(json.dumps(dict(index=i, rank=rank.hex(), source=source), ensure_ascii=False,
                                 separators=(',', ':'))+'\n')
            packed.write(rank)
    removable_bytes = sum(path.stat().st_size for path in POOL.iterdir() if path.is_file())
    shutil.rmtree(POOL)
    tick(limit)
    return dict(
        supported_declarations=total['before'], unique_exact_decks=total['unique'],
        exact_duplicate_declarations=total['before']-total['unique'],
        overlap_with_2086=total['overlap'], new_exact_decks=unique_new,
        omitted_by_cap=unique_new-len(selected), by_source=tally,
        unsupported_fixed_recipes=dict(discarded_unsupported), menu_cap=cap, menu_decks=len(selected),
        selected_by_source=dict(selected_groups), menu=pin(MENU), packed=pin(PACKED),
        scorer_benchmark=benchmark_rows, conservative_deck_draws_per_second=rate,
        benchmark_work_per_deck=per_deck_draws, timing_multiplier=TIMING_MULTIPLIER,
        budget_reserve_seconds=STAGE_RESERVE, constructor_parity_checks=constructor_checked,
        numeric_archive_rebuild_checks=sum(row['source'][0] == 'environmental-numeric' for row in archived_rows),
        verified_archive_decks=len(archived_rows), removed_final_pool_scratch_bytes=removable_bytes,
        unavailable=archive['inputs']['missing'], source_pins=(
            archive['source_pins']+list(specs.values())+[pin(path) for path in (
            PURHO, *FARO_NOTES, BANK_SOURCE, NATIVE, ROOT/'scripts/kf2088_menu.py',
            ROOT/'data/reference_texts/kalevala_english_pg5186.txt',
            ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt')]))
