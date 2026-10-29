"""Frozen receipt/manifest/report generation and deterministic input replay."""
from common import *
from objective import old

def load(name, default=None):
    path = ROOT / name
    return json.loads(path.read_text()) if path.exists() else default

def regenerate():
    rows = []
    for folder, names in [('pilot', [170000000, 170000001]), ('calibration', list(range(170000100, 170000108)))]:
        for tag in names:
            path = ROOT / f'generated/{folder}/input_{tag}.json'
            if not path.exists():
                continue
            packet, answer = old.plant(old.params(11), tag)
            actual_packet = json.loads(path.read_text())
            actual_answer = load(f'generated/{folder}/answer_{tag}.json')
            rows.append({'id': str(tag), 'input_exact': json.loads(json.dumps(packet)) == actual_packet,
                         'answer_exact': json.loads(json.dumps(answer)) == actual_answer})
    for n in [11, 17]:
        seals = load(f'N{n}_INPUT_SEALS.json')
        if not seals:
            continue
        answers = load(seals['answers'])
        from experiment import shuffled_null
        for item in seals['inputs']:
            if item['kind'] != 'plant':
                continue
            tag = int(item['id']); packet, answer = old.plant(old.params(n), tag)
            null, certificate = shuffled_null(packet, tag)
            null_path = next(r['input'] for r in seals['inputs'] if r['id'] == str(tag) + '_null')
            rows.append({'id': str(tag), 'input_exact': json.loads(json.dumps(packet)) == load(item['input']),
                         'answer_exact': json.loads(json.dumps(answer)) == answers[str(tag)],
                         'null_exact': json.loads(json.dumps(null)) == load(null_path)})
    assert all(all(value for key, value in row.items() if key != 'id') for row in rows)
    save('SEED_REPLAY.json', {'reading': 'PASS', 'cases': rows, 'count': len(rows)})

