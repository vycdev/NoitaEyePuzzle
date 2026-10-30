"""Delivery-only compact tables, narrative and bulk manifest; scientific outputs sealed."""
from runtime727 import *
import collections,math
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane5')
def load(name):return json.loads((D/name).read_text())
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def pretty(v):return 'undefined' if v is None else v if isinstance(v,str) else f'{v:.6f}'
def countci(r,key):
 z=r[key];ci=z['exact95_observed'];return str(z['count'])+'/'+str(r['allocated'])+(' ['+','.join(f'{v*100:.5f}%' for v in ci)+']' if ci else ' [undefined]')
clock('delivery_before',reserve=False)
for name in ('PILOT.json','VALIDATION.json','REPORT_REBUILD.json','CONTROLS.json','INSTRUMENTS.json','ALL_CARRIER_RETURN_REBUILD.json','FINAL_QA.json'):assert load(name)['status']=='PASS',name
z=load('SUMMARY.json');S=z['summaries'];A=load('ALLOCATION.json');subset=set(A['null_subset']);matched={};rowcount=0
for line in (G/'main_rows.jsonl').open():
 r=json.loads(line);rowcount+=1
 if r['trial'] in subset:
  for lang in ('all',r['language']):
   bucket=matched.setdefault(r['id']+'/'+lang,dict(allocated=0,observed=0,counts={key:0 for key in ('joint','corner','Q','E','p_run8','p_run13','p_confined8','p_confined13','f_run8','f_run13','f_confined8','f_confined13')}));bucket['allocated']+=1
   if r['status']=='ok':
    bucket['observed']+=1
    for key in bucket['counts']:bucket['counts'][key]+=int(r[key])
assert rowcount==5120
# Independently reconstruct matched counts from already independently checked report contrasts.
for arm in ('WF11','K0'):
 for lang in ('all','en','fi'):
  left=matched[arm+'/'+lang];right=matched[arm+'_NULL/'+lang];C=z['contrasts'][arm+'-own_null/'+lang]
  assert left['allocated']==right['allocated']==C['allocated_pairs']
  for key in left['counts']:
   actual=(left['counts'][key]-right['counts'][key])/left['allocated'];assert abs(actual-C['metrics'][key]['point'])<1e-9
save(D/'MATCHED_COUNTS.json',dict(status='PASS',counts=matched,reconstruction='directserializedrowcounts agreewithindependentlyrebuiltreportcontrasts;allallocateddenominators'))
# Presentation tables consume the independently reconstructed scientific JSON.
floorlines=['|Arm|Language|Passages≥18|Extras≥13|Closures≥69 (known)|Noncommuting≥119|Triangle agreements≥25|','|---|---|---:|---:|---:|---:|---:|']
for arm in ('WF11','K0','WF11_NULL','K0_NULL'):
 for lang in ('all','en','fi'):
  r=S[arm+'/'+lang+'/all'];floorlines.append('|'+ '|'.join([arm,lang]+[countci(r,'floor_'+k) for k in ('passages','extras','closures','noncommuting','triangle_agreements')])+'|')
(D/'FLOOR_TABLES.md').write_text('\n'.join(floorlines)+'\n')
runlines=['|Arm|Horizon|Run≥8|Confined≥8|Run≥13|Confined≥13|Zero/one/multiple ≥13 pairs|','|---|---|---:|---:|---:|---:|---|']
for arm in ('WF11','K0','WF11_NULL','K0_NULL'):
 r=S[arm+'/all/all']
 for name,pre in (('primary','p'),('full_body','f')):
  freq=r[name]['n_ge13'];n0=freq.get('0',0);n1=freq.get('1',0);multi=sum(int(v) for k,v in freq.items() if int(k)>=2)
  runlines.append('|'+ '|'.join([arm,name]+[str(r[pre+'_'+k]['count'])+'/'+str(r['allocated']) for k in ('run8','confined8','run13','confined13')]+[f'{n0}/{n1}/{multi}'])+'|')
(D/'CONFINEMENT_TABLES.md').write_text('\n'.join(runlines)+'\n')
# Verify every extra presentation cell against independent JSON values, via separate parsers.
for line in floorlines[2:]:
 cells=line.strip('|').split('|');r=S[cells[0]+'/'+cells[1]+'/all'];assert [int(c.split('/')[0]) for c in cells[2:]]==[r['floor_'+k]['count'] for k in ('passages','extras','closures','noncommuting','triangle_agreements')]
