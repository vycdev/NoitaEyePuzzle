from common import *
import sys,platform,subprocess,re
clock('before final audit and manifests')
protocol=json.loads((O/'CDCL_PROTOCOL.json').read_text());assert sha(O/'CDCL_PROTOCOL.json')==json.loads((O/'CDCL_PROTOCOL_SEAL.json').read_text())['sha256']
for pin in protocol['code_pins']:assert sha(O/pin['path'])==pin['sha256']
for pin in json.loads((O/'STAGE0.json').read_text())['verified_inputs']:
 assert sha(R/pin['path'])==pin['sha256']
for sealfile in ('ABLATION_SEALS.jsonl','CDCL_OUTPUT_SEALS.jsonl'):
 for line in (O/sealfile).read_text().splitlines():
  x=json.loads(line);assert sha(O/x['path'])==x['sha256']
ab=json.loads((O/'ABLATION.json').read_text());de=json.loads((O/'DEVELOPMENT.json').read_text());tiny=json.loads((O/'TINY_GATE.json').read_text());controls=json.loads((O/'FULL_CONTROLS.json').read_text());assert tiny['complete'] and tiny['pass_gate'] and controls['complete'] and controls['pass_controls']
for x in de['cases']:
 x['metrics']=x['search'].get('last_progress',x['search'])
 x['metrics_are_final']='last_progress' not in x['search']
 p=json.loads((G/f'pilot_{x["case"]}.packet.json').read_text());o=json.loads((G/f'cdcl_{x["case"]}.out.json').read_text())
 if x['fit']:legal(o['key'],p)
 s=x['metrics'];cutfile=G/f'cdcl_{x["case"]}.out.json.cuts.json'
 if cutfile.exists():
  actioncuts=json.loads(cutfile.read_text());assert s.get('blocked_actions',0)==len(actioncuts)
 else:
  assert not x['metrics_are_final'] and x['search']['reason']=='own-worker 1202s watchdog';actioncuts=[]
 for cut in actioncuts:
  assert sorted(cut['images'])==list(range(p['N']));d=distance(cut['images']);assert d==cut['distance'] and (d>p['m'] or (p['m']-d)%2)
 # Native statistics are kept verbatim. Exact cumulative learned counters are
 # extracted only when the native output explicitly labels them.
 native=G/f'cdcl_{x["case"]}.out.json.native_statistics.txt'
 s['native_statistics_sha256']=sha(native) if native.exists() else None
