"""Pin MOVE83 inputs, replay exact prefixes and audit root and certificate equivalence."""
from itertools import islice, permutations
from pathlib import Path
import csv
import hashlib
import json

from mv1401_launch import OUT, WORK, checkpoint, log, run
from mv1401_round import round_trips
from nm1399_run import encrypt, legal_row, load, packet_for, physical, read_jsonl

def stage1_deadline():
    events = (json.loads(line) for line in (OUT / 'CLOCK.jsonl').read_text().splitlines())
    start = next((event['awake_seconds'] for event in events if event['event'] == 'stage1_start'), None)
    if start is None:
        start = log('stage1_start', cap_seconds=4500)['awake_seconds']
    return start + 4500


STAGE1_DEADLINE = stage1_deadline()
SPARSE = Path('results/sparse83_1397_20261118')
NAMES = Path('results/names83_1399_20261118')
FREQ = Path('generated/fq1395/inputs')
NEW = WORK / 'decode'
BASE = Path('generated/nm1399/decode')
FLAGS = ['-O3', '-std=c++17', '-Wno-deprecated-declarations', '-I', 'scripts']


def pin(path):
    path = Path(path)
    with path.open('rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    return dict(path=str(path), bytes=path.stat().st_size, sha256=digest)


def verify(path, expected):
    observed = pin(path)
    assert (observed['bytes'], observed['sha256']) == (expected['bytes'], expected['sha256']), path
    return observed


def input_from_seal(receipt, suffix=None):
    item = next(item for item in load(receipt)['files'] if not suffix or item['path'].endswith(suffix))
    path = Path(item['path'])
    verify(path, item)
    return path


def input_copy(source, tag, cap, expansions=None):
    records = source.read_text().splitlines()
    header = records[0].split()
    header[3] = str(cap)
    records[0] = ' '.join(header)
    if expansions is not None:
        for i, record in enumerate(records):
            options = record.split()
            if options == ['frequent'] and records[i-1].strip().isdigit():
                records[i-1] = str(expansions)
                break
            if len(options) == 3 and options[-1] == 'frequent':
                options[1] = str(expansions)
                records[i] = ' '.join(options)
                break
        else:
            raise ValueError(f'Missing frequency options in {source}')
    path = WORK / 'inputs' / f'{tag}.txt'
    path.write_text('\n'.join(records) + '\n')
    return path


def native(tag, inp, cap, *, binary=NEW, mode=None, deadline=STAGE1_DEADLINE):
    out = WORK / 'outputs' / f'{tag}.json'
    seal_path = OUT / f'SEAL_{tag}.json'
    if out.exists():
        seal = load(seal_path)
        assert seal['files'][0] == pin(inp)
        for item in seal['files'][1:]:
            verify(item['path'], item)
        return out, load(out), seal['root']
    timing = run(tag, [binary, inp, out, *([mode] if mode else [])], cap, deadline)
    solver = load(out)
    metrics = {k: v for k, v in solver.items() if not isinstance(v, (list, dict))}
    files = [pin(inp), *[pin(path) for path in sorted(out.parent.glob(out.name + '*'))]]
    root = load(Path(str(out) + '.root.json'))
    checkpoint('SEAL_' + tag, timing=timing, native=metrics, root=root, files=files)
    print(f"{tag} {solver['status']}: {solver['nodes']} nodes, "
          f"{solver['certified_completions']} certificates, {solver['elapsed_seconds']:.3f}s", flush=True)
    return out, solver, root


def branch_prefix(path, length):
    with Path(path).open('rb') as f:
        return list(islice(f, length))


def prefix_check(tag, current, archived, length):
    reference = branch_prefix(archived, length)
    assert reference, archived
    actual = branch_prefix(str(current) + '.expansions.jsonl', len(reference))
    assert len(reference) == len(actual), (tag, len(reference), len(actual))
    for i, (a, b) in enumerate(zip(actual, reference, strict=True), 1):
        if a != b:
            raise AssertionError((tag, i, a, b))
    return dict(records=len(actual), sha256=hashlib.sha256(b''.join(actual)).hexdigest(),
                historical_log=pin(archived))


def toy():
    seal = NAMES / 'SEAL_toy_all_names.json'
    inp = input_from_seal(seal)
    records = inp.read_text().splitlines()
    _, _, count = map(int, records[4].split())
    # The four bodies are the only records containing exactly 61 fields.
    bodies = [list(map(int, row.split())) for row in records if len(row.split()) == 61]
    assert count == 120 and len(bodies) == 4 and all(line[0] == 30 for line in bodies)
    cipher = [row[1:31] for row in bodies]
    text = [row[31:] for row in bodies]
    n = 7
    q = [int(row.split()[1]) for row in records[-n:]]
    packet = dict(n=n, a=2, readers=[0, 3], ciphertext=cipher, crib=text)
    identity = list(range(n))
    legal = [row for row in permutations(range(n)) if legal_row(row, n, packet['readers'], 1)]
    exact = {row for row in legal if encrypt(packet, q, [identity, row], text) == cipher}
    out, _, root = native('toy_root', inp, 60, mode='root-rows')
    rows = Path(str(out) + '.rows').read_text().strip().split('\n\n')
    found = [{tuple(map(int, row.split())) for row in group.splitlines()} for group in rows]
    assert root['rows'] == [1, 1] and found == [{tuple(identity)}, exact]
    out, result, _ = native('toy_cert', inp, 60)
    witnesses = [item['witness'] for item in read_jsonl(Path(str(out) + '.texts.jsonl'))]
    for witness in witnesses:
        physical(packet, witness, witness['plaintext'], dict(enumerate(q)))
    assert {tuple(item['T'][1]) for item in witnesses} == exact
    assert result['certified_completions'] == len(exact)
    return dict(permutations=5040, legal=len(legal), surviving_rows=root['rows'], certificates=len(exact))


def roots():
    with (NAMES / 'ROOT_ROWS.tsv').open() as f:
        table = list(csv.reader(f, delimiter='\t'))[1:]
    receipts = {}
    for lang, col in [('en', 1), ('fi', 4)]:
        for names, historical in [('unknown', SPARSE / f'SEAL_{lang}100_600.json'),
                                  ('all', NAMES / f'SEAL_{lang}_root_right.json')]:
            tag = f'root_{lang}_{names}'
            inp = input_copy(input_from_seal(historical), tag, 120)
            out, current, root = native(tag, inp, 120, mode='root')
            old = load(historical)
            assert current['status'] == 'ROOT_COMPLETE' and root['complete']
            assert root['rows'] == old['root']['rows'] == [int(row[col+(names == 'all')]) for row in table]
            assert root['initial_rows'] == old['root']['initial_rows']
            historical_out = next(item for item in old['files']
                                  if Path(item['path']).suffixes == ['.json'])
            verify(historical_out['path'], historical_out)
            historical_out = Path(historical_out['path'])
            assert current['root_domains'] == load(historical_out)['root_domains']
            receipts[tag] = dict(rows=sum(root['rows']), seconds=current['root_seconds'], all_domains_equal=True)
    return receipts


def build():
    binary = WORK / 'decode'
    run('build', ['clang++', *FLAGS, 'scripts/mv1401_decode.cpp', '-o', binary], 90, STAGE1_DEADLINE)
    checkpoint('BUILD', binary=pin(binary), flags=FLAGS, source=[pin(path) for path in (
        'scripts/mv1401_decode.cpp', 'scripts/mv1401_moves.h', 'scripts/mv1401_matching.h',
        'scripts/tt1298_search.cpp', 'scripts/nm1399_decode.cpp', 'scripts/sf1397_index.h',
        '/Users/vycdev/code/NoitaEyePuzzle/generated/nc1393/fast.cpp')])


def regression():
    en_seal = NAMES / 'SEAL_en_all_600.json'
    old_en_log = input_from_seal(en_seal, '.expansions.jsonl')
    old_en_input = input_from_seal(en_seal)
    replay_seal = SPARSE / 'SEAL_replay29.json'
    old_29_log = input_from_seal(replay_seal, '.expansions.jsonl')
    en_length = len(branch_prefix(old_en_log, 300))
    in83 = input_copy(old_en_input, 'prefix83', 600, en_length)
    new83, solved, _ = native('prefix83', in83, 600)
    en_prefix = prefix_check('en83', new83, old_en_log, 300)
    in29 = input_copy(input_from_seal(replay_seal), 'prefix29', 300, 2000)
    new29, solved29, _ = native('prefix29', in29, 300)
    small = prefix_check('dev29', new29, old_29_log, 2000)
    assert small['records'] == 2000
    assert solved['status'] == solved29['status'] == 'NODE_LIMIT'
    checkpoint('PREFIX', card83=en_prefix, card29=small, seconds83=solved['elapsed_seconds'],
               seconds29=solved29['elapsed_seconds'])

    same_input, baseline, _ = native('prefix83_baseline', in83, 600, binary=BASE)
    assert baseline['status'] == 'NODE_LIMIT' and baseline['nodes'] == solved['nodes'] == en_length
    assert prefix_check('83Baseline', same_input, old_en_log, en_length)['sha256'] == en_prefix['sha256']
    return dict(card83=en_prefix, card29=small, nodes=en_length,
                candidate_seconds=solved['elapsed_seconds'], baseline_seconds=baseline['elapsed_seconds'],
                candidate_nodes_per_second=en_length/solved['elapsed_seconds'],
                baseline_nodes_per_second=en_length/baseline['elapsed_seconds'],
                historical_600_nodes_per_second=load(en_seal)['nodes_per_second'],
                speedup=baseline['elapsed_seconds']/solved['elapsed_seconds'])


def stage1():
    log('before_stage1_checks', deadline_seconds=STAGE1_DEADLINE)
    if not (OUT / 'BUILD.json').exists():
        build()
    else:
        record = load(OUT / 'BUILD.json')
        for item in [record['binary'], *record['source']]:
            verify(item['path'], item)
    binary = WORK / 'audit'
    if not (OUT / 'AUDIT.json').exists():
        run('audit_build', ['clang++', *FLAGS, 'scripts/mv1401_audit.cpp', '-o', binary], 60, STAGE1_DEADLINE)
        run('audit', [binary], 60, STAGE1_DEADLINE)
        checkpoint('AUDIT', **load(WORK / 'tmp/audit.log'))
    toy_result = toy()
    root_result = roots()
    rounds_tag = OUT / 'CANDIDATE_ROUND.json'
    if rounds_tag.exists():
        rounds = load(rounds_tag)['round_trips']
    else:
        prefix = 'candidate_round'
        if (WORK / 'outputs/candidate_round_en.json').exists():
            prefix = 'candidate_round_recheck'
        rounds = round_trips(NEW, STAGE1_DEADLINE, prefix)
        checkpoint('CANDIDATE_ROUND', round_trips=rounds)
    replay = regression()
    checkpoint('STAGE1', status='PASS' if replay['speedup'] >= 10 else 'EXACT_BELOW_10X',
               toy=toy_result, roots=root_result, round_trips=rounds, branch_prefixes=replay)


if __name__ == '__main__':
    stage1()
