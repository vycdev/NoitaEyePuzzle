"""Freeze the complete conditional protocol before any fresh calibration draw."""
from common import *

clock('before_stage0_protocol_freeze')
assert json.loads((ROOT / 'PRECHECK.json').read_text())['verdict'] == 'PASS'
assert json.loads((ROOT / 'VALIDATION.json').read_text())['verdict'] == 'PASS'
verify_pins()
protocol = {
 'task': 'step157 soft source-prior ciphertext-only reduced TC rung; wrong-key calibration first',
 'start_utc': START_UTC, 'cap_awake_seconds': CAP,
 'resources': {'worker_processes': 1, 'numerical_threads': 1, 'subagents': 0},
 'scope': 'Synthetic only. No Eye read/hash/fit; no use of step123 or step147 outputs. No owner-gate credit from calibration.',
 'generator': 'Unchanged step142 model.py plant(params(N), tag), including its original NS=142000000 hash salt. Fresh tag namespace is 157000000. Reduced source samples uniform anonymous symbols, not books; optional order-2 language term omitted.',
 'model': 'D=identity; N=11,A=4,m=2. Unknown sorted distinct readers and common S; each U_a is S with exactly m transposition factors; universal no-double. Cross-class swaps have positive support. All physical ciphertext labels, including cross-clock equalities, are enforced.',
 'objective': {
   'formula': 'log pi(K|C) = constant + log P_source(decode_K(C)); -infinity for illegal key, incomplete decode, impossible source or wrong opening tree. Uniform prior over legal factorized keys; not the original nonuniform TC key sampler posterior.',
   'source': 'Exact step142 reduced-source law: uniform common base; uniformly distinct child letters at each fork; independent .12 substitutions (replacement uniform over the other A-1 symbols) strictly after each body opening; uniform scaled motif length, starts and shared tokens with four mandatory copies; uniform BE child and block tokens in fork order; reject final opening-tree violations.',
   'marginalization': 'Sum all base, fork letters, substitution indicators, motif length/starts/tokens, BE child choices and tokens. Column factors conditional on shared motif, then sum placements and tokens. Opening-tree rejection normalizer is constant across keys and omitted.',
   'score_units': 'natural log probability, up to the common tree-rejection normalizer; no fitted term weights',
   'readability': 'Anonymous reduced packets do not establish English/Finnish readability.'
 },
 'stage0': 'Four step142 N11 packets and complete keys must regenerate exactly against historical input and answer-file seals; known reset-word control must recover exactly 14/14 action entries. Pin unchanged modules before any fresh draw.',
 'stage1': {
   'ids': [157000000 + i for i in range(8)], 'wrong_keys_per_plant': 64,
   'prefix_controls': '16 legal physical alternatives: four each matching encryption of all true body prefixes at t=1,2,4,6; corrupt 1,2,3,4 distinct transposition-factor table entries. Prefix matching is a calibration-only oracle.',
   'local_controls': '48 runs, sixteen each starting from 1,2,4 distinct factor entries corrupted. Steepest ascent scans every legal single-factor-pair replacement; at most three accepted moves and a fourth scan; only strict score improvements. Block the exact true physical tuple. Report whether a final full scan certifies no improving neighbor; repeated terminal optima allowed and counted explicitly.',
   'entry_definition': 'One action-table entry means a transposition-factor pair. A single cell of a permutation cannot be corrupted while keeping a legal permutation. Report actual resulting permutation-cell Hamming distances separately.',
   'control_generation': '20,000 bounded attempts per distinct starting physical key, unchanged readers/S, replacement pairs uniform over all distinct-site unordered pairs excluding original. Keep TC support and no-double; never accept the true physical tuple. Construction exhaustion is blocked calibration, never PASS.',
   'gap_rule': 'For terminal hill-climb keys, pool true-minus-wrong gaps by initial corruption 1,2,4 across all eight plants. Invalid candidates have +infinity gap. Median gaps must be nondecreasing and median(4)>median(1); infinity saturation does not count as growth. Also report initial gaps and per-plant gaps.',
   'success': 'True key score strictly greater than every one of 64 wrong-key scores in at least 7/8 plants AND pooled terminal gap grows by the declared rule. Equal-plaintext physical alternatives count as ties under this explicitly key-wise calibration; report plaintext-equivalence separately.',
   'stop': 'If either criterion fails, STOP TOO WEAK. Do not generate Stage2 plants/nulls or run recovery. Diagnose ties and source-positive different-text alternatives without retuning.',
   'threshold_rule': 'If PASS only, threshold = minimum true-key calibration score minus 1 nat. Freeze this formula now; materialize its value before any Stage2 generation.'
 },
 'stage2': {
   'ids_N11': [157100000 + i for i in range(4)], 'plants': 4, 'nulls': 4,
   'null': 'Independently permute ciphertext-label names for each entire body while fixing every label in that body opening/fork prefix. This is a body-specific key/gauge shuffle. It exactly preserves the opening tree and all within-body equality/isomorphism patterns, hence every pair of isomorphic substrings. It may destroy literal cross-body copied labels; it is a matched distortion, not assumed UNSAT. A single global relabelling is a positive and is never used as a null.',
   'search': 'Frozen one-thread CP hard-core witness enumeration with posterior beam width8. Unchanged step142 build/extract enforce all label trajectories, action support, opening/motif/BE source support; no supplied plaintext/key hint. Repeated CP calls block previous physical tuples, random_seed=157000000+witness_index; exact marginal score ranks all complete candidates. Maximum64 distinct candidates and 900 monotonic seconds per case including construction/scoring. First hard-core call may consume the remaining budget. This is a finite enumerated beam, not a complete posterior maximization.',
   'sealing': 'Separate input and answer files. Search process reads only input and calibrated threshold; all eight outputs hash-sealed before evaluator loads answers. Common workspace dataflow withholding, not permission-isolated blindness.',
   'success': 'At least98% plaintext characters under one globally optimal anonymous letter relabelling, legal complete key, exact full physical re-encryption, positive source mass; every residual is certified by the alternative legal key re-encrypting its full text to the planted ciphertext. At least3/4 and no null above the fixed threshold.',
   'reading': 'PASS >=3/4 with clean nulls; PARTIAL if a complete legal positive-source witness misses accuracy; FAIL if no such witness or null threshold fails. Capped searches remain UNKNOWN for model exclusion. Report best-minus-true posterior score after all outputs sealed.',
   'N17': 'Only if N11 PASS and at least4200 awake seconds remain: tags157100600/601 with2 plants+2 matched nulls; same settings and900seconds/case. N83 not authorized.'
 },
 'preservation': 'All new task/temp/cache writes under this result directory generated/; only new report and step157 pending ledger. No shared ledger/map/AGENTS edits, no other clone writes, no downloads/installations or external messages.'
}
save('PROTOCOL.json', protocol)
implementation = ['common.py', 'objective.py', 'calibrate.py', 'search.py', 'recover.py', 'validate.py', 'freeze.py', 'precheck.py']
save('PROTOCOL_SEAL.json', {'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'sha256': digest(ROOT / 'PROTOCOL.json'),
 'implementation': [{'path': name, 'bytes': (ROOT / name).stat().st_size, 'sha256': digest(ROOT / name)} for name in implementation],
 'fresh_draws_before_seal': 0, 'checkpoint': clock('stage0_protocol_frozen_checkpoint')})
print(json.dumps({'protocol_sha256': digest(ROOT / 'PROTOCOL.json'), 'fresh_draws': 0}))
