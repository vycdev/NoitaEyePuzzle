"""Run the bounded synthetic Separator16 asymmetric-crib experiment."""
from argparse import ArgumentParser
from hashlib import sha256
import json
import os
from pathlib import Path
from random import SystemRandom
import shutil
import subprocess
import sys

from as2002_oracle import archived_check, known_round_trip, toys
from as2002_packets import crib_vector, reshape
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from jc1962_cases import replay
from jl1966_cases import at_zero, score
from jl1966_run import git
import sj1999_run as baseline
from sj1999_cases import generate

OUT = ROOT / 'results/asymcrib_2002_20261128'
WORK = OUT / 'generated'
ARCHIVE = baseline.OUT
DEV = ('EN1', 'FI1', 'EN2', 'FI2')
CONTROL_KINDS = ('W4', 'shuffle')
CONTROLS = tuple(f'{lang}1-{kind}' for lang in ('EN', 'FI') for kind in CONTROL_KINDS)
FRESH = tuple(f'{lang}{i}' for i in range(1, 5) for lang in ('EN', 'FI'))
CAP = 900
CLOSEOUT_RESERVE = 240


def checkpoint(name, status, **fields):
    row = dict(status=status, utc=utc(), awake_seconds=round(awake() - read(OUT / 'START.json')['start_awake'], 3),
               **fields)
    write(OUT / f'{name}.json', row)
    print(name, status, row['awake_seconds'], flush=True)
    return row


def begin(name, limit=None):
    start = read(OUT / 'START.json')
    deadline = start['start_awake'] + start['hard_awake_seconds'] - CLOSEOUT_RESERVE
    if limit is not None:
        deadline = min(deadline, start['start_awake'] + limit)
    free_disk()
    assert awake() < deadline, f'Awake deadline reached before {name}'
    checkpoint(f'{name}_START', 'RUNNING', deadline_awake=deadline)
    return deadline


def archived_material():
    reference = read(ARCHIVE / 'FRESH_DRAWS.json')
    packets = read(ARCHIVE / 'FRESH_PACKETS.json')
    for tag in (*DEV, *CONTROLS):
        archived_input = ROOT / verify(reference['inputs'][tag])['path']
        assert packets[tag] == read(archived_input)
    answers = {tag: reference['draws'][tag]['answer'] for tag in DEV}
    for spec in answers.values():
        verify(spec)
    return packets, answers


def intake():
    deadline = begin('STAGE0', 1500)
    try:
        build = read(ARCHIVE / 'STAGE0.json')['build']
        for name in ('base', 'launcher', 'guard'):
            verify(build[name])
        base = read(ROOT / build['base']['path'])
        archived_plan = read(ARCHIVE / 'FREEZE.json')
        for spec in (*archived_plan['source'], archived_plan['backend_binary']):
            verify(spec)
        assert build['source_count'] == len(base['source'])
        packets, answers = archived_material()
        witness_pin = read(ARCHIVE / 'STAGE2.json')['cases']['FI1']['witnesses']
        witness = read(ROOT / verify(witness_pin)['path'])[0]
        assert replay(at_zero(packets['FI1']), witness) == 9
        pairs = {tag: (packets[tag], read(ROOT / answers[tag]['path'])) for tag in ('EN1', 'FI1')}
        cnf = archived_check(*pairs['FI1'])
        round_trips = {tag: known_round_trip(*pair) for tag, pair in pairs.items()}
        oracle = toys()
        assert awake() < deadline, 'Stage 0 exceeded its 25-minute allowance'
        checkpoint('STAGE0', 'PASS', build=build, archived_replay=dict(witness=witness_pin, messages=9),
                   uniform_36_dimacs=cnf, asymmetric_round_trips=round_trips,
                   toys=oracle, total_legal_toy_keys=sum(row['legal_keys'] for row in oracle))
    except Exception as error:
        checkpoint('STAGE0', 'FAIL', error=repr(error))
        raise


def vector(packet, shape):
    long, short = shape
    if long is None:
        return [short] * len(packet['ciphertext'])
    return crib_vector(packet['ciphertext'], long, short)[0]