fits={l:sum(x['fit'] for x in ab['rows'] if x['level']==l) for l in ('L2','L1s','L1r')}
conflicts=sum(x['metrics'].get('solver',{}).get('conflicts',0) for x in de['cases']);cuts=sum(x['metrics'].get('blocked_actions',0) for x in de['cases']);cegar=sum(x['metrics'].get('cegar_iterations',0) for x in de['cases']);live=sum(x['metrics'].get('live_learned_clauses',0) for x in de['cases']);seconds=sum(x['process_seconds'] for x in de['cases']);build=sum(x['metrics'].get('build_seconds',0) or 0 for x in de['cases'])
if de['pass_gate']:failure='PASS';nxt='Run the preregistered fresh four-plant known-text protocol in namespace 288000000 with matched nulls and independent equivalence evaluation.'
elif any(x['search'].get('phase')=='construction' or x['search'].get('last_progress',{}).get('phase')=='construction' for x in de['cases']):failure='ENCODING-SIZE / construction time cap';nxt='Build a more compact exact trajectory encoding, retaining the same ten-fixture completeness gate, before another full-size batch.'
elif cuts:failure='CEGAR / no complete legal witness within cap';nxt='Replace the support-only action relaxation with an exact transposition-distance encoding, starting with supplied S and readers on fresh synthetic controls.'
else:failure='LEARNING / conflicts without an observed complete relaxed witness; final-case counters censored by watchdog';nxt='Test an exact transposition-factorization CDCL model with S and readers supplied on fresh synthetic known-text controls.'
summary=dict(task='step288 known-text component ablation and CDCL',ablation_outcome=ab['outcome'],ablation_fits=fits,levels_run=ab['levels_run'],tiny_exact_sets=f'{sum(x["exact_set_equality"] for x in tiny["cases"])}/10',full_controls=f'{len(controls["cases"])}/12',cdcl_fits=de['solved'],cdcl_cases=4,process_seconds=seconds,build_seconds=build,cumulative_counters_are_lower_bounds=True,live_clause_count_definition="sum of three final retained counts and one1195.221-second retained snapshot; not a lower bound on the later retained count",counter_coverage='final counters for pilots0..2; last snapshot at1195.221s for pilot3; final6.941s unavailable',recorded_peak_resident_bytes=max(x['search'].get('max_resident_bytes',0) for x in de['cases']),conflicts=conflicts,live_learned_clauses_sum=live,cegar_iterations=cegar,blocked_actions=cuts,diagnosis=failure,readable_text_recovered=False,Eye_access=0,owner_gate_credit=0,next_task=nxt)
save('SUMMARY.json',summary)
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():files.append(dict(path=str(p.relative_to(O)),bytes=p.stat().st_size,sha256=sha(p)))
save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),generated_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
save('AUDIT.json',dict(status='PASS',frozen_code_pins=True,packet_pins=True,output_seals=True,all_returned_keys_independently_replayed=True,exact_m_check=True,all_saved_cegar_cuts_block_only_exact_illegal_relative_actions=True,final_case_cut_log='unavailable: watchdog; zero cuts observed through1195.221s snapshot',staged_budget_check='separate required metadata-only check before commit',worker_processes=1,worker_threads=1,python=sys.version,python_executable=sys.executable,platform=platform.platform(),historical_U_exposed=False,heldout_exposed=False,component_projection='D consumed only inside the component gauge projector; U skipped lexically',owner_gate_credit=0))
lines=[]
for l in ('L2','L1s','L1r'):
 attempted=sum(x['level']==l for x in ab['rows']);display=f'{fits[l]}/{attempted}' if attempted else 'NOT_RUN';lines.append(f'| {l} | {display} | '+('240 s/case' if attempted else 'L2 prerequisite failed')+' |')
abrows=[]
for x in ab['rows']:
 s=x['search'];abrows.append(f'| {x["level"]} / {x["case"]} | {s["status"]} | {s["nodes"]:,} | {s["max_depth"]} | '+', '.join(map(str,s['prunes_by_class']))+f' | {s["learned_nogoods"]} / {s["nogood_prunes"]} |')
devrows=[]
for x in de['cases']:
 s=x['metrics'];status=x['search']['status']+(' (snapshot)' if not x['metrics_are_final'] else '');devrows.append(f'| {x["case"]} | {status} | {x["process_seconds"]:.3f} | {s.get("build_seconds",0) or 0:.3f} | {s.get("variables",0):,} / {s.get("original_clauses",0):,} | {s.get("solver",{}).get("conflicts",0):,} | {s.get("live_learned_clauses",0):,} | {s.get("cegar_iterations",0)} / {s.get("blocked_actions",0)} |')
