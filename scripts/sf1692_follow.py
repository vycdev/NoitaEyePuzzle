"""Benchmark pins on opened practice and prepare the next sealed panel."""

from secrets import token_bytes, token_hex
import subprocess
import sys

from cg1689_packets import opened_key, verified
from fm1577_common import PYTHON, ROOT, awake, read, replay, write
from gp1581_runtime import pin
from sf1692_generate import sources
from sf1692_run import (OUT, PRIOR, WORK, acceptance, arm, begin, commit, environment, hard_stop,
                        note, resources, smooth, worker)

WORKER = 'sf1692_worker.py'
FRESH = 'W4-31-EN1692dev-floor'
PANEL = {f'W4-31-{lang.upper()}1692-{number}-floor': lang
         for lang in ('en', 'fi') for number in (1, 2)}
PIN_CAP = 600
PINS = (4, 8)


def own_code():
    return [ROOT / 'scripts' / name for name in ('sf1692_run.py', 'sf1692_follow.py',
                                                 'sf1692_generate.py', 'sf1692_worker.py',
                                                 'sf1692_pins.py', 'sf1692_checks.py')]


def generation(tag, label, frozen, stop):
    run, data = worker(tag, WORKER, 'generate', 120, stop, frozen, label)
    assert run['status'] == data.get('status') == 'PASS', (label, run['status'])
    return data


def opened_arm(label, paths, tables, debit, cap, stop, k, answer=None):
    record, key = arm(f'{label}-k{k}', paths, tables, debit, None, None, cap, stop, k=k)
    packet = read(verified(paths['full']))
    result = acceptance(packet, key, answer) if answer is not None else None
    text = answer['plaintext'] if answer is not None else packet['crib']
    used = {letter for body in text for letter in body[:-1] if letter is not None}
    remaining = set(record.get('pins_remaining', []))
    cut_free = {row for row, m in enumerate(record.get('final_m', [])) if m is None}
    is_graded = result is not None and result['accepted']
    freed = len((cut_free - remaining) & used)
    seconds = record['charged_awake_seconds']
    return dict(status=record['status'], charged_awake_seconds=seconds,
                budget_seconds=cap,
                pins_initial=record.get('pins_initial'), pins_remaining=record.get('pins_remaining'),
                pins_dropped=len(set(record.get('pins_initial', [])) - remaining),
                used_rows=len(used), used_rows_freed=freed, rows_freed=len(cut_free - remaining),
                used_rows_with_free_cutoffs=len(cut_free & used),
                meets_speed_and_release_target=is_graded and seconds <= PIN_CAP and freed <= 12,
                legal_key=record['legal_key'], grade=result, arm=record['run']['snapshot'])