def freeze():
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    begin('FREEZE')
    assert not (OUT / 'FREEZE.json').exists()
    archived_plan = read(ARCHIVE / 'FREEZE.json')
    packets, answers = archived_material()
    panel = {}
    for arm, shape in (('A', (72, 24)), ('M', (None, 29)), ('k12', (72, 12)),
                       ('k0', (72, 0)), ('whole', ('whole', 24))):
        panel[arm] = {}
        tags = (*CONTROLS, *DEV) if arm == 'A' else DEV
        for tag in tags:
            base = packets[tag]
            answer = read(ROOT / answers[tag.split('-')[0]]['path'])
            panel[arm][tag] = reshape(base, answer['plaintext'], vector(base, shape))
    packet_file = OUT / 'DEV_PACKETS.json'
    write(packet_file, panel)
    plan = dict(
        step=2002, solver='jc1966-v2 asymmetric packets', version='Separator16, nothing supplied',
        source=[*archived_plan['source'], *(pin(ROOT / f'scripts/as2002_{name}.py')
                                            for name in ('packets', 'oracle', 'run'))],
        build=read(OUT / 'STAGE0.json')['build'], backend_binary=archived_plan['backend_binary'],
        archive=pin(ARCHIVE / 'FREEZE.json'), oracle=pin(OUT / 'STAGE0.json'),
        frame=archived_plan['frame'], books=archived_plan['books'], support_bounds=[16, 16],
        development=dict(order=DEV, answers=answers, packet_bundle=pin(packet_file),
                         controls=CONTROLS, A=[72, 24], M=[None, 29], nominal_cells=[264, 261],
                         whole=['whole', 24], rung_short_lengths=[12, 0]),
        long_message='Longest body after the maximum common opening with any other message, '
                     'first index in a tie. Crib lengths are measured from position zero.',
        control_rule='Each of W4 and matched glyph shuffle on one deck per language in arm A '
                     'and again in the selected fresh shape. All four in each panel must prove keyless.',
        cutoff_cpu_seconds=CAP, seed=0, workers=2, hard_awake_seconds=12600,
        closeout_reserve_seconds=CLOSEOUT_RESERVE,
        read_rule='First returned legal key at or below 900 CPU seconds, exact all-nine '
                  'independent replay, and at least 98 percent under one crib-anchored bijective '
                  'renaming across all nine messages. Independently replay the renamed key as well.',
        gate1='At least 3/4 reads in A and all four controls proved keyless. Concentration helps '
              'at this budget if Gate 1 passes and M has at most one read. If Gate 1 fails, run '
              'one whole-message/24 diagnostic on the first A miss in the frozen development order '
              '(first case if all A read), then stop.',
        lower_rule='Test 72/12 and then 72/0. A rung needs 3/4 reads to continue. Select the '
                   'lowest passing rung, or A if the first rung fails. Stop descent at the first miss.',
        fresh=dict(order=FRESH, controls=CONTROLS,
                   draw_rule='Eight new 128-bit system-random seeds, same editions and practice '
                             'sampler as 1999. Draw after the selected-rung checkpoint. Seal seeds '
                             'and answers before launching workers. Seal witness receipts before grading.',
                   pass_rule='At least 3/4 per language and all four controls proved keyless.'),
        scope='Synthetic practice only. No Eye input or owner gate credit.',
    )
    write(OUT / 'FREEZE.json', plan)
    checkpoint('FREEZE_READY', 'PASS', protocol=pin(OUT / 'FREEZE.json'))


def pushed_plan():
    protocol = OUT / 'FREEZE.json'
    relative = str(protocol.relative_to(ROOT))
    assert protocol.read_bytes() == git('show', f'origin/main:{relative}')
    revision = git('log', '-1', '--format=%H', 'origin/main', '--', relative).decode().strip()
    plan = read(protocol)
    for spec in (*plan['source'], *plan['build'].values(), plan['archive'], plan['frame'],
                 plan['backend_binary'], plan['oracle'], plan['development']['packet_bundle']):
        if isinstance(spec, dict):
            verify(spec)
    return plan, revision