report=f'''# Known-text component ablation and CDCL — October 29, 2026

No readable text was recovered. **{ab['outcome']}** is the component-ablation outcome.
CDCL development returns **{de['solved']}/4** complete legal exact training fits.
The mandatory exact solution-set gate passes **10/10**, including five corrupted
companions; fresh N83/m8 controls pass **12/12**. This synthetic Tier 1 study
provides zero unknown-plaintext recovery-gate credit and no cipher SIGNAL.

## Scope, preservation and clocks

Start **2026-10-29T19:58:31Z**; four-hour charged awake cap, using UTC elapsed on
the owner-declared never-sleeping Mac. CLOCK.jsonl records checks before each
stage/case and checkpoints after them. One serial research worker, one thread,
with an idle parent supervisor. The sandbox rejects own-worker nice +10 with
Operation not permitted, so below-normal priority is unconfirmed. No other process, game, login, private fixture,
Eye input/hash/fit, power setting or event log is accessed. No public sources or
packages needed downloading. Shared ledgers and other task files are untouched.

STAGE0.json authenticates all four exact step123 packets against step187's frozen
hashes and all four source pins. Each packet retains all three bodies and 317
known characters. The exact supplied-component projection and its limited D
coordinate-conversion access are documented in REPRODUCE.md. Historical U,
pairs, regions and heldout answers are not materialized or exposed. The projected
S/readers are used only by the ablation; the binding CDCL batch reads only the
known-text packets. This is development data, not a blinded fresh recovery test.

## Stage 1: unchanged v2 search

ABLATION_PROTOCOL.json freezes the 240-second caps and conditional levels before
component projection. solver_v2.cpp is byte-identical to step187; ablation.cpp
copies its run body with only supplied-domain restriction added after build.

| Level | Legal exact fits / attempted | Budget / condition |
|---|---:|---|
{chr(10).join(lines)}

| Level / pilot | Status | Nodes | Maximum depth | Rejects: injection, path, distance, cycle, inequality, nogood | Nogoods / clause prunes |
|---|---|---:|---:|---|---:|
{chr(10).join(abrows)}

All three supplied-component corruption controls are rejected, including cheap
controls for conditionally skipped levels. Identity S violates the one-N-cycle
law at L2/L1s; duplicate readers violate injection at L1r. They test rejection
of illegal supplied components, not arbitrary wrong-but-legal key components.
Every returned witness would need exact-m legality and independent replay; no
partial state receives fit credit. ACTIONS-HARD means fewer than two L2 fits,
not proof that actions are the only source of computational difficulty.

## Stage 2: CNF soundness and finite gate

DESIGN.md gives both directions of the model correspondence. One-hot card
positions follow the common plaintext-prefix trie from the identity reset deck;
letter actions are permutation matrices, with exact element constraints via
binary shadows. An explicit orbit enforces S as one N-cycle. Bank/no-double
clauses are universal over all sites and letters. The initial action relaxation
moves at most 2m sites. Every SAT witness is checked with d=N-cycles(T), d<=m and
matching parity. A CEGAR clause blocks only the entire illegal T image tuple;
no support-pattern cut risks removing a legal cycle decomposition.

The ten exact projected solution sets match step187's independent physical
oracle, with positive counts 1,2,8,1,4 and zero in each corrupted companion.
Every enumerated witness re-encrypts independently. Three fresh full-size
N83/m8 supplied-key fixtures (seeds 288100000..288100002, 317 characters each)
exercise valid, corrupt-observation, wrong-parity and excess-distance cases.
Distance1 and distance10 actions pass support<=16 but are correctly rejected by
the lazy exact audit. Controls and development have separate keys and no shared
solver state. An initial variable-ID allocation bug was caught at A1, corrected once by
retaining the maximum cardinality-allocator ID, and all ten fixtures plus all
controls were rerun successfully. ENCODING_CORRECTION.json preserves the failure.
A relative-path worker CLI precheck was also repaired before the freeze; it did
not alter the model. ENCODING_GATE.json and WORKER_PRECHECK.json record these.

## Stage 3: frozen binding development batch

CDCL_PROTOCOL.json freezes source hashes, settings, inputs, 1200-second caps
including construction, and success >=3/4 before the batch. Every output is
sealed before any independent evaluation of any of the four candidates.

| Pilot | Status | Process s | Build s | Variables / submitted original clauses | Conflicts | Live learned clauses | CEGAR rounds / action cuts |
|---|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(devrows)}

Total process time **{seconds:.3f} s** for four 1200-second allocations, including
3.869 seconds of total output/watchdog overhead; construction **{build:.3f} s**.
At least **{conflicts:,} conflicts** are recorded. The sum of retained
learned/derived-clause snapshots is **{live:,}**. Observed CEGAR counts are
**{cegar} rounds / {cuts} action cuts**. Pilot3 was killed by the own-worker
1202-second watchdog: its last snapshot is at 1195.221 seconds, so its final
6.941 seconds and final action-cut log are unavailable. These counters are
lower bounds for cumulative conflicts/CEGAR activity, not four complete final
counters. Retained clause counts are snapshots and can fall after deletion. No witness was emitted
by any case. The first three recorded peak resident sizes are 12.22,13.82,13.02 GiB;
pilot3 peak memory is unavailable. The encoding is resource-heavy even though
construction succeeds in 6.07–6.36 seconds; no memory failure was recorded.
Live learned/derived counts come from CaDiCaL195's public redundant() accessor;
they include retained redundant derivations and exclude deleted clauses. The
installed PySAT interface does not expose a cumulative conflict-learned count. The installed statistics() method emits empty text; those files are preserved
and hashed, and counters here come from the public getters. Optional DRAT-derived additions include preprocessing/inprocessing and
must not be equated with conflict-learned counts. No proof of full-size UNSAT
or family exclusion is claimed. UNKNOWN at a cap is a failed development fit.

The v2 L2 ablation and unknown-key CDCL batch use different information and
budgets; their nodes/conflicts are not a matched speed comparison.

Failure localization: **{failure}**. This is an implementation/budget finding,
not a proof of intrinsic hardness or a cipher-family exclusion. L2 comparison
status is recorded in CDCL_L2_COMPARISON.json under the exact requested condition.
No fresh rung or Eye run starts here. Any future actual-input recovery still
requires the owner's frozen 98% plus proven-equivalence gate and matched nulls.

Compact receipts, source and commands are in this result directory; all bulky
inputs, executable, solver snapshots and outputs are ignored and SHA/size-pinned
in GENERATED_MANIFEST.json. AUDIT.json checks source/packet/output pins and every
returned witness. The staged artifact-budget check and commit/push complete the
closeout; no research-map build or shared-ledger edit is performed by lane 3.

NEXT: {nxt}
'''
(R/'notes/KNOWN_TEXT_CDCL_ABLATION_20261029.md').write_text(report)
pending=f'''# Step288 pending Tier 1 rows

The unchanged known-text propagator fits {fits['L2']}/4 development packets with S and readers supplied; the ablation outcome is {ab['outcome']}. The independent CDCL encoding passes all ten tiny exact-set fixtures and twelve full-size controls, then fits {de['solved']}/4 full-size development packets; no readable text or recovery-gate credit appears.

| ID | Hypothesis | Expected observation | Test | Result | Numerical receipt |
|---|---|---|---|---|---|
| step288-ablation | Supplying shuffle and readers removes the m8 propagator bottleneck | At least2/4 L2 complete legal exact fits | Frozen v2; four step123 packets,240s each; conditional L1s/L1r; corrupt components | UNCLEAR / {ab['outcome']} | L2 {fits['L2']}/4; see notes/KNOWN_TEXT_CDCL_ABLATION_20261029.md |
| step288-cdcl | Conflict learning makes the full known-text m8 trajectory model tractable | At least3/4 legal exact317-character fits | Exact10-fixture gate;12 supplied-key/invalid controls; frozen4x1200s CDCL | {'SIGNAL for synthetic feasibility only' if de['pass_gate'] else 'UNCLEAR / bounded development FAIL'} | {de['solved']}/4 fits; at least{conflicts} conflicts; {cegar} recorded CEGAR rounds/{cuts} cuts (last-case final counters unavailable); no Eye fit or gate credit |

NEXT: {nxt}
'''
(R/'notes/pending/step288_IDEAS_ROWS.md').write_text(pending)
clock('final audit, report, pending rows and manifest complete')
print(json.dumps(summary,indent=2))
