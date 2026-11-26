"""Freeze, search and grade the synthetic W4 sites-withheld panel."""

from hashlib import sha256
from pathlib import Path
from stat import S_IMODE
from sys import argv
from time import process_time, sleep
from unittest.mock import patch

from sw1853_run import OUT, PRACTICE, REGRESSION, WORK, begin, checked, checkpoint, frozen, setup

if __name__ == '__main__':
    setup()

from ft1578_runtime import Child, ROOT, awake, pin, read, verify, write
from sw1853_checks import shuffle
from sw1853_reader import EXTEND_COUNT, HINT_CPU_SECONDS, START_HOPS, certify, search

STAGES = {2: ('pilot-en', 'pilot-fi'), 3: ('fresh0-en', 'fresh0-fi', 'fresh1-en', 'fresh1-fi'),
          4: ('floor-en', 'floor-fi')}
BUDGETS = {2: 900, 3: 1800, 4: 1800}
CUTS_840 = (78, 81, 96, 81, 114, 102, 97, 98, 93)
FRAME = ROOT / 'results/commtrim_1761_20261125/PROTOCOL.json'
VERSION = 'sw1853-v1'
MASTER_SEED = 18530089
DEPENDENCIES = (
    'cg1426_pool.py', 'cw1656_worker.py', 'cz1759_model.py', 'cz1759_packets.py', 'el1774_model.py',
    'fm1577_common.py', 'fs1808_paths.py', 'fs1811_repair.py', 'ft1578_runtime.py', 'jl1778_outer.py',
    'jl1778_signal.py', 'lw1780_data.py', 'nj1775_model.py', 'pw1837_inputs.py', 'sc1409_replay_sat.py',
    'sc1409_sat.py', 'sp1788_paths.py', 'sy1785_symbolic.py', 'wt1694_solver.py',
)


def derive(master, label):
    seed = sha256(f'SITESW4_1853/{master}/{label}'.encode()).digest()[:16]
    return (1 << 128) | int.from_bytes(seed, 'big')


def freeze():
    import pysat
    from fm1577_common import LENGTHS
    from wt1694_solver import stock

    begin(1)
    for check in ('STAGE0', 'STAGE1_TOYS', 'STAGE1_REGRESSION', 'STAGE1_SHUFFLE', 'STAGE1_W4_WITNESS'):
        assert read(OUT / f'{check}.json')['status'] == 'PASS'
    decision = read(PRACTICE / f'STAGE2_DECISION_{REGRESSION}.json')['decision']
    archived = checked(decision['input'])['packet']
    assert tuple(sum(x is not None for x in row) for row in archived['crib']) == CUTS_840
    inputs = read(OUT / 'BOOKS.json')['books']
    cases = {}
    for stage, labels in STAGES.items():
        cases[stage] = {
            label: dict(book=inputs[label]['id'], seed=derive(MASTER_SEED, label),
                        cuts=CUTS_840 if stage == 4 else LENGTHS,
                        cpu_seconds=BUDGETS[stage],
                        shuffle_seed=derive(MASTER_SEED, f'{label}/shuffle')
                        if stage == 3 and label.startswith('fresh0') else None)
            for label in labels
        }
    protocol = dict(version=VERSION, sites='All 27 withheld. Anchor the most frequent supplied letter at 0 '
                    'by rotation. Every other letter starts with all 83 choices and cyclic nonadjacency.',
                    moves='Advance by one, then apply identity for letter 0 and any permutation touching '
                    'at most four cards for every other letter. No unobserved adjacent-glyph bans.',
                    corpus=pin(OUT / 'BOOKS.json'), frame=pin(FRAME), source='Public Gutenberg prose. Reuse '
                    'step 1837 opening-only natural-text framing and the W4 whole-deck no-double rejection prior.',
                    code=[pin(path) for path in sorted((ROOT / 'scripts').glob('sw1853_*.py'))],
                    inherited_code=[pin(ROOT / 'scripts' / name) for name in DEPENDENCIES],
                    engine=dict(pysat=pysat.__version__, sat='CaDiCaL 300', seed=stock.SEED,
                                bridge=pin(WORK / 'deadline.dylib')),
                    early_required_hops=START_HOPS, refinement_batch=EXTEND_COUNT,
                    proposed_layout_seconds_each=HINT_CPU_SECONDS, max_proposed_layouts=3,
                    master_seed=MASTER_SEED, cases=cases,
                    rules={2: 'Both practice decks qualify before starting Stage 3.',
                           3: 'At least 3/4 qualify and both within-message shuffles are proved keyless.',
                           4: 'Two fresh cases at 840 supplied letters, feasibility only.'},
                    qualifier='At least 1007/1027 letters correct. Both keys independently re-encrypt all '
                    'nine messages. Any residuals must belong to that proven ciphertext equivalence.',
                    seal='Commit and push decisions and key hashes before the grader reads the answer files.',
                    gate_credit=False)
    write(OUT / 'PROTOCOL.json', protocol)
    checkpoint('STAGE1', status='PASS', protocol=pin(OUT / 'PROTOCOL.json'))


