"""Audit the collected synthetic puzzle receipts without opening the evaluator answers."""

from array import array
from collections import Counter
import hashlib
import math
import shutil

from fg1438_handoff import BULK, RECEIPTS, ROOT, load, load_grader, require_published

OUT = ROOT / 'results/grade38b_1448_20261119'
PRACTICE = ROOT / 'results/pass716to38_1436_20261118/PROTOCOL.json'


def weakest_message(witness, prefixes, scores):
    offset = sum(27**size for size in range(1, 4))
    means = []
    for body, prefix in zip(witness['plaintext'], prefixes, strict=True):
        code = 0
        total = 0.0
        for position, letter in enumerate(body):
            code = (code * 27 + letter) % 27**4
            if position >= prefix:
                total += scores[offset + code]
        means.append(total / (len(body) - prefix))
    return min(means)


def inspect_cutoff(outcome, top, witnesses, grade, packet, selector, table_bytes, table):
    require = grade.require
    if not top:
        require(outcome['r2'] == 'abstain', 'Empty certificate list returned a result')
        return dict(r2='abstain', c1='abstain', reason='no certificates')
    texts = []
    for row in top:
        witness = witnesses[row['rank']]['witness']
        physical = grade.evaluate_witness(witness, packet)
        require(hashlib.sha256(physical).hexdigest() == row['text_sha256'] and
                witness['S_unknown_mean'] == row['S'] and
                witnesses[row['rank']]['seconds'] == row['seconds'],
                'Cutoff witness differs from the sealed certificate')
        texts.append(physical)
    consensus = bytes(Counter(column).most_common(1)[0][0] for column in zip(*texts, strict=True))

    def distance(left, right):
        return sum(x != y for x, y in zip(left, right, strict=True))

    center = min(range(len(top)), key=lambda index: distance(texts[index], consensus))
    radius = max(distance(texts[center], text) for text in texts)
    r2 = 'return' if radius <= grade.TOTAL * .02 and top[center]['old4'] >= grade.FLOOR else 'abstain'
    require(r2 == outcome['r2'] == 'abstain', 'R2 diagnosis differs from the frozen grade')

    first = top[0]
    witness = witnesses[first['rank']]['witness']
    score = grade.old4(witness['plaintext'], packet, table_bytes)
    require(math.isclose(score, first['old4'], rel_tol=0, abs_tol=1e-10), 'Language score drift')
    weakest = weakest_message(witness, grade.PREFIXES, table)
    guard = selector['worst_message'][packet['language']]
    margin = first['S'] - top[1]['S'] if len(top) > 1 else None
    c1 = (score >= grade.FLOOR and weakest >= guard and
          (margin is None or margin > selector['r0_margin']))
    return dict(r2=r2, consensus_rank=top[center]['rank'], consensus_old4=top[center]['old4'],
                farthest_hamming_distance=radius, c1='return' if c1 else 'abstain',
                c1_candidate_rank=first['rank'], c1_candidate_old4=score, c1_candidate_margin=margin,
                c1_candidate_weakest_message=weakest, c1_weakest_message_floor=guard,
                c1_candidate_key_replayed_messages=9, c1_character_accuracy=None,
                c1_return_ciphertext_equivalent=True if c1 else None)