def run_cases(group, packets, deadline):
    jobs = {}
    for label, case in packets.items():
        path = WORK / group / label / 'input.json'
        path.parent.mkdir(parents=True, exist_ok=True)
        write(path, case)
        jobs[label] = path, 0, CAP
    return baseline.run_jobs(jobs, deadline)


def plant_grade(row, tag, answer_dir):
    score(row, tag, source=answer_dir, threshold=98)
    row['passed_text_threshold'] = row['read']
    row['read'] = bool(row['read'] and row['status'] == 'KEY' and row['reencrypted_messages'] == 9
                       and row['first_key_cpu_seconds'] <= CAP)


def dev_grade(rows, plan):
    for (label, row) in rows.items():
        tag = label.rsplit('/', 1)[-1]
        spec = plan['development']['answers'].get(tag)
        if spec:
            plant_grade(row, tag, (ROOT / verify(spec)['path']).parent)


def pack_rows(rows):
    return dict(cases=rows, cpu_seconds=baseline.cpu(rows.values()))


def pilot():
    deadline = begin('STAGE1')
    plan, revision = pushed_plan()
    packets = read(OUT / 'DEV_PACKETS.json')
    queue = {f'A/{tag}': packets['A'][tag] for tag in CONTROLS}
    queue.update((f'{arm}/{tag}', packets[arm][tag]) for tag in DEV for arm in ('A', 'M'))
    rows = run_cases('pilot', queue, deadline)
    checkpoint('STAGE1_SEALED', 'SEALED', **pack_rows(rows))
    dev_grade(rows, plan)
    reads = {arm: sum(rows[f'{arm}/{tag}']['read'] for tag in DEV) for arm in ('A', 'M')}
    controls = baseline.control_tally([rows[f'A/{tag}'] for tag in CONTROLS])
    complete = all(row['status'] in baseline.FINAL for row in rows.values())
    gate = complete and reads['A'] >= 3 and controls['proved_keyless'] == len(CONTROLS)
    helped = gate and reads['M'] <= 1
    checkpoint('STAGE1_PANEL', 'PASS' if gate else 'FAIL' if complete else 'INCOMPLETE',
               freeze_commit=revision, **pack_rows(rows), reads=reads, controls=controls,
               gate1=gate, concentration_helps=helped)
    whole = None
    if complete and not gate and awake() < deadline:
        begin('STAGE1_WHOLE')
        tag = next((tag for tag in DEV if not rows[f'A/{tag}']['read']), DEV[0])
        diagnostic = run_cases('whole', {tag: packets['whole'][tag]}, deadline)
        dev_grade(diagnostic, plan)
        whole = pack_rows(diagnostic)
    checkpoint('STAGE1', 'PASS' if gate else 'FAIL' if complete else 'INCOMPLETE',
               freeze_commit=revision, reads=reads, gate1=gate, concentration_helps=helped,
               controls=controls, panel_cpu_seconds=baseline.cpu(rows.values()), whole_diagnostic=whole)


def lower():
    assert read(OUT / 'STAGE1.json')['gate1']
    deadline = begin('STAGE2')
    plan, revision = pushed_plan()
    packets = read(OUT / 'DEV_PACKETS.json')
    selected, rungs = 'A', {}
    for rung in ('k12', 'k0'):
        if awake() >= deadline:
            break
        begin(f'STAGE2_{rung}')
        rows = run_cases(rung, {tag: packets[rung][tag] for tag in DEV}, deadline)
        checkpoint(f'STAGE2_{rung}_SEALED', 'SEALED', **pack_rows(rows))
        dev_grade(rows, plan)
        reads = sum(row['read'] for row in rows.values())
        complete = all(row['status'] in baseline.FINAL for row in rows.values())
        rungs[rung] = checkpoint(f'STAGE2_{rung}', 'PASS' if reads >= 3 else 'FAIL' if complete else 'INCOMPLETE',
                                 **pack_rows(rows), reads=reads)
        if reads < 3:
            break
        selected = rung
    checkpoint('STAGE2', 'SELECTED', selected=selected, freeze_commit=revision,
               rungs={rung: dict(reads=receipt['reads'], status=receipt['status'], cpu_seconds=receipt['cpu_seconds'])
                      for rung, receipt in rungs.items()})


