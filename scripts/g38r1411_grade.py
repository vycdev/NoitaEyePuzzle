"""Grade and archive finished, revealed step 1394 puzzle practice cases."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

from lb1394_common import (
    PREFIXES, READERS, ROOT, TERMINAL, awake, evaluate_witness, free_disk, load,
    parse_packet, pin, rows, utc, verify_pin, write,
)
from lb1394_job import PLAN, artifact, cutoff_metadata, grade_cutoff

OLD_JOB = ROOT.parent / 'NoitaEyePuzzle-longjob-longbudget_1394'
JOB_REL = Path('results/longbudget_1394/generated')
OUT = ROOT / 'results/gate38ready_1411_20261118'
ARCHIVE = ROOT / 'generated/g38r1411/lb1394'
PRACTICE = {
    'partial': ('1389_en1', '1389_en0', '1389_null_en0', 'fresh1_en', 'fresh0_en'),
    'remaining': ('1378_en1', '1389_fi1'),
}


def replay(witness, packet):
    """Replay the position of each numbered card, independently of deck rotation."""
    flat = evaluate_witness(witness, packet)
    capacity = len(witness['q'])
    landings = [
        {((source + 1) % capacity): target for target, source in enumerate(row)}
        for row in witness['T']
    ]
    results = []
    for text, expected in zip(witness['plaintext'], packet['ciphertext'], strict=True):
        positions = {card: position for position, card in enumerate(witness['q'])}
        observed = []
        for letter in text:
            observed.append(next(card for card, site in positions.items() if site == READERS[letter]))
            positions = {card: landings[letter][site] for card, site in positions.items()}
        if tuple(observed) != expected:
            raise ValueError('Independent card-position replay failed')
        results.append(dict(characters=len(observed), sha256=hashlib.sha256(bytes(observed)).hexdigest()))
    return flat, results


def collect(source, relative, expected=None):
    """Copy and verify an exact allowlisted input without writing to the job copy."""
    original = source / relative
    target = ARCHIVE / relative
    actual = verify_pin(expected, original) if expected else pin(original)
    target.parent.mkdir(parents=True, exist_ok=True)
    if not target.exists():
        temporary = target.with_suffix(target.suffix + '.copying')
        shutil.copyfile(original, temporary)
        verify_pin(actual, temporary)
        if original.name == 'refill':
            temporary.chmod(0o700)
        temporary.replace(target)
    return target, verify_pin(actual, target)


def same_evaluation(actual, frozen):
    def normalize(item):
        return dict(item, witness={k: v for k, v in item.get('witness', {}).items() if k != 'path'})
    if normalize(actual) != normalize(frozen):
        raise ValueError(f'Frozen R2 decision disagrees with recomputation at {frozen["seconds"]} s')


def recover_evicted(case, prior, work):
    """Use frozen ordinal replay against the local archive when a cutoff lost witnesses."""
    import lb1394_common as common
    import lb1394_replay as original

    scratch = work / f'ordinal-{prior["seconds"]}-{int(awake() * 1e9)}'
    scratch.mkdir()
    assets = ARCHIVE / 'generated/lb1394/assets'
    overrides = (
        (common, dict(ROOT=ARCHIVE, ASSETS=assets, BULK=scratch)),
        (original, dict(ROOT=ARCHIVE, ASSETS=assets, BULK=scratch, JOB=ARCHIVE / JOB_REL)),
    )
    initial = [(module, {key: getattr(module, key) for key in fields}) for module, fields in overrides]
    try:
        for module, fields in overrides:
            vars(module).update(fields)
        for directory in ('tmp', 'cache'):
            (scratch / directory).mkdir()
        common.setup_environment()
        original.replace_missing(case, prior['seconds'])
    finally:
        for module, fields in initial:
            vars(module).update(fields)
    run = scratch / f'cutoff_replay_{case}_{prior["seconds"]}'
    audit = load(run / 'REPLAY.json')
    if audit['original_evaluation'] != prior or audit['evaluated']['missing_ranks']:
        raise ValueError('Ordinal replay did not recover the original cutoff')
    return audit['evaluated'], run / 'R2.json', pin(run / 'REPLAY.json')


def grade_case(case, sealed, config, lineage, plan, destination, allow_replay=False):
    attempt = Path(sealed['attempt'])
    if attempt.parent != JOB_REL / 'attempts' or not attempt.name.startswith(case + '-'):
        raise ValueError(f'Unexpected attempt directory {attempt}')
    copied = []
    for entry in sealed['files']:
        path = Path(entry['path'])
        if path.parent != attempt:
            raise ValueError(f'Unexpected attempt artifact {path}')
        _, local_pin = collect(OLD_JOB, path, entry)
        copied.append(local_pin)
    _, seal_pin = collect(OLD_JOB, attempt / 'SEALED.json')
    copied.append(seal_pin)
    local = ARCHIVE / attempt
    if load(local / 'SEALED.json') != sealed:
        raise ValueError(f'Attempt and progress seals disagree for {case}')

    source_pin = config['input']
    if lineage['input'] != source_pin:
        raise ValueError(f'Practice input lineage disagrees for {case}')
    source, local_pin = collect(OLD_JOB, Path(source_pin['path']), source_pin)
    copied.append(local_pin)
    packet = parse_packet(source)
    runtime = parse_packet(local / 'input.txt')
    if runtime != dict(packet, budget=plan['budget_seconds']):
        raise ValueError(f'Runtime input differs from frozen packet for {case}')

    truth = None
    plant_replay = None
    control = case == plan['decision']['null']
    if control:
        reference = parse_packet(ARCHIVE / 'generated/lb1394/inputs/1389_en0.txt')
        if packet['crib'] != reference['crib']:
            raise ValueError('Null crib differs from its matched plant')
        for ct, plant, prefix in zip(packet['ciphertext'], reference['ciphertext'], PREFIXES, strict=True):
            if (ct[:prefix] != plant[:prefix] or ct[prefix:] == plant[prefix:] or
                    sorted(ct[prefix:]) != sorted(plant[prefix:]) or any(a == b for a, b in zip(ct, ct[1:]))):
                raise ValueError('Null does not match the frozen shuffle recipe')
    else:
        answer = lineage['answer']
        answer_path, local_pin = collect(OLD_JOB, Path(answer['path']), answer)
        copied.append(local_pin)
        if answer_path.suffix == '.jsonl':
            record, = rows(answer_path)
            witness = record['witness']
        else:
            witness = load(answer_path)
            if 'key' in witness:
                witness = dict(witness['key'], plaintext=witness['plaintext'])
        truth, plant_replay = replay(witness, packet)

    native = load(artifact(local, ''))
    cutoffs = plan['cutoffs_seconds']
    frozen = sealed['evaluations']
    if (native['status'] not in TERMINAL or native['status'] != sealed['native_status'] or
            [row['seconds'] for row in frozen] != cutoffs):
        raise ValueError(f'Unexpected frozen endpoint or cutoffs for {case}')
    total, metadata = cutoff_metadata(artifact(local, '.certificates.jsonl'), cutoffs)
    if total != native['distinct_texts'] or total != sealed['certificates']:
        raise ValueError(f'Certificate stream count disagrees for {case}')
    work = ARCHIVE / 'recomputed' / case
    work.mkdir(parents=True, exist_ok=True)
    streams = [artifact(local, '.texts.jsonl'), *sorted(local.glob('snapshot-*.jsonl'))]
    results = []
    for prior in frozen:
        cutoff = prior['seconds']
        target = work / f'R2_{cutoff}.json'
        actual = grade_cutoff(cutoff, metadata[cutoff], streams, packet, target)
        same_evaluation(actual, prior)
        ordinal = None
        if actual['r2'] == 'needs_witness_replay':
            if not allow_replay:
                raise ValueError(f'{case} needs a separate ordinal witness replay at {cutoff} s')
            actual, target, ordinal = recover_evicted(case, prior, work)
        grade = dict(seconds=cutoff, r2=actual['r2'], certificates=actual['certificates'],
                     readable_certificates=actual['readable_certificates'], correct=None,
                     all_nine_replay=None, equivalent=None, passed=False)
        if ordinal:
            grade['ordinal_replay'] = ordinal
        if actual['r2'] == 'return':
            witness_path = target if ordinal else ARCHIVE / prior['witness']['path']
            witness = load(witness_path)
            text, verified = replay(witness, packet)
            if hashlib.sha256(text).hexdigest() != actual['selected']['text_sha256']:
                raise ValueError('Selected text differs from the frozen digest')
            correct = sum(a == b for a, b in zip(text, truth, strict=True)) if truth is not None else None
            grade.update(correct=correct, all_nine_replay=verified, equivalent=truth is not None,
                         passed=correct is not None and correct >= plan['decision']['correct_required'],
                         selected=actual['selected'], witness=pin(witness_path))
        if control:
            grade['null_clean'] = actual['r2'] == 'abstain' and actual['readable_certificates'] == 0
        results.append(grade)

    receipt = dict(case=case, native_status=native['status'], native_seconds=native['elapsed_seconds'],
                   expanded=native['expanded'], attempt=str(attempt), plant_replay=plant_replay,
                   matched_null=control, evaluations=results, archived=copied)
    write(destination / f'{case}.json', receipt)
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch', choices=PRACTICE)
    args = parser.parse_args()
    began = dict(utc=utc(), awake=awake(), free_bytes=free_disk())
    if args.batch == 'partial':
        start = load(OUT / 'STAGE0.json')
        began['awake_seconds'] = began['awake'] - start['awake_origin']
        if began['awake_seconds'] >= start['limit_awake_seconds']:
            raise TimeoutError('Step 1411 awake limit reached')
    plan = load(PLAN)
    lineage = load(PLAN.with_name('STAGE1.json'))['cases']
    endpoint = JOB_REL / ('RESULT.json' if args.batch == 'remaining' else 'PROGRESS.json')
    snapshot = (OLD_JOB / endpoint).read_bytes()
    progress = json.loads(snapshot)
    completed = {row['case']: row for row in progress['finished']}
    if not set(PRACTICE[args.batch]) <= completed.keys():
        raise ValueError('Requested cases lack a finished attempt in the job snapshot')
    if args.batch == 'remaining' and (progress['status'] != 'complete' or progress['running'] or progress['remaining']):
        raise ValueError('Step 1394 has no complete final endpoint')

    destination = OUT / f'lb1394_{args.batch}'
    destination.mkdir(parents=True, exist_ok=True)
    ARCHIVE.mkdir(parents=True, exist_ok=True)
    archived_progress = ARCHIVE / JOB_REL / endpoint.name
    archived_progress.parent.mkdir(parents=True, exist_ok=True)
    archived_progress.write_bytes(snapshot)
    assets = [collect(OLD_JOB, Path(spec['path']), spec)[1] for spec in plan['assets']]
    receipts = []
    for case in PRACTICE[args.batch]:
        free_disk()
        if args.batch == 'partial' and awake() - start['awake_origin'] >= start['limit_awake_seconds']:
            raise TimeoutError('Step 1411 awake limit reached')
        receipts.append(grade_case(
            case, completed[case], next(row for row in plan['cases'] if row['case'] == case),
            next(row for row in lineage if row['case'] == case), plan, destination,
            allow_replay=args.batch == 'remaining',
        ))
        print(case, [(row['seconds'], row['r2'], row['correct']) for row in receipts[-1]['evaluations']],
              flush=True)
    index = dict(status='PASS', started=began, utc=utc(), elapsed_awake_seconds=awake() - began['awake'],
                 free_bytes=free_disk(), snapshot=pin(archived_progress), assets=assets,
                 cases=[pin(destination / f'{case}.json') for case in PRACTICE[args.batch]],
                 archived_attempt_bytes=sum(item['bytes'] for row in receipts for item in row['archived']))
    if args.batch == 'partial':
        index['awake_seconds'] = awake() - start['awake_origin']
    write(destination / 'INDEX.json', index)


if __name__ == '__main__':
    main()