def main():
    grade = load_grader()
    require = grade.require
    start = load(OUT / 'STAGE0.json')['start_monotonic']
    diagnosis_start = load(OUT / 'STAGE2B_START.json')['awake_seconds']
    for name in ('RUN_FREEZE.json', 'SEALED_INPUTS.json', 'GENERATION_FREEZE.json',
                 'GRADING_FREEZE.json', 'LAUNCH_AMENDMENT.json', 'JOB_SEALED_OUTPUTS.json',
                 'WITNESS_REPLAYS.json', 'JOB_GRADE.json'):
        require_published(RECEIPTS / name)
    verdict = load(RECEIPTS / 'JOB_GRADE.json')
    require(verdict['status'] == 'FAIL', 'This audit is for the fail branch')
    require(not load(grade.REPLAY_SEAL)['repairs'], 'Reconstructed witnesses need separate inventory')
    grade.verify_pin(grade.pin(grade.TRACKED_SEAL), grade.JOB / grade.SEAL_NAME)
    outcomes, archive = grade.verify_seal(grade.ROOT)
    for spec in [*load(grade.FREEZE)['code'], *load(grade.FREEZE)['assets']]:
        grade.verify_pin(spec)
    inputs = {entry['case']: entry['input'] for entry in load(grade.INPUTS)['rows']}
    selector = load(PRACTICE)['selector']
    for field in ('guard', 'r2'):
        grade.verify_pin(selector[field], ROOT / selector[field]['path'])
    require((selector['floor'], selector['agreement'], selector['k']) == (grade.FLOOR, .98, 20),
            'Practice C1 and fresh R2 share different base settings')

    cases = {}
    for case, outcome in outcomes.items():
        run = grade.ROOT / outcome['attempt']
        source = grade.ROOT / grade.verify_pin(inputs[case])['path']
        grade.verify_pin(inputs[case], run / 'input.txt')
        packet = grade.parse_packet(source)
        native = load(run / 'native.json')
        observation = load(run / 'native.json.observation.json')
        require(not observation['tracker'] and observation['expanded'] == native['expanded'] ==
                outcome['expanded'], 'Unexpected native tracker or expansion count')
        total, metadata = grade.cutoff_metadata(run / 'native.json.certificates.jsonl', grade.CUTOFFS)
        require(total == outcome['certificates'], 'Certificate count differs from sealed endpoint')

        wanted = {row['rank'] for _, _, top in metadata.values() for row in top}
        witnesses = {row['rank']: row for row in grade.rows(run / 'native.json.texts.jsonl')
                     if row['rank'] in wanted}
        require(witnesses.keys() == wanted, 'A cutoff witness is missing from the final sealed stream')
        table_bytes = (grade.ASSETS / f'lm_{packet["language"]}.bin').read_bytes()
        table = array('d')
        table.frombytes(table_bytes)
        rows = []
        for published in verdict['cases'][case]:
            seconds = published['seconds']
            count, above_floor, top = metadata[seconds]
            require((count, above_floor) == (published['certificates'], published['readable_certificates']),
                    'Cutoff counts differ from the published grade')
            extra = inspect_cutoff(published, top, witnesses, grade, packet, selector, table_bytes, table)
            rows.append(dict(published, **{key: value for key, value in extra.items() if key != 'r2'}))
        cases[case] = dict(
            native_status=native['status'], native_awake_seconds=native['elapsed_seconds'],
            expanded=native['expanded'], nodes_per_native_second=native['expanded'] / native['elapsed_seconds'],
            maximum_depth_any_branch=native['maximum_depth'], beam_pruned=native['beam_pruned'],
            planted_path_tracker_enabled=False, deepest_planted_expansion=None, planted_queue_rank_at_end=None,
            endpoint_certificate_count=total, cutoff_top_witnesses_available=len(wanted),
            retained_witness_stream=grade.pin(run / 'native.json.texts.jsonl'),
            observation=grade.pin(run / 'native.json.observation.json'), cutoffs=rows)

    elapsed = grade.awake() - start
    require(elapsed < 12600 and elapsed - diagnosis_start < 2700, 'Awake deadline exceeded')
    require(all(file.is_relative_to(BULK) for file in archive), 'An output depends on the runner copy')
    grade.write(OUT / 'STAGE2B.json', dict(
        checked_utc=grade.utc(), awake_seconds=elapsed, diagnosis_awake_seconds=elapsed - diagnosis_start,
        free_bytes=shutil.disk_usage(ROOT).free, grade='FAIL', frontier='sealed fresh 7/16',
        frontier_commit='58db3541aadfb420321e72b1aeb3f2d39699907f',
        frozen_grade=grade.pin(RECEIPTS / 'JOB_GRADE.json'), c1_diagnostic_protocol=grade.pin(PRACTICE),
        no_search=True, no_answers_opened_by_audit=True, no_516_pilot=True, no_516_request=True,
        archive=dict(local_launch_tree=str(grade.ROOT.relative_to(ROOT)), copied_files_verified=len(archive),
                     copied_bytes_verified=sum(file.stat().st_size for file in archive),
                     local_case_seals={case: grade.pin(grade.ROOT / row['attempt'] / 'SEALED.json')
                                       for case, row in outcomes.items()},
                     local_result=grade.pin(grade.JOB / 'RESULT.json'),
                     reconstructed_witnesses=0, runner_copy_required=False,
                     planted_key_replay_verified_by_published_grade=4 * 9,
                     planted_evaluator_files_remain_separate='generated/fg1438/answers'),
        cases=cases))


if __name__ == '__main__':
    main()
