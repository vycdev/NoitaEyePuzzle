"""Verify the 1784 seal and run the separate opened W4 floor controls."""

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from random import Random
import os
import secrets
import stat
import sys
from unittest.mock import patch

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write
from se1731_panel import checked, confirm_pushed, git

WORK = ROOT / 'generated/sealw4na_1790'
OUT = ROOT / 'results/sealw4na_1790_20261125'
PRIOR = ROOT / 'results/w4repair_1784_20261125'
PRIOR_WORK = ROOT / 'generated/w4repair_1784'
FREEZE = '5abe84da8baecad047673c88c349cb37cb382535'
SEAL = '17089dd65f5e5c64185d7e4a626e64e212cdb6bc'
ORDER = ('sealed-en0', 'sealed-en1', 'sealed-fi0', 'sealed-fi1',
         'sealed-en-shuffle', 'sealed-fi-shuffle')
SPREAD_720 = (67, 70, 82, 69, 98, 87, 83, 84, 80)
BOOKS = {
    'en': (17314, 'Five Children and It', 'E. Nesbit', 'English'),
    'fi': (76226, 'Opin sauna', 'Maila Talvio', 'Finnish'),
}
OPENED = ('floor-en720', 'floor-fi720')


def configure():
    import wr1784_run as runner
    import wr1784_runtime as runtime
    import wr1784_rule as rule

    for folder in ('assets', 'inputs', 'solve', 'logs', 'tmp', 'sources', 'evaluator'):
        (WORK / folder).mkdir(parents=True, exist_ok=True)
    for module in (runner, runtime, rule):
        module.WORK, module.OUT = WORK, OUT
    runtime.ASSETS = rule.ASSETS = WORK / 'assets'
    runtime.SOUND_ROOT = rule.SOUND_ROOT = rule.ASSETS / 'sound-root.dylib'
    runtime.setup()
    command = runtime.stock.frozen.command

    def local_worker(phase, cap, *args):
        argv = command(phase, cap, *args)
        entry = argv.index(str(ROOT / 'scripts/wr1784_worker.py'))
        argv[entry] = str(Path(__file__).resolve())
        argv.insert(entry + 1, 'worker')
        return argv

    runtime.stock.frozen.command = local_worker
    return runner, runtime


def worker_entry(*args):
    import wr1784_rule as rule
    import wr1784_worker as frozen

    rule.WORK = WORK
    rule.ASSETS = WORK / 'assets'
    rule.SOUND_ROOT = rule.ASSETS / 'sound-root.dylib'
    frozen.main(*args)


def start_clock():
    from ft1578_runtime import environment

    original = read(OUT / 'STAGE0_START.json')
    protocol = read(PRIOR / 'FREEZE.json')
    clock = original | dict(clock='CLOCK_UPTIME_RAW anchored to initial UTC disk check',
                            freeze_commit=FREEZE, packet_commit=SEAL, workers=2,
                            starts=protocol['start_order'],
                            reader_budget_cpu_seconds=protocol['reader_budget_cpu_seconds'],
                            known_letters=protocol['known_letters'], cuts=protocol['cuts'],
                            rule=protocol['rule'], selection=protocol['selection'],
                            cpu_accounting=protocol['cpu_accounting'], order=ORDER,
                            disk_floor_bytes=protocol['disk_floor_bytes'],
                            child_footprint_bytes=protocol['child_footprint_bytes'])
    write(OUT / 'START.json', clock)
    environment(WORK / 'tmp')


def same_as_commit(path, revision):
    assert path.read_bytes() == git('show', f'{revision}:{path.relative_to(ROOT)}').stdout, path
    return pin(path)


def control(runtime):
    from ds1484_packets import encrypt
    from el1774_model import IDENTITY, proposal
    from lw1780_layout import audit, physical
    from nj1606_common import LENGTHS, mask
    from nj1775_model import bank

    seeds = {'bank': 1790000083, 'key': 1790000027, 'text': 1790001027}
    sites = list(bank('no-adjacent', seeds['bank']))
    key_rng, text_rng = Random(seeds['key']), Random(seeds['text'])
    text = [[text_rng.randrange(27) for _ in range(length)] for length in LENGTHS]
    key = dict(q=key_rng.sample(range(83), 83),
               T=[proposal('W4', x, key_rng) for x in range(27)], plaintext=text)
    packet = mask(dict(n=83, a=27, sites=sites, names=[], moves=[[0, IDENTITY]], lm='-',
                       source_model='-', ciphertext=encrypt(text, key['q'], key['T'], sites),
                       crib=text), runtime.CUTS)
    replay = physical(packet, key, frozen_law=False)
    path = WORK / 'inputs/control.packet.json'
    write(path, packet)
    domains, timing = runtime.export_root('control', path)
    return dict(seeds=seeds, packet=pin(path), root=pin(domains), replay=replay,
                root_audit=audit(path, key, read(domains)), timing=timing)


def stable(row):
    if isinstance(row, dict):
        return {key: stable(value) for key, value in row.items() if key != 'cpu_seconds'}
    if isinstance(row, list):
        return [stable(value) for value in row]
    return row


