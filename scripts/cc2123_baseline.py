"""Check supplied-move repair and frozen deck-supplied reading on practice sheets."""
from collections import deque
import ctypes as ct
from itertools import accumulate, chain, pairwise
from pathlib import Path
from random import Random
import subprocess
import sys
from time import sleep

from cc2123_common import (
    BASIN, BUILD, EXACT_S, LANE2, LANE3, ORDER, OUT, READER, ROOT, SHEETS, TWINS, WORK,
    awake, begin, copied, free_disk, launch, packet, pin, prepare, read, reap, run_one,
    scrambled, seed, stamp, stop, verify, write,
)
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, SPACE, encrypt, make_key, replay, support, trace
from ws1993_cases import separator_key


def setup(end):
    basin = read(BASIN / 'FREEZE.json')
    fixed = read(EXACT_S / 'STAGE0.json')['builds']['binaries'][0]
    co = read(READER / 'FREEZE.json')
    verify(co['source_pins'][0])
    native = BUILD / 'co2012-v1'
    if not native.exists():
        free_disk()
        subprocess.run([*co['build'], 'scripts/dr2012_v1.cpp', '-o', str(native)], cwd=ROOT,
                       timeout=end-awake(), check=True)
    build = [copied(basin['program'], LANE2, BUILD / 'br2061-v1'),
             copied(fixed, LANE3, BUILD / 'em2064-v1.dylib'), verify(co['executable'], native)]
    (BUILD / "br2061-v1").chmod(0o755)
    models = []
    for model in read(BASIN / 'STAGE0.json')['model_tables']:
        lang = Path(model['path']).stem
        dest = BUILD / f'{lang}.lm'
        models.append(copied(model, LANE2, dest))
        verify(co['models'][lang], dest)
    return dict(binaries=build, models=models, br_top=basin['top'])


def twins():
    saved = read(TWINS / 'PREREG.json')['opened']
    cases = {}
    for label in ORDER:
        row = saved[label]
        full = read(ROOT / verify(row['answer'])['path'])['key']
        glyphs = read(ROOT / verify(row['twin'])['path'])['ciphertext']
        key = make_key(full['deck'], 1, full['sites'], full['moves'][0])
        plain = full['plaintext']
        assert replay(key, plain, glyphs) == LENGTHS and support(key) == row['space_size']
        assert all(a != b for body in glyphs for a, b in pairwise(body))
        case = dict(key=key, glyphs=glyphs, plain=plain)
        write(SHEETS / f'{label}.json', case)
        cases[label] = case
    return cases


def exe(name):
    return [str(BUILD / name), str(BUILD / 'en.lm'), str(BUILD / 'fi.lm')]


def wire(case, mode, deck, label, cap, end, extra=()):
    return packet([[mode, 1, seed(label), cap, end], deck,
                   *[[len(body), *body] for body in case['glyphs']], *extra])


def exact_score(case):
    lib = ct.CDLL(str(BUILD / 'em2064-v1.dylib'))
    ptr, byte_ptr = ct.POINTER(ct.c_int), ct.POINTER(ct.c_uint8)
    lib.md_create.argtypes = [ct.c_int] * 5 + [ptr] * 2
    lib.md_create.restype = ct.c_void_p
    lib.md_destroy.argtypes = [ct.c_void_p]
    lib.md_destroy.restype = None
    lib.md_score.argtypes = [ct.c_void_p, byte_ptr, ptr]
    lib.md_score.restype = ct.c_int
    bounds, glyphs = ([0, *accumulate(LENGTHS)], list(chain.from_iterable(case['glyphs'])))
    key = case['key']
    handle = lib.md_create(N, SPACE + 1, len(LENGTHS), 20, key['sites'][SPACE],
                           (ct.c_int * len(bounds))(*bounds), (ct.c_int * len(glyphs))(*glyphs))
    try:
        return lib.md_score(handle, (ct.c_uint8 * N)(*key['physical']), (ct.c_int * N)(*key['row']))
    finally:
        lib.md_destroy(handle)


def known(end, template):
    rng = Random(seed('known'))
    _, rows, sites = separator_key(seed('known', 'bank'), seed('known', 'row'), 13)
    key = make_key(rng.sample(range(N), N), 1, sites, rows[SPACE])
    # Reuse the published fork geometry. Generate an independent token for
    # each plaintext-tree edge, with distinct tokens for sibling edges.
    tokens, used = {}, {}
    for body in template:
        for i, old in enumerate(body):
            parent, edge = tuple(body[:i]), tuple(body[:i+1])
            if edge in tokens:
                continue
            taken = used.setdefault(parent, set())
            choices = set(range(SPACE)) - taken
            if i % 7 == 6 and SPACE not in taken:
                token = SPACE
            else:
                token = rng.choice(sorted(choices))
            taken.add(token)
            tokens[edge] = token
    plain = [[tokens[tuple(body[:i+1])] for i in range(len(body))] for body in template]
    case = dict(key=key, plain=plain, glyphs=encrypt(key, plain))
    assert all(a != b for body in case['glyphs'] for a, b in pairwise(body))
    assert replay(key, plain, case['glyphs']) == LENGTHS and exact_score(case) == 0
    target = SHEETS / 'known.json'
    write(target, case)
    data = wire(case, -1, key['physical'], 'known', 0, end, (sites, key['row']))
    for native in ('br2061-v1', 'co2012-v1'):
        output, _ = run_one(exe(native), WORK / 'baseline', f'known-{native}', end, data)
        header, flat = output.splitlines()
        assert header.split()[:2] == ['decode', str(CELLS)]
        assert list(map(int, flat.split())) == list(chain.from_iterable(plain))
    return dict(bodies=9, cells=CELLS, doubles=0, exact_S=0, sheet=pin(target))