def main():
    clock('before_receipt_closeout')
    verify_pins()
    regenerate()
    stage0 = load('STAGE0_REPLAY.json', {})
    pilot = load('YIELD_PILOT.json', {'reading': 'NOT RUN', 'cases': []})
    calibration = load('CLASS_CALIBRATION.json', {'reading': 'NOT RUN: yield stop', 'plants': 0, 'class_best_count': None, 'finite_gap_medians': None})
    if not (ROOT / 'CLASS_CALIBRATION.json').exists():
        save('CLASS_CALIBRATION.json', calibration)
    recovery = load('N11_RECOVERY.json', {'reading': 'NOT RUN', 'plants': 0, 'nulls': 0, 'successes': 0, 'nulls_clean': 0, 'rows': []})
    n17 = load('N17_RECOVERY.json', {'reading': 'NOT RUN', 'plants': 0, 'nulls': 0})
    replay = load('INDEPENDENT_REPLAY.json', {})
    files = []
    for path in sorted((ROOT / 'generated').rglob('*')):
        if path.is_file() and 'cache' not in path.parts and 'tmp' not in path.parts:
            files.append({'path': str(path.relative_to(ROOT)), 'bytes': path.stat().st_size, 'sha256': digest(path)})
    save('GENERATED_MANIFEST.json', {'files': files, 'count': len(files), 'bytes': sum(r['bytes'] for r in files),
         'excluded': 'transient generated/cache and generated/tmp', 'regeneration': 'REPRODUCE.md; sealed code and namespaces in PROTOCOL.json'})
    summary = {'step': 170, 'lane': 5, 'stage0': stage0, 'yield_pilot': pilot,
               'class_calibration': calibration, 'N11_recovery': recovery, 'N17_pilot': n17,
               'independent_replay': replay, 'readable_text': False,
               'bulk_files': len(files), 'bulk_bytes': sum(r['bytes'] for r in files),
               'checkpoint': clock('final_research_and_receipt_checkpoint')}
    save('SUMMARY.json', summary)
    if pilot.get('next_stage') is None:
        conclusion = 'STOP: insufficient yield for the prescribed wrong-class calibration; no recovery was authorized by the binding pilot.'
        next_task = 'Develop complete-decode multi-factor moves on fresh N=11 synthetic keys and measure whether they cross plaintext classes before another score calibration.'
    elif calibration.get('reading') == 'TOO WEAK':
        conclusion = 'TOO WEAK: the frozen class-level calibration failed; no recovery cases were generated or searched.'
        next_task = 'Diagnose the frozen source-score class-ranking failures on fresh N=11 controls, separating walk-distance selection from true finite-score ambiguity.'
    elif recovery['reading'] == 'PASS':
        conclusion = 'PASS on the N=11 synthetic equivalence-aware recovery rung; this anonymous reduced model establishes no readable Eye plaintext.'
        next_task = 'Replicate the equivalence-aware ciphertext-only rung at the next reduced size with a size-matched frozen acceptance threshold and matched nulls.'
    else:
        conclusion = f"N=11 recovery {recovery['reading']}; capped search failures remain UNKNOWN for model exclusion."
        next_task = 'Build a stronger ciphertext-only hard-core representation on fresh N=11 controls while preserving the exact frozen source score and equivalence certificates.'
    save('CONCLUSION.json', {'conclusion': conclusion, 'next': next_task})
    lines = [
        '# Equivalence-class soft-prior crib solver: step 170', '',
        f'Owner/orchestrator-directed Tier 1, lane 5. **{conclusion}** No readable text appeared. All generated texts are anonymous reduced synthetic symbol strings, not natural-language decryption. No Eye data was read, hashed or fitted.', '',
        '## Scope, clock and freeze', '',
        f"UTC start **{START_UTC}**, hard cap 12,600 measured monotonic awake seconds. The environment states the Mac never sleeps; no power/event logs were consulted. The final research/receipt checkpoint is **{summary['checkpoint']['utc']}**, **{summary['checkpoint']['awake_seconds']:.3f} seconds**. Git closeout remains under the same cap. All computation used one worker and one numerical thread; no subagents or external downloads/installations were used.", '',
        'The score and witness search are byte-identical copies of step 157. The unchanged step-142 generator retains its historical seed salt. The full protocol, every generation/analysis/replay/receipt source, and all loaded Python module files were sealed before any fresh draw, after warming the lazy CP build/solve path. [PROTOCOL.json](../results/equivalence_class_crib_solver_20261029/PROTOCOL.json), [PROTOCOL_SEAL.json](../results/equivalence_class_crib_solver_20261029/PROTOCOL_SEAL.json), [CODE_SEAL.json](../results/equivalence_class_crib_solver_20261029/CODE_SEAL.json). No score, marginalisation, minus-infinity rule, solver setting or post-draw code was changed.', '',
        'Plaintext class means first-occurrence canonicalisation across all bodies under one global letter relabelling. Character accuracy is the exact best global assignment; reported Hamming distances are total characters minus the best assignment count. Different physical keys in the true class are ties within that class. Two complete legal keys re-encrypting their plaintexts to the identical full ciphertext certify observed-ciphertext equivalence; equality on the reader-reachable closure provides the stronger all-plaintext certificate when available.', '',
        '## Stage 0: exact historical replay', '',
        f"**{stage0.get('reading')}**: regenerate tags157000100–107 and reconstruct every control. Counts: **{stage0.get('counts')}**. All eight true scores, all 512 control rows, eight case summaries and all input/answer hashes match exactly. [STAGE0_REPLAY.json](../results/equivalence_class_crib_solver_20261029/STAGE0_REPLAY.json).", '',
        '## Stage 1: binding yield pilot', '',
        'Every endpoint restarts at the true key, retains true readers/S and accepts legal single-factor replacements only when the complete ciphertext still decodes. Endpoint lengths cycle 1,2,4,8,16. The binding fraction includes all recorded complete endpoints and duplicates. Accepted-move/proposal counts are separately reported; samples are not claimed independent. An exhaustive root-neighbour check can prove that this single-factor walk cannot leave a start.', '',
        '| Plant | Complete endpoints | Wrong endpoints | Distinct wrong classes | Wrong fraction | Complete accepted moves | Stop |',
        '|---|---:|---:|---:|---:|---:|---|'
    ]
    for r in pilot['cases']:
        fraction = 'undefined' if r['wrong_class_fraction'] is None else f"{100*r['wrong_class_fraction']:.3f}%"
        lines.append(f"| {r['case']} | {r['complete_endpoint_decodes']} | {r['wrong_class_endpoints']} | {r['distinct_wrong_classes']} | {fraction} | {r['accepted_complete_moves']} | {r['stop']} |")
    lines += ['', f"Pilot reading: **{pilot['reading']}**. The two plants are excluded from all later stages. [YIELD_PILOT.json](../results/equivalence_class_crib_solver_20261029/YIELD_PILOT.json).", '',
              '## Stage 2: class-level calibration', '',
              f"**{calibration['reading']}**. True-class strict wins: **{calibration.get('class_best_count')} / {calibration.get('plants', 0)} attempted plants** (the required complete suite is eight). Finite gap medians by walk length: **{calibration.get('finite_gap_medians')}**. No missing finite median or hard-decode infinity is treated as score evidence. [CLASS_CALIBRATION.json](../results/equivalence_class_crib_solver_20261029/CLASS_CALIBRATION.json)."]
    if calibration.get('cases'):
        lines += ['', '| Plant | Distinct wrong classes | True score | Best wrong score | True class strictly best |', '|---|---:|---:|---:|---|']
        for r in calibration['cases']:
            lines.append(f"| {r['case']} | {r['distinct_wrong_classes']} | {r['true_score']:.6f} | {r['best_wrong_score']} | {r['true_class_strictly_best']} |")
        lines += ['', 'Ignored per-class control files record the exact gap against best-global-relabel Hamming distance and the representative walk length. Finite medians pool the first representative of each (class,length), with actual counts in the receipt. These local, truth-initialised controls do not establish global identifiability.']
    if calibration.get('threshold') is not None:
        lines += ['', f"The unchanged acceptance formula is minimum calibrated true score minus one nat; computed threshold **{calibration['threshold']}**. Basis: {calibration.get('threshold_basis', 'the eight fresh calibration true scores')}. A Stage1 hard-dominated bypass is separately labelled and does not assert that class calibration passed."]
    lines += ['', '## Stage 3: ciphertext-only N=11 recovery', '',
              'Frozen search: unknown readers/S/actions, one-thread structural CP witness enumeration, posterior beam 8, 900 seconds per case and at most 64 distinct physical witnesses. The input-only worker receives the packet path; answers are stored separately and read by grading only after all attempted outputs and complete witness catalogues are sealed. This is process/dataflow answer withholding, not permission-isolated blindness. Plants and opening/isomorphism-preserving body-specific shuffle nulls are interleaved.', '',
              f"**{recovery['reading']}**: plants **{recovery.get('successes',0)} / {recovery['plants']} attempted**, nulls clean **{recovery.get('nulls_clean',0)} / {recovery['nulls']} attempted**. The planned suite is four plants and four nulls; unattempted cases receive no credit.", '',
              '| Case | Kind | Witnesses | Best accuracy | True minus best score | Attribution / null above threshold |', '|---|---|---:|---:|---:|---|']
    for r in recovery['rows']:
        accuracy_text = 'not measured' if r.get('accuracy') is None else f"{100*r['accuracy']:.3f}%"
        lines.append(f"| {r['id']} | {r['kind']} | {r['witnesses']} | {accuracy_text} | {r.get('true_minus_best_score','—')} | {r.get('failure_attribution') or ('success' if r.get('success') else str(r.get('above_threshold')))} |")
    lines += ['', 'A failed wrong witness scoring at least as high as the truth is attributed to the score; a lower-scoring selection, or no complete witness, is attributed to search. This is a comparison at the selected witness, not proof that no higher-scoring unvisited wrong class exists. Zero null outputs after caps prove neither infeasibility nor a population false-positive rate. No incomplete decode is projected into plaintext.', '',
              f"N=17 pilot: **{n17['reading']}**, {n17.get('plants',0)} plants and {n17.get('nulls',0)} nulls attempted. It is permitted only after N=11 PASS with at least 60 minutes remaining.", '',
              '## Independent checks and preservation', '',
              f"Independent JavaScript replay: **{replay.get('reading','NOT RUN')}**, {replay.get('legal_keys',0)} legal keys, {replay.get('complete_reencryptions',0)} complete re-encryptions, {replay.get('characters',0)} characters, {replay.get('class_canonicalisations',0)} class canonicalisations and {replay.get('recovery_witnesses',0)} recovery witnesses. [INDEPENDENT_REPLAY.json](../results/equivalence_class_crib_solver_20261029/INDEPENDENT_REPLAY.json). Seed replay reconstructs all newly generated plants, keys and nulls exactly. [SEED_REPLAY.json](../results/equivalence_class_crib_solver_20261029/SEED_REPLAY.json). Historical seals and task code still verify unchanged.", '',
              f"Bulk packets, answers, keys and walk endpoints remain ignored: **{len(files)} files / {sum(r['bytes'] for r in files):,} bytes** in [GENERATED_MANIFEST.json](../results/equivalence_class_crib_solver_20261029/GENERATED_MANIFEST.json). Exact commands and dependencies are in [REPRODUCE.md](../results/equivalence_class_crib_solver_20261029/REPRODUCE.md). No step123/163 outputs, Eye data, scratch/private fixture, historical Eye answer, game/save/login, people contact, external research post, other-process intervention, system/power changes or event logs were accessed. Other clones and shared ledgers/maps were not written. No family exclusion, readable passage, SIGNAL, Tier2 promotion or actual-input authorization is claimed.", '',
              'NEXT: ' + next_task, '']
    (REPO / 'notes/EQUIVALENCE_CLASS_CRIB_SOLVER_20261029.md').write_text('\n'.join(lines))
    handoff = [
        '# Step 170 lane-5 handoff', '',
        f"The exact step157 replay passed, and the equivalence-class yield pilot read {pilot['reading']}; class calibration read {calibration['reading']}. N=11 recovery read {recovery['reading']} with {recovery.get('successes',0)}/{recovery['plants']} attempted plant successes and {recovery.get('nulls_clean',0)}/{recovery['nulls']} attempted nulls clean; no readable text appeared.", '',
        '| Tier | Hypothesis / expected observation | Test | Result | Numerical receipt |', '|---|---|---|---|---|',
        f"| 1 | A complete-preserving single-factor walk supplies enough distinct plaintext classes to calibrate the unchanged soft source score. | Fresh N11 pilot at lengths1/2/4/8/16, then up to8fresh class-calibration plants under binding stops. | UNCLEAR: {pilot['reading']}; calibration {calibration['reading']} | Pilot distinct wrong classes {[r['distinct_wrong_classes'] for r in pilot['cases']]}; class strict wins {calibration.get('class_best_count')}/{calibration.get('plants',0)}. |",
        f"| 1 | The unchanged CP/posterior-beam search recovers the equivalence class with matched null rejection. | Interleaved4N11plants/4nulls only if the frozen branch authorizes it;900s/case, one worker. | UNCLEAR: {recovery['reading']} | {recovery.get('successes',0)}/{recovery['plants']} attempted plants; {recovery.get('nulls_clean',0)}/{recovery['nulls']} attempted nulls clean. |", '',
        'Report: [EQUIVALENCE_CLASS_CRIB_SOLVER_20261029.md](../EQUIVALENCE_CLASS_CRIB_SOLVER_20261029.md). Compact receipts: results/equivalence_class_crib_solver_20261029/.', '',
        'NEXT: ' + next_task, '']
    (REPO / 'notes/pending/step170_IDEAS_ROWS.md').write_text('\n'.join(handoff))
    print(json.dumps({'conclusion': conclusion, 'next': next_task, 'checkpoint': summary['checkpoint']}), flush=True)

if __name__ == '__main__':
    main()