def replay_en_b(runner, runtime):
    reference = read(PRIOR / 'DECISION_en-B.json')
    intake = read(PRIOR / 'INTAKE.json')['inputs']['en-B']
    packet = checked(reference['packet'])
    menus = read(PRIOR_WORK / 'solve/fresh-proposals.json')['en-B']
    paths = [checked(menus[str(index)]['proposal']) for index in runtime.STARTS]
    domains, root_timing = runtime.export_root('replay-en-B', packet)
    root_equal = domains.read_bytes() == checked(intake['domains']).read_bytes()
    job, output = runner.reader_job('replay-en-B', packet, domains,
                                    reference['selection'], paths, 2400)
    decision = runner.result(job, output, runtime.wait(job), packet)
    original, replay = read(checked(reference['solver'])), read(output)
    normalized_equal = stable(original) == stable(replay)
    witness_equal = checked(reference['witness']).read_bytes() == checked(decision['witness']).read_bytes()
    assert root_equal and normalized_equal and witness_equal, 'EN-B decision replay differs'
    return dict(root_bytes_equal=root_equal, decision_without_timing_equal=normalized_equal,
                witness_bytes_equal=witness_equal, root_timing=root_timing,
                reader_cpu_seconds=decision['reader_cpu_seconds'], output=pin(output))


def verify_seal(runner, runtime):
    git('fetch', 'origin', 'main')
    freeze_path, seal_path = (PRIOR / name for name in ('FREEZE.json', 'SEALED.json'))
    freeze_pin = same_as_commit(freeze_path, FREEZE)
    seal_pin = same_as_commit(seal_path, SEAL)
    assert confirm_pushed(freeze_path) == FREEZE
    assert confirm_pushed(seal_path) == SEAL
    protocol, seal = read(freeze_path), read(seal_path)
    assert seal['freeze_commit'] == FREEZE and seal['revealed_answers'] == seal['solver_runs'] == 0
    code = {item['path']: item for item in protocol['code'] + protocol['inherited_code']}
    for item in code.values():
        same_as_commit(checked(item), FREEZE)
    assert set(seal['packet_commitments']) == set(ORDER)
    packets = {tag: verify(seal['packet_commitments'][tag]) for tag in ORDER}

    # The seal expressly forbids opening the seed file at this stage. Also keep
    # the earlier evaluator path read-only, including its access mode.
    seed = seal['seed_commitment']
    path = ROOT / seed['path']
    info = path.stat()
    assert info.st_size == seed['bytes'], 'Sealed seed file size differs'
    assert stat.S_IMODE(info.st_mode) == 0 and not os.access(path, os.R_OK)
    seed_check = dict(commitment=seed, size_verified=True, sha256_verified=False,
                      mode='000', content_opened=False,
                      reason='Live hash would require opening the sealed file and changing its access mode.')
    runtime.checkpoint('PINS', status='SEED_HASH_BLOCKED', freeze=freeze_pin, seal=seal_pin,
                       code_files_verified=len(code), packets=packets, seed=seed_check)

    archived = read(checked(protocol['assets']))
    guard = read(checked(protocol['extension_guard']))
    for item in [*archived['built'], *archived['inherited'], guard['source'], guard['launcher']]:
        verify(item)
    built = runtime.build()
    new_guard = runtime.extend_launcher()
    originals = {Path(item['path']).name: item for item in
                 [*archived['built'], *archived['inherited'], guard['source'], guard['launcher']]}
    comparisons = {}
    for item in [*built['inherited'], *built['built'], new_guard['source'], new_guard['launcher']]:
        name = Path(item['path']).name
        old = originals[name]
        comparisons[name] = dict(old=old, rebuilt=item, equal=all(old[key] == item[key]
                                                                 for key in ('bytes', 'sha256')))
    equal = all(row['equal'] for row in comparisons.values())
    runtime.checkpoint('BUILD', status='BYTE_IDENTICAL' if equal else 'REPLAY_REQUIRED',
                       files=comparisons)
    regression = None if equal else replay_en_b(runner, runtime)
    if regression:
        runtime.checkpoint('EN_B_REGRESSION', status='PASS', **regression)
    known = control(runtime)
    stage = runtime.checkpoint('STAGE0', status='BLOCKED_SEED_HASH', pins=pin(OUT / 'PINS.json'),
                               build=pin(OUT / 'BUILD.json'), rebuilt_assets_equal=equal,
                               en_b_regression=regression, known_key=known)
    for number in (1, 2):
        runtime.checkpoint(f'STAGE{number}', status='BLOCKED_BEFORE_SEARCH',
                           reason='The pre-search seed commitment could not be verified read-only.',
                           decisions_pushed=0, sealed_searches=0, evaluator_files_opened=0)
    return stage


