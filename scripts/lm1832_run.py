"""Verify and run the staged step 1832 synthetic letter search checks."""
from datetime import datetime, timezone
from hashlib import sha256
import os
from pathlib import Path
from shutil import copy2
from subprocess import check_output
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / 'generated/langsearch_1832'
OUT = ROOT / 'results/langsearch_1832_20261126'
OLD = ROOT / 'results/freesite7_1817_20261126'
RECENT = ROOT / 'results/freesite8_1822_20261126'
JOINT = ROOT / 'results/freesite9_1830_20261126'
FREEZE_REV = 'c97c7f58c'
RECENT_REV = '2cdea71f0'
JOINT_REV = 'f6ac9694c'
START_UTC = '2026-11-26T11:21:44+00:00'
LIMIT = 12600
STAGES = (1800, 2700, 2700, 4200)
ORACLE = ('fresh-en0', 'fresh-en1')
PILOT = (*ORACLE, 'dev-en-1', 'fresh-fi0', 'fresh-shuffle')


def git(*args):
    return check_output(['git', *map(str, args)], cwd=ROOT, timeout=45)


def setup():
    for name in ('assets', 'inputs', 'workers', 'models', 'tmp'):
        (WORK / name).mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    (WORK / '.gitignore').write_text('*\n')
    environment(WORK / 'tmp')
    path = OUT / 'START.json'
    if not path.exists():
        start_utc = os.environ.get('LM1832_START_UTC', START_UTC)
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(start_utc)).total_seconds()
        write(path, dict(start_utc=start_utc, start_awake=awake()-elapsed,
                         clock='CLOCK_UPTIME_RAW', hard_awake_seconds=LIMIT, worker_limit=1,
                         initial_df_available_kib=122000000, free_bytes=free_disk(),
                         disk_floor_bytes=6 << 30, pre_exec_footprint_bytes=5 << 30))


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / 'START.json')['start_awake']
    row = dict(utc=utc(), awake_seconds=round(elapsed, 3),
               remaining_awake_seconds=round(LIMIT-elapsed, 3), **fields)
    write(OUT / f'{name}.json', row)
    print(name, row.get('status'), row['awake_seconds'], flush=True)
    return row


def begin(stage):
    prior = read(OUT / f'STAGE{stage}_START.json')
    now = awake()
    start = read(OUT / 'START.json')['start_awake']
    end = prior['deadline_awake'] if prior else min(
        (start if stage == 0 else now) + STAGES[stage], start + LIMIT - 180)
    if now >= end:
        raise TimeoutError(f'Stage {stage} awake deadline')
    if not prior:
        checkpoint(f'STAGE{stage}_START', status='RUNNING', deadline_awake=end, free_bytes=free_disk())
    return end


def tracked(path, revision):
    assert git('show', f'{revision}:{path.relative_to(ROOT)}') == path.read_bytes(), path
    return read(path)


def checked(spec):
    return read(ROOT / verify(spec)['path'])


def allowlisted_inputs(freeze):
    pins_1830 = tracked(JOINT / 'STAGE0_PINS.json', JOINT_REV)
    pins_1822 = tracked(RECENT / 'STAGE0_PINS.json', RECENT_REV)
    archive = Path('generated/freesite8_1822')
    latest = Path('generated/freesite9_1830')
    native_1822 = {Path(spec['path']).relative_to(archive): spec for spec in pins_1822['native_assets']}
    native_1830 = {Path(spec['path']).relative_to(latest): spec for spec in pins_1830['native']}
    native = []
    for spec in freeze['native_assets']:
        tail = Path(spec['path']).relative_to('generated/freesite7_1817')
        assert spec['sha256'] == native_1822[tail]['sha256']
        original = ROOT / verify(spec, ROOT / native_1822[tail]['path'])['path']
        if tail in native_1830:
            verify(spec, ROOT / native_1830[tail]['path'])
        target = WORK / tail
        if not target.exists():
            copy2(original, target)
        native.append(verify(spec, target))

    verified, decisions = [], {}
    for stage, name in ((2, 'PILOT_INPUTS'), (3, 'FRESH_INPUTS')):
        intake = tracked(RECENT / f'{name}.json', RECENT_REV)
        sealed = tracked(RECENT / f'STAGE{stage}_SEALED.json', RECENT_REV)
        scored = tracked(RECENT / f'STAGE{stage}.json', RECENT_REV)
        for tag, spec in intake['packets'].items():
            verified.append(verify(spec))
            if tag not in sealed['decisions']:
                continue
            item = sealed['decisions'][tag]
            assert item == scored['cases'][tag]['decision']
            for name in ('input', 'output', 'witness'):
                if item.get(name):
                    verified.append(verify(item[name]))
            assert checked(item['input'])['packet'] == checked(spec), tag
            decisions[tag] = {k: item[k] for k in ('input', 'output')}

    trials = tracked(JOINT / 'STAGE1.json', JOINT_REV)
    joint = {}
    for tag in ORACLE:
        case = trials['cases'][tag]
        assert case['input'] == decisions[tag]['input']
        trial = case['trials']['0']
        joint[tag] = [verify(trial[k]) for k in ('input', 'output')]
        assert checked(trial['input'])['packet'] == checked(case['input'])['packet']
    return dict(native=native, checked_1822=verified, checked_1830=joint,
                decisions={tag: decisions[tag] for tag in PILOT})


