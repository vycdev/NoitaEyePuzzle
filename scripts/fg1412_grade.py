"""Collect sealed Noita outputs and independently grade the four frozen cutoffs."""
import argparse
import hashlib
from itertools import islice
import json
import math
from pathlib import Path
import shutil
import struct
import subprocess
import time

from fg1412_common import (
    BUDGET, BULK, CASES, CUTOFFS, FLOOR, JOB, JOB_NAME, MIN_CORRECT, MIN_PLANTS,
    PREFIXES, RECEIPTS, ROOT, TOTAL, UPSTREAM, awake, committed, free_disk, load,
    own_environment, pin, require, runtime_packet, stage_receipt, utc, verify_pin, write,
)
from fg1412_job import ASSETS, FREEZE, INPUTS, WATCHDOG_GRACE
from lb1394_common import TERMINAL, evaluate_witness, parse_packet, rows
from lb1394_job import artifact, cutoff_metadata, grade_cutoff

SEAL_NAME = 'JOB_SEALED_OUTPUTS.json'
TRACKED_SEAL = RECEIPTS / SEAL_NAME
REPLAY_SEAL = RECEIPTS / 'WITNESS_REPLAYS.json'
SCORE_DIR = BULK / 'grade_work'


def attempt_path(case, release, job):
    relative = Path(release['attempt'])
    expected = job.relative_to(ROOT) / 'attempts'
    require(relative.parent == expected and relative.name.startswith(case + '-'), f'Unexpected attempt {relative}')
    return relative


def file_path(entry, base, expected):
    relative = Path(entry['path'])
    require(not relative.is_absolute() and '..' not in relative.parts and relative.parent == expected,
            f'Unexpected artifact {relative}')
    path = base / relative
    require(path.resolve() == path, f'Artifact redirected: {path}')
    verify_pin(entry, path)
    return path


def verify_seal(job_root):
    relative_job = JOB.relative_to(ROOT)
    directory = job_root / relative_job
    endpoint = load(directory / 'RESULT.json')
    require(endpoint['status'] == 'complete' and endpoint['budget_seconds'] == BUDGET and
            not endpoint['remaining'] and not endpoint['running'], 'Long job has no complete result')
    sealed_path = file_path(endpoint['sealed_outputs'], job_root, relative_job)
    require(sealed_path.name == SEAL_NAME, 'Unexpected sealed output manifest name')
    sealed = load(sealed_path)
    require(sealed['input_seal'] == pin(INPUTS) and sealed['run_freeze'] == pin(FREEZE) and
            sealed['no_answers_opened'] and tuple(sealed['cutoffs_seconds']) == CUTOFFS,
            'Output manifest differs from frozen inputs, runtime, or cutoffs')
    require(tuple(row['case'] for row in sealed['case_seals']) == CASES and
            tuple(row['case'] for row in endpoint['finished']) == CASES, 'Output manifest lacks all five cases')
    releases = {}
    archive = [sealed_path, directory / 'RESULT.json', directory / 'PROGRESS.json']
    for spec, outcome in zip(sealed['case_seals'], endpoint['finished'], strict=True):
        case = spec['case']
        rel = attempt_path(case, outcome, JOB)
        case_seal = file_path(spec['file'], job_root, rel)
        require(case_seal.name == 'SEALED.json' and load(case_seal) == outcome and
                outcome['native_status'] == spec['endpoint'] and outcome['cap_seconds'] == BUDGET,
                f'{case} output seal and RESULT differ')
        archive.append(case_seal)
        archive.extend(file_path(entry, job_root, rel) for entry in outcome['files'])
        releases[case] = outcome
    return releases, archive


def collect(job_root):
    _, archive = verify_seal(job_root)
    for source in archive:
        free_disk()
        target = ROOT / source.relative_to(job_root)
        target.parent.mkdir(parents=True, exist_ok=True)
        spec = pin(source)
        if not target.exists():
            provisional = target.with_suffix(target.suffix + '.copying')
            shutil.copyfile(source, provisional)
            verify_pin(spec, provisional)
            provisional.replace(target)
        verify_pin(spec, target)
    if TRACKED_SEAL.exists():
        verify_pin(pin(JOB / SEAL_NAME), TRACKED_SEAL)
    else:
        shutil.copyfile(JOB / SEAL_NAME, TRACKED_SEAL)
    print(f'Copied {len(archive)} manifest-listed files and the compact output seal.', flush=True)


