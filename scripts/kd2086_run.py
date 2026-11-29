"""Literal reset-rank coverage for the Noita Eye puzzle, step 2086."""

import argparse
from collections import Counter
import ctypes
from functools import cache
from hashlib import sha256
from itertools import product
import json
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
from time import process_time

import nd1802_run as historical
from cd1917_intake import encode as physical_encrypt
from fm1577_common import encrypt
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from sc2082k_pilot import make_key, read_book
from tz2034_model import layout
from wl2011_cases import draw_source, source_parts, validate_sheet

OUT = ROOT / 'results/keydeck_2086_20261129'
WORK = ROOT / 'generated/kd2086'
SOURCE = ROOT / 'scripts/kd2086_score.cpp'
LIBRARY = WORK / 'score.dylib'
BOOK_RECEIPT = ROOT / 'results/forkdepth_2083_20261129/PROTOCOL.json'
N = 83
IDENTITY = bytes(range(N))
WINDOWS = (16, 24, 32, 48)
CELLS = tuple(product((8, 12, 16), ('en', 'fi')))
SLICES = {'check': 0, 'natural': 1, 'dev': 2, 'keyword': 3}
BOUNDS = (1500, 2100, 3000, 1200)
DRAWS = {'natural': 1000, 'dev': 1000, 'keyword': 200}
LEDGER = {
    '1802 / 2085': 'The archived 27-residue natural screen was replayed. Its practice laws were L1249 and W4 and its menus were F and F2.',
    '2049 / 2052': 'An inferred arbitrary rank order and collision statistic were studied. Neither used a fixed keyword menu.',
    '2082 / 2083': 'Separator practice calibrated same-clock and fork counts, without literal deck orders or reset-residue coverage.',
    'October 23 dictionary': 'The keyword/deck trials scored opening language or complete decoders under the earlier movement rules.',
    'October 23 card trick': 'The candidate keys drove earlier literal deck decoders and procedure filters.',
    'October 24 developer passphrases': 'The trials used language and exact decoder feasibility with the earlier action banks.',
    'October 23 altar alphabet': 'The transcription enumerated 26-letter alphabets. The card-trick follow-up provides the relevant literal 83-card lifts.',
    'October 25 environmental keys': 'The finite artwork menu was scored for prior procedure feasibility or language.',
    'October 10 keyword rank mask': 'The same two deck constructors were screened with a moving endpoint decoder and a language probe.',
}


def seed(*parts):
    key = '/'.join(('kd2086-v1', *map(str, parts)))
    return int.from_bytes(sha256(key.encode()).digest()[:16], 'big')


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


@cache
def start():
    return read(OUT / 'START.json')


def stage_clock(stage, section=None):
    beginning = read(OUT / f'STAGE{stage}_START.json')
    hard_deadline = start()['start_awake'] + start()['awake_limit_seconds']
    if beginning is None:
        now = awake()
        stage_start = start()['start_awake'] if stage == 0 else now
        deadline = min(hard_deadline, stage_start + BOUNDS[stage])
        if now >= deadline:
            raise TimeoutError(f'Stage {stage} has no awake time remaining')
        checkpoint(f'STAGE{stage}_START', deadline_awake=deadline, section=section)
        return deadline
    if awake() >= beginning['deadline_awake']:
        raise TimeoutError(f'Stage {stage} awake budget expired')
    return beginning['deadline_awake']


def checkpoint(label, **fields):
    target = OUT / f'{label}.json'
    if target.exists():
        raise FileExistsError(target)
    payload = dict(utc=utc(), awake_seconds=round(awake() - start()['start_awake'], 6),
                   cpu_seconds=round(cpu(), 6), **fields)
    write(target, payload)
    print(label, fields.get('status', ''), payload['awake_seconds'], flush=True)


def compile_library(source, target):
    subprocess.run(['clang++', '-O3', '-std=c++17', '-dynamiclib', str(source), '-o', str(target)],
                   check=True, timeout=60)


@cache
def nodes():
    pairs = {(a, b): depth for a, b, depth in layout()['opening_pairs']}
    return tuple((t, b) for t in range(max(WINDOWS)) for b in range(9)
                 if not any(t < pairs[a, b] for a in range(b)))


def observations(bodies):
    return bytes(bodies[b][t] for t, b in nodes())


