"""Rows-only delivery audit and compact report; no source generation or Eye access."""
import ast,collections,hashlib,json,pathlib,platform,sys,time
import rebuild892 as r
from clock892 import clock,P

def read(n):return json.loads((P/n).read_text())
def write(n,x):(P/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 clock('delivery_validation_before');control=read('CONTROLS.json');m=read('MAIN_TABLES.json');pilot=read('PILOT.json');s=read('SENSITIVITY.json');ref=read('REFERENCE_MAIN.json');rec=read('RECOUNT.json');saved=read('SAVED_SEED_COMPARE.json')
 # Reproduce the descriptive post-main language comparison from named rows.
 old=collections.defaultdict(collections.Counter)
 old_rows=pathlib.Path(next(x['path'] for x in saved['bulk_inputs'] if x['path'].endswith('/rows.jsonl')))
 for line in old_rows.open():
  row=json.loads(line)
  if row['setting'] in ['C1_2_5_0','G3L_2_5_1']:
   old[row['law'],row['language']]['n']+=1;old[row['law'],row['language']]['MAPW']+=row['MAPW']
 comparisons={}
 for law in ['C1','G3L']:
  comparisons[law]={}
  for lang in ['en','fi']:
   own=m['tables'][law]['languages'][lang];original=old[law,lang];fresh=ref['tables'][law]['languages'][lang]
   comparisons[law][lang]={'rebuild':[own['MAPW'],own['n']],'original875':[original['MAPW'],original['n']],'fresh_reference':[fresh['MAPW'],fresh['n']],'rebuild_vs875':r.two_proportion(own['MAPW'],own['n'],original['MAPW'],original['n']),'rebuild_vs_fresh_reference':r.two_proportion(own['MAPW'],own['n'],fresh['MAPW'],fresh['n'])}
 m['descriptive_language_comparisons']=comparisons
 m['comparisons_minus_confinement']={law:r.two_proportion(m['tables'][law]['minus_conf'],m['tables'][law]['n'],*v) for law,v in r.REFERENCE.items()}
 write('MAIN_TABLES.json',m)
 pins=read('STAGE1_PINS.json');pin_checks={n:sha(P/n)==h for n,h in pins.items()};assert all(pin_checks.values())
 assert control['pass'] and len(control['baseline_controls'])==14 and all(v['final_label']=='FAILED_CONTROL' for v in control['faults'])
 assert len(control['faults'])>=5 and len(control['fork_controls'])==96
 assert m['label']==r.final_label(m['tables']) and rec['status']=='PASS'
 validation={};passing=0
 for ns in ['main','reference_main']:
  expected=m['tables'] if ns=='main' else ref['tables']
  for cell,table in expected.items():
   counts=collections.Counter();hist=collections.Counter();proposals=rejects=framing=0;languages=collections.Counter();n=0
   for line in (P/'generated'/ns/(cell+'.jsonl')).open():
    row=json.loads(line);mm=row['metrics'];n+=1;languages[row['language']]+=1
    assert [len(x) for x in row['source']['texts']]==r.LENGTHS
    assert all(r.lcp(row['source']['texts'][a],row['source']['texts'][b])==k for a,b,k in r.TREE)
    assert sum(mm['hist'].values())==mm['J'] and sum(int(k)*v for k,v in mm['hist'].items())==mm['R']
    assert r.passes(mm)==row['MAPW']
    for field in ['MAPW','minus_conf','minus_RJ','minus_both']:counts[field]+=row[field]
    hist.update(mm['hist']);proposals+=row.get('proposals',0);rejects+=row.get('source_rejections',0);framing+=row.get('framing_retries',0)
   assert n==2048 and languages=={'en':1024,'fi':1024}
   assert all(counts[k]==table[k] for k in counts) and dict(hist)==table['class_histogram']
   assert proposals==table['source_proposals'] and rejects==table['source_rejections'] and framing==table['framing_retries']
   passing+=counts['MAPW'];validation[ns+':'+cell]={'n':n,'counts':dict(counts),'language_balance':dict(languages),'histogram_rebuilt':True,'exact_forks_all_rows':True}
 assert passing==rec['passing_rows']==1435
 syntax=[]
 for f in P.glob('*.py'):ast.parse(f.read_text());syntax.append(f.name)
 z={'status':'PASS','stage1_pins_unchanged':pin_checks,'rows_only_tables':validation,'recounted_passing_rows':passing,'syntax_files':syntax,'same_model_family_not_blind':True,'workers_max':2,'numerical_threads_per_worker':1,'note':'Two single-thread Python jobs overlapped briefly during receipt verification; no helpers remain after their completed sessions. Main/control programs run serially.','saved_seed_summary':{k:{a:v[a] for a in ['n','saved_source_byte_matches','null_repeat_byte_matches','saved_windows_replayed','counter_MAPW_disagreements','counter_geometry_disagreements']} for k,v in saved['tables'].items()}}
 write('VALIDATION.json',z)
 original=pathlib.Path('results/source_returns_20261102')
 reuse={name:{'source':str(original/src),'original_sha256':sha(original/src),'copy_sha256':sha(P/name)} for name,src in [('ref_common892.py','common875.py'),('ref_law892.py','law875.py'),('ref_counter892.py','counter875.py'),('ref_census892.cpp','census_native875.cpp')]}
 write('REUSE.json',{'reference_copies':reuse,'changes':'Imports renamed to task namespace; task-local paths/runtime clock. Original source/null/card/scanner algorithms preserved. Fresh reference seed provider uses892; saved replay uses875.','rebuild_starting_point':'results/mapw_redteam_20261102/rebuild889.py; repaired before stage2 only'})
 input_paths=[pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json'),pathlib.Path('data/reference_texts/newton_ms28_english_tablet.txt'),pathlib.Path('results/grammar_map_20261102/PROTOCOL.json')]
 write('INPUTS.json',{'files':[{'path':str(f),'bytes':f.stat().st_size,'sha256':sha(f)} for f in input_paths],'saved_row_inputs':saved['bulk_inputs'],'public_books_only':True,'no_raw_Eye_or_private_fixture':True,'owned_paths':['results/mapw_redteam2_20261102/','notes/MAPW_REDTEAM2_20261102.md','notes/pending/step892_IDEAS_ROWS.md']})
 write('ENVIRONMENT.json',{'python':sys.version,'machine':platform.machine(),'platform':platform.system(),'dependencies':['Python standard library','numpy/scipy for exact binomial power only','clang++ single-thread native literal scanner'],'caches':'task generated/tmp and generated/cache','clock_basis':'UTC elapsed conservatively charged awake on owner-described never-sleeping Mac'})
 main_table=['|Cell|n|MAPW|−confinement|−R/J|Both removed|Source rejections/proposals|Price bits|Framing retries|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for cell,v in m['tables'].items():
  rate=f"{v['conditioning_price_bits']:.6f}" if v['conditioning_price_bits'] is not None else 'inherits parent'
  main_table.append(f"|{cell}|{v['n']}|{v['MAPW']}|{v['minus_conf']}|{v['minus_RJ']}|{v['minus_both']}|{v['source_rejections']}/{v['source_proposals']}|{rate}|{v['framing_retries']}|")
 histogram_table=['|Cell|Whole nontrivial class-size histogram (size: count)|','|---|---|']
 for cell,v in m['tables'].items():histogram_table.append('|'+cell+'|'+', '.join(f'{k}: {n}' for k,n in v['class_histogram'].items())+'|')
 sens_table=['|One-clause variant|Threshold changes|C1|G3L|','|---|---|---:|---:|']
 for name,v in s['variants'].items():sens_table.append(f"|{name}|{json.dumps(v['thresholds'],separators=(',',':'))}|{v['counts']['C1']}|{v['counts']['G3L']}|")
 report=f'''# MAPW prose rebuild, repaired rerun — step 892

**Part A: {m['label']}. Part B: {s['label']}.** No readable unknown plaintext appeared or was sought. The fixed pooled MAPW share reproduces, with an important qualification: **the language effects reverse and the conditioning cost roughly doubles**. This is a source-only Tier1 check, not a cipher recovery result or new cipher SIGNAL. Both laws jointly satisfy the supplied agreement label; neither drives a non-agreeing verdict.

The rebuild is by the **same model family and is not a blind author**. It starts from889's prose readings and code. Original871/875 implementations were not opened until the repaired build, readings, controls and pins were written. Those five stage-one pinned files remain byte-identical. No changes to the source/counter build followed reconciliation.

## Construction repair and controls

One repair round sufficed. The immutable-colliding-suffix/prefix-only loop is replaced by top-down tree construction: resample a colliding child edge or leaf suffix while retaining shared definitions. Null repacking also enforces exact fork characters by framing-only retries. Source no-run24 rejection is counted separately. There were no remaining caps or construction failures. The task's revised two-proportion final label replaced889's rounded fixed bands before reconciliation.

All14 analytical hand texts pass, including every specified MAPW boundary. Every pairwise exact fork passes on96 balanced source blocks and64 matched nulls (five fork nodes,36 pair relations/block). All five actual mutations—off-by-one window, unmerged windows, confinement ignored, wrong R band, and alignment-preserving null—reach **FAILED_CONTROL through the final-label function** and its rendered receipt. [Controls](../results/mapw_redteam2_20261102/CONTROLS.json), [readings addendum](../results/mapw_redteam2_20261102/PROSE_READINGS_ADDENDUM.md), [repairs](../results/mapw_redteam2_20261102/REPAIRS.md).

## Reconciliation

128 saved seeds per C1, G3L, matched null and prose cell:640 rows. All384 original source texts match saved bytes;256 null saved-window lists replay, and256 deterministic null-text repeats agree (full saved null text is not present). The rebuilt counter agrees on **640/640 MAPW decisions**. It has36 null geometry differences (11C1,25G3L), all extra displacement-zero windows; none changes MAPW. Rebuild byte identity is inapplicable because the frozen RNG schedules differ (observed0/640).

Divergences in one line: **public versus random openings and fork+1 boundary; Å/whitespace normalization; private lead-in lengths and fit rules; filler chunking; label/body/reference scheduling; seed/rejection streams; G3L collision fallback; null packing/frozen characters; window domain and empty-census convention.** These are classified individually in [DIVERGENCES.md](../results/mapw_redteam2_20261102/DIVERGENCES.md). No demonstrated original-code departure from its own prose changes MAPW on a saved row. G3L's unchecked rare fallback is explicitly recorded as a semantic risk; no repeated-object-per-body violation occurs in128 saved G3L blocks. No rebuild was adjusted to match originals.

## Pilot, power and fresh main

Pilot256/cell: C1 **39**, G3L **43**, both nulls and both prose cells **0**. The worst2048-cell forecast was13.18seconds; observed main cells take6.31–13.18seconds, so no1024 fallback. Exact joint-binomial enumeration of the specified pooled z test rejects the8% versus16% alternative with probability **{pilot['power']['2048']['two_sided_rejection_probability']:.11f}** at n2048 versus2048, two-sided alpha.01 (1024 alternative: {pilot['power']['1024']['two_sided_rejection_probability']:.8f}). This demonstrates separation at the requested alternative, not equivalence at arbitrary small differences.

All main cells have1024English/1024Finnish blocks. C1 **337/2048=16.4551%**, versus875's324/2048, pooled two-sided **p={m['comparisons']['C1']['p']:.6f}**. G3L **354/2048=17.2852%**, versus359/2048, **p={m['comparisons']['G3L']['p']:.6f}**. Confinement removal leaves both counts and p values unchanged. Every null and prose count is0/2048, below the fixed4/2048 cap.

{chr(10).join(main_table)}

C1 rejects36.2391% of source proposals and G3L37.3317%; prices 0.649256/0.674192 bits per accepted block exceed 875's 0.307201/0.325305. Bits are −log2(accepted/source proposals), excluding separately recorded framing redraws. The nulls inherit parent source conditioning, have2783/2628 exact-fork repack retries and two packing failures each; neither has a map/score rejection filter. Study prose rejects0, outside-book blend54/2102. Complete per-source counters and language/book splits are in [MAIN_TABLES.json](../results/mapw_redteam2_20261102/MAIN_TABLES.json).

The extra fresh original-code reference gives C1 **367/2048** (p=.072794 versus 875), G3L **377/2048** (p=.463826), prices 0.293472/0.303781 bits; no cross-counter MAPW disagreements on4096 original-source blocks. This run was additional calibration, not a replacement main.

**Pooled agreement conceals strong language differences.** C1 rebuilt EN/FI=144/193 versus875's249/75; G3L=136/218 versus266/93, each denominator1024. Descriptive two-sample p values are respectively3.82e−9/1.06e−14 and4.75e−13/1.40e−14. The fresh original reference retains the original direction (C1 263/104, G3L285/92). These post-hoc splits do not change the fixed pooled label, but rule out treating the source distributions as interchangeable. Scheduling/whitespace/framing causes were not isolated here.

UNTOUCHED is an English transport control: Newton English0/1024 plus matched study Finnish0/1024. The only Finnish reference in data/reference_texts is Kalevala7000, already a study book; no outside-study Finnish book exists there. Study prose is independently drawn0/2048. Newton's short finite corpus and declared cyclic continuation remain qualifications.

## Whole class-size histogram and independent recount

Counts below sum **all nontrivial classes across all accepted blocks**, not just passing rows. Per-block histograms remain in authenticated bulk rows.

{chr(10).join(histogram_table)}

A separately written diagonal scanner plus adjacency/BFS recount verifies16 balanced blocks in each of8 rebuild/reference cells **and every MAPW-passing row's complete window list**. Total1549 distinct blocks,1435 passing rows (691rebuild,744reference), no mismatch. [RECOUNT.json](../results/mapw_redteam2_20261102/RECOUNT.json) links the authenticated full passing-window list; [validation](../results/mapw_redteam2_20261102/VALIDATION.json) independently reconstructs all tables, exact forks, histogram totals, balances and final label from saved rows.

## Report-only sensitivity

Baseline C1/G3L=337/354; each row changes one clause. Nested bands use the pre-reconciliation5% half-width contraction/expansion about the midpoint. Shifted bands multiply both endpoints, with ceil(lower), floor(upper). They are not set-nested tightenings.

{chr(10).join(sens_table)}

The sharpest clause is **unused bodies**: requiring3 instead of2 leaves74/76 (21.96%/21.47% of baseline). Only this genuine tightening halves both laws, so **BROAD**. M13 leaves306/329; largest4 leaves337/351. The strongest shifted-band loss is R down5%, leaving213/224; it still does not halve either law. Supplemental alternative endpoint-nested bands are also shown in SENSITIVITY.json: R344–379 leaves184/177, J105–115 leaves230/222; neither halves both, so the BROAD conclusion does not depend on that ambiguity. All six main cells' sensitivities are saved.

## Clock, scope and reproduction

Start **2026-11-02T09:44:10Z**, deadline12:44:10Z. UTC elapsed is conservatively charged awake on the owner-described never-sleeping Mac. [CLOCK.jsonl](../results/mapw_redteam2_20261102/CLOCK.jsonl) records each stage's before/complete checkpoints. All required research stages finished by 09:56:50 UTC (760.3 awake seconds); the supplementary language-split audit and delivery/checks followed under the same cap. At most two single-thread workers briefly overlap; main work is serial. No package installation or persistent change, and all own helper sessions finish.

All inputs are synthetic/public-book data, with named historical bulk read-only from lane2 and study books read-only from lane1. All writes, compiler temps and caches are local to step892. No raw Eye input, key fit, private fixture/historical plaintext answer, game/saves, login, contact/external post, unrelated-process intervention, settings or power/event logs. The owner's98% plus proven-equivalence recovery gate is unused and unchanged. Shared ledger/map/README/AGENTS and other steps' directories remain untouched; the lane1 handoff is [step892_IDEAS_ROWS.md](pending/step892_IDEAS_ROWS.md).

[Reproduction](../results/mapw_redteam2_20261102/REPRODUCE.md), [generated manifest](../results/mapw_redteam2_20261102/GENERATED_MANIFEST.json), [source/counter pins](../results/mapw_redteam2_20261102/STAGE1_PINS.json). No blind-author or language-independent reproduction claim is made. The agreement is conditional on the supplied tree/frontier, exposed card, chosen public books and frozen prose interpretation.

NEXT: Factorially isolate whitespace and private lead-in length as causes of reversed English/Finnish MAPW rates on fresh public-book blocks with supplied framing.
'''
 import re
 def polish(text):
  for left,right in [('from889','from 889'),('Original871/875','Original 871/875'),('replaced889','replaced 889'),('All14','All 14'),('on96','on 96'),('and64','and 64'),('nodes,36','nodes, 36'),('cell:640','cell: 640'),('All384','All 384'),('bytes;256','bytes; 256'),('and256','and 256'),('has36','has 36'),('11C1,25G3L','11 C1, 25 G3L'),('observed0/640','observed 0/640'),('in128','in 128'),('Pilot256','Pilot 256'),('worst2048','worst 2048'),('was13.18seconds','was 13.18 seconds'),('take6.31','take 6.31'),('13.18seconds','13.18 seconds'),('no1024','no 1024'),('the8%','the 8%'),('versus16%','versus 16%'),('n2048','n=2048'),('versus2048','versus 2048'),('alpha.01','alpha .01'),('have1024English/1024Finnish','have 1024 English/1024 Finnish'),("versus875's324","versus 875's 324"),('versus359','versus 359'),('is0/2048','is 0/2048'),('fixed4/2048','fixed 4/2048'),('rejects36.2391','rejects 36.2391'),('G3L37.3317','G3L 37.3317'),('have2783','have 2783'),('rejects0','rejects 0'),('blend54','blend 54'),('on4096','on 4096'),("versus875's249","versus 875's 249"),('versus266','versus 266'),('denominator1024','denominator 1024'),('respectively3.82','respectively 3.82'),('and4.75','and 4.75'),('G3L285','G3L 285'),('English0/1024','English 0/1024'),('Finnish0/1024','Finnish 0/1024'),('Kalevala7000','Kalevala 7000'),('drawn0/2048','drawn 0/2048'),('verifies16','verifies 16'),('of8','of 8'),('Total1549','Total 1549'),('blocks,1435','blocks, 1435'),('691rebuild,744reference','691 rebuild, 744 reference'),('pre-reconciliation5%','pre-reconciliation 5%'),('requiring3','requiring 3'),('of2','of 2'),('leaves74/76','leaves 74/76'),('leaves306/329','leaves 306/329'),('leaves337/351','leaves 337/351'),('down5%','down 5%'),('leaving213/224','leaving 213/224'),('R344–379','R 344–379'),('leaves184/177','leaves 184/177'),('J105–115','J 105–115'),('leaves230/222','leaves 230/222'),('deadline12:44','deadline 12:44'),("owner's98%","owner's 98%"),('G3L354/2048','G3L 354/2048'),('controls0/2048','controls 0/2048')]:
   text=text.replace(left,right)
  return text.replace('|-0.000000|','|0.000000|')
 report=polish(report)
 pathlib.Path('notes/MAPW_REDTEAM2_20261102.md').write_text(report)
 pending='''Two pooled MAPW shares reproduce under the fixed rule after one framing repair: C1 337/2048 (p=.580844), G3L354/2048 (p=.836759), with both structural nulls and both prose controls0/2048. Language effects reverse and rejection prices roughly double, so REBUILD_AGREES/BROAD supports the conditional pooled source share, not interchangeable sources or a cipher solution.

|Step|Hypothesis|Expected observation|Test|Tier1 result|Numerical receipt|
|---|---|---|---|---|---|
|892|A prose rebuild reproduces875's selected heavy-repetition MAPW shares|Both laws pass the pooled two-proportion comparison; null/prose remain sparse|Repaired889 construction;14 hand controls,96 source/64 null fork controls,5 deliberate faults;640 saved rows;256 pilot and2048 main per6cells; extra original references; independent recount; clause sensitivity|UNCLEAR: REBUILD_AGREES/BROAD for pooled card, strong language divergence; no new cipher SIGNAL|C1 337/2048,p.580844;G3L354/2048,p.836759;all4controls0;unused3 leaves74/76;prices.649/.674bits;875 EN/FI directions reverse. Report notes/MAPW_REDTEAM2_20261102.md; results/mapw_redteam2_20261102/|

NEXT: Factorially isolate whitespace and private lead-in length as causes of reversed English/Finnish MAPW rates on fresh public-book blocks with supplied framing.
'''
 pathlib.Path('notes/pending/step892_IDEAS_ROWS.md').write_text(polish(pending))
 clock('delivery_validation_complete',status='PASS',PartA=m['label'],PartB=s['label'])
 # Bulk-only manifest: no private inputs and no volatile self-hash.
 files=[{'path':str(f.relative_to(P)),'bytes':f.stat().st_size,'sha256':sha(f)} for f in sorted((P/'generated').rglob('*')) if f.is_file()]
 write('GENERATED_MANIFEST.json',{'files':files,'regeneration':'REPRODUCE.md; namespaces892|controls, saved original875 seeds,892|pilot,892|main,892|reference-main','total_bytes':sum(x['bytes'] for x in files)})
 print(json.dumps({'status':'PASS','PartA':m['label'],'PartB':s['label'],'bulk_bytes':sum(x['bytes'] for x in files)}))
if __name__=='__main__':main()