def require_published(path):
    committed(path)
    committed(path, 'origin/main')


def normalized_selection(selection):
    return dict(selection, witness={k: v for k, v in selection.get('witness', {}).items() if k != 'path'})


def selections(outcome, directory, packet, cutoffs, scratch):
    native = load(artifact(directory, ''))
    require(native['status'] == outcome['native_status'] and native['status'] in TERMINAL and
            outcome['returncode'] == 0 and outcome['stop_reason'] is None and
            tuple(row['seconds'] for row in outcome['evaluations']) == tuple(cutoffs),
            f'{outcome["case"]} lacks a native terminal endpoint')
    total, metadata = cutoff_metadata(artifact(directory, '.certificates.jsonl'), cutoffs)
    require(total == native['distinct_texts'] == outcome['certificates'], 'Certificate count mismatch')
    filenames = {Path(entry['path']).name for entry in outcome['files']}
    needed = {'native.json', 'native.json.texts.jsonl', 'input.txt'}
    if total:
        needed.add('native.json.certificates.jsonl')
    require(needed <= filenames, 'Unsealed native output or input')
    streams = [artifact(directory, '.texts.jsonl'), *sorted(directory / name for name in filenames
                                                           if name.startswith('snapshot-'))]
    scratch.mkdir(parents=True, exist_ok=True)
    selected = []
    for frozen in outcome['evaluations']:
        cutoff = frozen['seconds']
        target = scratch / f'R2_{cutoff}.json'
        actual = grade_cutoff(cutoff, metadata[cutoff], streams, packet, target)
        require(normalized_selection(actual) == normalized_selection(frozen), f'{cutoff} s R2 changed')
        selected.append((actual, target))
    return selected, metadata


def replay_cutoff(source, packet, original, missing, summary, scratch, cap=BUDGET * 2):
    """Recover an evicted cutoff witness using the original certificate ordinal prefix."""
    count, _, top = summary
    require(count > 0 and missing['certificates'] == count, 'No certificate ordinal for replay')
    directory = scratch / f'ordinal-{missing["seconds"]}-{int(awake() * 1e9)}'
    directory.mkdir(parents=True)
    input_path = directory / 'input.txt'
    runtime_packet(source, input_path, cap, packet['language'], ASSETS)
    output = artifact(directory, '')
    replay_certificates = artifact(directory, '.certificates.jsonl')
    all_texts = artifact(directory, '.alltexts.jsonl')
    original_rows = rows(original)
    matched = offset = 0
    free_disk()
    # The native enumeration limit counts key visits. A separate retain-all call
    # stops at the exact distinct-text ordinal and can recover evicted witnesses.
    with (directory / 'solver.log').open('w') as log:
        deadline = awake() + cap + WATCHDOG_GRACE
        child = subprocess.Popen([ASSETS / 'refill', input_path, output, '--retain-all'], cwd=ROOT,
                                 stdout=log, stderr=subprocess.STDOUT)
        try:
            while matched < count:
                ended = child.poll() is not None
                if replay_certificates.exists():
                    with replay_certificates.open('rb') as stream:
                        stream.seek(offset)
                        while matched < count:
                            line = stream.readline()
                            if not line.endswith(b'\n'):
                                break
                            offset = stream.tell()
                            matched += 1
                            check_ordinal(next(original_rows), json.loads(line), matched)
                if matched == count:
                    break
                require(not ended and awake() < deadline, 'Replay missed the sealed certificate ordinal')
                free_disk()
                time.sleep(1)
        finally:
            if child.poll() is None:
                child.kill()
            child.wait()
    times = {row['rank']: row['seconds'] for row in top}
    witness_path = directory / 'witnesses.jsonl'
    with witness_path.open('w') as stream, all_texts.open() as witnesses:
        for rank in range(1, count + 1):
            raw = witnesses.readline()
            if rank in times:
                stream.write(json.dumps(dict(json.loads(raw), rank=rank, seconds=times[rank])) + '\n')
    decision = grade_cutoff(missing['seconds'], summary, [witness_path], packet, directory / 'R2.json')
    require(not decision['missing_ranks'], 'Some cutoff top-20 witnesses remain unavailable')
    with replay_certificates.open('rb+') as stream:
        stream.truncate(offset)
    return dict(cutoff=missing['seconds'], matched_ordinals=matched, decision=decision,
                witnesses=pin(witness_path), native=pin(output), replay_certificates=pin(replay_certificates))


