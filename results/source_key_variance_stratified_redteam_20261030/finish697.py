"""Delivery-only compact receipts, report and pending ledger intake."""
from base697 import *
import ast

def finish():
 clock('delivery_before',True)
 for script in D.glob('*.py'):ast.parse(script.read_text(),filename=str(script))
 controls=load(D/'CONTROLS.json');val=load(D/'VALIDATION.json');census=load(D/'CENSUS.json');pilot=load(D/'PILOT.json');sup=load(D/'SUPPLEMENT_CONTROLS.json')
 assert controls['status']==val['status']==pilot['status']==sup['status']=='PASS'
 replay=G/'replay1';assert load(replay/'REPLAY_STATUS.json')['status']=='AGREES_FINITE'
 recipe=[]
 for name in ['SUMMARY.json','BOOTSTRAP.json','BOOTSTRAP_INDICES.json','TABLES.md']:
  assert (D/name).read_bytes()==(replay/name).read_bytes(),name;recipe.append(name)
 assert (G/'main/rows.jsonl').read_bytes()==(replay/'generated/main/rows.jsonl').read_bytes()
 for name in ['sources.json','keys.json','failures.json']:
  assert (G/'factory/final_seed_reconstruction'/name).read_bytes()==(replay/'generated/factory/final_seed_reconstruction'/name).read_bytes()
 boot=load(D/'BOOTSTRAP.json');lines=['# Empirical crossed intervals','', 'Nearest-rank 2.5%/97.5%; 2,000 draws per language. Original E8 has zero missingness, so both rectangle routes retain4×32 in every draw and give the same intervals. Fractions exclude constant draws, whose undefined counts are explicit. These are finite empirical product-mixture intervals, not book-quota or unseen-book intervals.','', '|Language|Metric|View|Mean95%|Total95%|Source95%|Key95%|Interaction95%|','|---|---|---|---|---|---|---|---|']
 fmt=lambda x:'undefined' if x is None else f'{x:.10g}'
 band=lambda x:'['+', '.join(fmt(v) for v in x)+']'
 undefined=[]
 for l in LANGS:
  for metric in METRICS:
   for a in VIEWS:
    b=boot[l][metric][a];assert b['complete_columns']==b['complete_rows'];est=b['complete_columns']['estimates']
    lines.append('|'+ '|'.join([l,metric,a,*[band(est[c]['percentile95']) for c in ['mean',*COMPONENTS]]])+'|')
    for c in ['mean',*COMPONENTS]:assert est[c]['defined']==2000 and est[c]['undefined']==0
    for c in COMPONENTS[1:]:
     e=est['fraction_'+c]
     if e['undefined']:undefined.append({'language':l,'metric':metric,'view':a,'component':c,**e})
 lines+=['','|Language|Metric|View|Source fraction95% (defined/undefined)|Key fraction95% (defined/undefined)|Interaction fraction95% (defined/undefined)|','|---|---|---|---|---|---|']
 for l in LANGS:
  for metric in METRICS:
   for a in VIEWS:
    est=boot[l][metric][a]['complete_columns']['estimates'];items=[]
    for c in COMPONENTS[1:]:
     e=est['fraction_'+c];items.append(band(e['percentile95'])+f" ({e['defined']}/{e['undefined']})")
    lines.append('|'+ '|'.join([l,metric,a,*items])+'|')
 (D/'BOOTSTRAP_TABLES.md').write_text('\n'.join(lines)+'\n')
 status={'status':'AGREES_FINITE','unknown_readable_text':False,'synthetic_only':True,'original_packets':512,'paired_cells':256,'sources':8,'cores':64,'arm_keys':128,'bodies':4608,'characters_each_direction':525824,'all_original_saved_raw_fields_exact':True,'historical_numeric_max_error':census['max_historical_numeric_error'],'independent_numeric_max_error':val['max_independent_numeric_error'],'all_24_point_decompositions_exact':True,'raw_bootstrap_metric_view_draw_records':48000,'bootstrap_distinct_index_draws_per_language':2000,'fraction_undefined_entries':undefined,'scientific_discrepancies':0,'own_distinct_harness_repairs':len(load(D/'HARNESS_REPAIRS.json')['repairs']),'full_fresh_root_recipe_test':{'status':'PASS','byte_identical_report_outputs':recipe,'own_rows_and_regenerated_complete_objects_byte_identical':True},'recovery_credit':0}
 save(D/'FINAL_STATUS.json',status)
 note=ROOT/'notes/SOURCE_KEY_VARIANCE_STRATIFIED_REDTEAM_20261030.md';txt=note.read_text().split('\n## Authentication and legal design',1)[0];txt=txt.replace('In progress. Synthetic-only, exposed finite-data validation','**AGREES_FINITE. No unknown readable text appeared or was sought.** Synthetic-only, exposed finite-data validation',1)
 txt+='''
## Authentication and legal design

[Authentication](../results/source_key_variance_stratified_redteam_20261030/AUTHENTICATION.json) checks every committed result file at `1fff7f9c`, the frozen protocol and source/driver adapters, all named main input bytes against679's committed generated manifest,47 completed632/644 implementation pins,37 loaded runtime modules and nine public books. The owned factory mirror starts empty; it applies exactly the two authenticated679 adapters (source-only export and key namespace). Prior files, other clones, shared ledgers/maps and README/AGENTS are unchanged. Scoped ledger/map precedents632/644/669/679 establish ancestry; no forbidden continuation was a scientific input.

[Design audit](../results/source_key_variance_stratified_redteam_20261030/DESIGN_AUDIT.json) derives scientific hashes from `{pt,alphabet}` and the nine frozen key fields. Complete object hashes are separate. It verifies8 distinct scientific sources,64 distinct cores,128 distinct actual arm keys,256 paired cells and512 originals/4,608 bodies. Every source stays fixed across32 columns; each actual key stays fixed across four rows; K0/R share their actual core/deck. The base, core and arm read/action dimensions are independently checked at27/30, with all permutations and attempt caps checked in [supplemental controls](../results/source_key_variance_stratified_redteam_20261030/SUPPLEMENT_CONTROLS.json). Labels alone are never identity evidence.

|Language|Source row|Book|Seed|Attempts|Opening-tree rejections|
|---|---:|---:|---:|---:|---:|
'''
 for r in load(D/'DESIGN_AUDIT.json')['sources']:
  q=r['q'];txt+=f"|{q['language']}|{q['row']}|{r['book']['id']}|{q['seed']}|{r['attempts']}|{r['rejections']['opening_tree']}|\n"
 txt+='''
These are eight draws from18 proposals/10 opening-tree rejections, not512 source draws. EN quotas1400 twice and1342/5186 once; FI11940/13691/13920/36190 once,7000/45046 zero. No outcome rejection or additional natural-source campaign occurred. Final seed reconstruction compares entire accepted objects, rejected plans, baseline event histories and base/core attempt vectors, not just labels or hashes.

## Independence, controls and pilot

Only authenticated factory generation (including its canonical discovery) is shared. None of679's counter, physical, matrix, auditor, bootstrap or renderer implementations is imported/copied. The owned [scatter encoder/decoder and instrument](../results/source_key_variance_stratified_redteam_20261030/instrument697.py) scatters named cards through inverse action destinations, reconstructs banks and guards, and independently scans lag opportunities and passage graphs. Its slow discovery starts fresh partial bijections at every diagonal start. The [primary consumer](../results/source_key_variance_stratified_redteam_20261030/matrix697.py) uses row-major parsing and exact double-centering; the [second consumer](../results/source_key_variance_stratified_redteam_20261030/consumer697.py) parses columns first, uses exact second moments and a separately expressed floating projection/bootstrap. Both reconstruct missing rectangles, all row/key marginals, deletions, language means, JSON and Markdown.

J5 freezes18/13/69/119/25 for passages/extras/closures/noncommutation/triangle agreements, with closure UNKNOWN and any triangle conflict failing. Closure search certifies AT_LEAST69 or exhausts below69, with20,000,000-node cap. C5 adds zero doubles,45≤S2≤95, positive actual first-two-bin opportunities,144×early_hits≤6×early_opportunities and144×next_hits≥8×next_opportunities. Offsets remain report-only. E8 is exactly sum(lags1–8)/sum(lags1–32), undefined at zero denominator.

[Controls](../results/source_key_variance_stratified_redteam_20261030/CONTROLS.json) use twelve real serialized512-row allocations through both complete report/bootstrap writers,2,000 draws per language each: source/key/interaction ±1 arrays;2e+3f+5ef with exact4/9/25,total38; binary variants with1/4; constants0,0.1,1/7 with exact zero/undefined; paired arm-specific missingness with4×30 and2×32 intersection rectangles; and all-missing E8 with no decomposition. Bootstrap draws that become constant also require exact zero/undefined. Arm missingness is retained and intersected before differences. Full-allocation source-only, key-only and mixed outputs are distinct in the actual writer; no natural component size is a stopping condition.

Eight authenticated completed632 corner/noncorner fixtures spanning both arms/languages agree in all relevant raw lag/opportunity/floor/status fields, canonical maps, physical ciphertext/plaintext and corner decisions. Literal controls test every floor boundary, no offset floor, both S2 bounds, exact early/next inequalities, zero opportunities, undefined E8, real interrupted closure UNKNOWN and unequal-length actual opportunities.

The mutation controls reject transposed indices, duplicate/missing cells, cell-specific source/key replacement, off-law alphabet, broken paired core, wrong opportunity or E8 denominator, mean-for-variance and component-difference substitution, constant-float fractions and report-order corruption. Additional faults pass through persisted JSONL/Markdown files and both standalone consumers. [Harness repair chronology](../results/source_key_variance_stratified_redteam_20261030/HARNESS_REPAIRS.json) records two distinct construction faults, each fixed once and followed by a full rerun: the high-S2 literal fixture overloaded two lag positions; a deliberately invalid denominator mutation failed before its comparison wrapper. The corrected mutation uses individually admissible32 opportunities per lag. Neither changed a scientific rule or natural observation. All failed logs/pre-fix scripts and patches remain preserved; no unresolved control fault remains.
'''
 txt+=f'''
The exposed pilot selects rows0/1 and columns0/1/2/3 by identifier in each language,32 packets total. Authenticated loading took{pilot['seconds']['authenticated_loading']:.3f}s (initial byte authentication{pilot['authentication_seconds']:.3f}s), physical{pilot['seconds']['physical']:.3f}s, own counters{pilot['seconds']['counter']:.3f}s, slow discovery{pilot['seconds']['slow_discovery']:.3f}s, genuine seed reconstruction{pilot['seconds']['genuine_seed_reconstruction']:.3f}s. Full4×32/2,000-draw primary and independent report rehearsals took{pilot['seconds']['full_size_primary_report_2000']:.3f}/{pilot['seconds']['independent_report_2000']:.3f}s. Pilot tiling is disclosed software timing only. The complete independent comparison finished before main; doubled remaining forecast plus1,500s reserve was{pilot['twice_forecast_plus_reserve']:.3f}s against{pilot['remaining_cap_seconds']:.3f}s remaining. [Pilot receipt](../results/source_key_variance_stratified_redteam_20261030/PILOT.json).

## Complete finite census and validation

All512 originals independently encode/decode **525,824 characters in each direction**, including guard counts. Every saved field agrees exactly, including all64 raw lag and opportunity entries, five bin arrays, J5/C5, exact E8 numerator/denominator, floor/status and offsets. E8 is defined512/512; doubles and closure UNKNOWN are zero. All24 language×metric×arm/contrast point decompositions, exact rational identities, row/key summaries, missingness and deletion sensitivities agree. Both FI-minus-EN and50:50 mean contrasts reproduce without pooling variance or asserting cross-language key identity.

|Language|Arm|Packets|J5|C5|
|---|---|---:|---:|---:|
'''
 for l in LANGS:
  for a in ARMS:txt+=f"|{l}|{a}|128|{census['J5'][l][a]}|{census['C5'][l][a]}|\n"
 txt+='\n'+(D/'TABLES.md').read_text()
 txt+='''
The paired J5 interaction fractions are68.2361% EN/69.1045% FI; C5 gives78.1753%/68.9737%. Paired key fractions are31.4125%/29.5522% (J5) and16.9946%/19.0453% (C5). Key fractions within single arms are also reproduced, rather than inferred from the paired magnitudes. These comparisons are finite algebra, not a preference for one cipher family.

All2,000 source-row/key-column index draws per language regenerate exactly from seeds679040001/679040002 and equal679's authenticated indices. The paired arms and nine bodies stay together. Every one of48,000 metric/view draw records, both rectangle routes and all nearest-rank interval/count outputs agree with679. [Bootstrap tables](../results/source_key_variance_stratified_redteam_20261030/BOOTSTRAP_TABLES.md) give every mean/component interval and every fraction's defined/undefined count; [JSON](../results/source_key_variance_stratified_redteam_20261030/BOOTSTRAP.json) retains both rectangle routes. Undefined fraction draws are constant, not missing observations. Original missingness is zero, while the real serialized missing fixtures exercise reselection on every draw.
'''
 txt+=f'''
[Validation](../results/source_key_variance_stratified_redteam_20261030/VALIDATION.json) independently rediscovers all passages/floors on exactly32 distinct cells/64 packets: for each language rows0,1,2,3 use columns0–3,4–7,8–11,12–15 respectively, spanning all eight rows and16 distinct columns per language. Every identity and canonical map hash is listed. Fresh empty owned storage regenerates all8 sources,64 cores and128 arm keys from frozen seeds, with complete object and byte equality including attempt/rejection histories. Eight balanced paired cells/16 packets use (row,column)=(0,0),(1,8),(2,16),(3,24) in each language; source/key/map/ciphertext/counter objects match, with16,432 additional characters each direction. No copied generated objects substitute for generation.

The second standalone consumer reconstructs the full own report from own saved rows, all missing/constant controls and all bootstrap draws. Scientific IDs/exact rationals and rendered canonical tables compare exactly; numerical comparisons use abs2e-9/rel2e-10. Maximum historical numerical error is{census['max_historical_numeric_error']:.3g}, maximum independent full-census error is{val['max_independent_numeric_error']:.3g}; no discrepancy is rounded away. A further complete fresh-root test of the packaged reproduction command passes and reproduces own rows, all four final numerical/table outputs and regenerated complete objects byte for byte. It repeats the same seeds, supplies no new source draws and does not increase sample size.

## Historical chronology, scope and delivery

Step679's nonzero-constant numerical fault was discovered **after its initial census**. Its correction was followed by complete same-draw controls/pilot/main/validation reruns. Identical original/final output bytes do not erase that chronology. This red-team independently exercises nonzero constants and confirms the corrected finite results; it does not regrade the first pass or claim blindness. Exposed validation earns no fitted-recovery gate credit; the98%-plus-proven-equivalence gate remains unchanged.

The supported conclusion is **AGREES_FINITE**: the legal objects, observed counters, exact orthogonal algebra, paired contrasts and empirical-mixture calculations reproduce. Unsupported conclusions remain causal source/key variance, a separately identified Bernoulli residual, stable book or unseen-source population components, common EN/FI key variance, and any transfer to Eye plaintext or cipher-family weights. Four source rows and singleton books are material limitations alongside numerical agreement. No new source campaign is allocated.

All writes are confined to this report, its result directory and step697's pending intake. No Eye/private fixture/historical answer, forbidden continuation, game/login, external contact/post, system/power/event logs, other-process intervention or global install occurred. The owner-authorized Git delivery follows the research checkpoint. [Exact regeneration command](../results/source_key_variance_stratified_redteam_20261030/REPRODUCE.md), [bulk SHA-256/size manifest](../results/source_key_variance_stratified_redteam_20261030/GENERATED_MANIFEST.json), [final status](../results/source_key_variance_stratified_redteam_20261030/FINAL_STATUS.json) and [UTC checkpoints](../results/source_key_variance_stratified_redteam_20261030/CLOCK.jsonl) are retained. Primary research validation ended at716.774 charged awake seconds; complete command replay and delivery remain within the same four-hour cap with the25-minute reserve protected.

NEXT: Derive exact cross-arm covariance certificates explaining paired J5/C5 source/key/interaction magnitudes on these same legal rectangles, without new source draws.
'''
 # Readable spacing in prose; canonical scientific tables remain byte-exact.
 replacements={'against679': 'against 679', ',47': ', 47', ',37': ', 37', 'completed632': 'completed 632', 'authenticated679': 'authenticated 679', 'precedents632': 'precedents 632', 'verifies8': 'verifies 8', ',64': ', 64', ',128': ', 128', ',256': ', 256', 'and512': 'and 512', 'across32': 'across 32', 'at27': 'at 27', 'from18': 'from 18', 'not512': 'not 512', 'quotas1400': 'quotas 1400', 'and1342': 'and 1342', 'FI11940': 'FI 11940', ',7000': ', 7000', 'of679': 'of 679', 'freezes18': 'freezes 18', 'below69': 'below 69', 'with20': 'with 20', 'doubles,45': 'doubles, 45', 'opportunities,144': 'opportunities, 144', 'sum(lags1': 'sum(lags 1', 'serialized512': 'serialized 512', 'writers,2': 'writers, 2', ';2e': '; 2e', 'exact4': 'exact 4', ',total38': ', total 38', 'with1': 'with 1', 'constants0': 'constants 0', 'with4': 'with 4', 'and2': 'and 2', 'admissible32': 'admissible 32', 'rows0': 'rows 0', 'columns0': 'columns 0', 'language,32': 'language, 32', 'took0': 'took 0', 'physical0': 'physical 0', 'counters0': 'counters 0', 'discovery16': 'discovery 16', 'reconstruction1': 'reconstruction 1', 'Full4': 'Full 4', 'took3': 'took 3', 'plus1': 'plus 1', 'was1956': 'was 1956', 'against13802': 'against 13802', 'All512': 'All 512', 'all64': 'all 64', 'defined512': 'defined 512', 'All24': 'All 24', 'and50': 'and 50', 'are68': 'are 68', 'gives78': 'gives 78', 'are31': 'are 31', 'and16': 'and 16', 'All2': 'All 2', 'seeds679': 'seeds 679', 'equal679': 'equal 679', 'of48': 'of 48', 'with679': 'with 679', 'exactly32': 'exactly 32', 'cells/64': 'cells / 64', 'all8': 'all 8', 'and128': 'and 128', 'cells/16': 'cells / 16', 'with16': 'with 16', 'abs2': 'abs 2', '/rel2': ' / rel 2', 'is0': 'is 0', 'is2': 'is 2', 'Step679': 'Step 679', 'the98': 'the 98', 'step697': 'step 697', 'at716': 'at 716', 'the25': 'the 25', 'and16': 'and 16'}
 prose=[]
 for line in txt.splitlines(True):
  if not line.startswith('|'):
   for before,after in replacements.items():line=line.replace(before,after)
  prose.append(line)
 txt=''.join(prose)
 note.write_text(txt)
 pending=ROOT/'notes/pending/step697_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
 pending.write_text('''Step697 independently reproduces step679’s legal English and Finnish source/key rectangles and all finite variance results, including complete physical replay, raw counters, exact decompositions and crossed intervals. No unknown readable text appeared; agreement supports finite algebra and empirical mixtures, with four source rows/singleton books insufficient for causal or unseen-book claims.

|Step / Tier|Hypothesis / test|Result and exact scope|
|---|---|---|
|697 / Tier1 / legal-design|Authenticate679 at1fff7f9c and derive scientific source/key identities within each language.|PASS:8 sources,64 cores,128 arm keys,256 paired cells,512 originals; fixed4×32 rectangles per language, actual paired core/deck; EN27/FI30 cannot share a key domain.18 proposals/10 opening-tree rejections; no new draws.|
|697 / Tier1 / controls-pilot|Independent full512-row consumers and2000-draw instruments must identify source/key/interaction truth, constants and missingness before census.|PASS:12 allocations,8 authenticated632 fixtures, literal floors/opportunities/UNKNOWN,22 original/supplemental mutation checks;2 distinct construction fixes each fully rerun. Identifier2×4×2 pilot passes independent report comparison and runtime1956.846s versus13802.113s remaining.|
|697 / Tier1 / census|Recompute all physical/raw observations and finite source/key decompositions.|AGREES_FINITE:525824 characters each direction; all512 rows,24 exact point decompositions and48000 bootstrap metric/view draw records match. EN J5 K/R31/45,C5 2/20; FI51/47,5/14. Paired J5 interaction68.236/69.104%,C5 78.175/68.974%; paired key31.413/29.552% and16.995/19.045%.|
|697 / Tier1 / validation|Slow rediscovery, genuine empty-storage seed reconstruction and standalone column-first consumers must agree.|PASS:32 distinct cells/64 packets rediscovered;8sources/64cores/128arm keys regenerated with complete histories;8 paired cells/16 packets replayed; full fresh-root command also reproduces own rows/reports/objects byte-identically. No causal/population, family-weight, Eye or recovery-gate credit. [Report](../SOURCE_KEY_VARIANCE_STRATIFIED_REDTEAM_20261030.md).|

NEXT: Derive exact cross-arm covariance certificates explaining paired J5/C5 source/key/interaction magnitudes on these same legal rectangles, without new source draws.
''')
 # The finalizer and replay controller are delivery code; original scientific freeze stays unchanged.
 generated=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
 save(D/'GENERATED_MANIFEST.json',{'scope':'Only owned generated/; includes authenticated mirrors, full controls, failed-control evidence, main raw draws and fresh-root command replay','files':generated,'total_bytes':sum(x['bytes'] for x in generated)})
 clock('delivery_report_manifest_checkpoint',True)
 seal=[pin(p) for p in sorted(D.iterdir()) if p.is_file() and p.name not in ['DELIVERY_SEAL.json','DELIVERY_CHECKS.json']]+[pin(note),pin(pending)]
 save(D/'DELIVERY_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'exposed_validation_not_blind':True,'status':'AGREES_FINITE','files':seal})
 print(json.dumps({'status':'AGREES_FINITE','controls':len(controls['serialized_full_allocation']),'faults':len(controls['faults'])+len(sup['serialized_faults']),'generated_files':len(generated),'generated_bytes':sum(x['bytes'] for x in generated),'max_independent_error':val['max_independent_numeric_error']}))
if __name__=='__main__':finish()