def protocol_on_origin():
    path = OUT / 'PROTOCOL.json'
    protocol = read(path)
    frozen(str(path.relative_to(ROOT)), 'origin/main')
    for code in protocol['code'] + protocol['inherited_code']:
        verify(code)
        frozen(code['path'], 'origin/main')
    verify(protocol['engine']['bridge'])
    verify(protocol['corpus'])
    verify(protocol['frame'])
    return protocol


def make_case(label, spec):
    from cz1759_model import prefix_lengths
    import lw1780_data as generator
    from pw1837_inputs import OpeningPractice

    source = read(OUT / 'BOOKS.json')['books'][label]
    assert source['id'] == spec['book']
    verify(source['raw'])
    _, body = generator.parse_body((ROOT / source['raw']['path']).read_text(encoding='utf-8-sig'))
    assert sha256(body.encode()).hexdigest() == source['normalized_sha256']
    frame = read(FRAME)['framing']
    practice = OpeningPractice(frame, {source['id']: body})
    with patch.object(generator, 'derive', derive):
        full, key, evidence = generator.draw(practice, source, spec['seed'], spec['cuts'])
    packet = {field: full[field] for field in ('n', 'a', 'names', 'moves', 'ciphertext', 'crib')}
    key['sites'] = full['sites']
    assert packet['n'] == 83 and packet['a'] == 27
    assert prefix_lengths(packet['ciphertext']) == prefix_lengths(key['plaintext']) == practice.pairs
    assert all(left != right for line in packet['ciphertext'] for left, right in zip(line, line[1:]))
    assert certify(packet, key)['letters'] == 1027
    degree = [sum(i != j for i, j in enumerate(row)) for row in key['T']]
    assert degree == [0] + [4] * 26
    source_path = WORK / 'packets' / f'{label}.json'
    answer_folder = WORK / 'evaluator'
    answer_folder.mkdir(exist_ok=True)
    answer = answer_folder / f'{label}.answer.json'
    assert not source_path.exists() and not answer.exists()
    write(source_path, packet)
    write(answer, key)
    answer_pin = pin(answer)
    answer.chmod(0)
    return source_path, answer_pin, dict(book=source['id'], plant_attempts=evidence['attempts'],
                                        used_letters=len({x for row in key['plaintext'] for x in row}),
                                        source_offsets=evidence['offsets'])


def call_reader(label, path, budget, end):
    output = WORK / 'workers' / f'{label}.json'
    log = WORK / 'workers' / f'{label}.log'
    remaining = end - awake()
    if remaining <= 0:
        return dict(status='AWAKE_LIMIT', packet=pin(path), cpu_seconds=0)
    child = Child('sw1853_panel.py', ['worker', path, output, budget, end], log, remaining)
    try:
        result = child.poll()
        while result is None:
            sleep(0.6)
            result = child.poll()
    finally:
        if child.result is None:
            child.poll(stop='controller_exit')
    decision = read(output) or {}
    if result['returncode'] != 0 and not result['watchdog']:
        raise RuntimeError(f'{label} exited {result["returncode"]}. {log.read_text()[-4000:]}')
    if result['watchdog']:
        decision['status'] = f'WATCHDOG_{result["watchdog"].upper()}'
    assert result['cpu_seconds'] <= budget + 0.1 or result['watchdog'], result
    return decision | dict(packet=pin(path), timing=result, log=pin(log), output=pin(output) if output.exists() else None)


