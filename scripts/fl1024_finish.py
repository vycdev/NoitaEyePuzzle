"""Final report and manifests after the frozen gate and its conditional Eye run."""
from fl1024_common import *
def main():
 clock('stage5_finish_start');p=read(R/'PRICE1024.json');c=read(R/'CONTROLS1024.json');g=read(R/'GATE_RESULT1024.json');e=read(R/'EYE_RESULT1024.json');rec=read(R/'RECOUNT1024.json');a=read(R/'RESERVATION_AUDIT1024.json');easy=read(R/'EASIER1024.json')['rows'];pilot=read(R/'PILOT1024.json')['rows']
 # Earlier sources/assets and the frozen current consumer are preserved.
 preserved=[]
 for z in read(R/'PINS1024.json')['files']:
  path=Path(z['path']);path=path if path.is_absolute()else ROOT/path;assert sha(path)==z['sha256'],path;preserved.append(dict(path=z['path'],sha256=z['sha256']))
 freeze=read(R/'GATE1024.json')
 for n,h in freeze['scripts'].items():assert sha(ROOT/n)==h,n
 assert sha(ROOT/'scripts/fl1024_relation.cpp')==freeze['native_source_sha256']and sha(G/'engine_S')==freeze['engine_sha256']
 write(R/'PRESERVATION1024.json',dict(passed=True,earlier_pins=preserved,frozen_gate_scripts_unchanged=True,raw_eye_read_only_if_gate_passed=bool(g['passed']or not e['packet_read_for_conditioning']),shared_files_not_edited=True))
 files=[dict(path=str(q.relative_to(ROOT)),bytes=q.stat().st_size,sha256=sha(q))for q in sorted(G.rglob('*'))if q.is_file()and q.name!='GENERATED_MANIFEST1024_DETAILS.json']
 manifest=R/'GENERATED_MANIFEST1024_00.tsv';manifest.write_text('sha256\tbytes\tpath\n'+''.join(f"{z['sha256']}\t{z['bytes']}\t{z['path']}\n"for z in files));write(R/'GENERATED_MANIFEST1024.json',dict(files=len(files),bytes=sum(z['bytes']for z in files),manifest=manifest.name,sha256=sha(manifest),seeds='1024xxxxxx;ANNEALseed1024100000;sourcecatalog1024000030;gate1024300000/1024310000/1024400000 formulas inGATE1024;Eye1024900004..1024900007',dependencies='Python3.12,numpy,clang++;noinstall',regenerate_native='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/fl1024_regenerate.py',one_shot_sequence='stage0,sources(initial),build,controls,pilot,io_replay,qualify,certificate_controls,sources reserve,freeze;commit/push;gate;conditional eye nulls then eye;anatomy/rank_replay;request;recount;finish',reproduction_note='All scripts fl1024_. Prior exact inputs/fixtures are read-only at the pin/call paths. Original active pilot used allfour-easier guard; ADMINISTRATIVE1024corrected designatedthree before easiercalls and qualify applies it without search rerun. No reproduced search counts as a fresh gate. Bulk remains ignored.'))
 mins=elapsed()/60;write(R/'ACCOUNTING1024.json',dict(start_utc=START.isoformat(),checkpoint_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_minutes=mins,conservative_machine_minutes=mins,machine_limit_minutes=210,awake_limit_minutes=240,reserved_closeout_minutes=20,numerical_workers=1,native_child_wall_seconds=sum(z['wall_seconds']for z in records(G/'CALLS1024.jsonl')),helpers_remaining=0))
 hard=[]
 for v in ['L','S','LS']:
  rr=[]
  for bid in ['PG52999','PG78723']:
   z=next((z for z in pilot if z['variant']==v and z['book']==bid),None)
   rr.append(f"{z['first_truth_seconds']:.3f}s / {z['nodes_to_truth']:,}nodes"if z and z['truth']else f"capped {z['seconds']:.3f}s / {z['nodes']:,}nodes"if z else'not admitted / not run')
  hard.append(f"|{v}|{rr[0]}|{rr[1]}|")
 easytable='\n'.join(f"|{z['book']}|{z['first_truth_seconds'] if z['truth']else'censored'}|{z['nodes_to_truth']if z['truth']else z['nodes']}|{z['status']}|"for z in easy)
 grades='\n'.join(f"|{z['plant']}|PG{z['book']}|{z['correct']}/1027|{z['passed']}|{z['keys']}|"for z in g['grades'])
 an=read(R/'ANATOMY1024.json')if(R/'ANATOMY1024.json').exists()else None
 ant='\n'.join(f"|{z['variant']}|{z['book']}|{z['bindings']}|{z['nonfirst']}|{z['sum_rank_minus_one']}|{z['max_rank']}|"for z in an['rows'])if an else'Not required after successful development qualification.'
 readable=e.get('readable',False)
 nexttask=('Inspect the structural differences between the 408 rejected Finnish relation forms and the language-ordered 151-letter opening family on fresh synthetic controls.'if e.get('complete')and not e['eye_keys']else'Benchmark a new frozen L control/pilot separating full-size truth recovery from reduced complete-set validation, then test the hard relation plants.')
 report=f'''# Finnish language ordering and suffix reachability — step 1024

{'ALERT: readable Eye text appeared; see the exact preserved candidate and replay receipts.'if readable else'Readable text appeared only in synthetic plants, controls and truth-supplied diagnostics. No readable Eye text appeared.'}

Start **{START.isoformat()}**, lane3; closeout checkpoint **{mins:.3f} conservative machine and awake minutes**. All elapsed UTC seconds, including orchestration, model loading and Git, are charged. One serial numerical worker; 210 machine minutes including20reserved for closeout and a four-hour awake ceiling. ACCOUNTING1024 records the charge. Owned files are scripts/fl1024_*, results/finnish_language_relation_1024_20261104/, this note and notes/pending/step1024_IDEAS_ROWS.md. Shared ledgers, maps, README, AGENTS and other pending files are untouched.

## Pins, sources and freshness

PINS1024 authenticates the1022Jconsumer andPRUNE1022, GATE1017/GATE1022,1019P1source and MODELS1013order5 assets, independent physical implementation,1011checker and959nullbuilder. The933packet SHA is92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f. Stage0 hashed it without parsing. Initial pins/reservation audit completed in3.061minutes and controls in6.432minutes. The initial audit covered12,166committed metadata files across the historical3clones; an exact-path inventory later found all15ownerclones. The pre-gate refresh covers **{a['metadata_files']:,} manifests across15clones**, including used_ids and1021/1023pins, before choosing or generating any fresh plant. The initial snapshot is retained. Duplicate Git blobs are parsed once, while every manifest path and commit stays in the audit. This full-clone supplement occurred after the requested Stage0deadline and before freshbook selection; it is disclosed rather than backdated.

Fresh Finnish books: **PG56493, PG74766, PG68948, PG48755**, language-verified and >20,000normalized characters, disjoint by used/reserved identity and raw/normalized/collapsed SHA. Source texts and raw catalog remain ignored. Later concurrent reservations can qualify freshness; no uncommitted source manifest is claimed audited. No fresh book trained a language model.

The task wording calls PG78723Finnish, but the pinned PROFILE78723input isA27 and1016/1017classify it asEnglish. That packet remains unchanged and uses the pinnedA27English model in L diagnostics; PG52999usesA30Finnish. The three easier Finnish truths are the prior1022Jsuccesses PG53397/52687/38133. PG52989is measured as an additional diagnostic. ADMINISTRATIVE1024records this correction **before** the easier calls. The original controller retained an unnecessarily stronger allfour-easier qualification; PRICE_CONTROLLER_ORIGINAL1024is preserved, and qualify applies the requested designated-three rule without another search or changed truth grade. No gate output is retried or regraded.

## Variants, proof and controls

**S passes; L is dropped; LS is not admitted.** All variants retain J. L uses1019P1's1:4ANNEALthenLDSportfolio, preserves the relation consumer's MRV label and every origin-site choice, and ranks local letters plus forced continuations by the pinned fifth-order model. It does not substitute P2H_SEED. S transports supersets of possible origin sites through remaining suffixes; only an empty set refutes. Losing correlations only admits extra paths, and reaching the32768-transition allowance or saturation returns MAYBE. SOUNDNESS1024.md gives the induction and completeness proof. The unchanged exact consumer alone emits keys. No heuristic score cuts a state.

S matches **12/12 complete reduced sets** against BASE/J and an independent physical oracle, **4/4 English truths**, and **20/20 Finnish negatives**, exhaustive. Reset and deliberately unconditional unsound-prune faults change the answer set and are caught; reversed-language-order fault5preserves all12complete sets. Fault5is passive for S, which has numeric ordering, and supplies no validation of L's ranking. No failed variant is repaired after exposure.

L matches all12complete reduced sets and emits the expected English EN0truth at **0.384540seconds / one exact node**, but its complete census caps at **10.0148native seconds /185,344nodes**. The self-imposed control freeze demanded an exhaustive census even for full-size English truth controls, stronger than the task's complete-set requirement on reduced cases. This limitation is preserved as a failed control, with no retry, larger cap, regrade or solver repair. The remaining full-size L controls/faults were not reached. The failure does not demonstrate a lost answer or slow first-truth recovery. LS is excluded by the explicit both-variants-pass rule. Two compiler fixes preceded all controls: declaration placement and a byte-to-int cast.

S never consults language values. Passing '-' instead of reading its unused100MBmodel preserves all4English truth sets and20Finnish empty sets and every non-clock native counter; IO_REPLAY1024records the complete replay. The binary, suffix bound, J, candidate order, seed and native caps remain identical. This I/O boundary was frozen before freshplants and saves roughly a second of unnecessary loading per call.

## Positive development and frozen C

All development is exposed synthetic work with zero gate credit. Full729/900keyword domains are used; the hard(25,7)keyword is not supplied to recovery calls. Each output is sealed before its answer comparison. Censored time to truth is never imputed from a cap.

|Variant|PG52999|PG78723|
|---|---|---|
'''+ '\n'.join(hard)+f'''

|Exposed Finnish truth|First exact truth seconds|Nodes to truth, or final if capped|Status|
|---|---:|---:|---|
{easytable}

S recovers one hard truth and all three designated easier truths; **C=600seconds** is the smaller allowed cap that works, because PG78723first recovers after300seconds. The extra PG52989miss does not add an owner-gate prerequisite. PRUNE1024freezes S,32768-transition suffix allowance, unchangedJ/numericMRVorder, no model loading, seed1024100000and C600.

## Fresh Finnish gate

PRUNE1024, GATE1024 and EYE_RUN1024were pushed at **222dd5afc5338927e18bc4937106606072fc4fcc before any fresh plant**; FREEZE_PUSHED1024verifies it. The unchanged1017design chooses four uniform original real forms, each among20wrong effective entries with two matched structural nulls and identical21guesses:252calls,248negatives. Four true positive calls run first. The previous first-plant estimator is removed. Stop after two no-witness positives or60machine minutes; unrun work isUNKNOWN. All outputs seal before answer comparison. This is procedural separation within one executor, not OS-enforced blinding.

Gate **{g['status']}**: **{g['plant_passes']}/4owner passes**, **{g['calls']}/252calls**, negatives **{g['negative_calls']}/248**, exhaustive empty **{g['negative_empty']}**, negative keys **{g['negative_keys']}**, negative caps **{g['negative_caps']}**, all nonexhaustive censuses **{g['all_caps']}**. Remaining calls **{g['remaining_calls']}** are unrun UNKNOWN. Every emitted key and every plant independently re-encrypts all9bodies. Selection remains lexicographic(w,q) across emitted parent witnesses. The unchanged1011checker certifies every accepted residual; >=98%means>=1007/1027, at least3/4plants, and every negative must exhaust empty. A capped negative fails.

|Plant|Source|Correct characters|Owner pass|Parent keys|
|---|---|---:|---|---:|
{grades}

## Conditional Eye run

Status **{e['status']}**. Eye-parent null calls **{e['null_calls']}/1632**, keys **{e['null_keys']}**, caps **{e['null_caps']}**. Eye calls **{e['eye_calls']}/408**, keys **{e['eye_keys']}**, caps **{e['eye_caps']}**, complete **{e['complete']}**. Consumer conditioning read **{e['packet_read_for_conditioning']}**.

Only a passed owner gate authorizes the dedicated959builder to read the authenticated parent, create four nulls at seeds1024900004..1024900007and independently certify/seal them. Every1632nullcall must exhaust empty before the consumer's single conditioning read and one408-entry A30menu. The40-minute allowance includes construction and allcalls; exact unrun/capped ranges remain in REQUEST_DRAFT_1024. A witness must decode all14freepositions, re-encrypt all9bodies and receive pinned Finnish transliteration inspection plus literal review. Known nine-body skeleton constraints are calibration, not held-out evidence. No unrun or capped setting counts empty.

## Rank diagnostics and independent recount

The following optional diagnostic supplies the planted keyword/naming and earns no recovery credit. Native L/S traces reach each exact planted text, and separate Python replay recomputes the LMRVbranch, conditional fifth-order scores and every rank. Depth57–60frontiers, true/top scores and free-form versus later bindings are retained in ANATOMY1024/RANK_REPLAY1024. Conditional local rank is not global plaintext rank; more nonfirst bindings than the active LDSband prevents visiting the true path. L was dropped before a hard recovery pilot, so these traces do not claim what its600second budget would recover.

|Order|Truth|Bindings|Nonfirst|Sum(rank−1)|Maximum rank|
|---|---|---:|---:|---:|---:|
{ant}

Separate RECOUNT1024 verifies **{rec['total_native_calls']}native calls**, **{rec['fullsize_witnesses_physically_replayed']}full-size witness/plant replays**, **{rec['characters_reencrypted']}characters**, **{rec['reduced_witnesses_physically_replayed']}reduced witness replays** and recomputes all12complete physical oracles without another search. Truth-supplied diagnostics and injected-fault outputs receive no recovery credit. Matched gate nulls are rebuilt byte-for-byte and independently checked. PRESERVATION1024verifies all earlier pins and frozen consumer code. All bulk inputs/outputs, binaries, sources and metadata remain ignored with SHA/size rows in GENERATED_MANIFEST1024_00.tsv.

No package install, private fixture, historical Eye answer, game/save/login, other-clone write, jl964/long-job access, contact/external research post, unrelated-process intervention, settings, power or event logs occurred. Python was absent from this shell's PATH, so successful runs use /Users/vycdev/eyeloop/venv/bin/python explicitly. Git publication is the requested repository push. Staged artifact-budget checks pass; lane1owns ledger folding and the research map. Capped recovery is UNKNOWN for model exclusion and supplies no cipher SIGNAL or Tier2promotion.

NEXT: {nexttask}
'''
 (ROOT/'notes/FINNISH_LANGUAGE_RELATION_20261104.md').write_text(report)
 pending=ROOT/'notes/pending/step1024_IDEAS_ROWS.md';pending.parent.mkdir(parents=True,exist_ok=True)
 pending.write_text(f'''S's sound suffix bound preserved every control answer and recovered the exposed English hard truth at 436.263 seconds, qualifying at C=600 with the three designated Finnish truths. The fresh Finnish gate produced {g['plant_passes']}/4 owner passes; the conditional Eye run made {e['null_calls']} null and {e['eye_calls']} Eye calls, with {e['eye_keys']} Eye keys and no readable Eye text.

|Tier|Hypothesis|Test|Result|Numerical receipt|
|---|---|---|---|---|
|1|Sound suffix reachability makes complete relation naming practical at600seconds|12finite complete sets,4English truths,20Finnish negatives,exposedpositivepilot and frozen freshFinnishgate|UNCLEAR|Scontrols pass;hard1/2;3/3designatedFinnishtruths;gate{g['plant_passes']}/4;[report](../FINNISH_LANGUAGE_RELATION_20261104.md)|
|1|P1language order can reorder the complete relation consumer|12finite complete sets and EnglishEN0censuscontrol|UNCLEAR|12/12sets;truth .384540s;10.0148scensuscap;L dropped unchanged;LS notadmitted|
|1|The408-entryA30effective relation menu admits an Eye key|Frozen conditional959nulls-first sweep|{'UNCLEAR'if not e['complete']else'NOTHING'}|null{e['null_calls']}/1632,Eye{e['eye_calls']}/408,keys{e['eye_keys']},caps{e['eye_caps']};unrunUNKNOWN|

NEXT: {nexttask}
''')
 clock('stage5_finish_checkpoint',machine_minutes=elapsed()/60,readable_eye=readable)
if __name__=='__main__':main()