def rename_bytes(label, draws):
    rng = Random(seed('global-relabel', *label))
    return b''.join(bytes(rng.sample(range(N), N)) for _ in range(draws))


@cache
def scanner():
    byte_ptr = ctypes.POINTER(ctypes.c_uint8)
    integer_ptr = ctypes.POINTER(ctypes.c_int)
    scan = ctypes.CDLL(str(LIBRARY)).kd2086_scan
    scan.argtypes = (byte_ptr, byte_ptr, integer_ptr, ctypes.c_int,
                     byte_ptr, ctypes.c_int, byte_ptr, ctypes.c_int, integer_ptr,
                     ctypes.POINTER(ctypes.c_uint16))
    scan.restype = None
    return scan


def rank_map(deck):
    rank = bytearray(N)
    for site, card in enumerate(deck):
        rank[card] = site
    return bytes(rank)


def reset(rank, advance):
    deck = sorted(range(N), key=rank.__getitem__)
    return [deck[(advance * site) % N] for site in range(N)]


def natural(name='F'):
    return bytes(value for _, _, rank in historical.family(name) for value in rank)


def scan(glyphs, ranks, windows, permutations, *, deadline, table=False):
    stops = [sum(t < cutoff for t, _ in nodes()) for cutoff in windows]
    glyphs = glyphs[:stops[-1]]
    bins_by_clock = [Counter() for _ in range(windows[-1])]
    for glyph, (t, _) in zip(glyphs, nodes(), strict=False):
        bins_by_clock[t][glyph] += 1
    # Within one clock a residue receives copies of just one glyph.
    assert sum(max(row.values()) for row in bins_by_clock) < 256
    assert len(ranks) % N == len(permutations) % N == 0
    n_maps = len(ranks) // N
    u8, i32, u16 = ctypes.c_uint8, ctypes.c_int, ctypes.c_uint16
    values = (u8 * len(glyphs)).from_buffer_copy(glyphs)
    times = (u8 * len(glyphs))(*(t for t, _ in nodes()[:len(glyphs)]))
    rank_array = (u8 * len(ranks)).from_buffer_copy(ranks)
    stops_array = (i32 * len(stops))(*stops)
    scores = (u16 * (n_maps * 82 * len(windows)))() if table else None
    maxima = []
    block = max(1, min(128, 24000 // n_maps))
    for offset in range(0, len(permutations), N * block):
        if awake() >= deadline:
            raise TimeoutError('Awake limit before scoring next complete block')
        batch = permutations[offset:offset + N * block]
        draws = len(batch) // N
        output = (i32 * (draws * len(windows)))()
        scanner()(values, times, stops_array, len(stops), rank_array, n_maps,
                  (u8 * len(batch)).from_buffer_copy(batch), draws, output, scores if not offset else None)
        maxima.extend(tuple(output[i:i+len(windows)]) for i in range(0, len(output), len(windows)))
    return maxima, scores


def scalar(glyphs, ranks, windows, permutation=IDENTITY):
    tables = []
    for offset in range(0, len(ranks), N):
        rank = ranks[offset:offset+N]
        for advance in range(1, N):
            residues = [(t, (rank[permutation[g]] - advance*t) % N)
                        for g, (t, _) in zip(glyphs, nodes(), strict=True)]
            tables.extend(sum(sorted(Counter(r for t, r in residues if t < w).values(),
                                     reverse=True)[:27]) for w in windows)
    return tables


@cache
def corpora():
    specs = read(BOOK_RECEIPT)['books']
    result = {}
    for lang in ('en', 'fi'):
        entries = [specs[which][lang][0] for which in ('audit', 'reference')]
        result[lang] = []
        for spec in entries:
            verify(spec['pin'])
            tokens = read_book(ROOT / spec['pin']['path'])
            result[lang].append((spec['id'], spec['pin'], tokens))
    return result


def digest(value):
    return sha256(json.dumps(value, separators=(',', ':'), sort_keys=True).encode()).hexdigest()


@cache
def parts():
    return source_parts(layout())


def sheet_pair(phase, size, lang, index, ranks, deadline):
    label = (phase, size, lang, index)
    rng = Random(seed('literal-key', *label))
    book_id, _, text = corpora()[lang][index % 2]
    quarter = SLICES[phase]
    first, last = (len(text) * v // 4 for v in (quarter, quarter+1))
    clear, source = draw_source(layout(), text[first:last], f'kd2086-v1/{label}', parts())
    key, rejected = make_key(f'SEP{size}', f'kd2086-v1/{label}', lambda: check(deadline))
    index = rng.randrange(len(ranks)//N)
    advance = rng.randrange(1, N)
    deck = reset(ranks[index*N:(index+1)*N], advance)
    moves, readers = key['moves'], key['readers']
    out = []
    for reset_deck in (deck, key['q']):
        glyphs = encrypt(clear, reset_deck, moves, readers)
        assert physical_encrypt(readers, reset_deck, moves, clear) == glyphs
        assert len(validate_sheet(layout(), glyphs)) == 18
        assert set().union(*map(set, glyphs)) == set(IDENTITY)
        out.append(glyphs)
    return out, dict(phase=phase, size=size, language=lang, sheet=label[-1],
                     book=book_id, token_slice=[first, last], source=source,
                     rank_index=index, advance=advance, move_rejections=rejected[-1],
                     plaintext_sha256=digest(clear), moves_sha256=digest(moves),
                     readers=readers, reset_sha256=[digest(deck), digest(key['q'])],
                     cipher_sha256=[digest(g) for g in out],
                     verified_cells=1027, doubles=[0, 0])


def check(deadline):
    if awake() >= deadline:
        raise TimeoutError('Stage awake limit reached')


def tail(scores, observed):
    histogram = Counter(scores)
    exceed = sum(count for value, count in histogram.items() if value >= observed)
    return dict(coverage=observed, p=(1+exceed)/(1+len(scores)),
                null_at_least=exceed, null_histogram=dict(histogram))


def score_pair(phase, size, lang, index, ranks, windows, deadline):
    bodies, manifest = sheet_pair(phase, size, lang, index, ranks, deadline)
    permutation = rename_bytes((phase, size, lang, index), DRAWS[phase])
    cases = []
    for sheet in bodies:
        results, _ = scan(observations(sheet), ranks, windows, IDENTITY+permutation, deadline=deadline)
        cases.append({w: tail([row[i] for row in results[1:]], results[0][i])
                      for i, w in enumerate(windows)})
    return dict(sheet=manifest, relabellings_sha256=sha256(permutation).hexdigest(),
                keyed=cases[0], random_reset=cases[1])


def rates(rows, window):
    return {f'{size}-{lang}': [
        sum(row[arm][str(window)]['p'] < .01 for row in rows
            if row['sheet']['size'] == size and row['sheet']['language'] == lang)
        for arm in ('keyed', 'random_reset')] for size, lang in CELLS}


def passed(hit_rates):
    return all(keyed >= 8 and random <= 1 for keyed, random in hit_rates.values())


def collect_pilot(phase, ranks, windows, deadline, per_cell):
    rows = []
    folder = WORK / phase
    folder.mkdir(exist_ok=True)
    for size, lang in CELLS:
        for i in range(per_cell):
            check(deadline)
            path = folder / f'{size}-{lang}-{i}.json'
            row = read(path)
            if row is None:
                row = score_pair(phase, size, lang, i, ranks, windows, deadline)
                write(path, row)
            rows.append(read(path))
        print(phase, size, lang, {w: rates(rows, w)[f'{size}-{lang}'] for w in windows}, flush=True)
    return rows


def archive_replay(deadline):
    commit = historical.require_freeze()
    old_library = WORK / 'nd1802_score.dylib'
    compile_library(historical.SOURCE, old_library)
    historical.LIBRARY = old_library
    historical.started = lambda: start()
    check(deadline)
    bodies, eye_pin = historical.load_eyes()
    assert eye_pin == read(historical.OUT / 'STAGE1.json')['eye_input']
    assert historical.inventory(bodies) == dict(glyphs=1027, labels=83, doubles=0)
    glyphs = historical.observations(bodies)
    archived = read(historical.OUT / 'STAGE3.json')['results']
    replay = {}
    for name in ('F', 'F2'):
        maps = historical.family(name)
        old, = historical.native(glyphs, maps, IDENTITY, 32, name=name)
        best = historical.winner(glyphs, maps, 32, old[32])
        assert json.loads(json.dumps(best)) == {k: archived[name][k] for k in best}
        new, _ = scan(observations(bodies), natural(name), (32,), IDENTITY, deadline=deadline)
        assert new == [(best['covered'],)]
        replay[name] = dict(coverage=best['covered'], cells=best['observations'],
                            archived_p=archived[name]['p'], advance=best['step'],
                            digit_order=best['digit_order'], direction_order=best['direction_order'])
    assert [replay[name]['coverage'] for name in ('F', 'F2')] == [123, 128]
    return dict(replay=replay, freeze_commit=commit, eye_input=eye_pin)


def stage0():
    deadline = stage_clock(0, 'ledger and archived regression')
    free_bytes = free_disk()
    compile_library(SOURCE, LIBRARY)
    archived = archive_replay(deadline)
    ranks = natural()
    checks = []
    for i in range(10):
        bodies, manifest = sheet_pair('check', 16, ('en', 'fi')[i%2], i, ranks, deadline)
        glyphs = observations(bodies[0])
        permutation = rename_bytes(('check', i), 1)
        for permutation in (IDENTITY, permutation):
            maximum, native_scores = scan(glyphs, ranks, WINDOWS, permutation, deadline=deadline, table=True)
            simple_scores = scalar(glyphs, ranks, WINDOWS, permutation)
            assert list(native_scores) == simple_scores
            assert maximum[0] == tuple(max(simple_scores[j::len(WINDOWS)]) for j in range(len(WINDOWS)))
        checks.append(manifest)
    protocol = {
        'rule': 'Coverage of the 27 busiest residues, keeping one representative per shared opening node',
        'frame': 'Published step 1802 post-marker lengths and opening tree, using step 2034 repaired copy projection for practice',
        'synthetic_model': 'Unit advance, then the space-only no-double move on 8, 12 or 16 sites. Paired uniform shared reset with identical prose, sites and move.',
        'books': {lang: [entry[1] for entry in corpora()[lang]] for lang in ('en', 'fi')},
        'corpus_slices': SLICES,
        'corpus_preprocessing': 'Step 2082 middle-half A27 folding, with disjoint additional quarters inside the middle half. Books held out from 1802.',
        'source_pins': [pin(ROOT / 'scripts' / name) for name in (
            'kd2086_run.py', 'kd2086_score.cpp', 'nd1802_score.cpp', 'nd1802_run.py',
            'sc2082k_pilot.py', 'tz2034_model.py', 'wl2011_cases.py', 'cd1917_intake.py',
            'fm1577_common.py')],
        'geometry_pins': [pin(ROOT / 'results' / name) for name in (
            'windowlegal_2011_20261128/EYE_LAYOUT.json', 'schedprice_2027_20261128/TIES.json')],
        'null': 'Uniform independent global permutations for each paired sheet. Include ties in the plus-one tail. Draw counts 1000/200/2000.',
        'gate': 'Strict p<.01, keyed >=8/10 and random <=1/10 per size and language.',
        'selection_if_pass1_fails': '12 fresh dev sheets (one natural/random pair per cell); maximize difference in hit counts, then keyed hits, then mean keyed-minus-random null-percentile margin, then shorter cutoff.',
        'eye_release': 'Only independently powered menus. F2 historical secondary stays out unless independently powered. Top 10 by coverage, then deck index, then ascending advance. Stop keyword path if PASS2 fails.',
        'seed': 'First 128 bits of SHA256(kd2086-v1/<label>), big endian. A shared advance is drawn uniformly from 1..82.',
    }
    checkpoint('PROTOCOL', **protocol)
    checkpoint('STAGE0', status='PASS', free_disk_bytes=free_bytes, exact_repeat=False,
               ledger=LEDGER, ledger_paths=['notes/IDEAS.md', 'notes/EYE_FACTS.md',
                                            'data/research-map.json', 'research-map.html'],
               archived=archived, eye_reads=1, synthetic_sheets_checked=checks,
               independent_setting_scores_checked=10*2*6*82*len(WINDOWS),
               retained_cells={w: sum(t < w for t, _ in nodes()) for w in WINDOWS})


def stage1():
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    deadline = stage_clock(1, 'frozen 32-clock natural pilot')
    rows = collect_pilot('natural', natural(), (32,), deadline, 10)
    hit_rates = rates(rows, 32)
    checkpoint('STAGE1', status='PASS' if passed(hit_rates) else 'UNPOWERED',
               cutoff=32, null_draws=1000, rates=hit_rates, cases=rows, eye_reads=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', type=int, choices=(0, 1))
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    environment(WORK / 'tmp')
    globals()[f'stage{args.stage}']()


if __name__ == '__main__':
    main()