def pin_benchmark():
    stop = begin(2)
    old = read(OUT / 'FREEZE.json')['opened_inputs']['en']
    baseline = read(PRIOR / 'ARM_en-smoother.json')['charged_awake_seconds']
    frozen = OUT / 'PINS_FREEZE.json'
    recipe = sources(ROOT)
    exact, checks = worker('pin-tiny', WORKER, 'check', 90, stop)
    assert exact['status'] == checks.get('status') == 'PASS'
    note('PIN_TINY', 'PASS', run=exact, tests=checks)
    note('PINS_FREEZE', 'FROZEN', k=PINS, model=read(OUT / 'FREEZE.json')['model'],
         pinning='Count supplied letters only. Sort by decreasing frequency then ascending row. '
                 'Assume one rank-1 gate per selected row in addition to the 1689 cut gate. '
                 'Place pin assumptions first. If a failed core contains pins, drop just those pins. '
                 'If it contains only cuts, apply 1689 widening. Add k to the 109 round ceiling.',
         rank_tables='Unchanged 1687 smoother tables. Use the pinned retained table and measured '
                     'smoother time for old English. For fresh English share one table with its shuffle '
                     'and charge the full smoother debit to each arm.',
         round_limit_by_k={k: 109 + k for k in PINS}, budget_for_pass=PIN_CAP,
         budget_old_english_seconds=baseline, budget_fresh_english_and_shuffle_seconds=PIN_CAP,
         comparison='The older packet arms can continue until the exact 1689 comparison time. '
                    'The 600-second success threshold still applies to every case.',
         selection='Maximize the number of plants reaching acceptance within 600 s and freeing at most '
                   '12 used rows. Then maximize accepted plants, minimize the sum of charged awake '
                   'seconds rounded down to whole seconds and prefer smaller k on ties.',
         null_rule='Any full legal shuffle replay is a false accept. An exhausted or full-time-capped '
                   'shuffle without a key clears this pilot. Memory or worker errors remain unresolved.',
         schedule=['old k4', 'fresh k4', 'old k8', 'fresh k8', 'fresh matched shuffle at chosen k'],
         generator=recipe, generation_cases={FRESH: dict(language='en', master_seed_hex=token_hex(32))},
         implementation=[pin(path) for path in own_code()])
    freeze_commit = commit('Freeze step 1692 English pins and fresh puzzle seed',
                           [frozen, OUT / 'STAGE2_START.json', OUT / 'PIN_TINY.json',
                            OUT / 'RUN_pin-tiny.json', *own_code()])
    case = generation('fresh-en-generate', FRESH, frozen, stop)
    paths = case['packets']
    packet = read(verified(paths['plant']['full']))
    answer = read(verified(case['answer_commitment']))
    assert replay(packet, answer, 'W4') == 9
    tables, debit, smooth_record = smooth('fresh-en-smooth', verified(paths['plant']['crop']), stop)
    note('PIN_INPUTS', 'OPENED', freeze_commit=freeze_commit, old=old, fresh=case, smoother=smooth_record)
    old_tables = verified(old['tables'])
    old_answer = opened_key('en', old)
    rows = {}
    for k in PINS:
        rows[k] = dict(old=opened_arm('en1654', old, old_tables, old['historical_smoothing_seconds'],
                                      baseline, stop - 8, k, old_answer),
                       fresh=opened_arm('en1692dev', paths['plant'], tables, debit,
                                        PIN_CAP, stop - 8, k, answer))
        note(f'PINS_K{k}', 'RECORDED', cases=rows[k])

    def preference(k):
        grades = rows[k].values()
        return (sum(row['meets_speed_and_release_target'] for row in grades),
                sum(bool(row['grade'] and row['grade']['accepted']) for row in grades),
                -int(sum(row['charged_awake_seconds'] for row in grades)), -k)

    better = max(PINS, key=preference)
    shuffle = opened_arm('en1692dev-shuffle', paths['shuffle'], tables, debit, PIN_CAP,
                         stop - 8, better)
    null_clear = not shuffle['legal_key'] and shuffle['status'] in ('UNSAT', 'TIME_CAP')
    success = all(row['meets_speed_and_release_target'] for row in rows[better].values()) and null_clear
    faster = [k for k in PINS if rows[k]['old']['grade'] and rows[k]['old']['grade']['accepted']
              and rows[k]['old']['charged_awake_seconds'] < baseline]
    note('STAGE2', 'PASS' if success else 'NO_PASS', better_k=better, cases=rows,
         shuffle=shuffle, baseline_seconds=baseline, faster_old_english_k=faster)


def panel_setup(stop, k, run_panel, reason):
    plan = OUT / 'PANEL_FREEZE.json'
    seed_dir = WORK / 'panel-entropy'
    seed_dir.mkdir(exist_ok=True)
    cases = {}
    for label, lang in PANEL.items():
        entropy = seed_dir / f'{label}.bin'
        with entropy.open('xb') as stream:
            stream.write(token_bytes(32))
        cases[label] = dict(language=lang, seed_commitment=pin(entropy))
    code = [pin(path) for path in own_code()]
    note('PANEL_FREEZE', 'FROZEN' if run_panel else 'PREPARED_UNRUN',
         model=read(OUT / 'FREEZE.json')['model'], run_authorized_this_step=run_panel, reason=reason,
         generator=sources(ROOT), implementation=code, generation_cases=cases,
         pinning_protocol=pin(OUT / 'PINS_FREEZE.json'), preferred_exploratory_k=k,
         budget_if_run_seconds=PIN_CAP, pairs=len(PANEL),
         acceptance='First independently replayed legal key with at least 98% correct on the plant '
                    'and no legal key on the matched shuffle. A full-cap shuffle is unresolved for exclusion. '
                    'Seal decisions for all eight arms together. Use one k throughout.',
         generation_command='python -B scripts/sf1692_follow.py regenerate-panel',
         dependencies='Python 3.12, 1687 recipe and the exact sources and evaluator seeds pinned here.')
    freeze_commit = commit('Freeze step 1692 sealed 31-card puzzle packet generation', [plan])
    manifests = {label: generation(f'panel-generate-{label}', label, plan, stop) for label in PANEL}
    bundle = {}
    for label, case in manifests.items():
        inputs = {kind: read(verified(spec['full'])) for kind, spec in case['packets'].items()}
        ciphertexts = {kind: packet.pop('ciphertext') for kind, packet in inputs.items()}
        assert inputs['plant'] == inputs['shuffle']
        bundle[label] = dict(shared=inputs['plant'], ciphertexts=ciphertexts)
    bundle_path = OUT / 'PANEL_PACKETS.json'
    # Each full packet is "shared" plus the selected "ciphertexts" entry.
    # The solver bundle carries the supplied cribs only.
    write(bundle_path, bundle)
    note('PANEL_INPUTS', 'SEALED', freeze_commit=freeze_commit, manifests=manifests,
         answer_files_opened_by_solver_or_controller=False,
         solver_bundle=pin(bundle_path),
         bundle_format='Each full solver input combines shared with its selected ciphertexts entry '
                       'as the ciphertext field. The matched crop derives from the shared crib.',
         retained='The committed solver bundle carries the supplied input only. '
                  'Evaluator answers and entropy stay in the ignored task directory.')
    inputs_commit = commit('Commit four sealed 31-card W4 puzzle packet pairs',
                           [OUT / 'PANEL_INPUTS.json', bundle_path])
    return manifests, inputs_commit


