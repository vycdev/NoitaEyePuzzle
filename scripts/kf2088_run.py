"""Frozen 32-clock opening concentration for recorded Noita puzzle decks."""

import argparse
from collections import Counter
import ctypes
import json
from functools import cache
from hashlib import sha256
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from time import process_time

import kd2086_run as old
from cd1917_intake import encode as physical_encrypt
from fm1577_common import decrypt, encrypt
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from sc2082k_pilot import make_key, read_book, seed as separator_seed
from tz2034_model import layout
from wl2011_cases import draw_source, validate_sheet

OUT = ROOT / 'results/keydeckfull_2088_20261129'
WORK = OUT / 'generated'
ARCHIVE = old.OUT
SCORE = ROOT / 'scripts/kf2088_score.cpp'
N, ADVANCES, CLOCKS, CELLS = 83, 82, 32, old.CELLS
IDENTITY = bytes(range(N))
TIMES = bytes(t for t, _ in old.nodes() if t < CLOCKS)
assert len(TIMES) == 179
PILOT_RENAMES = 200
EYE_RENAMES = 500
MENU = WORK / 'MENU.jsonl'
PACKED = WORK / 'MENU.ranks'
HELD_OUT = ROOT / 'results/gaplayout_1799_20261126/PILOT_PROTOCOL.json'


def seed(*parts):
    return int.from_bytes(sha256('/'.join(('kf2088-v1', *map(str, parts))).encode()).digest()[:16], 'big')


def digest(data):
    return sha256(data).hexdigest()


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


@cache
def start():
    return read(OUT / 'START.json')['start_awake']


def checkpoint(name, **fields):
    path = OUT / f'{name}.json'
    if path.exists():
        raise FileExistsError(path)
    write(path, dict(utc=utc(), awake_seconds=round(awake()-start(), 6),
                     process_and_child_cpu_seconds=round(cpu(), 6), **fields))
    print(name, fields.get('status', ''), round(awake()-start(), 2), flush=True)


def deadline(stage):
    if stage == 0:
        return start() + 1800
    return min(start() + 10800, read(OUT/'STAGE1_START.json')['deadline_awake'])


def tick(limit):
    if awake() >= limit:
        raise TimeoutError('Declared awake deadline reached')


def begin(stage):
    saved = read(OUT/f'STAGE{stage}_START.json')
    if saved:
        limit = saved['deadline_awake']
        tick(limit)
        return limit
    if stage == 1:
        limit = min(start()+10800, awake()+7200)
    else:
        limit = deadline(stage)
    tick(limit)
    checkpoint(f'STAGE{stage}_START', deadline_awake=limit)
    return limit


def renames(draws, *label):
    rng = Random(seed('global-relabel', *label))
    return b''.join(bytes(rng.sample(range(N), N)) for _ in range(draws))


@cache
def scanner():
    u8p = ctypes.POINTER(ctypes.c_uint8)
    i32p = ctypes.POINTER(ctypes.c_int)
    function = ctypes.CDLL(str(WORK/'score.dylib')).kf2088_scan
    function.argtypes = (u8p, u8p, u8p, ctypes.c_int, u8p, ctypes.c_int, ctypes.c_int,
                         i32p, ctypes.c_int, u8p, u8p)
    function.restype = None
    return function


