"""Coordinate-only intake and public-book provenance for step 1915."""

from math import comb, factorial, log2, perm

from ce1888_score import trimmed_windows
from es1884_load import LENGTHS, ROOT, digest, pin, read
from fm1577_common import decrypt, encrypt
from gr1911_model import clause_cells
from gr1911_practice import (BACKBONE, CONTRACT, LANGUAGES, SUPPLY, admitted, guarded_books,
                             make_control, project, replay_reservations, source, survival, union_hash)
from ss1915_model import (affine_normalize, charts, common_candidate, decode, draw, encode,
                          encode_with_pre_swap, matched_candidate)

OUT = ROOT / 'results/strideswap_1915_20261127'
FRAME = ROOT / 'results/fieldshift_1883_20261127/STAGE0.json'
RELEASE = SUPPLY.with_name('STAGE3.json')
RECIPE = SUPPLY.with_name('RECIPE_R.json')
PRIOR = ROOT / 'results/glyphrows_1911_20261127'
ARMS = ('Shared swap', 'W4', 'L1249', 'Per-letter swap')
PREMISES = ('all_18', 'backbone_12')
SEED = 'ss1915/v1'
PANEL, SOURCE_LIMIT, KEY_LIMIT = 10, 10, 1024


def geometry():
    """Use archived coordinates, with the actual Eye glyph source closed."""
    frame = read(FRAME)
    assert tuple(frame['lengths']) == LENGTHS
    pairs = [tuple(item) for item in frame['opening_pairs']]
    raw = [{k: v for k, v in w.items() if k != 'offset'} for w in frame['windows_with_offsets']]
    assert [w['id'] for w in raw] == list(range(18))
    release = read(RELEASE)
    released = set(map(tuple, release['top']['edge']))
    assert read(RECIPE)['repaired_bundle'] == release['bundle']
    trimmed = trimmed_windows({'windows': raw})
    assert len(pairs) == 36 and len(trimmed) == 18
    return pairs, raw, trimmed, released


def books_after_1911(pairs, check):
    books, audit = guarded_books(pairs, check)
    stage0, pilot = (PRIOR / f'gr1911_{stage}.json' for stage in ('STAGE0', 'PILOT'))
    for path, key in ((stage0, 'records'), (pilot, 'source_draws')):
        parent = read(path)
        replay_reservations(books, pairs, parent[key], check)
        assert union_hash(books) == parent['final_union_sha256']
        audit['parent_receipts'].append(pin(path))
        audit['replayed_draws'][path.stem] = len(parent[key])
    audit['inherited_union_sha256'] = union_hash(books)
    return books, audit


def selected(raw, premise):
    return raw if premise == PREMISES[0] else [w for w in raw if w['id'] in BACKBONE]


def geometry_receipt(shape):
    pairs, raw, *_ = shape
    forks = {(i, j): f for i, j, f in pairs}
    counts = []
    for w in raw:
        i, j, s, t = (w[k] for k in ('i', 'j', 's', 't'))
        f = forks[i, j]
        a, b = s-f, t-f
        counts.append(dict(id=w['id'], fork=f, left=a, right=b, total=a+b,
                           fork_frame_max_swaps=a+b-2, reset_frame_max_swaps=s+t-2))
    return counts


def stage0(shape, books, audit, check):
    pairs, raw, *_ = shape
    forks = {(i, j): f for i, j, f in pairs}
    samples, bad_bounds = [], 0
    for lang in LANGUAGES:
        for index in range(12):
            check()
            seed = f'{SEED}/stage0/{lang}/{index}'
            text, passage, record = source(books, pairs, lang, seed, ('FORM', 'QUOTE')[index % 2])
            plain, edits = project(text, passage, seed, pairs, raw)
            key = draw(seed + '/key')
            key.validate(common=True)
            packet = encode(plain, key)
            assert decode(packet, key) == plain
            assert encode(plain, affine_normalize(key)) == encode_with_pre_swap(plain, key) == packet
            prefixes = survival(packet, raw)
            assert prefixes == [w['n'] for w in raw]
            distances = charts(plain, key, raw, forks)
            bad_bounds += sum(d['reset_distance'] > c['total'] for d, c in zip(
                distances, geometry_receipt(shape), strict=True))
            samples.append(dict(**record, edits=edits['edits'], glyph_sha256=digest(packet),
                                prefixes=prefixes, full_geometry=admitted(packet, shape),
                                chart_distances=distances))
    return dict(roundtrip_messages=9*len(samples), full_windows=18*len(samples),
                full_window_decks=len(samples), full_geometry_decks=sum(r['full_geometry'] for r in samples),
                reset_power_distances_exceeding_naive_bound=bad_bounds,
                window_to_fork=geometry_receipt(shape), records=samples, source_audit=audit,
                final_union_sha256=union_hash(books), eye_reads=0,
                unrestricted_bank_bits=log2(factorial(83)*perm(83, 27)*comb(83, 2)*perm(82, 27)))


def carrier(plain, arm, seed, shape, check, plant_key):
    stride_draws = 0
    for attempt in range(KEY_LIMIT):
        check()
        key_seed = f'{seed}/{arm}/key/{attempt}'
        if arm == ARMS[0]:
            key, attempts = common_candidate(plain, key_seed)
            stride_draws += attempts
        elif arm == ARMS[-1]:
            key = matched_candidate(plain, plant_key, key_seed)
        else:
            key = make_control(arm, key_seed)
            if len({tuple(row) for row in key[1]}) != 27:
                continue
        if key is None:
            continue
        is_stride = arm in (ARMS[0], ARMS[-1])
        packet = encode(plain, key) if is_stride else encrypt(plain, *key)
        assert all(a != b for row in packet for a, b in zip(row, row[1:]))
        if admitted(packet, shape):
            if is_stride:
                key.validate(common=arm == ARMS[0])
                assert decode(packet, key) == plain
            else:
                assert decrypt(packet, *key) == plain
            return packet, dict(seed=key_seed, attempts=attempt+1, stride_draws=stride_draws,
                                wire_sha256=digest(packet)), key
    return None, dict(attempts=KEY_LIMIT, stride_draws=stride_draws), None


def panel(books, shape, check, records):
    pairs, raw, *_ = shape
    packets = {}
    for index in range(PANEL):
        for language in LANGUAGES:
            form = ('FORM', 'QUOTE')[index % 2]
            for attempt in range(SOURCE_LIMIT):
                check()
                seed = f'{SEED}/pilot/{language}/{index}/source/{attempt}'
                text, passage, record = source(books, pairs, language, seed, form)
                plain, edits = project(text, passage, seed, pairs, raw)
                record.update(index=index, key_draws={}, edits=edits['edits'], admitted=False)
                records.append(record)
                cases, plant_key = {}, None
                for arm in ARMS:
                    packet, receipt, key = carrier(plain, arm, seed, shape, check, plant_key)
                    record['key_draws'][arm] = receipt
                    if packet is None:
                        break
                    if arm == ARMS[0]:
                        plant_key = key
                    cases[language, arm, index] = packet
                else:
                    equal, unequal = clause_cells(pairs, raw)
                    assert all(plain[i][s] == plain[j][t] for (i, s), (j, t) in equal)
                    assert all(plain[i][s] != plain[j][t] for (i, s), (j, t) in unequal)
                    record['admitted'] = True
                    packets.update(cases)
                    break
    return packets