def sealed_panel(stop, k, manifests, inputs_commit):
    keys, records = {}, {}
    for label, case in manifests.items():
        # Both members of a pair have exactly the same known crop.
        spec = case['packets']
        tables, debit, ranking = smooth(f'panel-smooth-{label}', verified(spec['plant']['crop']), stop - 20)
        keys[label], records[label] = {}, dict(smoother=ranking)
        for kind in ('plant', 'shuffle'):
            records[label][kind], keys[label][kind] = arm(
                f'panel-{label}-{kind}', spec[kind], tables, debit, None, None, PIN_CAP, stop - 20, k=k)
    note('PANEL_DECISIONS', 'SEALED', input_commit=inputs_commit, arms=records, answer_opened=False)
    decision_commit = commit('Seal step 1692 fresh panel decisions before grading',
                             [OUT / 'PANEL_DECISIONS.json'])
    grading = {}
    for label, case in manifests.items():
        pack = read(verified(case['packets']['plant']['full']))
        truth = read(verified(case['answer_commitment']))
        assert replay(pack, truth, 'W4') == 9
        grading[label] = dict(grade=acceptance(pack, keys[label]['plant'], truth),
                              shuffle_status=records[label]['shuffle']['status'],
                              shuffle_legal_key=records[label]['shuffle']['legal_key'])
    return note('STAGE3', 'GRADED', k=k, input_commit=inputs_commit, decision_commit=decision_commit,
                cases=grading, answers_opened=True)


def panel():
    pilot = read(OUT / 'STAGE2.json')
    start = awake()
    run_panel = pilot['status'] == 'PASS' and hard_stop() - start >= 5400
    reason = ('Opened pin benchmark passed with at least 90 minutes remaining' if run_panel else
              'Opened pin benchmark missed its target' if pilot['status'] != 'PASS' else
              'Fewer than 90 measured awake minutes remained')
    stop = begin(3)
    k = pilot['better_k']
    manifests, inputs_commit = panel_setup(stop - 20, k, run_panel, reason)
    if run_panel:
        sealed_panel(stop, k, manifests, inputs_commit)
    else:
        note('STAGE3', 'SEALED_UNRUN', reason=reason, pairs=len(manifests), input_commit=inputs_commit,
             answers_opened=False, attempted_plants=0, attempted_shuffles=0)


def regenerate_panel():
    # The evaluator runs generation with the original seeds. Use distinct
    # receipts so the frozen generation snapshots never change.
    frozen = OUT / 'PANEL_FREEZE.json'
    expected = read(OUT / 'PANEL_INPUTS.json')['manifests']
    for label in expected:
        stop = awake() + 120
        output = WORK / f'regeneration-{label}.json'
        subprocess.run([PYTHON, '-B', ROOT / 'scripts' / WORKER, 'generate', output,
                        str(stop), frozen, label], cwd=ROOT, check=True)
        assert read(output) == expected[label]
    print('All four regenerated pairs match their committed SHA-256 manifests.')


if __name__ == '__main__':
    environment()
    mode, = sys.argv[1:]
    if mode == 'regenerate-panel':
        regenerate_panel()
    else:
        try:
            if mode == 'pins':
                pin_benchmark()
                panel()
            elif mode == 'panel':
                panel()
            else:
                raise SystemExit('Usage: sf1692_follow.py pins|panel|regenerate-panel')
        finally:
            resources()
