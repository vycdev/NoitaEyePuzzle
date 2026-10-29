"""Task-owned receipt/report delivery; never updates shared ledgers or maps."""
import ast, datetime as dt, hashlib, json, subprocess, sys
from pathlib import Path
import run as R
C=R.C;ROOT=R.ROOT;OUT=R.OUT;GEN=R.GEN
def read(name):return R.read(name)
def interval(xs,digits=3):return '–'.join(f'{v:.{digits}f}' for v in xs)
def fail(s):return ', '.join(s['failed']) or 'none'
def tidy_markdown(text):
 """Space compact numeric prose while preserving exact code, paths and hashes."""
 import re
 protected=[]
 def hide(m):
  protected.append(m.group());prefix=' ' if m.start() and text[m.start()-1].isalnum() and not m.group().startswith('](') else ''
  return prefix+'\x00'+chr(0xe000+len(protected)-1)+'\x00'
 text=re.sub(r'```[\s\S]*?```|`[^`\n]*`|\]\([^)]+\)|(?:notes|results|scripts)/[^\s)]+|[a-f0-9]{64}|\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z|\d+(?:\.\d+)?[eE][+-]\d+|marathon8b',hide,text)
 text=re.sub(r'(?<=\d)(?=[A-Za-z])',' ',text)
 text=re.sub(r'(?<=%)(?=[A-Za-z])',' ',text)
 words='a|only|The|the|All|all|Every|every|respectively|and|are|have|has|gives|at|is|from|first|includes|another|receive|requires|lane|Tier|length|lag|period|step|ranks|medians|joint|Namespaces|unused|least|by|remaining|membership|fresh|default|pilot|descriptive|frozen|Both|both|two|Two|Binding|Default|exact|predeclared|crosses|finds|with|on|uses|main|law|central|binomial|saturates|historical|Python'
 text=re.sub(r'\b('+words+r')(?=\d)',r'\1 ',text)
 text=re.sub(r'\bn(?=\d)','n=',text)
 text=text.replace('useslog','uses log').replace('Alog','A log').replace('flatness,b,T_b','flatness, b, T_b').replace('T_bcalculations','T_b calculations').replace('one-sidedMWp','one-sided MW p').replace('95%CP','95% CP').replace('synthetic32','synthetic 32').replace('Step89','Step 89').replace('’s95','’s 95').replace('of.6','of 0.6').replace('b6/','b 6/').replace('CP.','CP 0.').replace('cap_seconds10800','cap_seconds 10800').replace('full64','full 64')
 for i,value in enumerate(protected):text=text.replace('\x00'+chr(0xe000+i)+'\x00',value)
 return text