def ledger():
    import re

    primary = [ROOT / name for name in ('notes/IDEAS.md', 'data/research-map.json', 'research-map.html')]
    pending = sorted((ROOT / 'notes/pending').glob('*.md'))
    markers = re.compile(r'fewest consistent|most constrained hidden|language (?:model|prior) inside|'
                         r'single.letter.{0,30}exact prefix|language.directed.{0,20}hidden letter|'
                         r'1825.SELFEXT|LANGRANK_1821|STALLORDER29|FREE.NAMING.BEAM|1830.JOINT', re.I)
    files, hits = [], {}
    for path in (*primary, *pending):
        receipt = pin(path)
        files.append(receipt)
        found = [(i, match[0]) for i, line in enumerate(path.read_text().splitlines(), 1)
                 for match in markers.finditer(line)]
        if found:
            hits[receipt['path']] = found
    return dict(pattern=markers.pattern, files=len(files),
                inventory_sha256=sha256('\n'.join(f'{p["sha256"]} {p["path"]}' for p in files).encode()).hexdigest(),
                hits=hits, exact_repeat=False,
                distinctions=['1332 free naming or first-use proposals', '1519 structural hidden ordering at 29 cards',
                              '1821 row-release ranking', '1825 batched external continuation with sites supplied',
                              '1830 evaluator-named simultaneous release with no hidden letters'])


def rosters():
    from lm1832_models import title_key

    roster_1817 = tracked(OLD / 'BOOKS.json', '1c5a31d0b')
    roster_1820 = tracked(OLD / 'BOOKS.json', 'c57174835')
    roster_1822 = tracked(RECENT / 'FRESH_BOOKS.json', RECENT_REV)
    parent = ROOT / 'results/freesite_1795_20261125/fs1795_freeze.json'
    development = read(parent)['roster']['books']
    candidates = read(OLD / 'SOURCE_CANDIDATES.json')
    books = {
        '1817': list(roster_1817['books'].values()),
        '1817-regressions-and-development': list(development.values()),
        '1820': list(roster_1820['books'].values()),
        '1822': list(roster_1822['books'].values()),
        '1830': [roster_1822['books'][tag] for tag in ORACLE] + list(roster_1820['books'].values()),
    }
    identities = {step: sorted({(x['id'], x['title']) for x in items}) for step, items in books.items()}
    spaces = [x for items in books.values() for x in items]
    ids = {x['id'] for x in spaces} | {r[0] for rows in candidates.values() for r in rows}
    titles = {title_key(x['title']) for x in spaces} | {title_key(r[1]) for rows in candidates.values() for r in rows}
    hashes = {d for x in spaces for d in (x['raw']['sha256'], x.get('normalized_sha256'),
                                         x.get('wire_sha256'), x.get('space_fold_sha256')) if d}
    sources = [OLD / 'BOOKS.json', OLD / 'SOURCE_CANDIDATES.json', OLD / 'DEVELOPMENT_INPUTS.json',
               OLD / 'SEALED_INPUTS.json', parent, RECENT / 'FRESH_BOOKS.json',
               RECENT / 'PILOT_INPUTS.json', JOINT / 'STAGE1.json', JOINT / 'GRADE1820.json',
               ROOT / 'results/sealpanel_1820_20261126/INPUT_PINS.json']
    return (ids, titles, hashes), dict(books=identities, exclusions=sorted(ids),
                                      roster_pins=[pin(p) for p in sources],
                                      historical_1817_books_blob=sha256(git('show', f'1c5a31d0b:{sources[0].relative_to(ROOT)}')).hexdigest())


def stage0():
    from fs1795_reader import certify
    from lm1832_models import NORMAL, ORDER, SMOOTH, train

    end = begin(0)
    for revision in (FREEZE_REV, RECENT_REV, JOINT_REV, '6ceee4c52'):
        git('merge-base', '--is-ancestor', revision, 'origin/main')
    freeze = tracked(OLD / 'PANEL_FREEZE.json', FREEZE_REV)
    for spec in (freeze['rule'], *freeze['code'], *freeze['dependencies']):
        path = ROOT / verify(spec)['path']
        assert git('show', f'{FREEZE_REV}:{spec["path"]}') == path.read_bytes()
    known_spec = tracked(RECENT / 'STAGE0.json', RECENT_REV)['known']['input']
    known = checked(known_spec)
    replay = certify(known['packet'], known['key'])
    assert replay == dict(messages=9, letters=1027, forward=True, reverse=True)
    evidence = allowlisted_inputs(freeze)
    review = ledger()
    checkpoint('PINS', status='VERIFIED', reader=FREEZE_REV, freeze=pin(OLD / 'PANEL_FREEZE.json'),
               rule=verify(freeze['rule']), roundtrip_input=known_spec, roundtrip=replay,
               ledger=review, **evidence)
    forbidden, audit = rosters()
    models = train(WORK / 'models', forbidden, end, awake)
    checkpoint('MODELS', status='FROZEN_BEFORE_ORACLE', audit=audit, models=models,
               alphabet=NORMAL, ngram_order=ORDER, pseudocounts=SMOOTH,
               tie='ascending alphabet index', whole_book_holdouts=True,
               code=pin(ROOT/'scripts/lm1832_models.py'))
    checkpoint('STAGE0', status='PASS', models=pin(OUT/'MODELS.json'), pins=pin(OUT/'PINS.json'))


if __name__ == '__main__':
    setup()
    if sys.argv[1] == '0':
        stage0()
    else:
        from lm1832_power import stage1
        stage1()