def cipher(data, key, *, decrypt=False):
    # Pass the password through a private descriptor, outside child argv and the environment.
    reader, writer = os.pipe()
    try:
        with os.fdopen(writer, 'wb') as stream:
            stream.write(key.hex().encode() + b'\n')
        options = ['-d'] if decrypt else []
        return subprocess.run(['/usr/bin/openssl', 'enc', '-aes-256-cbc', '-pbkdf2', *options,
                               '-pass', f'fd:{reader}'], input=data, pass_fds=(reader,),
                              capture_output=True, check=True, timeout=15).stdout
    finally:
        os.close(reader)


def fresh():
    assert read(OUT / 'STAGE1.json')['gate1']
    deadline = begin('STAGE3')
    plan, revision = pushed_plan()
    selection = read(OUT / 'STAGE2.json')
    selected = selection['selected'] if selection else 'A'
    shape = (72, {'A': 24, 'k12': 12, 'k0': 0}[selected])
    rng = SystemRandom()
    plants = {tag: dict(edition=tag, m=16, seed=f'{rng.getrandbits(128):032x}',
                        controls=tag in {'EN1', 'FI1'}) for tag in FRESH}
    _, evaluator, draws, original = generate(dict(plan, plants=plants, k=36), WORK / 'draws')
    answer_paths = {tag: evaluator / f'{tag}-answer.json' for tag in FRESH}
    answers = {tag: read(path) for tag, path in answer_paths.items()}
    packets = {tag: reshape(original[tag], answers[tag.split('-')[0]]['plaintext'], vector(original[tag], shape))
               for tag in (*CONTROLS, *FRESH)}
    clear = json.dumps(dict(answers=answers, plants=plants, draws=draws), sort_keys=True).encode()
    key = os.urandom(32)
    sealed = WORK / 'fresh-evaluator.sealed'
    sealed.write_bytes(cipher(clear, key))
    assert cipher(sealed.read_bytes(), key, decrypt=True) == clear
    for path in answer_paths.values():
        path.unlink()
    clear_hash = sha256(clear).hexdigest()
    del clear, answers, plants, draws
    write(OUT / 'FRESH_PACKETS.json', packets)
    checkpoint('STAGE3_DRAWS', 'SEALED', selected=selected, shape=shape, freeze_commit=revision,
               selection=pin(OUT / 'STAGE2.json') if selection else None, evaluator=pin(sealed),
               answers_sha256=clear_hash, packets=pin(OUT / 'FRESH_PACKETS.json'))
    rows = run_cases('fresh', packets, deadline)
    checkpoint('STAGE3_SEALED', 'SEALED', **pack_rows(rows))
    clear = cipher(sealed.read_bytes(), key, decrypt=True)
    assert sha256(clear).hexdigest() == clear_hash
    decoded = json.loads(clear)
    for tag, path in answer_paths.items():
        write(path, decoded['answers'][tag])
        verify(decoded['draws'][tag]['answer'], path)
        plant_grade(rows[tag], tag, evaluator)
    write(OUT / 'FRESH_DRAWS.json', dict(plants=decoded['plants'], draws=decoded['draws']))
    reads = {lang: sum(rows[tag]['read'] for tag in FRESH if tag.startswith(lang)) for lang in ('EN', 'FI')}
    controls = baseline.control_tally([rows[tag] for tag in CONTROLS])
    passed = min(reads.values()) >= 3 and controls['proved_keyless'] == len(CONTROLS)
    complete = all(row['status'] in baseline.FINAL for row in rows.values())
    checkpoint('STAGE3', 'PASS' if passed else 'FAIL' if complete else 'INCOMPLETE',
               freeze_commit=revision, selected=selected, shape=shape, reads=reads, controls=controls,
               **pack_rows(rows))


def main():
    parser = ArgumentParser(description=__doc__)
    commands = dict(intake=intake, freeze=freeze, pilot=pilot, lower=lower, fresh=fresh)
    parser.add_argument('command', choices=commands)
    args = parser.parse_args()
    environment(WORK)
    interruptible()
    commands[args.command]()


if __name__ == '__main__':
    main()
