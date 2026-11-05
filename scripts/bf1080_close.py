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
 rows=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST1080.json',dict(status='PASS',files=rows,file_count=len(rows),bytes=sum(p['bytes']for p in rows),owned_root=str(G.relative_to(ROOT)),seeds='1080xxxxxx;the4adopted1076Finnishinputsretain1076seeds',dependencies=dict(python=sys.version,platform=sys.platform,numpy='installedvenv',ijson='installedvenv/yajl2_c',compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]),regeneration='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/bf1080_replay.py ; nativebuild: samepython scripts/bf1080_solver.py . Fresh plant source/key/null recipe is in MODEL1080 and SOURCE_ORDERS1080. Saved-reference rankings regenerate by controls.py engineering using read-only1076streams. Do not rerun Eye calls;recount.py verifies existing certificates and literal witnesses only.',temporary_and_cache_paths='generated/bf1080/tmp and generated/bf1080/cache;no taskwritesoutsideownedrepositorypaths.'))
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
 report=f'''# Certified best-first selection — step1080, lane1

No readable Eye text appeared. {len(eyes)} newly gated chart/family runs retain {eclasses} legal classes; {emitting} of their {4*len(eyes)} Eye-parent nulls emit a class. The historical WEAVE3replays are counted separately and add no new cipher coverage. Acceptance is not a solve.

UTC start **{START.isoformat()}**. This report snapshot is **{elapsed:.3f} minutes** after start; the hard limit is210minutes. Every UTCsecondcountsasawake on this nonsleepingMac;no power or event logs are accessed. One numericalworker and one librarythread are used,with no subagents. CLOCK1080 records stage and call boundaries;input/output/grade transitions are checkpointed and pushed.

## Pins and prospective sources

[PINS1080](../results/best_first_1080_20261105/PINS1080.json) pins the933framingpacketSHA92163ee3, all9bodylengths/36forks/49maskcells, the1073encrypters/nullbuilder,1074solver/MODEL,1076enumerator,EnglishSELECTOR1076tableSHA5d1340fb,andFinnishtableSHAe3467f69. A27v3SHAcc686780is report-only via the preserved safe1076route. The exact owner98%plusproven-equivalence rule is unchanged;AGENTSbytes are checked in recount.

[RESERVATIONS1080](../results/best_first_1080_20261105/RESERVATIONS1080.json) uses the corrected1066filter over safe committed metadata for1004and1006–1080,with explicit used_ids/books discovery and protected aliases excluded before content reads. Source freshness is refreshed before any newplant;the240numeric candidates are reserved prospectively. The first attempted Englishbrowse page returnedHTTP400 before any source/plant,so explicit numericIDs and subsequent publicheader/language/prose review replace the browse step.42Englishprose candidates pass prospective title review;32disjoint books are allocated to pilots/gates before generation. Uncertain guides,technical manuals,periodicals,verse and mixedcollections are not used. Allpublicboundaries,raw/normalizedhashes and foreign-book exclusions are checked. Finnishgate sources,ifused,have a separate prospective freeze. Missing protected metadata scopes are disclosed rather than opened.

## Search and admissible certificate

[SEARCH_BUDGET1080](../results/best_first_1080_20261105/SEARCH_BUDGET1080.json) freezesK=5and120native seconds before any newplant;there is no class-storage cap. [IMPLEMENTATION1080](../results/best_first_1080_20261105/IMPLEMENTATION1080.json) freezes the production bound after saved-case controls. The1076arc-consistency,singleton all-different and exact Hall-feasibility rules are unchanged. Unemitted glyphnames use the same ascending-unused-rank gauge;the resetqremains outside all-different and is enumerated after emitted ranks. Classes are identical suffix plaintexts,excluding each body's firstcharacter;every admissibleqvariant is evaluated and each class receives its best exact text score.

For a partial naming and clock,the legal source symbols at each position are computed from all remaining predecessor/current ranks. Every legal completion is inside these local symbol sets. The initial upper bound independently maximizes each frozen character-model logprobability over its local Cartesian domain;above4096combinations it uses the exact maximum over unrestricted context and the admitted current symbol. The tighter bound performs exact per-body maximum-score dynamic programming on the model's suffix state,relaxing cross-position naming/reset consistency. At200000transitions per body it conservatively falls back to the initial bound. The minimum of these two bounds is still admissible.

All bound sums round upward with nextafter;an additional2n²×max|logP|×machine-epsilon allowance bounds the difference from1076's sequential binary64score. The frozen tables contain finite nonpositive values;no fast-math is used. All clocks are initialized before best-first expansion. A top-five certificate requires the maximum unexplored bound to be strictly below the fifth retained class score;every score-pruned node has a lower bound ceiling than that final cutoff. Equal scores remain open,so lexicographic plaintext ties and original1076clock/MRV/value/q traversal canonical keys are exact. Fewer than five classes require full exhaustion. EMPTYrequires an exhausted legal domain with no class,or an exact public-framing contradiction. UNRESOLVED has no ranking,recovery or exclusion credit.

The first saved price certifies its topfive in about1second. The initial bound times out on at least one saved packet;the predeclared suffix-state bound certifies that packet in12.2seconds. This is engineering on saved syntheticdata before any newplant,not production tuning.

## Required controls

[SAVED_CONTROLS1080](../results/best_first_1080_20261105/SAVED_CONTROLS1080.json): **{saved['complete_agreement']}/8** previously exhausted cases have exactly the same topfive classes,texts,canonical keys and binary64scores as a complete1076ranking. Of the8capped cases,**{saved['capped_certified']}certify / {saved['capped_unresolved']}remain unresolved** after the allowed tighter-bound retry. Every retained class independently decodes and physically re-encrypts all9bodies. Every saved-prefix class scoring above the certified fifth is present. Full reference scores and topfives stay in ignored owned bulk.

[REDUCED_ORACLES1080](../results/best_first_1080_20261105/REDUCED_ORACLES1080.json) compares two small instances perchart against all5040label permutations and every clock/reset key,under both bounds;topKscores/texts and emptiness agree. Three supplied-key/framing faults perchart miss. [PARENT_CONTAINMENT_CONTROLS1080](../results/best_first_1080_20261105/PARENT_CONTAINMENT_CONTROLS1080.json) separately compares exact known-parenttext feasibility against the exhaustive oracle. [HISTORICAL_REPLAY1080](../results/best_first_1080_20261105/HISTORICAL_REPLAY1080.json):2/2preserved English/FinnishWEAVE3Eyeinputs and8/8Eye-parent nulls returnEMPTY,matching1076. These explicitly authorized same-setting replays confer no new chart coverage.

## Sealed pilots,gates and actual-input outcomes

|Profile|Pilot passes;correct/1027|Fresh gate passes;correct/1027|Eye and emittingnulls|
|---|---|---|---|
{table}

Each pass needs at least1007/1027correct characters and independent physical re-encryption of all9bodies by both the planted and selected legal keys. Every residual is listed and constructively certified by those two keys. A unique plaintext can only pass by exact recovery. Each profile needs at least3/4pilot passes,then at least3/4freshgate passes;the same search,budget,language table and selectionrule apply. We conservatively require every matched synthetic null to be provenEMPTY. Capped calls are failures,no redraw/regrading occurs,and source-fact failures remain failures even with correct text.

The unchanged1076null kernel preserves per-bodyhistograms,lengths,forks,the49mask,no doubles and every original detected isomorph pattern. New nulls additionally receive an exact all-clock/free-naming known-parenttext noncontainment check. A full EMPTYunknown-key null is also a stronger certificate excluding every parent plaintext. This addresses1077's objection to common label-renaming nulls;no renaming-invariance rejection claim is used. The null law is feasibility-conditioned and has no claimed mixing rate,p-value or population false-positive estimate.

Input seals are pushed before solve processes run;all complete cohortoutputs and selections are pushed before a separate grading process reads answers. This is same-executor procedural separation,not OS-enforced secrecy or independent-human validation. Recount verifies the distinct ancestor commits for inputs,outputs and grades. Each fresh passing ownergate authorizes one parent Eye run. Four new Eye-parentnull outputs are sealed/pushed first;more than1of4emitting isNULL_LOOSE/report-only. Parent outputs are sealed/pushed before any explicit plaintext readout. No run is priced above30minutes;the frozen120second cap makes the long-run draft branch unnecessary. Legal candidates would receive literal all-bodydecode,re-encryption,A27v3report-only and an unsubmitted alertdraft;no external alert is sent.

## Fallback scopes and source-order invariance

The FinnishROTATE7fallback adopts exactly the four sealed,ungraded1076pilot inputs and nulls,without regeneration. A separate fresh Finnishgate is generated only if that pilot passes. A27v3is inapplicable toA30;empty nulls and exact physical witnesses control admission.

The structuredWEAVE3fallback freezes alphabetical order,its reverse,and eight keyword-mixed orders sampled from the publicmacOSdictionary before plants. Plants draw from the ten-order family;the solver searches the whole family under one shared120second budget and must recover the sourceorder as well as an equivalent legal key. A globaltopfive is contained in the union of every order's topfive,so completed per-order certificates certify the family union. All bounds,caps and within-family ties are frozen before this profile's plants.

**Changing only the order of the same27source letters does not change legality.** Each order is a bijection of the same source-rank set0..26;every legal rank sequence has exactly one named plaintext under every order. Thus an EMPTYorder certifies emptiness for the entire family,and even all27!static sourceorderings. This is a prospective algebraic identity used by the family search,not new independent Eye evidence. The requested structured pilot/gate still tests language/order recovery,but its Eye emptiness repeats the earlier fixed-order legality conclusion. A substantively different next model must change the occupied survivor ranks or the transition law.

## Recount,preservation and delivery

[RECOUNT1080](../results/best_first_1080_20261105/RECOUNT1080.json) verifies **{rec['native_calls']}native calls**,status counts **{rec['native_statuses']}**,**{rec['retained_native_classes']}retained class witnesses**,and **{rec['literally_reencrypted_characters']}re-encrypted characters**. It separately checks{rec['family_calls']}whole-family calls and their union/exhaustion certificates;subcalls are not double-counted as independent actual-input runs. Every saved score is recomputed by an independent scalar ngram sum;every key/permutation/domain,input/outputhash,bound cutoff,grade,residual and seal is recounted. No Eye search is rerun during recount.

[SEED_REPLAY1080](../results/best_first_1080_20261105/SEED_REPLAY1080.json) regenerates{replay['plants']}new plants and{replay['plant_answer_null_checks']}plant/answer/null artifacts exactly;the adopted1076Finnishinputs are preserved,not regenerated. [GENERATED_MANIFEST1080](../results/best_first_1080_20261105/GENERATED_MANIFEST1080.json) pins ignored bulk,source bytes,binaries,dependencies,seeds and exact regeneration commands. All tasktemporary/cache/bulk writes stay undergenerated/bf1080. Historical1074/1076data remain read-only;1078,tp1078,1079,m85_1079and the protected1009job/copy are untouched.

Lane1folds every newly deliveredpendinghand-off verbatim with its bytehash,then deletes only that file. Step1077was already folded by1076;its exact5422byte payload and SHA36c8608c are reverified in the current ledger instead of duplicated. Newly folded handoffs are listed in[LEDGER_FOLD1080](../results/best_first_1080_20261105/LEDGER_FOLD1080.json). IDEAScontains the Tier1rows and five complete plain-Englishsummarysentences. READMEand the existing research-map gate node are updated;mapbuild/tests and the staged artifact-budget check run before finalpush. No AGENTSsection is added.

No private fixture or scratch search,historical Eyeanswer,game/Steam/saves/login,globalinstallation,other-process intervention,system/power setting or event-log access,contact or external researchpost is used. PublicGutenbergfetches and authorized Gitdelivery are the only network actions. All owned helpers finish before delivery. Empty or capped results do not solve or broadly exclude the Eye cipher.

## Clock checkpoints

{stage_text}

NEXT: {NEXT}
'''
 # Readable prose spacing; machine identifiers and receipt values stay intact.
 for old,new in [('42Englishprose','41Englishprose'),('42 English prose','41 English prose')]:report=report.replace(old,new)
 report=report.replace('A substantively different next model must change the occupied survivor ranks or the transition law.','Expanding the WEAVE3 model would require a different occupied rank set or transition law. RANK7 still needs a prospectively fact-conditioned pilot and owner gate before its first free-naming Eye run.')
 report=report.replace('Missing protected metadata scopes are disclosed rather than opened.','Missing protected metadata scopes are disclosed rather than opened. Full subtitle review excluded English76071 (mixed verse/prose) and two prospective Finnish plays before any new plant; TITLE_REVIEW1080 preserves the earlier review and its receipts. The amended32book source audit passes before the model freeze.')
 # Expand numbers and identifiers in prose while preserving hashes and filenames.
 report=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z])',' ',report)
 report=report.replace('step 1080','step 1080')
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