for line in runlines[2:]:
 cells=line.strip('|').split('|');r=S[cells[0]+'/all/all'];pre='p' if cells[1]=='primary' else 'f';assert [int(c.split('/')[0]) for c in cells[2:6]]==[r[pre+'_'+k]['count'] for k in ('run8','confined8','run13','confined13')]
save(D/'PRESENTATION_CHECK.json',dict(status='PASS',floor_rows=12,run_rows=8,scientific_source='SUMMARY.json independentlyrebuiltallfields and2000resampleintervals',matched_counts='secondreconstructionfromreportcontrasts',extra_Markdown='countcells independently parsed and checked; CIs from independentlyrebuiltJSON'))
pilot=load('PILOT.json');val=load('VALIDATION.json');C=load('CONTROLS.json');I=load('INSTRUMENTS.json');gen=load('GENERATION.json');orig=[S[x+'/all/all'] for x in ('WF11','K0')]
main=['|Arm|Joint|Current corner|Q|E|Run≥13 lags 1..64|Confined≥13 lags 1..64|Run≥13 full body|','|---|---:|---:|---:|---:|---:|---:|---:|']
for arm in ('WF11','K0','WF11_NULL','K0_NULL'):
 r=S[arm+'/all/all'];main.append('|'+arm+'|'+ '|'.join(str(r[k]['count'])+'/'+str(r['allocated']) for k in ('joint','corner','Q','E','p_run13','p_confined13','f_run13'))+'|')
matchedlines=['|Arm (512 matched blocks)|Original joint/corner/Q/E|Own-null joint/corner/Q/E|Original run8/confined8/run13/confined13|Own-null run8/confined8/run13/confined13|','|---|---|---|---|---|']
for arm in ('WF11','K0'):
 a=matched[arm+'/all']['counts'];b=matched[arm+'_NULL/all']['counts'];matchedlines.append('|'+arm+'|'+'/'.join(str(a[k]) for k in ('joint','corner','Q','E'))+'|'+'/'.join(str(b[k]) for k in ('joint','corner','Q','E'))+'|'+'/'.join(str(a[k]) for k in ('p_run8','p_confined8','p_run13','p_confined13'))+'|'+'/'.join(str(b[k]) for k in ('p_run8','p_confined8','p_run13','p_confined13'))+'|')
def central(arm,scope):
 r=S[arm+'/all/'+scope];return f"{r['observed']} carriers; S2 {pretty(r['S2']['median'])}, E8 {pretty(r['E8']['median'])}, R/J/M {'/'.join(pretty(r[k]['median']) for k in ('R','J','M'))}, H {pretty(r['H'])}"
contrastlines=[]
for field in ('joint','corner','Q','E','p_run13','p_confined13'):
 c=z['contrasts']['WF11-K0/all']['metrics'][field];contrastlines.append(f"{field}: {pretty(c['point'])} [{pretty(c['bootstrap95'][0])}, {pretty(c['bootstrap95'][1])}]")