def grade(output, case, deck_supplied=None):
    lines = iter(output.splitlines())
    result = dict(named=0, reencrypted_bodies=0)
    for line in lines:
        parts = line.split()
        kind, *fields = parts
        if kind == 'final':
            score, depth, capped = map(int, fields)
            result.update(final_score=score, depth=depth, capped=bool(capped))
        elif kind == 'deck':
            result['deck'] = list(map(int, fields))
        elif kind == 'search':
            result.update(native_cpu_s=float(fields[0]), search_capped=bool(int(fields[-1])))
        elif kind in ('exact', 'coverage'):
            if kind == 'exact':
                when, lang, size = fields
                marker, cells, objective = next(lines).split()
                assert marker == 'witness' and int(cells) == CELLS
            blocks = [list(map(int, next(lines).split())) for _ in range(3)]
            if kind == 'coverage':
                result['max_coverage'] = int(fields[0])
                continue
            key = make_key(blocks[0], 1, blocks[1], blocks[2])
            assert blocks[0] == (result.get('deck') if deck_supplied is None else deck_supplied)
            named = trace(key, case['glyphs'])
            assert replay(key, named, case['glyphs']) == LENGTHS
            result.update(named=CELLS - sum(a != b for x,y in zip(named,case['plain'],strict=True)
                                            for a,b in zip(x,y,strict=True)),
                          reencrypted_bodies=9, recovered_key=key, first_or_selected_cpu_s=float(when),
                          language=int(lang), recovered_size=int(size), score=float(objective))
    result['read'] = result['named'] >= MIN_CORRECT and result['reencrypted_bodies'] == 9
    return result


def baseline(end, cases, top):
    directory = WORK / 'baseline'
    queue = deque(('br', label) for label in ORDER)
    jobs, results = {}, {label: {} for label in ORDER}
    try:
        while queue or jobs:
            while queue and len(jobs) < 2 and awake() < end:
                phase, label = queue.popleft()
                case = cases[label]
                key = case['key']
                if phase == 'br':
                    start = scrambled(key['physical'], label)
                    data = wire(case, 2, start, f'{label}/repair', 600, end,
                                ([key['sites'][SPACE], 0], key['row'], ['K', top]))
                    argv = exe('br2061-v1')
                else:
                    start = results[label]['br']['deck']
                    data = wire(case, 0, start, f'{label}/name', 600, end)
                    argv = exe('co2012-v1')
                jobs[(phase, label)] = launch(argv, directory, f'{phase}-{label}', data)
            if not jobs:
                break
            for (phase, label), job in list(jobs.items()):
                receipt = reap(job, end)
                if receipt is None:
                    continue
                del jobs[(phase, label)]
                result = receipt | dict(status='DONE' if receipt['returncode'] == 0 else 'CLOCK_STOP')
                if receipt['returncode'] == 0:
                    deck = results[label]['br']['deck'] if phase == 'co' else None
                    result.update(grade(job[1].read_text(), cases[label], deck))
                elif awake() < end:
                    raise RuntimeError(job[2].read_text()[-2000:])
                results[label][phase] = result
                print(phase, label, result.get('named'), result['cpu_s'], flush=True)
                write(OUT / 'BASELINE_PROGRESS.json', results)
                if phase == 'br' and result.get('read'):
                    queue.append(('co', label))
            if jobs:
                sleep(.15)
    finally:
        for job in jobs.values():
            stop(job)
    return results, list(queue)


def build_namer(end):
    frozen = read(READER / 'FREEZE.json')
    source = ROOT / verify(frozen['source_pins'][0])['path']
    original = source.read_text()
    marker = 'class Search {'
    assert original.count(marker) == 1
    # Expose methods to the packet adapter without changing any search code.
    local = BUILD / 'co2012_naming_source.cpp'
    core, separator, _ = original.partition('\nint main(')
    assert separator
    local.write_text(core.replace(marker, 'struct Search {', 1) + '\n')
    native = BUILD / 'cc2123-namer'
    wrapper = ROOT / 'scripts/cc2123_namer.cpp'
    free_disk()
    cmd = [*frozen['build'], '-I', str(BUILD), str(wrapper), '-o', str(native)]
    subprocess.run(cmd, timeout=end-awake(), check=True, cwd=ROOT)
    return dict(adapter=pin(wrapper), source=pin(local), binary=pin(native))