def scan(glyphs, ranks, permutations, limit, *, stops=None, workers=2, table=False):
    glyphs = glyphs[:len(TIMES)]
    assert len(glyphs) == len(TIMES)
    assert len(ranks) % N == len(permutations) % N == 0
    decks, draws = len(ranks)//N, len(permutations)//N
    stops = tuple(stops or (decks,))
    assert tuple(sorted(set(stops))) == stops and stops[-1] == decks
    u8, i32 = ctypes.c_uint8, ctypes.c_int
    values = (u8 * len(glyphs)).from_buffer_copy(glyphs)
    clocks = (u8 * len(TIMES)).from_buffer_copy(TIMES)
    maps = (u8 * len(ranks)).from_buffer_copy(ranks)
    ends = (i32 * len(stops))(*stops)
    scores = (u8 * (decks*ADVANCES))() if table else None
    maxima = []
    # Keep the time between checks bounded even for a large menu.
    block = max(2, min(32, 300_000 // decks))
    for offset in range(0, draws, block):
        tick(limit)
        batch = permutations[N*offset:N*(offset+block)]
        count = len(batch)//N
        output = (u8 * (count*len(stops)))()
        scanner()(values, clocks, maps, decks, (u8 * len(batch)).from_buffer_copy(batch),
                  count, workers, ends, len(stops), output, scores if not offset else None)
        maxima.extend(tuple(output[i:i+len(stops)]) for i in range(0, len(output), len(stops)))
    return maxima, scores


def setup_regression():
    old.LIBRARY = WORK/'score2086.dylib'
    old.compile_library(old.SOURCE, old.LIBRARY)
    old.compile_library(SCORE, WORK/'score.dylib')


def regression():
    limit = begin(0)
    from kd2086_menu import open_menu, recast

    setup_regression()
    ranks, rows = open_menu()
    for row in rows:
        source = row['source']
        if source[0] == 'environmental-numeric':
            continue  # Rebuilt with the original numeric-source enumerator during pool construction.
        assert old.rank_map(recast(source[-1], source[-2])) == bytes.fromhex(row['rank'])
    historical = old.historical
    record = old.read(ARCHIVE/'STAGE3.json')
    frozen = historical.require_freeze()
    bodies, eye_pin = historical.load_eyes()
    assert eye_pin == record['eye_input']
    assert historical.inventory(bodies) == dict(glyphs=1027, labels=83, doubles=0)
    values = old.observations(bodies)
    archived_eyes = {}
    for key, maps, expected in (('F', old.natural(), 123), ('keyword', ranks, 130)):
        old_scores, old_table = old.scan(values, maps, (CLOCKS,), IDENTITY, deadline=limit, table=True)
        fast, table = scan(values, maps, IDENTITY, limit, table=True)
        assert list(old_table) == list(table)
        assert old_scores == fast == [(expected,)]
        winner = table[:].index(expected)
        assert winner // ADVANCES == record['results'][key]['top10'][0]['deck_index']
        assert winner % ADVANCES + 1 == record['results'][key]['top10'][0]['advance']
        archived_eyes[key] = dict(coverage=expected, deck_index=winner//ADVANCES,
                                  advance=1+winner%ADVANCES)
    del bodies, values

    archived_sheets = []
    for stage, phase, idx, limit_maps in ((1, 'natural', 0, old.natural()), (2, 'keyword', 0, ranks),
                                         (2, 'keyword', 59, ranks)):
        saved = read(ARCHIVE/f'STAGE{stage}.json')['cases'][idx]
        spec = saved['sheet']
        labels = spec['size'], spec['language'], spec['sheet']
        generated = old.score_pair(phase, *labels, limit_maps, (CLOCKS,), limit)
        assert json.loads(json.dumps(generated['sheet'])) == spec
        assert generated['relabellings_sha256'] == saved['relabellings_sha256']
        for arm in ('keyed', 'random_reset'):
            observed = generated[arm][CLOCKS]
            expected = saved[arm][str(CLOCKS)]
            assert observed == {**expected, 'null_histogram': {
                int(k): v for k, v in expected['null_histogram'].items()}}
        archived_sheets.append(dict(stage=stage, labels=labels,
                                    coverages=[saved[a]['32']['coverage'] for a in ('keyed', 'random_reset')],
                                    p=[saved[a]['32']['p'] for a in ('keyed', 'random_reset')]))

    check_maps = ranks[17*N:117*N] + b''.join(
        bytes(Random(seed('parity-random-deck', i)).sample(IDENTITY, N)) for i in range(100))
    for i in range(10):
        size, lang = CELLS[i % len(CELLS)]
        sheets, manifest = make_pair(size, lang, i, check_maps, limit, 'parity', 2)
        glyphs = old.observations(sheets[i%2])
        for perm in (IDENTITY, renames(1, 'parity', i)):
            expected, original = old.scan(glyphs, check_maps, (32,), perm, deadline=limit, table=True)
            actual, table = scan(glyphs, check_maps, perm, limit, table=True)
            assert expected == actual and list(original) == list(table)
        if i == 5:
            roundtrip = manifest
    checkpoint('REGRESSION', status='PASS', archived_eyes=archived_eyes, archived_eye_input=eye_pin,
               archived_eye_reads=1, archived_natdeck_freeze=frozen, archived_sheets=archived_sheets,
               setting_score_comparisons=10*200*82*2, fresh_roundtrip=roundtrip)
    return limit


@cache
def pilot_books():
    source = read(HELD_OUT)['books']['selected']
    corpora = {}
    for lang in ('en', 'fi'):
        corpora[lang] = []
        for arm in ('plant', 'reference'):
            row = source[lang][arm]
            verify(row['raw'])
            corpora[lang].append((row['id'], row['raw'], read_book(ROOT/row['raw']['path'])))
        assert not ({row[0] for row in corpora[lang]} & {row[0] for row in old.corpora()[lang]})
    return corpora


def make_pair(size, lang, index, ranks, limit, namespace='pilot', quarter=2):
    label = f'kf2088-v1/{namespace}/{size}/{lang}/{index}'
    books = pilot_books() if namespace == 'pilot' else old.corpora()
    book, spec, tokens = books[lang][index % 2]
    first, last = (len(tokens)*part//4 for part in (quarter, quarter+1))
    clear, source = draw_source(layout(), tokens[first:last], label, old.parts())
    key, rejected = make_key(f'SEP{size}', label, lambda: tick(limit))
    rng = Random(seed(namespace, 'literal-key', size, lang, index))
    choices = rng.randrange(len(ranks)//N), rng.randrange(1, N)
    deck_index, advance = choices
    deck = old.reset(ranks[deck_index*N:(deck_index+1)*N], advance)
    outputs = []
    for reset_deck in (deck, key['q']):
        cipher = encrypt(clear, reset_deck, key['moves'], key['readers'])
        assert decrypt(cipher, reset_deck, key['moves'], key['readers']) == clear
        assert physical_encrypt(key['readers'], reset_deck, key['moves'], clear) == cipher
        assert len(validate_sheet(layout(), cipher)) == 18
        assert set().union(*map(set, cipher)) == set(IDENTITY)
        assert sum(a == b for body in cipher for a, b in zip(body, body[1:])) == 0
        outputs.append(cipher)
    mapping = dict(zip(deck, key['q'], strict=True))
    assert all(mapping[a] == b for ca, cb in zip(*outputs, strict=True)
               for a, b in zip(ca, cb, strict=True))
    return outputs, dict(size=size, language=lang, sheet=index, book=book, book_pin=spec,
                         token_slice=[first, last], source=source, readers=key['readers'],
                         rank_index=deck_index, advance=advance, move_rejections=rejected[-1],
                         plaintext_sha256=old.digest(clear), moves_sha256=old.digest(key['moves']),
                         reset_sha256=[old.digest(deck), old.digest(key['q'])],
                         cipher_sha256=[old.digest(g) for g in outputs],
                         doubles=[0, 0], verified_bodies=9, verified_cells=1027)


def verify_protocol():
    frozen = read(OUT/'PROTOCOL.json')
    assert frozen['status'] == 'FROZEN' and frozen['eye_relabels'] == EYE_RENAMES
    for spec in (*frozen['files'], frozen['menu'], frozen['packed']):
        verify(spec)
    for group in frozen['books'].values():
        for spec in group:
            verify(spec)
    ranks = PACKED.read_bytes()
    assert len(ranks) == N * frozen['menu_decks']
    return frozen, ranks


def freeze():
    tick(deadline(0))
    regression = read(OUT/'REGRESSION.json')
    build = read(OUT/'MENU_BUILD.json')
    assert regression['status'] == build['status'] == 'PASS'
    size = build['menu_decks']
    prefixes = sorted({max(1, size*k//8) for k in (1, 2, 4, 6, 7, 8)})
    checkpoint('PROTOCOL', status='FROZEN', menu=build['menu'], packed=build['packed'],
               menu_cap=build['menu_cap'], menu_decks=size, pilot_relabels=PILOT_RENAMES,
               eye_relabels=EYE_RENAMES, clocks=CLOCKS, advances=list(range(1, N)),
               observations=len(TIMES), residues=27, workers=2, prefix_sizes=prefixes,
               books={lang: [spec for _, spec, _ in pilot_books()[lang]] for lang in ('en', 'fi')},
               pilot_source_slice='Third quarter within the folded middle half of four books held out '
                                  'from the frozen-score replay and the Stage 0 timing benchmark.',
               pilot_cells=[dict(language=lang, size=m, pairs=10) for m, lang in CELLS],
               seeds='First 128 bits of SHA256 of slash-delimited kf2088-v1 namespace. Choices from Python Random.',
               pilot_pair=('Draw a uniform menu index and advance 1..82, cross with a uniform-random '
                           'reset. Hold passage, move and sites fixed. Draw 200 iid permutations of the '
                           'random-reset glyphs and compose with the exact whole-sheet label map to '
                           'obtain the corresponding keyed nulls. Each arm has the same exact menu-max '
                           'null scores; the two arms have coupled null samples.'),
               prefix_diagnostic=('Score cumulative maxima at predeclared 1/8, 1/4, 1/2, 3/4, 7/8 '
                                  'and whole menu. Each proper prefix has a separate uniform deck draw '
                                  'with shared passage, move, sites, advance and matched control. Use '
                                  'the same label-coupled nulls. Only full menu can release the Eyes. '
                                  'On failure report largest tested prefix passing in all six cells.'),
               score='Sum the 27 busiest residues of rank[renamed glyph] minus advance*clock mod 83.',
               gate='At strict p<.01: >=8/10 keyed and <=1/10 uniform resets in each of six cells.',
               tail='Full menu maximum for each global relabel. Ties included, plus-one denominator.',
               eye=('One fresh fixed-menu count at 32 clocks with no reader or language score after a '
                    'full-menu pass. Rank settings by descending coverage, menu index, then advance.'),
               stage_limits_seconds=[1800, 7200, 10800],
               files=[pin(path) for path in (SCORE, ROOT/'scripts/kf2088_pool.cpp',
                      ROOT/'scripts/kf2088_menu.py', ROOT/'scripts/kf2088_run.py',
                      OUT/'MENU_BUILD.json', OUT/'REGRESSION.json', HELD_OUT)] +
                     read(ARCHIVE/'PROTOCOL.json')['geometry_pins'] +
                     read(ARCHIVE/'PROTOCOL.json')['source_pins'])
    checkpoint('STAGE0', status='PASS', regression=pin(OUT/'REGRESSION.json'), archive_read_attempts=2,
               menu_build=pin(OUT/'MENU_BUILD.json'), protocol=pin(OUT/'PROTOCOL.json'),
               ledger=dict(
                   prior_exact_screen=False,
                   inspected=['notes/IDEAS.md', 'data/research-map.json', 'research-map.html',
                              'notes/EYE_FACTS.md', 'notes/KEYDECK_20261129.md'],
                   comparisons={
                       '1802 / 2085': 'F and F2 natural orders with L1249/W4 archival pilot.',
                       '2049 / 2052': 'Fitted rank order with a different collision score.',
                       '2086': 'Same score and Separator power pilot for F and 3,000 sampled keyword decks.',
                       'October faro / riffle / packets': 'Positional moves, historical decoder screens '
                                                           'or exact reconstructed packet orders.',
                   }))


def reset_renaming(origin, target):
    mapping = bytearray(range(256))
    for before, after in zip(origin, target, strict=True):
        mapping[before] = after
    return bytes(mapping)


def tail(draws, observed):
    assert len(draws) > 0
    return old.tail(draws, observed)


def score_pair(size, lang, index, ranks, prefixes, limit):
    sheets, manifest = make_pair(size, lang, index, ranks, limit)
    label = f'kf2088-v1/pilot/{size}/{lang}/{index}'
    random_deck = Random(separator_seed(f'{label}/reset')).sample(range(N), N)
    assert old.digest(random_deck) == manifest['reset_sha256'][1]
    glyphs = [old.observations(sheet) for sheet in sheets]
    advance = manifest['advance']
    relabel = renames(PILOT_RENAMES, 'pilot', size, lang, index)
    # Random-reset identity followed by the shared iid global relabels.
    maxima, _ = scan(glyphs[1], ranks, IDENTITY+relabel, limit, stops=prefixes)
    observed, _ = scan(glyphs[0], ranks, IDENTITY, limit)
    true_rank = ranks[N*manifest['rank_index']:N*(manifest['rank_index']+1)]
    true_deck = old.reset(true_rank, advance)
    assert glyphs[1].translate(reset_renaming(random_deck, true_deck)) == glyphs[0]
    # Verify the coupling against the other arm for the first relabel per case.
    bridge = reset_renaming(true_deck, random_deck)
    corresponding = bytes(relabel[x] for x in bridge[:N])
    check, _ = scan(glyphs[0], ranks, corresponding, limit, stops=prefixes)
    assert check[0] == maxima[1]
    blocks = {}
    for col, cap in enumerate(prefixes):
        if cap == prefixes[-1]:
            planted = manifest['rank_index']
            score = observed[0][0]
        else:
            planted = Random(seed('prefix-key', cap, size, lang, index)).randrange(cap)
            deck = old.reset(ranks[planted*N:(planted+1)*N], advance)
            renamed_glyphs = glyphs[1].translate(reset_renaming(random_deck, deck))
            result, _ = scan(renamed_glyphs, ranks[:cap*N], IDENTITY, limit)
            score = result[0][0]
        nulls = [row[col] for row in maxima[1:]]
        blocks[cap] = dict(rank_index=planted, keyed=tail(nulls, score),
                           random_reset=tail(nulls, maxima[0][col]))
        # Both arms use the same maxima, so keep one histogram.
        blocks[cap]['random_reset'].pop('null_histogram')
    return dict(sheet=manifest, relabel_sha256=digest(relabel), prefixes=blocks,
                coupling_checks=1, null_draws=PILOT_RENAMES)


def grade(cases, cap):
    outcomes = {}
    for size, lang in CELLS:
        cell = [r['prefixes'][str(cap)] for r in cases if r['sheet']['size'] == size and
                r['sheet']['language'] == lang]
        assert len(cell) == 10
        outcomes[f'{size}-{lang}'] = [
            sum(r[arm]['p'] < .01 for r in cell) for arm in ('keyed', 'random_reset')]
    return outcomes


def audit_pilot(cases, frozen):
    assert len(cases) == 60
    assert {(r['sheet']['size'], r['sheet']['language'], r['sheet']['sheet']) for r in cases} == {
        (size, lang, i) for size, lang in CELLS for i in range(10)}
    for row in cases:
        assert row['sheet']['verified_bodies'] == 9 and row['sheet']['doubles'] == [0, 0]
        assert row['null_draws'] == PILOT_RENAMES and row['coupling_checks'] == 1
        for cap in frozen['prefix_sizes']:
            item = row['prefixes'][str(cap)]
            assert 0 <= item['rank_index'] < cap
            hist = item['keyed']['null_histogram']
            nulls = [int(k) for k, freq in hist.items() for _ in range(freq)]
            assert len(nulls) == PILOT_RENAMES
            for arm in ('keyed', 'random_reset'):
                val = item[arm]
                recalc = tail(nulls, val['coverage'])
                assert (val['null_at_least'], val['p']) == (recalc['null_at_least'], recalc['p'])
    grid = {str(cap): grade(cases, cap) for cap in frozen['prefix_sizes']}
    winner = max((int(cap) for cap, rates in grid.items() if old.passed(rates)), default=None)
    return grid, winner


def pilot():
    frozen, ranks = verify_protocol()
    limit = begin(1)
    cases_dir = WORK/'cases'
    cases_dir.mkdir(exist_ok=True)
    cases = []
    for size, lang in CELLS:
        tick(limit)
        cell_name = f'{size}-{lang}'
        for i in range(10):
            tick(limit)
            path = cases_dir/f'{cell_name}-{i}.json'
            if not path.exists():
                wall, consumed = awake(), cpu()
                row = score_pair(size, lang, i, ranks, frozen['prefix_sizes'], limit)
                write(path, dict(row, seconds=awake()-wall, cpu_seconds=cpu()-consumed))
                print('Pilot pair', cell_name, i+1, 'of 10', round(awake()-start()), flush=True)
            cases.append(read(path))
        if not (OUT/f'PILOT_{cell_name}.json').exists():
            present = [row['prefixes'][str(frozen['menu_decks'])] for row in cases[-10:]]
            checkpoint(f'PILOT_{cell_name}', status='COMPLETE', cases=10,
                       wall_seconds=sum(row['seconds'] for row in cases[-10:]),
                       cpu_seconds=sum(row['cpu_seconds'] for row in cases[-10:]),
                       rates=[sum(r[arm]['p'] < .01 for r in present) for arm in ('keyed', 'random_reset')])
    rates, largest = audit_pilot(cases, frozen)
    status = 'PASS' if largest == frozen['menu_decks'] else 'UNPOWERED'
    checkpoint('STAGE1', status=status, menu=frozen['menu'], eye_reads=0,
               rates=rates[str(frozen['menu_decks'])], prefix_rates=rates,
               largest_powered_tested_prefix=largest, null_draws=PILOT_RENAMES,
               cases=cases, scored_case_cpu_seconds=sum(row['cpu_seconds'] for row in cases),
               audited_tails=2*len(cases)*len(frozen['prefix_sizes']))


def eye_screen():
    from heapq import nsmallest

    frozen, ranks = verify_protocol()
    pilot_receipt = read(OUT/'STAGE1.json')
    assert pilot_receipt and pilot_receipt['status'] == 'PASS'
    assert old.passed(pilot_receipt['rates']) and pilot_receipt['menu'] == frozen['menu']
    limit = begin(2)
    checkpoint('EYE_RELEASE', status='AUTHORIZED', protocol=pin(OUT/'PROTOCOL.json'),
               pilot=pin(OUT/'STAGE1.json'), menu=frozen['menu'], relabels=EYE_RENAMES,
               unexamined_prediction='A fixed newly screened recorded deck concentrates the first '
                                    '32 clocks at an unusual full-menu maximum.',
               prior_information='Published lengths, opening tree, 83 labels and no doubles. '
                                 'Archive replay of the earlier F and keyword maxima.',
               fresh_eye_reads=0)
    tick(limit)
    bodies, eye_pin = old.historical.load_eyes()
    assert eye_pin == read(OUT/'REGRESSION.json')['archived_eye_input']
    assert old.historical.inventory(bodies) == dict(glyphs=1027, labels=83, doubles=0)
    glyphs = old.observations(bodies)
    relabels = renames(EYE_RENAMES, 'eye')
    assert all(sorted(relabels[i:i+N]) == list(IDENTITY) for i in range(0, len(relabels), N))
    maxima, table = scan(glyphs, ranks, IDENTITY+relabels, limit, table=True)
    nulls = [v[0] for v in maxima[1:]]
    result = tail(nulls, maxima[0][0])
    indices = nsmallest(10, range(len(table)), key=lambda i: (-table[i], i))
    origins = [json.loads(line)['source'] for line in MENU.read_text().splitlines()]
    top = []
    for setting in indices:
        i, d = divmod(setting, ADVANCES)
        rank, step = ranks[i*N:(i+1)*N], d+1
        bins = Counter((rank[g] - step*t) % N for g, t in zip(glyphs[:len(TIMES)], TIMES, strict=True))
        assert table[setting] == sum(sorted(bins.values(), reverse=True)[:27])
        top.append(dict(deck_index=i, source=origins[i], advance=step, coverage=table[setting],
                        rank=list(rank), reset=old.reset(rank, step),
                        menu_adjusted_p=tail(nulls, table[setting])['p']))
    assert len(top) == 10 and top[0]['coverage'] == result['coverage']
    checkpoint('STAGE2', status='HIT' if result['p'] < .01 else 'NO_HIT',
               result=result, observations=len(TIMES), top10=top, menu=frozen['menu'],
               relabels=EYE_RENAMES, relabel_sha256=digest(relabels), eye_input=eye_pin,
               equality_control='Each global renaming is an 83-label bijection, so equality, all '
                                'opening fork lengths and zero doubles are unchanged.',
               fresh_eye_reads=1, eye_reader_runs=0, eye_language_scores=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('regression', 'build', 'freeze', 'pilot', 'eyes'))
    arguments = parser.parse_args()
    environment(WORK/'tmp')
    if arguments.stage == 'build':
        from kf2088_menu import build
        checkpoint('MENU_BUILD', status='PASS', **build())
    else:
        {'regression': regression, 'freeze': freeze, 'pilot': pilot, 'eyes': eye_screen}[arguments.stage]()


if __name__ == '__main__':
    main()