links='../results/wf_fresh_run_confinement_20261030/'
text=f'''# WF11 fresh sources: current corner and long-return confinement — step 727 (queue 767)

**COMPLETED, synthetic report-only replication. No readable unknown text appeared or was sought.** Start 2026-10-30 13:57:22 UTC, four-hour measured-awake limit, final 25-minute delivery reserve. The never-sleeping Mac uses UTC elapsed time cross-checked against monotonic checkpoints. All 2,048 paired source blocks (1,024 EN/1,024 FI) and 1,024 own-null attempts on 512 preassigned blocks completed; null caps={gen['null_caps']}. No Eye input, Eye hash, fitted unknown key, 725 output, or recovery-gate run was accessed.

The model is unchanged: 632 TB3/A+BE3 source over the same nine authenticated public books; WF11 affine naming and selector law; 661 K0 law; protected-block null with 2,048 feasibility-conditioned transposition proposals and up to 100,000 residual draws/body. The two originals share the exact plaintext, language and book. Shared initial deck, naming or actions are not assumed. These are fresh source blocks and keys from namespace 727000000+, rather than new held-out books. Framing remains nine independently reset bodies in east1/west1/east2/west2/east3/west3/east4/west4/east5 order, lengths 98/102/117/101/136/123/118/119/113. Indices start at the first encoded c1 character; c0 metadata is excluded. [Protocol]({links}PROTOCOL.json), [allocation]({links}ALLOCATION.json), [authentication]({links}AUTHENTICATION.json), [completed 703 commit authentication]({links}COMMIT_AUTHENTICATION.json).

## Counts

{chr(10).join(main)}

Five floors remain 18 passages, 13 extras, 69 known closures, 119 noncommuting comparisons and 25 triangle agreements; UNKNOWN closures, any triangle conflict or any double fail joint. Current corner adds 45≤S2≤95, occupancy 1–4≤6/144 and occupancy 5–8≥8/144. S2 uses only lags 1–32; occupancy 33–64 is separate. Q requires R≥363, J≥111, M=R−J≥252, and E is the conjunction of Q and corner. No selected or amended rule was used. [Pooled/language five-floor counts and exact 95% intervals]({links}FLOOR_TABLES.md), [all 24 overall/own-corner descriptive rows]({links}TABLES.md), [full JSON: joint/corner/Q/E exact intervals, cap bounds, occupancy, first-event totals and pair distributions]({links}SUMMARY.json).

Original E exact 95% intervals: WF11 [{','.join(f'{100*x:.5f}%' for x in orig[0]['E']['exact95_observed'])}]; K0 [{','.join(f'{100*x:.5f}%' for x in orig[1]['E']['exact95_observed'])}]. All successes and failures remain in allocated denominators. JSON also gives observed exact intervals and sharp completion bounds for capped nulls; zero observed counts are not zero population probabilities.

Overall WF11: {central('WF11','all')}. Overall K0: {central('K0','all')}. Within each arm's own corners, WF11: {central('WF11','own_corner')}; K0: {central('K0','own_corner')}. S2, E8 and R/J/M in these summaries are medians; continuous paired contrast fields use means. H is the pooled first-event hazard ratio 5–8 versus 1–4, recomputed from summed events/risk rather than averaged packet ratios. Undefined statistics and bootstrap draws remain explicit.

## Pair confinement and horizons

{chr(10).join(runlines)}

WF11 has many more long-run groups, but only {orig[0]['p_confined13']['count']} of its {orig[0]['p_run13']['count']} groups with a run≥13 meet the one-pair/rest≤3 shape. K0 has {orig[1]['p_confined13']['count']} of {orig[1]['p_run13']['count']}. These counts describe the frozen synthetic prior.

The primary horizon is post-fork lags 1–64 after a nonempty common opening, exactly the horizon used for the published Lmax 13 versus 3 shape. Full-body post-fork maxima separately reproduce 703's horizon. A confinement success means exactly one of 36 pairs has maximum ≥8 or ≥13, respectively, while every other pair has maximum ≤3. A run crossing the primary endpoint is clipped for the primary maximum; the entire run remains stored. Zero and multiple qualifying-pair cases, dominant/rest maxima, all tied dominant pairs, all pair identities, and every equal-run start/end/length/lag/opening-or-post-fork classification are retained for every block in generated/main_rows.jsonl. SUMMARY.json retains aggregate dominant/rest and zero/one/multiple distributions and qualifying pair-ID frequencies for each language/population. [Confinement table]({links}CONFINEMENT_TABLES.md).

## Matched comparisons

{chr(10).join(matchedlines)}

All original/null contrasts use only the 512 common preassigned blocks (256 per language), never all 2,048 originals against 512 nulls. WF11−K0 pooled contrasts and descriptive 95% bootstrap intervals are: {'; '.join(contrastlines)}. SUMMARY.json reports pooled, EN and FI contrasts for both original arms and each original versus its own null, including 2,000 language/stable-book-ID/null-availability-stratified whole-block resamples (18 main strata; per-window starts are excluded), pooled H and own-corner summaries. All four roles move together; nearest-rank endpoints use ceil(p*n)−1. [Matched count reconstruction]({links}MATCHED_COUNTS.json). No significance-based winner, family likelihood, weight or key-bit claim follows.

## Prospective controls, pilot and validation

The model, definitions, allocation and [consumer checklist]({links}CHECKLIST.md) were written before any credited generation. The excluded two-block legal controls completed before the excluded pilot: 8 carriers, direct/inverse physical engines, universal no-double and per-body reset checks, literal passage/floor/graph/return/run reconstruction, and {C['fault_rejection_count']} rejected fault-injection cases. These exercise each five-floor predicate, joint/corner/Q/E conjunctions, role and trial joins, lag/opening/denominator mistakes, passage floors, run horizons and pair selection. UNKNOWN, conflicts, no returns, empty corners, caps, inclusive thresholds and nearest-rank endpoint ties are covered. [Control receipts]({links}CONTROLS.json). The planned 2,048/512 mathematical reporting instruments detect coherent structural/map/return/confinement effects pooled and by language, and return exact zero for every defined identical-arm contrast. They reconstruct every JSON/Markdown field and all 2,000 resample intervals independently. Every block has a distinct window-start field, while stable book IDs yield exactly 18 main strata; nonzero planted effects must have nondegenerate intervals. The actual full-metadata book-key mutant is rejected. The mathematical floor primitives are explicit; these are sensitivity instruments, not legal-factory plants or natural rare-event power estimates. Actual-return fixtures distinguish one-pair 13 from two-pair 13 and reject a separate pair's Lmax 4. The real reporter, bootstrap and renderer mutations are tested. [Instruments]({links}INSTRUMENTS.json), [primitives]({links}INSTRUMENT_DEFINITIONS.json).

The excluded 32-block pilot ran both originals and both nulls through generation, own counters, physical replay, 128 slow audits, 8 distinct balanced all-four-role seed replays and full reporting/reconstruction. Forecast main+validation+report={pilot['main_forecast']['total']:.3f}s; twice this plus 1,500s delivery={pilot['main_forecast']['twice_plus_delivery']:.3f}s versus {pilot['main_forecast']['remaining']:.3f}s remaining. Release did not depend on natural rare counts or WF11 winning. [Pilot]({links}PILOT.json), [pre-pilot freeze]({links}FREEZE.json).

All 4,096 originals independently physically encode and decode, covering {val['characters_encode_and_decode']:,} characters in each direction; all 1,024 null attempts are accounted for and every completed null passes opening/fork, histogram, no-double, common-label protected-passage and proposal-budget checks. Sixteen distinct preassigned null-available blocks, 8 EN/8 FI spanning all nine books, supply 64 literal slow passage/floor/graph/return/every-run audits. Eight distinct balanced blocks regenerate all 32 roles into initially empty owned storage, byte-equivalent to main packets and identical after rescoring. [Validation]({links}VALIDATION.json). The prospectively controlled independent positional-set return consumer also reconstructs every return/run/pair-confinement field on all {load('ALL_CARRIER_RETURN_REBUILD.json')['complete_carriers']:,} completed carriers, covering {load('ALL_CARRIER_RETURN_REBUILD.json')['pair_records']:,} pair records ([all-carrier receipt]({links}ALL_CARRIER_RETURN_REBUILD.json)); this final validation wrapper changes no estimator or source setting. The separately written report consumer rebuilds every reported scientific JSON field and Markdown cell and all 2,000 resample intervals, with fixed 10-decimal serialization. [Report rebuild]({links}REPORT_REBUILD.json), [presentation checks]({links}PRESENTATION_CHECK.json), [independent allocation/shared-plaintext/interval-variation QA]({links}FINAL_QA.json). No unresolved numerical disagreement occurred. A standalone passage-floor control gap was found after the first pilot: that pilot and 207 completed partial-main blocks were preserved but uncredited. The actual literal discovery faults, all affected controls, full allocation instruments and a fresh disjoint 32-block pilot were rerun before every credited main block, under the original clock. Report QA later found both reducers had grouped by complete book metadata, including per-window starts, producing singleton strata and collapsed intervals. That completed 2,048-block cohort and its pilot were also preserved but uncredited. Stable book IDs, real-metadata fault tests, known 9/18 stratum counts and nondegenerate planted intervals were then validated before the final disjoint pilot (727180000+) and main (727400000+). All final controls precede every credited block; [book-identity restart]({links}BOOK_IDENTITY_RESTART.json). See [earlier restart]({links}CONSUMER_WIRING_RESTART.json); syntax/wiring fixes and affected reruns are retained in [harness corrections]({links}HARNESS_FIXES.json).

## Dependence and finite scope

Source, key and null factories and canonical discovery descend from 703/661/632 and older completed factories. Their provenance is shared, so fresh seeds do not provide an independent factory/discovery implementation. The task-owned counters, literal discovery audits, physical engines and separate reporting consumers provide the stated cross-checks. The initial 52-file authenticated mirror was pruned to 41 runtime CJS modules and 2 protocol JSON inputs; only the editedSource export and an identical relative-import alias differ in packaging. Legacy measurement modules load transitively but their measurement reducers do not supply scientific rows. [Factory closure]({links}FACTORY_CLOSURE.json), [dependency replay]({links}DEPENDENCY_REPLAY.json).

The nine-book source prior, affine WF11 law, source-plan conditioning and finite feasibility-conditioned null walk limit generalization. The null is not certified stationary or uniformly mixed. The census describes return shapes and event frequencies under those synthetic settings and is independent of 725's key search; it neither identifies an Eye cipher nor changes the 98% plus proven-equivalence owner recovery gate. No game, save, login, private fixture, historical answer, external post/contact, download or installation was used. One serial scientific worker and one numerical thread were enforced; an own-child background-policy request was sandbox-denied, so inherited scheduling was retained and efficiency-core affinity is not independently verified. [Environment]({links}ENVIRONMENT.json). All remaining bulk/temp/cache bytes are in this task's ignored generated directory; initial owned-script bytecode was relocated there ([cache layout]({links}CACHE_LAYOUT.json)); [hash manifest]({links}GENERATED_MANIFEST.json), [regeneration]({links}REPRODUCE.md), [clock checkpoints]({links}CLOCK.jsonl). Shared ledgers/maps and other lanes were not edited.

Scoped source syntax, JSON/link and frozen-byte checks, staged artifact budget and whitespace checks passed. [Scoped checks]({links}SCOPED_CHECKS.json), [closeout]({links}CLOSEOUT.json).

NEXT: Isolate which TB3 fork edits create WF11 multi-pair long returns, using fresh supplied-key synthetic ablations and the frozen 1–64 horizon.
'''
(ROOT/'notes/WF_FRESH_RUN_CONFINEMENT_20261030.md').write_text(text)
a,b=orig
summary=f"A fresh synthetic WF11/K0 replication completed 2,048 paired blocks and 1,024 own-null attempts, with original corners {a['corner']['count']}/{b['corner']['count']}, E {a['E']['count']}/{b['E']['count']} and primary 13-run confinement {a['p_confined13']['count']}/{b['p_confined13']['count']}. After two uncredited restarts, the final cohort passed all 4,096 physical round trips, 64 literal audits and independent 2,000-resample reporting; no readable unknown text, Eye fit, family selection or recovery credit resulted."
pending=f'''{summary}

|Date / Tier 1 / step727|Hypothesis and test|Result and finite scope|
|---|---|---|
|2026-10-30 / Tier 1 / WF11 current corner fresh replication|Compare unchanged WF11/K0 on 2,048 paired nine-book blocks, with both nulls on 512 preassigned blocks; controls precede the excluded 32-block pilot.|UNCLEAR / completed descriptive census: joints {a['joint']['count']}/{b['joint']['count']}, corners {a['corner']['count']}/{b['corner']['count']}, Q {a['Q']['count']}/{b['Q']['count']}, E {a['E']['count']}/{b['E']['count']}, each per 2,048; null caps {gen['null_caps']}/1,024. Descriptive prior-conditioned census; no cipher SIGNAL. [Report](../WF_FRESH_RUN_CONFINEMENT_20261030.md).|
|2026-10-30 / Tier 1 / long-return pair confinement|Retain every equal run and pair maximum under primary lags 1–64 and full-body horizons; require exactly one pair≥13 and all others≤3.|Primary run ≥13 {a['p_run13']['count']}/{b['p_run13']['count']}; confined ≥13 {a['p_confined13']['count']}/{b['p_confined13']['count']}; fullbody run ≥13 {a['f_run13']['count']}/{b['f_run13']['count']}. Zero/multiple pairs and pair IDs retained; shared factories and finite null mixing limit the result; no family likelihood or key-bit claim. [Receipts](../../results/wf_fresh_run_confinement_20261030/CONFINEMENT_TABLES.md).|
'''
(ROOT/'notes/pending/step727_IDEAS_ROWS.md').write_text(pending)
# Hash only owned generated data; no external input discovery or broad repository search.
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=digest(p)))
save(D/'GENERATED_MANIFEST.json',dict(status='SEALED',files=files,scope='ownedgeneratedonly;exactregenerationinREPRODUCE.md'))
clock('delivery_checkpoint',reserve=False)
print(summary,flush=True)