def check_ordinal(old, new, rank):
    fields = ('rank', 'S', 'old4', 'text_sha256')
    require(old['rank'] == rank and all(old[field] == new[field] for field in fields),
            f'Replay diverged at certificate ordinal {rank}')


def check_shuffle(packet, parent):
    require(packet['crib'] == parent['crib'], 'Matched null supplied text differs')
    for ct, reference, n in zip(packet['ciphertext'], parent['ciphertext'], PREFIXES, strict=True):
        require(ct[:n] == reference[:n] and ct[n:] != reference[n:] and sorted(ct[n:]) == sorted(reference[n:]) and
                all(left != right for left, right in zip(ct, ct[1:])), 'Matched null suffix or prefix differs')


def old4(text, packet, table):
    value, count = 0.0, 0
    for body, known in zip(text, packet['crib'], strict=True):
        for position, existing in enumerate(known):
            if existing >= 0:
                continue
            word = body[max(0, position - 3):position + 1]
            code = 0
            for letter in word:
                code = code * 27 + letter
            offset = sum(27**n for n in range(1, len(word)))
            value += struct.unpack_from('<d', table, 8 * (offset + code))[0]
            count += 1
    require(count == TOTAL - sum(PREFIXES), '4-gram score has wrong suffix length')
    return value / count


def evaluate_case(decision, path, packet, truth, lm):
    grade = dict(seconds=decision['seconds'], r2=decision['r2'], certificates=decision['certificates'],
                 readable_certificates=decision['readable_certificates'], correct=None,
                 residuals_certified=0, passes=False)
    if decision['r2'] == 'return':
        witness = load(path)
        actual = evaluate_witness(witness, packet)
        score = old4(witness['plaintext'], packet, lm)
        require(hashlib.sha256(actual).hexdigest() == decision['selected']['text_sha256'] and
                math.isclose(score, decision['selected']['old4'], rel_tol=0, abs_tol=1e-10) and score >= FLOOR,
                'Returned witness differs from sealed digest or readability score')
        grade.update(returned_all_nine_exact=True, old4=score)
        if truth is not None:
            residuals = [i for i, (a, b) in enumerate(zip(actual, truth, strict=True)) if a != b]
            correct = TOTAL - len(residuals)
            grade.update(correct=correct, residuals_certified=len(residuals), residual_positions=residuals,
                         ciphertext_equivalent=True, passes=correct >= MIN_CORRECT)
    else:
        require(decision['r2'] == 'abstain', 'R2 witness reconstruction must finish before revealing answers')
    if truth is None:
        grade['null_clean'] = decision['r2'] == 'abstain' and decision['readable_certificates'] == 0
    return grade


def verdict(plants, null, cutoffs):
    result = []
    for index, cutoff in enumerate(cutoffs):
        count = sum(row[index]['passes'] for row in plants)
        clean = null[index]['null_clean']
        result.append(dict(seconds=cutoff, plants_passing=count, null_clean=clean,
                           passes=count >= MIN_PLANTS and clean))
    return result


def raw_production():
    require_published(INPUTS)
    require_published(FREEZE)
    require_published(TRACKED_SEAL)
    for item in load(FREEZE)['assets']:
        verify_pin(item)
    verify_pin(pin(TRACKED_SEAL), JOB / SEAL_NAME)
    outcomes, _ = verify_seal(ROOT)
    entries = load(INPUTS)['rows']
    cases = {}
    for entry in entries:
        case = entry['case']
        outcome = outcomes[case]
        directory = ROOT / attempt_path(case, outcome, JOB)
        source = ROOT / verify_pin(entry['input'])['path']
        packet = parse_packet(source)
        verify_pin(pin(source), directory / 'input.txt')
        selected, metadata = selections(outcome, directory, packet, CUTOFFS, SCORE_DIR / case)
        cases[case] = source, packet, directory, selected, metadata
    check_shuffle(cases['null_en0'][1], cases['en0'][1])
    return cases


