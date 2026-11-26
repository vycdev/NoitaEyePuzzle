"""Check and run synthetic reader-site repair on the step 1853 practice decks."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from random import Random
import re
from stat import S_IMODE
from subprocess import check_output
from time import process_time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

WORK = ROOT / 'generated/sitefix_1858'
OUT = ROOT / 'results/sitefix_1858_20261126'
OLD = ROOT / 'results/sitesw4_1853_20261126'
BRIDGE = ROOT / 'generated/sitesw4_1853/deadline.dylib'
START_UTC = '2026-11-26T16:37:43+00:00'
RESTART_UTC = '2026-11-26T16:38:21+00:00'
AWAKE_LIMIT = 12600
RESERVE = 180
FAULT_SEED = 18580021
TOY_SEED = 18580031
SHUFFLE_SEED = 18580041
VERSION = 'sf1858-v1'
CASES = ('pilot-en', 'pilot-fi')
REVISIONS = {
    '5abe84da8': ('scripts/wr1784_rule.py', 'scripts/wr1784_run.py',
                 'scripts/wr1784_worker.py', 'scripts/wr1784_repair.py',
                 'results/w4repair_1784_20261125/FREEZE.json'),
    '7d9ad080d': ('scripts/sw1853_reader.py', 'scripts/sw1853_checks.py', 'scripts/sw1853_run.py',
                 'scripts/sw1853_panel.py', 'results/sitesw4_1853_20261126/PROTOCOL.json'),
}


def git(*args):
    return check_output(['git', *args], cwd=ROOT)


def setup():
    WORK.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    environment(WORK / 'sf1858_tmp')
    if not (OUT / 'START.json').exists():
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(START_UTC)).total_seconds()
        write(OUT / 'START.json', dict(start_utc=START_UTC, resumed_utc=RESTART_UTC,
                                      start_awake=awake() - elapsed, awake_limit=AWAKE_LIMIT,
                                      worker_limit=2, clock='CLOCK_UPTIME_RAW anchored to UTC on the always-awake Mac'))


def checkpoint(label, **fields):
    elapsed = awake() - read(OUT / 'START.json')['start_awake']
    result = dict(utc=utc(), awake_seconds=round(elapsed, 3),
                  remaining_awake_seconds=round(AWAKE_LIMIT - elapsed, 3), **fields)
    write(OUT / f'{label}.json', result)
    return result


def begin(label):
    end = read(OUT / 'START.json')['start_awake'] + AWAKE_LIMIT - RESERVE
    if awake() >= end:
        raise TimeoutError(f'Awake time reserved for closeout before {label}')
    checkpoint(f'{label}_START', status='RUNNING')
    return end


def frozen(path, revision):
    expected = git('show', f'{revision}:{path}')
    assert (ROOT / path).read_bytes() == expected, path
    return pin(ROOT / path)


def archive(label):
    from sw1853_reader import certify

    seal = read(OLD / 'STAGE2_SEALED.json')['cases'][label]
    packet = read(ROOT / verify(seal['decision']['packet'])['path'])
    spec = seal['answer']
    path = ROOT / spec['path']
    assert S_IMODE(path.stat().st_mode) == 0 and path.stat().st_size == spec['bytes']
    # Step 1853 already opened and graded these two synthetic development decks.
    path.chmod(0o400)
    try:
        verify(spec)
        key = read(path)
    finally:
        path.chmod(0)
    replay = certify(packet, key)
    assert replay == dict(messages=9, letters=1027, forward=True, reverse=True)
    decision = seal['decision']
    counts = Counter(x for body in packet['crib'] for x in body)
    anchor = min(counts, key=lambda x: (-counts[x], x))
    assert anchor == decision['anchor']
    return packet, key, decision['guesses'], anchor


def audit_ledger():
    pattern = re.compile(r'core.guided|failed.assumption|assumption.core|sitefix|W4|FREESITE|JOINTLAYOUT|ERRTOL|RETREFUTE|SITESW4', re.I)
    reports = {
        '1778': 'JOINTLAYOUT_20261125',
        '1795': 'FREESITE_20261125',
        '1802': 'FREESITE2_20261126',
        '1805': 'FREESITE3_20261126',
        '1808': 'FREESITE4_20261126',
        '1811': 'FREESITE5_20261126',
        '1813': 'FREESITE6_20261126',
        '1817': 'FREESITE7_20261126',
        '1822': 'FREESITE8_20261126',
        '1830': 'FREESITE9_20261126',
        '1836': 'ERRTOL_20261126',
        '1849': 'RETREFUTE_20261126',
        '1853': 'SITESW4_20261126',
    }
    paths = [ROOT / path for path in ('notes/IDEAS.md', 'data/research-map.json')]
    paths.extend(ROOT / 'notes' / f'{title}.md' for title in reports.values())
    reviewed = []
    for path in paths:
        lines = path.read_text().splitlines()
        reviewed.append(pin(path) | dict(lines=len(lines), keyword_hits=sum(bool(pattern.search(x)) for x in lines)))
    return dict(exact_duplicate=False, files=reviewed, named_steps=reports,
                prior='1778 ranked layouts and repaired move rows. FREESITE and ERRTOL used L1249. '
                      '1849 tested L1249 return constraints. 1853 tried site assumptions as search starts '
                      'but obtained no core and did not repair any bank. The W4 width cores in the map '
                      'control move rows, not 83-card site coordinates.')


def stage0():
    begin('STAGE0')
    duplicate = audit_ledger()
    assert not duplicate['exact_duplicate'], duplicate
    revisions = {rev: dict(commit=git('rev-parse', rev).decode().strip(),
                           files=[frozen(path, rev) for path in paths])
                 for rev, paths in REVISIONS.items()}
    proposals = [frozen(str((OLD / f'{name}.json').relative_to(ROOT)), 'bddace145')
                 for name in ('STAGE2', 'STAGE2_SEALED')]
    retention = read(OLD / 'RETENTION.json')['files']
    verify(next(item for item in retention if ROOT / item['path'] == BRIDGE))
    sealed = read(OLD / 'STAGE2_SEALED.json')['cases']
    decks = {}
    for label in CASES:
        packet, _, guesses, anchor = archive(label)
        assert len(guesses) == 3 and all(bank['sites'][anchor] == 0 for bank in guesses)
        decks[label] = dict(packet=sealed[label]['decision']['packet'], answer=sealed[label]['answer'],
                            proposal_sha256=sha256(repr(guesses).encode()).hexdigest(),
                            proposal_count=len(guesses), anchor=anchor,
                            replay=dict(messages=len(packet['crib']), letters=sum(map(len, packet['crib'])),
                                        forward=True, reverse=True))
    checkpoint('STAGE0', status='PASS', revisions=revisions, proposal_receipts=proposals,
               deadline=pin(BRIDGE), decks=decks, ledger=duplicate)


def layout(sites, anchor, n):
    return [(site - sites[anchor]) % n for site in sites]


def used_letters(packet):
    return sorted({x for body in packet['crib'] for x in body if x is not None})


def separated(sites, n):
    return len(sites) == len(set(sites)) and all((site + 1) % n not in sites for site in sites)


def one_site_faults(packet, true_sites, anchor, label):
    rng = Random(f'{FAULT_SEED}/{label}')
    letters = rng.sample([x for x in used_letters(packet) if x != anchor], 10)
    faults = []
    for letter in letters:
        bank = true_sites.copy()
        candidates = [site for site in range(packet['n']) if site != bank[letter]
                      and separated(bank[:letter] + [site] + bank[letter + 1:], packet['n'])]
        bank[letter] = rng.choice(candidates)
        faults.append(dict(letter=letter, site=bank[letter], layout=bank))
    return faults


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('stage0', 'toys', 'stage1', 'grade1', 'stage2', 'grade2',
                                          'prepare3', 'stage3', 'grade3'))
    parser.add_argument('case', nargs='?')
    args = parser.parse_args()
    setup()
    if args.stage == 'stage0':
        stage0()
        return
    if args.stage in ('stage2', 'grade2', 'prepare3', 'stage3', 'grade3'):
        from sf1858_repair import dispatch
        dispatch(args.stage, args.case)
        return
    from sf1858_checks import grade1, stage1, toys
    if args.stage == 'stage1':
        stage1(args.case)
    else:
        {'toys': toys, 'grade1': grade1}[args.stage]()


if __name__ == '__main__':
    main()