def manifest():
 rows=[]
 for p in sorted(GEN.rglob('*')):
  if p.is_file():rows.append(dict(path=str(p.relative_to(OUT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
 R.save('GENERATED_MANIFEST.json',{'files':rows,'total_bytes':sum(x['bytes'] for x in rows),'bulk_ignored':True})
def report():
 C.checkpoint('delivery_before');R.pincheck()
 v=read('VALIDATION.json');assert v['all_pass']
 default=read('DEFAULT_CARDS.json')['summary'];pilot=read('PILOT.json');mech=read('MECHANISM.json')['encoders'];extra=read('MECHANISM_SUPPLEMENT.json');tails=read('POOLED_TAILS.json')['encoders'];onsets=read('ONSET_SUPPLEMENT.json')['encoders'];group=read('GROUP_AUDIT.json')['encoders']
 frozen=read('FREEZE.json')
 for f in frozen['driver_hashes']:assert hashlib.sha256((OUT/f['path']).read_bytes()).hexdigest()==f['sha256']
 names=['quantile','flat','midranks','rho','scalars','exact_ae','directed','noncommuting','triangles','closures','score','summarize']
 def bodies(p):return {n.name:ast.dump(n,include_attributes=False) for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)}
 a,b=bodies(ROOT/'scripts/card_redteam_20261029.py'),bodies(ROOT/'scripts/marathon8b_card_20261029.py');assert all(a[n]==b[n] for n in names)
 provenance=json.loads((ROOT/'results/marathon8b_20261029/PROVENANCE.json').read_text());imports=[]
 for f in provenance['code']:
  assert hashlib.sha256((ROOT/f['path']).read_bytes()).hexdigest()==f['sha256'];imports.append(f)
 R.save('SOURCE_AUDIT.json',{'preexisting_step87_code_pins':imports,'all_match':True,'frozen_driver_hashes_match':True,'step82_scoring_AST_matches':names,'synthetic_only':True,'private_fixture_or_scratch_access':False,'raw_or_cached_eye_packet_read_or_hash':False,'new_eye_statistics':0,'owner_recovery_gate_credit':0,'writes_only_task_results_requested_report_and_pending':True,'helpers':'one single-thread Node child plus waiting Python controller; numeric/UV pools1, all awaited; no unrelated-process operations'})
 elapsed=C.checkpoint('report_checkpoint')
 text=['# Route-lock follow-up — October 29, 2026','',
 '**No readable Eye plaintext appeared.** Both S01 and S02 replicate their b failure under the frozen pooled-tail rule. A conditional phase-conjugacy law is proved, but it explains only6.63%/12.67% of complete detected passages, below the80% mechanism target. Neither fixed copy-dose arm passes the binding power pilot; all fresh128dose cards are skipped as **dose too weak to tell**. This is a synthetic supplied-key result, with no Eye fit, new Eye statistic, recovery-gate credit or cipher identification.','',
 'UTC start **2026-10-29T10:27:34Z**; three-hour measured-awake cap includes preparation, waits and delivery. Charge is max(UTC elapsed, same-venv monotonic elapsed plus initial charge); the owner declares this Mac never sleeps. Every stage has before/after checkpoints. Report checkpoint **'+f'{elapsed:.3f}'+'seconds**; final Git/check time remains charged. [Clock](../results/route_lock_followup_20261029/CLOCK.jsonl).','',
 '## Freeze and historical oracles','',
 'The [protocol](../results/route_lock_followup_20261029/PROTOCOL.json) SHA256 is `'+frozen['protocol_sha256']+'`, frozen before the first new or regenerated packet. [FREEZE](../results/route_lock_followup_20261029/FREEZE.json) preserves the hash of an unexecuted initial draft and its pre-plant correction: D2 uses a causal forward copy, guaranteeing exact repeated substrings even when length30overlaps lag28by2positions. No plant, outcome or arm was inspected before that correction. Namespaces89000000/89100000/89200000/89300000 are disjoint from83/85/86/87/88; the unused89300000dose namespace remains undrawn.','',
 'S01/S02 codec, step76sampler, step82m8/full codec, detector and card-v2 scorer are imported unchanged and hash-pinned. Only scorer output/clock globals are rebound to task-owned paths. Card SHA256 `151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb`; the12scoring function ASTs also match step82. All256regenerated step87route packet lines match the old saved bytes, all256score fields reproduce, and the preselected first4of each route codec pass bit-for-bit oracles. [Oracles](../results/route_lock_followup_20261029/ORACLES.json), [source audit](../results/route_lock_followup_20261029/SOURCE_AUDIT.json).','',
 '## Mechanism: exact conditions and limits','',
 'Write the common output labelling as Λ and σδ(Λ[x])=Λ[x+δ]. S01 preserves this relation on every shared continuation once its three-event grant queues agree and previous outputs are related. Equality of the entire alphabet bank in phase-normalized coordinates gives a sufficient entrance condition. S02 reduces exactly to z=h+token, with increment s[a]+a+1 on ordinary letters and s[a]−a−1 on space; previous-output exclusion is its only other effective state. Equal normalized previous outputs, or equal alphabet banks at entry, preserve the same σδ relation.','',
 'There is **no universal finite state-convergence length**: S01 has a legal period4grant/deny queue cycle with two copies permanently one step apart; S02 has a legal zero-increment letter whose two exclusion states alternate forever. These witnesses refute unconditional convergence to the specified phase relation, without ruling out a different relabelling on a constant-letter stream. The complete induction, equations and scope are in [MECHANISM_LAW](../results/route_lock_followup_20261029/MECHANISM_LAW.md).','',
 '| Supplied-key measure,32packets each | S01 | S02 |','| --- | ---: | ---: |']
 for name,key in [('Detected canonical passages','passages'),('Entire identical-plaintext passages','exact_plaintext_passages'),('Entire passages proved by the strict law','strict_whole_law_explained'),('Entire maps agreeing with predicted cyclic map, descriptive','whole_cyclic_map'),('Shared plaintext runs≥8','shared_runs_ge8'),('Runs reaching sufficient-law condition','synchronized_runs'),('Censored before run end','censored_runs'),('Sufficient-law onset median, consumed characters','onset_median'),('Noncommuting comparisons','noncommuting_total'),('Timed triangle failures','timed_triangle_failures')]:text.append(f'| {name} | {mech["S01"][key]} | {mech["S02"][key]} |')
 text+=['',f'The frozen whole-passage explained fractions are **39/588=6.63%** and **131/1034=12.67%**; respectively93.37%/87.33% remain unexplained by this law. Even allowing every entire window whose arrows happen to follow the predicted cyclic map gives only73/588=12.41% and174/1034=16.83%. The80% mechanism target fails for both. A detected maximal window can extend beyond a genuine copied/synchronized core; a proved tail does not certify its ends. There are177/588S01 and509/1034S02windows containing certified tails of at least24characters. [Mechanism counts](../results/route_lock_followup_20261029/MECHANISM.json), [supplement](../results/route_lock_followup_20261029/MECHANISM_SUPPLEMENT.json).','',
 'Onsets above are the sufficient-law entrance times among runs that reach that condition, including short remaining suffixes; full histograms and censoring are retained. A separate replay requiring at least8remaining outputs gives observed σ-suffix medians4/0and sufficient-law medians5/0for S01/S02. Arbitrary finite-bijection suffix medians1/0are also reported, but those may be incidental and do not establish a state law. No one of these distinct notions is substituted for another. [Onset distributions](../results/route_lock_followup_20261029/ONSET_SUPPLEMENT.json).','',
 'All588S01and1034S02passage maps are well-defined partial bijections. The timed triangle C∘A=E holds by construction on its aligned positional support, independently of encoder; zero failures are therefore not independent evidence of synchronization. All2602/6901noncommuting comparison failures involve at least one map outside the common cyclic group. An independent audit of every possible phase delta finds73S01and180S02whole cyclic maps, with0failures on241/1324defined two-order opportunities. Thus this law does not explain the complete noncommuting fingerprint. [All-delta group audit](../results/route_lock_followup_20261029/GROUP_AUDIT.json).','',
 '| Key encoding upper bound | S01 EN/FI bits | S02 EN/FI bits |','| --- | ---: | ---: |',
 '| Used mechanical parameters | 1005.828 /1024.900 | 591.928 /611.001 |','| After exact initial-phase/output-label gauge | 999.453 /1018.525 | 585.553 /604.626 |','',
 'S01 uses2log₂(83!)+Alog₂82+log₂83bits; S02 useslog₂(83!)+Alog₂82+log₂83. Unused generated fields and S02priority are excluded. Initial phase is absorbed into Λ exactly. These are conservative parameter-encoding upper bounds, not entropy or attack-work estimates; further equivalences can reduce them. **Zero key bits were deduced from ciphertext** here, and no required attacker bit count or lower bound is established. The attacker needs only an observationally equivalent effective key.','',
 '## Binding64-packet copy-dose pilot','',
 'All cohorts are32EN/32FI. D1 invokes the unchanged sampler with optional membership1.2instead of.6, saturating its Bernoulli probability at1.0; its conditional position draws retain the sampler’s own random-consumption behavior. D2 adds one exact in-body repeat per body, uniform length25–30and lag28–35, preserving lengths and the opening tree; it may overwrite an original optional/forced motif. Trial-paired sources are identical across ciphers. Both definitions were fixed before plants.','',
 '| Arm / control | Default b median | Dose b median | One-sided MW p | Lever |','| --- | ---: | ---: | ---: | --- |']
 for x in pilot['tests']:text.append(f'| {x["arm"]} / {x["id"]} | {x["default_median"]:.3f} | {x["dose_median"]:.3f} | {x["raw_one_sided_p"]:.6g} | FAIL |')
 text+=['','The binding rule requires a higher median and p<.01in at least one of these four fixed tests. None qualifies. All four raw p-values are reported without a new multiple-testing claim. No arm was retuned or selected. [Pilot](../results/route_lock_followup_20261029/PILOT.json).','',
 '| Default pilot card, n64 | Failed items | Joint structure |','| --- | --- | ---: |']
 for ident in ['S01','S02','m8','full']:
  s=pilot['summary']['default/'+ident];text.append(f'| {ident} | {fail(s)} | {s["joint"][0]}/64 |')
 text+=['','S02’s descriptive64-packet pilot passes; the independently frozen256-packet confirmation below fails b. A pilot pass is not a fresh confirmation or a cipher identification.','',
 '## Default256-packet confirmation','',
 'Each encoder has128EN/128FI. Inclusive empirical endpoints are ranks7/250; structure requires≥26/256for each item. Every scalar and structure item is reported; there are no closure caps.','',
 '| Scalar, stored exact Eye value | S01 central95% / verdict | S02 central95% / verdict |','| --- | --- | --- |']
 for k,eye in C.SCALARS.items():
  s1=default['default/S01']['scalars'][k];s2=default['default/S02']['scalars'][k]
  text.append(f'| {k}, {eye:.12g} | {interval(s1["central95"],6)} / {"PASS" if s1["pass"] else "FAIL"} | {interval(s2["central95"],6)} / {"PASS" if s2["pass"] else "FAIL"} |')
 text+=['','| Structure item / threshold | S01 hits/256 | S02 hits/256 |','| --- | ---: | ---: |']
 for k,n in C.THRESHOLDS.items():text.append(f'| {k} ≥{n} | {default["default/S01"]["structure"][k]["hits"][0]} | {default["default/S02"]["structure"][k]["hits"][0]} |')
 text+=['','Both pass all six individual structure frequencies and five of six scalars; **only b fails**. Joint structure is **26/256S01**, **119/256S02**; adjacent doubles and timed triangle failures are zero. Neither whole card passes. The joint frequency is reported separately from the card’s six individual frequency conditions. [All item receipts](../results/route_lock_followup_20261029/DEFAULT_CARDS.json).','',
 '## Pooled tails:128historical+256fresh per encoder','',
 '| Encoder / scalar | Plants≥stored exact Eye | Fraction | Exact binomial95% CP interval |','| --- | ---: | ---: | ---: |']
 for ident in ['S01','S02']:
  for k in ['b','flatness','T_b']:
   x=tails[ident][k];text.append(f'| {ident} / {k} | {x["k"]}/{x["n"]} | {100*x["fraction"]:.3f}% | {100*x["clopper_pearson95"][0]:.3f}–{100*x["clopper_pearson95"][1]:.3f}% |')
 text+=['','Both pooled b fractions are below the predeclared2.5%cutoff, so both b failures are **REPLICATED** by that point-fraction rule. S01’s95%interval crosses2.5%, so this is not a95%population exclusion; S02’s upper limit is2.266%. The intervals and verdict are conditional on the frozen source/key prior, not universal cipher-family exclusions. [Pooled tails](../results/route_lock_followup_20261029/POOLED_TAILS.json).','',
 '## Copy-dose card verdicts','',
 '| Arm | S01 fresh128 | S02 fresh128 | m8 fresh128 | full fresh128 |','| --- | --- | --- | --- | --- |','| D1 | SKIPPED | SKIPPED | SKIPPED | SKIPPED |','| D2 | SKIPPED | SKIPPED | SKIPPED | SKIPPED |','',
 'All are skipped because the binding lever failed: **dose too weak to tell**. The m8/full64-packet dose pilots were scored and retained; they are not substituted for the unrun fresh128cards. No dose-arm CANDIDATE exists to prompt n400confirmation. [Skip receipt](../results/route_lock_followup_20261029/DOSE_CARDS.json).','',
 '## Validation and delivery','',
 f'**{v["packet_roundtrips"]}scored packets /{v["roundtrip_characters"]}characters** all roundtrip under supplied keys, with zero adjacent doubles, correct lengths/labels/opening tree and replayed partial bijections. This includes1088new plants and256regenerated historical packets. Trial/arm source hashes match across ciphers; every cohort is language-balanced with distinct keys. Twenty seeded-random packets receive60independent flatness,b,T_bcalculations; maximum absolute error is{v["max_absolute_error"]:.3g}. Two128-packet reference files replay byte-for-byte, for another256supplied-key roundtrips. [Validation](../results/route_lock_followup_20261029/VALIDATION.json).','',
 'The unchanged card uses only its stored exact Eye scalar values; no raw/cached Eye packet was opened or hashed and no new Eye statistic was computed. No unknown-key fit, private fixture, scratch traversal, historical plaintext answer, game/saves/login, download/install, contact, external research post, other-process intervention, settings or power/event-log access occurred. One single-thread Node child plus a waiting Python controller at a time; all helpers finish. Public corpus reads in lane1are read-only and hash-pinned. All caches/temp/bulk files remain in this task’s ignored generated directory. Shared IDEAS/README/AGENTS/map files and the other lanes’ result directories are untouched.','',
 'The task-owned [pending rows](pending/step89_IDEAS_ROWS.md) supply Tier1entries and a two-sentence summary for lane1. [Reproduction](../results/route_lock_followup_20261029/REPRODUCE.md), [bulk size/SHA manifest](../results/route_lock_followup_20261029/GENERATED_MANIFEST.json), [checks](../results/route_lock_followup_20261029/CHECKS.json). No shared map build is run.','',
 'NEXT: Decompose S01/S02’s noncyclic detected passages into synchronized copied cores, exclusion-boundary extensions and incidental matches on fresh synthetic packets with matched controls.','']
 (ROOT/'notes/ROUTE_LOCK_FOLLOWUP_20261029.md').write_text(tidy_markdown('\n'.join(text)))
 pending='''# Step 89 pending Tier 1 rows

S01/S02 preserve a proved conditional phase-conjugacy law, but it explains only 39/588 and 131/1,034 complete detected passages; the default b failure replicates at pooled 6/384 and 3/384 under the frozen rule. Neither fixed copy dose moves b at the binding threshold, so both fresh dose-card arms stop as “dose too weak to tell”; no readable Eye plaintext, fitted key or new Eye statistic appears.

| Tier | Scope | Result | Evidence / limit |
| --- | --- | --- | --- |
| 1 | Step89 route-lock synchronization, supplied-key synthetic32per encoder | Informative mechanism failure: strict whole-passage law6.63%S01/12.67%S02; medians5/1 shared characters among synchronized runs; no universal finite state-convergence length | 588/1034partial bijections; law-group maps commute, all2602/6901noncommuting failures involve a noncyclic map; timed triangles positional. No cipher SIGNAL. |
| 1 | Step89 fresh default256each + step87main128each | Both fail only b; all six structure items pass; joint26/256and119/256 | Pooled b6/384=1.5625% (95%CP.5755–3.3697%) and3/384=.78125% (.1614–2.2661%); frozen point-fraction replication, not universal exclusion. |
| 1 | Step89 fixed D1/D2 source-dose pilot64per control/arm | Binding lever fails all four comparisons, minimum one-sidedMWp=.117197 | D1=.6→1.2optional membership (saturates1); D2one length25–30/lag28–35in-body repeat/body. All fresh128dose cards SKIPPED, no arm selected or retuned. |

Report: notes/ROUTE_LOCK_FOLLOWUP_20261029.md. Receipts: results/route_lock_followup_20261029/. Synthetic-only; no recovery-gate credit, Eye fitting/statistics, or Tier2promotion. NEXT: Decompose noncyclic detected passages into copied cores, exclusion boundaries and incidental matches on fresh synthetic packets with matched controls.
'''
 (ROOT/'notes/pending/step89_IDEAS_ROWS.md').write_text(tidy_markdown(pending))
 (OUT/'REPRODUCE.md').write_text(tidy_markdown('''# Reproduce step89 route-lock follow-up

Use the delivered commit in a separate checkout; preserve delivered receipts and ignored data. Require Node and the pinned Python3.12venv with SciPy; no package installation or network download is needed. The nine public books are read only from `NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle`, with exact paths/hashes in SOURCE_AUDIT and VALIDATION. No historical research CLI or target adapter is invoked.

Protocol and production code SHA pins are in PROTOCOL.json; retain it unchanged. Its card-v2 SHA is151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb. The preplant definition correction in FREEZE occurred before any packet; retain that history. Only task-owned result paths and the explicitly requested report/pending files are written. Never write into marathon8b, s2_robust_null or sparse_action_solver results.

For a rerun, start with an empty task-owned generated directory; re-anchor CLOCK_BASE.json with current UTC for start_utc/anchor_utc, the absolute venv Python’s `time.monotonic()`, and cap_seconds10800. Empty CLOCK.jsonl. Do not reuse the delivered clock baseline. Retain all protocol/model/scoring/seed settings.

Set OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, VECLIB_MAXIMUM_THREADS=1, UV_THREADPOOL_SIZE=1, PYTHONDONTWRITEBYTECODE=1; set TMPDIR/XDG_CACHE_HOME to task-owned generated/tmp and generated/cache. From repository root run, sequentially:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py oracles
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py mechanism
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/diagnostics.py
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py default
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py dose
node --single-threaded --v8-pool-size=1 results/route_lock_followup_20261029/onsets.cjs
node --single-threaded --v8-pool-size=1 results/route_lock_followup_20261029/group_audit.cjs
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/run.py validation
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/bit_oracles.py
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/deliver.py report
/Users/vycdev/eyeloop/venv/bin/python -B results/route_lock_followup_20261029/deliver.py manifest
```

The scored historical256packet cohort uses the pinned step87main trial/job order; the saved job file itself is ignored. In this delivered clone its original job/packet/score files exist. Without them, reconstruct trials with `balanced(87100000,128)` from run.py and the selected codec order in committed `results/marathon8b_20261029/B_SELECTION.json`, filtering to S01/S02. Generate only these route jobs with unchanged `worker.cjs` historical mode into the step89generated directory, then compare the two route reference files to the SHA/size pins in delivered VALIDATION. No historical/other-lane directory may be written. Exact old per-packet score comparison additionally requires the original score bulk; the eight preselected stored card values and IEEE754hex vectors are committed in ORACLES, but are not a substitute for all256old scores. The delivered run had all original bulk and passed the complete oracle, so no missing-input limitation applies to its results.

The observed lever fails, so `dose` writes a skip receipt and generates no fresh dose cards. A new rerun uses the same seeds and should reach the same branch. Supplementary onset replay and mechanism diagnostics do not change the frozen strict whole-window metric. The scorer caps closures at69or reports UNKNOWN; production receipts contain zero caps, and no unresolved count is made exact.

Every output job file and worker packet file uses task-local ignored paths; packets are exclusive-created. One awaited single-thread Node child plus one Python controller at most. Actual packet counts are in VALIDATION. Stage results and independent checks are deterministic apart from clock/runtime metadata. Run `python scripts/check_artifact_budget.py` on only owned staged files. No research-map build or shared-ledger update belongs to this side lane.
'''))
 manifest();C.checkpoint('delivery_after')
if __name__=='__main__':globals()[sys.argv[1]]()