def run(stage):
    end = begin(stage)
    protocol = protocol_on_origin()
    if stage > 2 and read(OUT / f'STAGE{stage - 1}.json')['status'] != 'PASS':
        checkpoint(f'STAGE{stage}', status='GATED', reason=f'Stage {stage - 1} did not pass', cases=[])
        return
    cases = {}
    inputs = protocol['cases'][str(stage)]
    for label in STAGES[stage]:
        if awake() >= end:
            break
        spec = inputs[label]
        path, answer, evidence = make_case(label, spec)
        case = dict(decision=call_reader(label, path, spec['cpu_seconds'], end),
                    answer=answer, evidence=evidence)
        if spec['shuffle_seed'] is not None:
            control_path = WORK / 'packets' / f'{label}-shuffle.json'
            write(control_path, shuffle(read(path), spec['shuffle_seed']))
            case['shuffle'] = call_reader(f'{label}-shuffle', control_path, spec['cpu_seconds'], end)
        cases[label] = case
        checkpoint(f'STAGE{stage}_PROGRESS', status='RUNNING', finished=list(cases))
    checkpoint(f'STAGE{stage}_SEALED', status='SEALED_BEFORE_GRADING', cases=cases,
               unstarted=[label for label in STAGES[stage] if label not in cases])


def grade(stage):
    protocol_on_origin()
    seal_path = OUT / f'STAGE{stage}_SEALED.json'
    frozen(str(seal_path.relative_to(ROOT)), 'origin/main')
    seal = read(seal_path)
    results = {}
    for label, case in seal['cases'].items():
        decision = case['decision']
        answer_path = ROOT / case['answer']['path']
        assert S_IMODE(answer_path.stat().st_mode) == 0
        answer_path.chmod(0o400)
        try:
            planted = checked(case['answer'])
        finally:
            answer_path.chmod(0)
        packet = checked(decision['packet'])
        planted_replay = certify(packet, planted)
        result = dict(status=decision['status'], cpu_seconds=decision.get('timing', {}).get('cpu_seconds', 0),
                      qualifies=False, planted_replay=planted_replay, **case['evidence'])
        if decision['status'] == 'LEGAL_KEY':
            key = decision['key']
            witness_replay = certify(packet, key)
            residuals = [[m, i, want, found] for m, (a, b) in enumerate(zip(planted['plaintext'], key['plaintext'], strict=True))
                         for i, (want, found) in enumerate(zip(a, b, strict=True)) if want != found]
            correct = planted_replay['letters'] - len(residuals)
            result.update(correct=correct, qualifies=correct >= 1007, ciphertext_equivalent=True,
                          residuals=residuals, replay=witness_replay)
        result['settled'] = decision.get('settled')
        result['stats'] = decision.get('stats')
        result['candidate_keys_checked'] = decision.get('candidates', 0)
        if guesses := decision.get('guesses'):
            sites = planted['sites']
            base = sites[decision['anchor']]
            result['proposed_sites_correct'] = [sum((actual - base) % packet['n'] == guess
                                                    for actual, guess in zip(sites, bank['sites'], strict=True))
                                                for bank in guesses]
        if 'shuffle' in case:
            null = case['shuffle']
            result['shuffle'] = dict(status=null['status'], cpu_seconds=null.get('timing', {}).get('cpu_seconds', 0),
                                     keyless=null['status'] == 'PROVED_KEYLESS' and 'key' not in null)
        results[label] = result
    qualified = sum(case['qualifies'] for case in results.values())
    shuffles = [case['shuffle'] for case in results.values() if 'shuffle' in case]
    pass_ = (qualified == 2 if stage != 3 else
             qualified >= 3 and len(shuffles) == 2 and all(row['keyless'] for row in shuffles))
    checkpoint(f'STAGE{stage}', status='PASS' if pass_ else 'POWER_STOP' if stage in (2, 3) else 'FEASIBILITY',
               qualified=qualified, cases=results, unstarted=seal['unstarted'], seal=pin(seal_path))


def worker(path, output, budget, end):
    packet = read(Path(path))
    budget = int(budget) - process_time() - 0.3
    search(packet, Path(output), float(end), budget, WORK / 'deadline.dylib')


if __name__ == '__main__':
    phase = argv[1]
    if phase == 'worker':
        worker(*argv[2:])
    elif phase == 'freeze':
        freeze()
    elif phase == 'run':
        run(int(argv[2]))
    elif phase == 'grade':
        grade(int(argv[2]))