def handoff(end, cases, top, rows):
    based = WORK / 'baseline'
    pending = deque(label for label in ORDER if rows[label].get('br', {}).get('read'))
    unfinished = deque(label for label in ORDER if 'br' not in rows[label])
    jobs = {}
    try:
        while pending or unfinished or jobs:
            if unfinished and not any(phase == 'br' for phase, _ in jobs) and len(jobs) < 2 and awake() < end:
                label = unfinished.popleft()
                case = cases[label]
                key = case['key']
                data = wire(case, 2, scrambled(key['physical'], label), f'{label}/repair', 600, end,
                            ([key['sites'][SPACE], 0], key['row'], ['K', top]))
                jobs[('br', label)] = launch(exe('br2061-v1'), based, f'br-repeat-{label}', data)
            while pending and len(jobs) < 2 and awake() < end:
                label = pending.popleft()
                key = rows[label]['br']['recovered_key']
                sites = sorted(key['sites'][:SPACE]) + [key['sites'][SPACE]]
                data = wire(cases[label], 1, key['physical'], f'{label}/co-handoff', 60, end,
                            (sites, key['row']))
                jobs[('co_handoff', label)] = launch(exe('cc2123-namer'), based, f'co-handoff-{label}', data)
            if not jobs:
                break
            for (phase, label), job in list(jobs.items()):
                receipt = reap(job, end)
                if receipt is None:
                    continue
                del jobs[(phase, label)]
                result = receipt | dict(status='DONE' if receipt['returncode'] == 0 else 'CLOCK_STOP')
                if receipt['returncode'] == 0:
                    deck = None if phase == 'br' else rows[label]['br']['deck']
                    result.update(grade(job[1].read_text(), cases[label], deck))
                elif awake() < end:
                    raise RuntimeError(job[2].read_text()[-2000:])
                rows[label][phase] = result
                if phase == 'br' and result.get('read'):
                    pending.append(label)
                print(phase, label, result.get('named'), result['cpu_s'], flush=True)
                write(OUT / 'BASELINE_PROGRESS.json', rows)
            if jobs:
                sleep(.15)
    finally:
        for job in jobs.values():
            stop(job)
    return rows, list(pending) + list(unfinished)


def main():
    prepare()
    if sys.argv[1:] == ['--handoff']:
        end = read(OUT / 'STAGE0_START.json')['deadline_awake']
        if awake() >= end:
            raise TimeoutError('Stage 0 expired before the naming handoff')
        intake = read(OUT / 'STAGE0_INTAKE.json')
        cases = {label: read(ROOT / verify(spec)['path']) for label, spec in intake['sheets'].items()}
        rows = read(OUT / 'BASELINE_PROGRESS.json')
        started = WORK / 'baseline'
        partial = {stem: {ext: pin(started / f'{stem}.{ext}') for ext in ('in', 'out', 'log')}
                   for stem in ('br-FI2', 'co-FI1')}
        adapter = build_namer(end)
        stamp('NAMING_HANDOFF', status='FROZEN', partial_stock_attempts=partial, adapter=adapter,
              note='Stock co2012 mode 0 searches the space move again. Handoff uses the same co2012 '
                   'scorer and naming anneals, supplied with the repaired reset deck, space pull row '
                   'and unlabelled bank. The interrupted FI2 repair repeats with the original seed.')
        rows, missing = handoff(end, cases, intake['builds']['br_top'], rows)
        br = sum(row.get('br', {}).get('read', False) for row in rows.values())
        co = sum(row.get('co_handoff', {}).get('named') == CELLS for row in rows.values())
        stamp('STAGE0', status='PASS' if br >= 5 and co >= 5 else 'FAIL', br_reads=br,
              co_exact=co, unlaunched=missing, rows=rows)
        return
    end = begin('STAGE0', 1200, from_start=True)
    (WORK / 'baseline').mkdir(exist_ok=True)
    builds = setup(end)
    cases = twins()
    roundtrip = known(end, cases[ORDER[0]]['plain'])
    stamp('STAGE0_INTAKE', status='PASS', builds=builds, known=roundtrip,
          sheets={label: pin(SHEETS / f'{label}.json') for label in ORDER},
          baseline=dict(arm='K24', scramble_cards=24, br_cap_cpu_s=600, co_cap_cpu_s=600,
                        co_fields=['repaired deck', 'unit advance', 'ciphertext'],
                        rule='At least five 98%-plus-exact-replay repairs and five paired 1027/1027 co2012 reads.'))
    rows, missing = baseline(end, cases, builds['br_top'])
    br = sum(row.get('br', {}).get('read', False) for row in rows.values())
    co = sum(row.get('co', {}).get('named') == CELLS for row in rows.values())
    stamp('STAGE0', status='PASS' if br >= 5 and co >= 5 else 'FAIL', br_reads=br,
          co_exact=co, unlaunched=missing, rows=rows)


if __name__ == '__main__':
    main()