def opened_books(generator):
    from cs1767_packets import allocations
    from nj1606_common import LENGTHS

    assert allocations(LENGTHS)['720']['S'] == list(SPREAD_720)
    excludes = {
        'sealw4840_1777_20261125': ('STAGE0', 'STAGE2'),
        'hiddenw4_1772_20261125': ('SEALED_PROTOCOL', 'OPEN_BOOKS'),
        'w4repair_1784_20261125': ('BOOKS', 'FREEZE'),
    }
    with patch.multiple(generator, WORK=WORK, BOOKS=BOOKS, RESERVATIONS=excludes):
        return generator.books()


def opened_plan(runner, runtime):
    import lw1780_data as generator

    if runtime.remaining() < 4200:
        return runtime.checkpoint('STAGE3', status='SKIPPED_TIME_FLOOR', gate_credit=False)
    runtime.begin('STAGE3')
    books = opened_books(generator)
    seeds = {tag: secrets.randbits(128) for tag in OPENED}
    runtime.checkpoint('OPENED_PROTOCOL', status='SEEDS_COMMITTED_BEFORE_DRAW',
                       freeze_commit=FREEZE, books=books, seeds=seeds, known_letters=720,
                       cuts=SPREAD_720, layout='floor', fixed_starts=runtime.STARTS,
                       reader_budget_cpu_seconds=1500, order=OPENED, workers=2, gate_credit=False)
    protocol = OUT / 'OPENED_PROTOCOL.json'
    runtime.push('Commit the W4 floor feasibility seeds', [OUT / 'STAGE3_START.json', protocol])
    assert confirm_pushed(protocol)


def opened_run(runner, runtime):
    import lw1780_data as generator
    from nj1775_model import bank
    from s83_1739_work import proposal_inputs

    path = OUT / 'OPENED_PROTOCOL.json'
    commit = confirm_pushed(path)
    protocol = read(path)
    books = protocol['books']['books']
    model = generator.practice(books)
    answers, inputs, evidence = {}, {}, {}
    for tag, lang in zip(OPENED, ('en', 'fi'), strict=True):
        with patch.multiple(generator, bank=lambda _, seed: bank('floor', seed)):
            packet, answers[tag], evidence[tag] = generator.draw(model, books[lang],
                                                                 protocol['seeds'][tag], SPREAD_720)
        physical_path = WORK / 'inputs' / f'{tag}.packet.json'
        answer_path = WORK / 'evaluator' / f'{tag}.answer.json'
        write(physical_path, packet)
        write(answer_path, answers[tag])
        root, timing = runtime.export_root(tag, physical_path)
        prefix, _ = proposal_inputs((physical_path, root), WORK / 'inputs' / f'{tag}.prefix.json')
        inputs[tag] = dict(packet=pin(physical_path), domains=pin(root), prefix=pin(prefix), root_timing=timing)
    runtime.checkpoint('OPENED_INPUTS', status='DRAWN', inputs=inputs, draws=evidence,
                       seed_commit=commit, gate_credit=False)
    rows = runner.proposals(inputs, tags=OPENED, state_name='opened-proposals')
    decisions = {}

    def launch(tag):
        item, stored = inputs[tag], rows[tag]
        packet = checked(item['packet'])
        selection = runner.choose(stored.values())
        menus = [checked(stored[str(index)]['proposal']) for index in runtime.STARTS]
        job, output = runner.reader_job(tag, packet, checked(item['domains']), selection, menus, 1500)
        return job, output, packet, selection, menus

    def collect(tag, job, args, timing):
        output, packet, selection, menus = args
        result = runner.result(job, output, timing, packet)
        result.update(selection=selection, fixed_starts_completed=len(rows[tag]),
                      proposal_cpu_seconds=round(sum(row['timing']['cpu_seconds']
                                                     for row in rows[tag].values()), 6))
        runtime.checkpoint(f'DECISION_{tag}', **result, packet=pin(packet),
                           known_letters=720, budget=1500, gate_credit=False)
        decisions[tag] = (result, packet, menus)

    runner.collect_parallel(OPENED, launch, collect)
    grades = {}
    for tag in OPENED:
        result, packet, menus = decisions[tag]
        grades[tag] = runner.grade_case(tag, read(packet), result, answers[tag])
        grades[tag].update(read_cpu_seconds=result['reader_cpu_seconds'],
                           proposal_cpu_seconds=result['proposal_cpu_seconds'], decision=result['status'])
        if grades[tag]['status'] != 'PASS':
            grades[tag]['oracle'] = runner.oracle(tag, read(packet), answers[tag], result['selection'], menus)
    runtime.checkpoint('STAGE3', status='COMPLETE', grades=grades, gate_credit=False)


def main(action):
    if action == 'intake':
        start_clock()
    runner, runtime = configure()
    if action == 'intake':
        verify_seal(runner, runtime)
        runtime.push('Record the sealed W4 panel intake and lock blocker',
                     [OUT, WORK / '.gitignore', Path(__file__).resolve()])
    elif action == 'opened-plan':
        opened_plan(runner, runtime)
    elif action == 'opened-run':
        opened_run(runner, runtime)
    else:
        raise ValueError(action)


if __name__ == '__main__':
    if sys.argv[1] == 'worker':
        worker_entry(*sys.argv[2:])
    else:
        main(sys.argv[1])