def prepare_replays(cases):
    repairs = []
    for tag, (source, packet, directory, selections_at_cutoff, metadata) in cases.items():
        for decision, _ in selections_at_cutoff:
            if decision['r2'] == 'needs_witness_replay':
                free_disk()
                repairs.append(dict(case=tag, **replay_cutoff(source, packet, artifact(directory, '.certificates.jsonl'),
                            decision, metadata[decision['seconds']], SCORE_DIR / tag)))
    write(REPLAY_SEAL, dict(output_seal=pin(TRACKED_SEAL), repairs=repairs, no_answers_opened=True, utc=utc()))


def production_grade(cases):
    require_published(REPLAY_SEAL)
    receipt = load(REPLAY_SEAL)
    require(receipt['output_seal'] == pin(TRACKED_SEAL) and receipt['no_answers_opened'],
            'Replay seal does not match original outputs')
    repairs = {(row['case'], row['cutoff']): row for row in receipt['repairs']}
    needed = {(tag, row['seconds']) for tag, (_, _, _, selected, _) in cases.items()
              for row, _ in selected if row['r2'] == 'needs_witness_replay'}
    require(len(repairs) == len(receipt['repairs']) and set(repairs) == needed, 'Missing or extra cutoff repairs')
    result_cases = {}
    # Check every reconstructed selection, including abstentions, before any answer is opened.
    for tag, (_, packet, directory, selected, metadata) in cases.items():
        checked = []
        for decision, target in selected:
            repair = repairs.get((tag, decision['seconds']))
            if repair:
                for field in ('witnesses', 'native', 'replay_certificates'):
                    verify_pin(repair[field])
                cutoff = decision['seconds']
                original = rows(artifact(directory, '.certificates.jsonl'))
                replayed = 0
                for replayed, new in enumerate(rows(ROOT / repair['replay_certificates']['path']), 1):
                    check_ordinal(next(original), new, replayed)
                require(replayed == repair['matched_ordinals'] == metadata[cutoff][0], 'Replay length differs')
                target = SCORE_DIR / tag / f'replay_R2_{cutoff}.json'
                actual = grade_cutoff(cutoff, metadata[cutoff], [ROOT / repair['witnesses']['path']], packet, target)
                require(normalized_selection(actual) == normalized_selection(repair['decision']) and
                        not actual['missing_ranks'], 'Rebuilt cutoff decision differs from replay seal')
                decision = actual
            checked.append((decision, target))
        result_cases[tag] = checked
    answer_specs = {row['case']: row.get('answer') for row in load(INPUTS)['rows']}
    lm_tables = {lang: (ASSETS / f'lm_{lang}.bin').read_bytes() for lang in ('en', 'fi')}
    scores = {}
    for tag, selected in result_cases.items():
        _, packet, _, _, _ = cases[tag]
        answer = answer_specs[tag]
        truth = evaluate_witness(load(ROOT / verify_pin(answer)['path']), packet) if answer else None
        scores[tag] = [evaluate_case(decision, path, packet, truth, lm_tables[packet['language']])
                       for decision, path in selected]
    table = verdict([scores[tag] for tag in CASES[:4]], scores[CASES[-1]], CUTOFFS)
    write(RECEIPTS / 'JOB_GRADE.json', dict(status='PASS' if table[-1]['passes'] else 'FAIL',
          decision_cutoff=BUDGET, cutoffs=table, cases=scores, output_seal=pin(TRACKED_SEAL),
          witness_replays=pin(REPLAY_SEAL), note='Planted and returned keys replay the same ciphertext exactly.', utc=utc()))


