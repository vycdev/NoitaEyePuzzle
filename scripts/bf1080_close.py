"""Lane1 report, verbatim pending folds, map, manifest and final delivery."""
from bf1080_common import *
NEXT='Freeze a fact-conditioned RANK7 prose source law and run a fresh pilot and owner gate with the unchanged certified search.'
def fold():
 p=ROOT/'notes/IDEAS.md';data=p.read_bytes();out=read(R/'LEDGER_FOLD1080.json')if(R/'LEDGER_FOLD1080.json').exists()else dict(files=[])
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=q.read_bytes();h=hashlib.sha256(raw).hexdigest();marker=f'<!-- step1080-fold {q.name} sha256:{h} -->\n'.encode();assert marker not in data;data+=b'\n\n'+marker+raw+(b''if raw.endswith(b'\n')else b'\n');assert raw in data;out['files'].append(dict(path=str(q.relative_to(ROOT)),sha256=h,bytes=len(raw),exact_payload_preserved=True));q.unlink()
 previous=[]
 for r in read(OLD/'LEDGER_FOLD1076.json')['files']:
  if 'step1077_'not in r['path']:continue
  name=Path(r['path']).name;marker=f'<!-- step1076-fold {name} sha256:{r["sha256"]} -->\n'.encode();at=data.index(marker)+len(marker);raw=data[at:at+r['bytes']];assert hashlib.sha256(raw).hexdigest()==r['sha256'];previous.append(dict(**r,already_folded_by1076=True,reverified_in_current_ledger=True))
 p.write_bytes(data);out.update(status='PASS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),previous_folds_reverified=previous,policy='Every newly deliveredpendinghandoff appended byte-for-byte with originalSHA256,then only thehandoffdeleted. Step1077was alreadyfolded by1076and its exact payloadis reverified;no duplicate added.');write(R/'LEDGER_FOLD1080.json',out);return out
def manifest():
 import numpy,ijson
 rows=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST1080.json',dict(status='PASS',files=rows,file_count=len(rows),bytes=sum(p['bytes']for p in rows),owned_root=str(G.relative_to(ROOT)),seeds='1080xxxxxx; the four adopted1076Finnishinputs retain1076seeds',dependencies=dict(python=sys.version,platform=sys.platform,numpy=numpy.__version__,ijson=ijson.__version__,ijson_backend=ijson.backend,compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]),regeneration_commands=[PY+' scripts/bf1080_solver.py',PY+' scripts/bf1080_replay.py',PY+' scripts/bf1080_recount.py'],regeneration='The replay command regenerates synthetic plant/key/order/source/null objects from the frozen public bytes and seeds and compares their canonical artifacts. MODEL1080 and SOURCE_ORDERS1080 specify the generators. Saved reference rankings use controls.py engineering and the read-only1076streams. Preserve existing call logs; do not rerun Eye calls. The recount command validates existing certificates and literal witnesses only.',temporary_and_cache_paths='Production subprocesses use generated/bf1080/tmp and generated/bf1080/cache. Initial manual development-compile transient locality is not established; see TEMP_LOCALITY1080.json.'))
def profiles():
 out=[]
 for profile in ['EN_RANK7','EN_ROTATE7','EN_FOLD11','FI_ROTATE7','ORDER_WEAVE3']:
  p=R/f'PILOT1080_{profile}.json';g=R/f'GATE1080_{profile}.json';e=R/f'EYE1080_{profile}.json'
  out.append(dict(profile=profile,pilot=read(p)['summary']if p.exists()else None,gate=read(g)['summary']if g.exists()else None,eye=read(e)if e.exists()else None))
 return out
def document():
 clock('stage6_document_before');rec=read(R/'RECOUNT1080.json');assert rec['status']=='PASS';replay=read(R/'SEED_REPLAY1080.json');assert replay['status']=='PASS';folded=fold();ps=profiles();saved=read(R/'SAVED_CONTROLS1080.json');tiny=read(R/'REDUCED_ORACLES1080.json');history=read(R/'HISTORICAL_REPLAY1080.json');eyes=[p['eye']for p in ps if p['eye']];eclasses=sum(e['classes']for e in eyes);emitting=sum(e['null_emitting']for e in eyes);rows=[];ledger=[]
 for x in ps:
  profile=x['profile'];p=x['pilot'];g=x['gate'];e=x['eye'];pi=f"{p['passes']}/4;{p['correct']}"if p else'not run';ga=f"{g['passes']}/4;{g['correct']}"if g else'not run (pilot not passed)'if p else'not run';ey=f"{e['status']};{e['classes']}classes;{e['null_emitting']}/4nulls"if e else'not run';rows.append(f'|{profile}|{pi}|{ga}|{ey}|');status='NOTHING / EYE_EMPTY'if e and e['status']=='EYE_EMPTY'else'UNCLEAR';ledger.append(f'|2026-11-05 / Tier 1 / 1080-{profile}|Frozen deleted-symbol puzzle chart under free83glyphnaming;certified best-first English/Finnishselection,K5,120secondcap,unchanged1076legality and source law. Fresh pilot and distinct ownergate;all9body exactre-encryption,residualequivalence,and parent-excluding structuralnulls. StructuredWEAVE3also pays for oneof the ten frozen sourceorders.|{status}:pilot {pi};gate {ga};Eye {ey}. Every unresolvedcallfailsrecovery and remainsUNKNOWNfor exclusion. A27v3report-only. Static sourceorderpermutations preserve legality and add no independent Eye coverage.|')
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60;boundary=dict(start_utc=START.isoformat(),report_utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_minutes=elapsed,hard_minutes=210);write(R/'CLOSEOUT1080.json',dict(**boundary,profiles=[dict(profile=p['profile'],pilot=p['pilot'],gate=p['gate'],eye_status=p['eye']['status']if p['eye']else None)for p in ps],eye_calls=len(eyes),eye_classes=eclasses,eye_nulls_emitting=emitting,eye_nulls=4*len(eyes),saved_complete_agreement=saved['complete_agreement'],saved_capped_certified=saved['capped_certified'],native_statuses=rec['native_statuses'],family_statuses=rec['family_statuses'],next=NEXT))
 stageclocks=[json.loads(z)for z in(R/'CLOCK1080.jsonl').read_text().splitlines()];stages=[z for z in stageclocks if z['stage']in ['stage0_complete','stage1_complete','stage2_model_frozen','cohort_graded','eye_parent_sealed','stage5_complete','seed_replay_complete','stage6_recount_complete']]
 table='\n'.join(rows);stage_text='\n'.join(f"- {z['stage']}{' '+z['profile']if'profile'in z else''}: {z['utc']}, {z['awake_seconds']/60:.3f} minutes."for z in stages)
 report=f'''# Certified best-first selection — step 1080, lane 1

No readable Eye text appeared. The {len(eyes)} gated chart or source-order runs returned {eclasses} legal classes, with {emitting}/{4*len(eyes)} emitting Eye-parent nulls. Historical WEAVE3 replays are counted separately. Acceptance alone is not a solve.

UTC start: **{START.isoformat()}**. Report snapshot: **{elapsed:.3f} awake minutes**, under the 210-minute hard limit. This Mac does not sleep, so every elapsed UTC second counts. One numerical worker and one library thread were used; no subagents were spawned. CLOCK1080 records stage and call boundaries. No power settings or event logs were accessed.

## Method and pins

[PINS1080](../results/best_first_1080_20261105/PINS1080.json) pins the 933 framing packet SHA92163ee3, nine body lengths totaling 1027 characters, 36 forks, the 49-cell mask, the 1073 chart encrypters and null builder, the 1074 solver and MODEL, and the 1076 enumerator and selectors. The English order-5 table remains SHA5d1340fb; the Finnish order-4 table remains SHAe3467f69. A27 v3 SHAcc686780 is report-only through the safe preserved 1076 reconstruction. AGENTS.md is unchanged.

[SEARCH_BUDGET1080](../results/best_first_1080_20261105/SEARCH_BUDGET1080.json) freezes K=5 and 120 native seconds before any new plant. There is no enumeration storage cap. [IMPLEMENTATION1080](../results/best_first_1080_20261105/IMPLEMENTATION1080.json) freezes the production bound after engineering on saved synthetic packets. All fresh pilots, gates and Eye calls use those settings.

The 1076 legality equations, singleton all-different propagation and exact Hall feasibility checks are unchanged. Unemitted glyph names have the same ascending unused-rank completion. The reset q is outside all-different and is enumerated after emitted ranks. A class groups identical suffix plaintexts, excluding each body's first character, and receives the best frozen likelihood among its exact q variants. Original clock/MRV/value/q traversal traces preserve 1076 canonical-key ties; plaintext ties use lexicographic rank sequences.

For each partial naming, every legal completion lies inside the computed local source-symbol sets. The initial bound sums the maximum of each frozen ngram term over those sets. Above 4096 local combinations it relaxes the context completely while retaining the admitted current symbol. The tighter bound performs per-body maximum-score dynamic programming over language-model suffix states, relaxing shared naming and q consistency. A 200000-transition limit per body falls back to the initial bound. Both bounds are upper bounds, so their minimum is admissible.

Bound sums use upward nextafter rounding plus a conservative 2n² × max|logP| × machine-epsilon allowance for the difference from the frozen sequential binary64 score. Tables contain finite nonpositive values and the binary uses no fast-math. Every clock is initialized before best-first expansion. CERTIFIED_TOPK requires the maximum unexplored bound to be strictly below the fifth score; equality stays open to resolve ties. Fewer than five classes require exhaustion. EMPTY requires exhaustive legality rejection, or an exact public-framing contradiction. UNRESOLVED earns no ranking, recovery or exclusion credit. These are algorithmic certificates under the pinned implementation, checked against exhaustive small cases and saved full rankings.

The first saved price took about 1.2 seconds. The initial bound capped on a RANK7 packet; the tighter bound certified it in 12.2 seconds. One saved WEAVE3 packet remained unresolved under both bounds. No production settings changed after fresh plants began.

## Required controls

[SAVED_CONTROLS1080](../results/best_first_1080_20261105/SAVED_CONTROLS1080.json) records **{saved['complete_agreement']}/8 exact complete-ranking agreements**, including classes, texts, canonical keys and scores. Of eight previously capped packets, **{saved['capped_certified']} certify and {saved['capped_unresolved']} remains unresolved**. Every returned witness physically re-encrypts all nine bodies. In every certified capped case, every old-prefix class scoring above the certified fifth is present. Full reference scores remain in ignored owned bulk.

[REDUCED_ORACLES1080](../results/best_first_1080_20261105/REDUCED_ORACLES1080.json) checks two instances per chart against all 5040 label permutations and every clock/reset key, under both bounds: 16 top-K comparisons and eight emptiness comparisons agree. All three injected supplied-key or framing faults per chart miss, 12 total. [PARENT_CONTAINMENT_CONTROLS1080](../results/best_first_1080_20261105/PARENT_CONTAINMENT_CONTROLS1080.json) adds 12 exact known-parent feasibility comparisons. [READONLY_PRESERVATION1080](../results/best_first_1080_20261105/READONLY_PRESERVATION1080.json) verifies the saved inputs, outputs and historical pins.

[HISTORICAL_REPLAY1080](../results/best_first_1080_20261105/HISTORICAL_REPLAY1080.json) reproduces EMPTY on both English/Finnish WEAVE3 Eye inputs and all eight Eye-parent nulls. These requested same-setting replays add no new cipher coverage. They all finish before fresh pilots.

## Fresh pilots, gates and Eye outcomes

|Profile|Pilot passes; correct/1027|Fresh gate passes; correct/1027|Eye and emitting nulls|
|---|---|---|---|
{table}

A pass requires at least 1007/1027 correct characters, legal full-body re-encryption by both the planted and selected keys, and a constructive certificate for every residual. Every residual position and both keys are retained in ignored equivalence receipts. A unique plaintext can only pass exactly. Eligibility also retains the frozen 1074/1076 input-fact checks; source failures remain failures without redraw. Each chart needs at least 3/4 pilot passes followed by at least 3/4 fresh owner-gate passes. Every synthetic null is conservatively required to be EMPTY; A27 v3 never supplies a gate threshold.

RANK7 recovers 1027/1027/1018/1027 characters, but two frozen Pearson checks fail at 182.602 and 192.462 against the ceiling of 180, leaving 2/4 eligible passes. FOLD11 has one unresolved search and three input-fact failures, with Pearson values 262.127, 197.796 and 180.500; its pilot is 1/4. Those charts get no fresh gate or Eye run. The English ROTATE7 pilot has one input-fact failure; its fresh gate has one unresolved case and three certified 1018-character recoveries. All nine differences in each such recovery are body-first characters certified by full legal re-encryption, rather than guessed corrections.

Inputs are sealed and pushed before solving. Complete cohort outputs and selections are pushed before a separate grading process reads answers. This is procedural separation by the same executor, not OS isolation or independent-human blinding. Recount verifies the distinct ancestor commits for input, output and grade seals. Four new Eye-parent null outputs are pushed before each sole parent run. Parent outputs are pushed before text readout. More than one emitting Eye-parent null would mean NULL_LOOSE/report-only. The 120-second cap stays below the 30-minute request-draft threshold. No alert is sent externally.

The unchanged 1076 null kernel preserves per-body histograms, lengths, forks, the mask, no doubles and every original detected isomorph pattern. New nulls also receive exact all-clock/free-naming parent-plaintext exclusion checks. An EMPTY full null search independently excludes every possible parent plaintext. This avoids the 1077 common-renaming null problem. The feasibility-conditioned kernel has no claimed mixing rate, p-value or population false-positive rate.

## Fallbacks and limits

The Finnish ROTATE7 pilot uses exactly the four sealed, ungraded 1076 inputs and nulls, without regeneration. Its fresh gate uses four new reserved Finnish prose books. A27 v3 is inapplicable to A30; physical witnesses and empty nulls control admission.

The WEAVE3 fallback freezes alphabetical order, reverse order and eight keyword-mixed orders sampled from the public macOS dictionary before its plants. Order and an equivalent legal key must be recovered, with exact planted family-order agreement recorded and required by this profile. Each whole-family call has one shared 120-second budget. The global top five lies in the union of the ten per-order top fives; completed per-order certificates therefore certify that union.

Reordering the same 27 source letters leaves the allowed rank set unchanged. Every legal rank sequence has a named plaintext under every such ordering. An EMPTY order therefore proves emptiness for the whole family, and even all 27! static source orders. The requested family gate tests language/order recovery, but its empty Eye result repeats the prior fixed-order legality conclusion and adds no independent cipher coverage. RANK7 remains ungated; the next proposed task changes its prospective source-generation law, rather than regrading these failed cases.

[RESERVATIONS1080](../results/best_first_1080_20261105/RESERVATIONS1080.json) and [FINAL_SOURCE_AUDIT1080](../results/best_first_1080_20261105/FINAL_SOURCE_AUDIT1080.json) record explicit books and used_ids. The corrected 1066 filter audits safe committed metadata for 1004 and 1006–1080 and excludes protected namespaces before reads. A refresh precedes new plants. The attempted English browse page returned HTTP400, so 240 fresh numeric candidates were reserved before public-header review. Full subtitles rejected English76071 (mixed verse/prose) and two prospective Finnish plays before any new plant. The initial reviews and audits are preserved in TITLE_REVIEW1080; 41 English prose candidates remain approved, with 32 allocated prospectively to disjoint cohorts. Raw/normalized hashes and training/plant/foreign-ID separation pass. Protected missing scopes are disclosed, not opened.

## Recount and delivery

[RECOUNT1080](../results/best_first_1080_20261105/RECOUNT1080.json) checks **{rec['native_calls']} native calls**, with statuses **{rec['native_statuses']}**, **{rec['retained_native_classes']} retained class witnesses** and **{rec['literally_reencrypted_characters']} re-encrypted characters**. It separately checks {rec['family_calls']} whole-family calls and their union/exhaustion certificates; subcalls do not become independent Eye runs. Scalar ngram sums exactly reproduce every retained score. Literal chart lists independently replay every key and body; input/output hashes, bounds, grades, residuals and seals are recounted. No Eye search is rerun.

[SEED_REPLAY1080](../results/best_first_1080_20261105/SEED_REPLAY1080.json) regenerates {replay['plants']} new plants and {replay['plant_answer_null_checks']} plant/answer/null artifacts exactly, including order draws. Adopted 1076 Finnish inputs are preserved. [GENERATED_MANIFEST1080](../results/best_first_1080_20261105/GENERATED_MANIFEST1080.json) pins ignored bulk, source bytes, binaries, dependencies, seeds and regeneration commands. All temporary/cache/bulk writes stay in generated/bf1080. Historical 1074/1076 data and 1078/1079 owned paths remain read-only; the protected 1009 job/copy is untouched.

Lane 1 folds delivered pending rows verbatim with byte hashes and deletes only the folded handoffs. Step1077 was already folded by1076; its exact 5422-byte payload and SHA36c8608c are reverified without duplication. [LEDGER_FOLD1080](../results/best_first_1080_20261105/LEDGER_FOLD1080.json) lists newly folded handoffs. IDEAS has the Tier 1 rows and five plain-English daily sentences. README and the existing map node are updated; map build/tests and staged artifact checks run before final push. AGENTS gets no new section.

No private fixture or scratch search, historical Eye answer, game/Steam/saves/login, global installation, other-process intervention, system/power setting, event-log access, contact or external research post is used. Only public Gutenberg fetches and authorized Git delivery use the network. All owned helpers finish before delivery. Empty and capped results do not solve or broadly exclude the Eye cipher.

## Clock checkpoints

{stage_text}

NEXT: {NEXT}
'''
 (ROOT/'notes/BESTFIRST_20261105.md').write_text(report)
 daily=f'''<!-- BEGIN_DAILY_STEP1080 -->
## Daily summary — November 5, 2026, step 1080

We built a search that proves which five legal decodings have the best frozen language scores without listing every alternative.
It matches all eight earlier complete rankings and certifies {saved['capped_certified']} of the eight previously capped puzzles after a stronger bound is used where needed.
Fresh invented prose tests keep correct text, exact puzzle replay, shuffled controls and incomplete searches separate.
The {len(eyes)} authorized chart or source-order searches produced {eclasses} legal Eye decodings and no readable Eye text.
The next test should condition RANK7 source generation on the public count checks before drawing new test cases, then repeat the recovery gates.
<!-- END_DAILY_STEP1080 -->

<!-- BEGIN_STEP1080 -->
## Step1080 — Certified best-first language selection

|Date / Tier1 / ID|Hypothesis, expected observation and test|Result and limits|
|---|---|---|
'''+ '\n'.join(ledger)+f'''

[Report](BESTFIRST_20261105.md) · [Saved controls](../results/best_first_1080_20261105/SAVED_CONTROLS1080.json) · [Recount](../results/best_first_1080_20261105/RECOUNT1080.json).

NEXT: {NEXT}
<!-- END_STEP1080 -->

'''
 for old,new in [('Step1080','Step 1080'),('Tier1','Tier 1'),('free83glyphnaming','free 83 glyph naming'),('selection,K5,120secondcap','selection, K5, 120 second cap'),('all9body exactre-encryption,residualequivalence','all 9 body exact re-encryption, residual equivalence'),('parent-excluding structuralnulls','parent-excluding structural nulls'),('also pays for oneof','also pays for one of'),('nullsrequired','nulls required'),('failsrecovery','fails recovery'),('UNKNOWNfor','UNKNOWN for'),('A27v3report-only','A27 v3 report-only'),('sourceorderpermutations','source order permutations')]:daily=daily.replace(old,new)
 ideas=ROOT/'notes/IDEAS.md';ideas.write_bytes(daily.encode()+ideas.read_bytes())
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Certified best-first language selection tested; no readable Eye text appeared.**

All eight complete saved rankings agree exactly; {saved['capped_certified']}/8 previously capped puzzles now certify their best five classes. Fresh English and Finnish pilots use exact all-nine-body replay and parent-excluding nulls. {len(eyes)} gated chart/family Eye runs retain {eclasses} legal classes; {emitting}/{4*len(eyes)} Eye-parent nulls emit. Capped calls remain unresolved, and source-order permutations preserve legality.

[Report](notes/BESTFIRST_20261105.md) · [Recount](results/best_first_1080_20261105/RECOUNT1080.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='small-key-recovery-gate-controls');node['observed']+=f" Step1080: all8complete saved free-naming rankings agree;{saved['capped_certified']}/8capped cases certify;{len(eyes)}gated chart/family Eye runs,{eclasses}legal classes,{emitting}/{4*len(eyes)}emitting Eye-parent nulls. Source-order permutations preserve legality;structuredWEAVE3adds no new independent cipher coverage.";node['limits']+=' Step1080free-naming scope retains the1074/1076conditional public-prose construction and exact98%plus-equivalence gate. An unresolved call is no exclusion;A27v3report-only.';node['next']=NEXT
 for label,path in [('Step1080certifiedbest-first controls and gates','notes/BESTFIRST_20261105.md'),('Step1080independentcall/witness/sealrecount','results/best_first_1080_20261105/RECOUNT1080.json')]:node['evidence'].append(dict(label=label,path=path))
 write(mp,data);clock('stage6_document_complete',eye_runs=len(eyes),eye_classes=eclasses)
def validate():
 clock('stage6_validation_before');subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('bf1080_*')]+[str(R.relative_to(ROOT)),'notes/BESTFIRST_20261105.md','notes/IDEAS.md','notes/pending','README.md','data/research-map.json','research-map.html','.gitignore'];subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True);write(R/'VALIDATION1080.json',dict(status='PASS',map_build=True,map_tests=True,staged_artifact_budget=True,staged_whitespace=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()));clock('stage6_validation_complete');checkpoint('final report, independent recount, ledger folds and map checks',extra=['notes/BESTFIRST_20261105.md','notes/IDEAS.md','notes/pending','README.md','data/research-map.json','research-map.html','.gitignore'])
if __name__=='__main__':globals()[sys.argv[1]]()