def revealed_dev():
    archive = ROOT / 'generated/g38r1411/lb1394'
    history = ROOT / 'results/gate38ready_1411_20261118/lb1394_partial'
    plan = load(UPSTREAM / 'PLAN.json')
    lineage = {row['case']: row for row in load(UPSTREAM / 'STAGE1.json')['cases']}
    details = {}
    for case in ('1389_en0', '1389_en1', '1389_null_en0', 'fresh0_en', 'fresh1_en'):
        baseline = load(history / f'{case}.json')
        for entry in baseline['archived']:
            verify_pin(entry)
        directory = archive / baseline['attempt']
        sealed = load(directory / 'SEALED.json')
        input_pin = next(row['input'] for row in plan['cases'] if row['case'] == case)
        packet = parse_packet(archive / input_pin['path'])
        verify_pin(input_pin, archive / input_pin['path'])
        answer = lineage[case].get('answer')
        if answer:
            file = archive / answer['path']
            verify_pin(answer, file)
            witness = load(file)
            if 'key' in witness:
                witness = dict(witness['key'], plaintext=witness['plaintext'])
            truth = evaluate_witness(witness, packet)
        else:
            check_shuffle(packet, parse_packet(archive / 'generated/lb1394/inputs/1389_en0.txt'))
            truth = None
        lm = (ASSETS / f'lm_{packet["language"]}.bin').read_bytes()
        selected, _ = selections(sealed, directory, packet, CUTOFFS, SCORE_DIR / 'dev' / case)
        graded = [evaluate_case(row, path, packet, truth, lm) for row, path in selected]
        for current, previous in zip(graded, baseline['evaluations'], strict=True):
            for name in ('seconds', 'r2', 'correct', 'certificates', 'readable_certificates'):
                require(current[name] == previous[name], f'{case} differs from revealed audit on {name}')
        details[case] = graded
    null = details['1389_null_en0']
    plants = [details[case] for case in ('1389_en0', '1389_en1', 'fresh0_en', 'fresh1_en')]
    gates = verdict(plants, null, CUTOFFS)
    minus_one = [dict(row, passes=False) for row in plants[-1]]
    rejected_null = [dict(row, null_clean=False) for row in null]
    require(gates[-1]['passes'] and not verdict([*plants[:-1], minus_one], null, CUTOFFS)[-1]['passes'] and
            not verdict(plants, rejected_null, CUTOFFS)[-1]['passes'], 'Gate threshold or null check failed')
    case = 'fresh0_en'
    baseline = load(history / f'{case}.json')
    source = archive / next(row['input']['path'] for row in plan['cases'] if row['case'] == case)
    original = artifact(archive / baseline['attempt'], '.certificates.jsonl')
    early = list(islice(rows(original), 20))
    cutoff = early[-1]['seconds']
    _, summaries = cutoff_metadata(original, [cutoff])
    summary = summaries[cutoff]
    repaired = replay_cutoff(source, parse_packet(source), original, dict(seconds=cutoff, certificates=summary[0]),
                             summary, SCORE_DIR / 'dev' / case, cap=180)
    require(repaired['matched_ordinals'] == 20 and not repaired['decision']['missing_ranks'], 'Early replay failed')
    stage_receipt('GRADER_DEV', cases=details, cutoffs=gates, no_fresh_gate_credit=True,
                  comparisons=len(details) * len(CUTOFFS), threshold_3of4_check=True, null_veto_check=True,
                  ordinal_replay=repaired)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['collect', 'replay', 'grade', 'revealed-dev'])
    parser.add_argument('--job-root', type=Path)
    args = parser.parse_args()
    own_environment(BULK)
    if args.command == 'collect':
        require(args.job_root is not None, 'Pass the finished clone with --job-root')
        job_root = args.job_root.resolve()
        require(job_root != ROOT and job_root.name.startswith(f'NoitaEyePuzzle-longjob-{JOB_NAME}'),
                'Expected the finished 1412 job copy')
        collect(job_root)
    elif args.command == 'revealed-dev':
        revealed_dev()
    elif args.command == 'replay':
        require(not REPLAY_SEAL.exists(), 'Preserve any existing witness replay seal')
        prepare_replays(raw_production())
    else:
        require(not (RECEIPTS / 'JOB_GRADE.json').exists(), 'Preserve existing gate grade')
        production_grade(raw_production())


if __name__ == '__main__':
    main()
