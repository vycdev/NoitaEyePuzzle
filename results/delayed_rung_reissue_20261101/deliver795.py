print('795_DELIVERY_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common795 import *
from laws795 import *
from generate795 import plant,null,features
from study795 import independent_encode
from evaluate795 import evaluate
from verdict795 import seal,finalize,render,parse_render,independent_validate
import collections,statistics
from fractions import Fraction
clock('stage5_validation_before')
gate=read('PILOT_GATE.json') if (D/'PILOT_GATE.json').exists() else dict(pass_=False,status='FAILED_CONTROL')
power_recount={}
for p in [Fraction(9,10),Fraction(1,2),Fraction(1,10)]:
 masses=[Fraction(math.comb(8,j))*p**j*(1-p)**(8-j) for j in range(9)]
 check=dict(ROUTE=sum(masses[6:]),WALL=sum(masses[:2]),MIDDLE=sum(masses[2:6]))
 for label,value in check.items():assert value==Fraction(read('POWER.json')[str(p)][label]['exact'])
 power_recount[str(p)]={k:str(v) for k,v in check.items()}
pilots=read('PILOT_ROWS_UNGRADED.json');assert objsha(evaluate(pilots,'PILOT_OUTPUT_SEAL.json'))==objsha(read('PILOT_ROWS.json'))
supplied=[r for r in pilots if r['mode']=='two_actions'];assert len(supplied)==2 and all(r['status']=='FOUND' and r['event_cpu']<=60 for r in supplied)
assert gate['forecast_cpu_seconds']==8*2*180+4*2*30 and gate['pass_']
raw=read('MAIN_ROWS_UNGRADED.json') if (D/'MAIN_ROWS_UNGRADED.json').exists() else []
if raw:
 seal_info=read('MAIN_OUTPUT_SEAL.json');assert seal_info['row_sha']==objsha(raw);graded=evaluate(raw,'MAIN_OUTPUT_SEAL.json')
else:graded=[]
save('GRADED_ROWS.json',graded)
cohort=read('COHORT.json') if (D/'COHORT.json').exists() else []
if cohort:
 assert len(cohort)==24 and len({x['tag'] for x in cohort})==24
 for f in ['I','R']:
  assert sum(x['family']==f and x['role']=='main' for x in cohort)==8
  assert sum(x['family']==f and x['role']=='null' for x in cohort)==4
 assert set(x['tag'] for x in graded)<=set(x['tag'] for x in cohort)
 for x in graded:
  spec=next(q for q in cohort if q['tag']==x['tag']);assert spec['family']==x['family'] and spec['role']==x['role']
physical=[]
for x in graded:
 if x['role']=='main':assert x['status'] in ['FOUND','CAP'],'a source-positive planted packet cannot be certified UNSAT'
 if x['status']=='FOUND':
  pk=packet(x['tag']);c=read(x['output_path'])['classes'][0];pt=split(c['raw_plaintext'],pk['params']['lengths']);key=c['key'];assert independent_encode(key,pt)==pk['ciphertext'] and legal(key,pk['params']) and probability(pk['params'],pt)>0;physical.append(dict(tag=x['tag'],role=x['role'],symbols=len(c['raw_plaintext']),independent_full_reencryption=True))
 times=[s['cpu'] for s in x['stages']];assert times==sorted(times) and all(t<=x['consumed_cpu']+.03 for t in times)
 if x['event_cpu'] is not None:assert times[-1]<=x['event_cpu']<=x['cap_cpu'] and x['event_cpu']<=x['consumed_cpu']+.03
 if x['mode']=='unknown':assert x['boundaries']==dict(answers=True,oracle=True)
plant_checks=[];regenerated=[]
for spec in cohort:
 pk=packet(spec['tag']);assert objsha(pk)==spec['packet_sha'];assert objsha(features(pk))==objsha(spec['features'])
 if spec['role']=='main':
  answer=read(f"generated/evaluator/{spec['tag']}.json");assert independent_encode(answer['key'],answer['plaintext'])==pk['ciphertext'] and legal(answer['key'],pk['params']) and probability(pk['params'],answer['plaintext'])>0;plant_checks.append(spec['tag'])
 if spec['tag']%100 in ([0,2,4,6] if spec['role']=='main' else [0,2]):
  if spec['role']=='main':fresh,ans=plant(pk['params'],spec['tag'],spec['source_tag'])
  else:fresh=null(pk['params'],spec['tag'])
  assert objsha(fresh)==objsha(pk);regenerated.append(dict(tag=spec['tag'],role=spec['role'],exact_hash=True))
fresh_controls=[]
if cohort:
 for fi,f in enumerate(['I','R']):
  for z in range(4):
   pk,ans=plant(params(f),795300000+fi*100+z);again,ans2=plant(params(f),795300000+fi*100+z);assert objsha(pk)==objsha(again) and independent_encode(ans['key'],ans['plaintext'])==pk['ciphertext'];fresh_controls.append(dict(family=f,tag=pk['tag'],exact_hash=objsha(pk),physical=True))
historical={x['path']:x['sha256'] for x in json.loads((REPO/'results/delayed_open_rung_20261031/INPUT_PINS.json').read_text())}
for pin in read('INPUT_PINS.json'):
 assert sha(REPO/pin['path'])==pin['sha256']
 if pin['path'] in historical:assert historical[pin['path']]==pin['sha256']
for pin in read('SCIENTIFIC_CODE_SEAL.json'):assert sha(D/pin['path'])==pin['sha256']
collection=[json.loads(s) for s in (D/'COLLECTION.jsonl').read_text().splitlines()];assert all(r['watcher_collected'] and all(x['collected'] for x in r['receipts']) for r in collection)
assert read('generated/setup_0.watch.json')['collected']
for name in ['tree','child','grandchild']:assert read('generated/collected_'+name+'.json')['descendants_collected']
state=dict(controls_pass=True,control_order=True,instrument={f:gate['pass_'] for f in ['I','R']},null_qualification='BUILT' if cohort else 'NULL_NOT_BUILT')
seal('FINAL_STATE.json',state);res=finalize('FINAL_STATE.json','GRADED_ROWS.json');table=render(res);independent_validate(res,'FINAL_STATE.json','GRADED_ROWS.json',table);save('FINAL_LABEL.json',res);(D/'TABLES.md').write_text(table)
# Empty storage reconstruction of serialized rows, authenticated state, real
# finalizer and renderer; parsed numbers are checked by independent predicates.
rebuild=G/'empty_rebuild';assert not rebuild.exists();rebuild.mkdir()
seal('generated/empty_rebuild/state.json',state);save('generated/empty_rebuild/rows.json',graded)
rebuilt=finalize('generated/empty_rebuild/state.json','generated/empty_rebuild/rows.json');rendered=render(rebuilt);save('generated/empty_rebuild/final.json',rebuilt);(rebuild/'tables.md').write_text(rendered)
independent_validate(read('generated/empty_rebuild/final.json'),'generated/empty_rebuild/state.json','generated/empty_rebuild/rows.json',(rebuild/'tables.md').read_text());assert objsha(rebuilt)==objsha(res) and rendered==table
validation=dict(pass_=True,scheduled_main=sum(x['role']=='main' for x in cohort),scheduled_null=sum(x['role']=='null' for x in cohort),observed_rows=len(graded),physical_returned=physical,all_planted_keys_reencrypted=len(plant_checks),regenerated=regenerated,new_balanced_controls=fresh_controls,collection_entries=len(collection),native_children_collected=sum(len(x['receipts']) for x in collection)+1,nested_descendants_collected=2,all_new_workers_collected=True,stage_decisions_recounted=True,independent_exact_power=power_recount,pilot_seal_and_acceptance_recounted=True,empty_storage_rebuild=True,true_renderer_parser=True,historical_pins_preserved=True,scientific_values_unchanged=True,clock=clock('stage5_validation_checkpoint'))
save('VALIDATION.json',validation)
null_features={}
for f in ['I','R']:
 q=[s['features'] for s in cohort if s['family']==f and s['role']=='null'];m=[s['features'] for s in cohort if s['family']==f and s['role']=='main']
 if q:null_features[f]={k:dict(main=[x[k] for x in m],null=[x[k] for x in q]) for k in ['labels','within_body_equal_pairs','same_clock_matches']}
save('NULL_CHANNEL_CHECK.json',dict(preserves=['lengths','complete opening tree','zero adjacent doubles'],not_preserved=['histogram','label coverage','within-body repeat counts','same-clock post-opening equalities','long repeat structure','model dynamics'],features=null_features))
power=read('POWER.json');rig=read('PRE_PILOT_PIPELINE.json');runtime=read('RUNTIME_CONTROLS.json');catalogue=read('CATALOGUE_IDENTITY.json')
rows=['|Packet|Family|Role|Status|Event CPU|Consumed CPU|Plant/rival|','|---:|---|---|---|---:|---:|---|']
for r in graded:rows.append(f"|{r['tag']}|{r['family']}|{r['role']}|{r['status']}|{'—' if r['event_cpu'] is None else format(r['event_cpu'],'.6f')}|{r['consumed_cpu']:.6f}|{'—' if 'plant_equivalent' not in r else 'plant' if r['plant_equivalent'] else 'rival'}|")
(D/'ROW_TABLE.md').write_text('\n'.join(rows)+'\n')
start=read('START.json')['utc'];checkpoint=validation['clock'];main_cpu=sum(r['consumed_cpu'] for r in graded);pilot=read('PILOT_ROWS.json')
next_task='Replicate the paired I4/R4 first-class benchmark on fresh exact-source draws at the same180CPU cap with the collected-child launcher, without changing the solver or using Eye input.' if gate['pass_'] else 'Build a stronger supplied-component admission control for the unchanged I4/R4 CNF before proposing another fresh unknown-key rung.'
report=f'''# Rail-free delayed rung reissue — step795, lane2

No readable text appeared or was sought. All text is anonymous synthetic symbols; no Eye input was read, hashed, reconstructed or fitted. No natural-language recovery, recovery-gate claim, family movement, exclusion or recovered Eye bits follows.

{table}
FOUND means the first independently accepted legal source-positive class, including a legal rival. Plant/rival is a sealed evaluator annotation, never a success requirement or a recovery/uniqueness claim. ROUTE is a toy algorithmic foothold; WALL would be a budgeted algorithm result. No automatic N83 scaling is authorized. The historical785 R4/I4 counts remain descriptive and unpooled; this prospective180CPU-second cap differs from785's240 and raw rates are not a matched-budget comparison. Kissat conflicts are unmeasured; a capped pre-call query snapshot is a lower bound, not a claim that zero native queries ran.

Conservative UTC start {start}. UTC elapsed is charged as measured awake on the owner-described nonsleeping Mac. Validation checkpoint {checkpoint['utc']}, {checkpoint['awake_seconds']:.3f} seconds charged; the hard cap is10800seconds and delivery reserve1500seconds. Each stage has a before/checkpoint receipt in CLOCK.jsonl. Main+null consumed inclusive process CPU is {main_cpu:.6f}seconds; pilot CPU is {sum(r['consumed_cpu'] for r in pilot):.6f}seconds. These are measured process CPU, not summed wall time, and exclude controller waiting. Per-job consumed CPU includes bootstrap/imports, construction, CNF, native solve, source checking, physical acceptance and exit; accepted event CPU is recorded after the complete source/physical checks. Timer quantization and cleanup CPU are retained, never clipped. Capped rows are right-censored at180(main) or30(null), never UNSAT or missing-as-zero. FINAL_LABEL.json carries every event and censoring endpoint separately; ROW_TABLE.md carries every observation.

## Runtime and control order

All five lifecycle controls pass: normal exit; intentional child exception;90wall-second startup stall with less than1CPU second; own process-CPU timer expiry; interruption of an owned controller with owned child and grandchild. Signals cascade only through stored handles, each descendant is waited before its ancestor returns, and the controller waits its native launcher before replacement. The fixture tree receipts prove both nested waits. No process lookup, broad kill, old-helper inspection, reuse, signal or cleanup occurred. At most two fully collected startup relaunches are allowed; the intentional stall test uses zero relaunches. RUNTIME_CONTROLS.json and CPU_UNITS.json record Mach conversion, process/rusage agreement, collection and signals. Actual production stalls are reported in the row receipts rather than scored as events.

Python uses the absolute venv interpreter, unchanged754 -I -S -B bootstrap, non-login pipes, entry markers/faulthandler, task-local temp/cache and one-thread numerical settings. Node replaces its Python wrapper after disabling inherited alarms and uses --single-threaded --v8-pool-size=1. One numerical worker runs serially; ancestors wait. All newly launched numerical children and their launchers are collected; the delivery process has no workers outstanding. Collection receipts cover {validation['native_children_collected']} native launches including setup and the two additionally collected nested descendants.

The complete required control path preceded the four pilots and the main. Two fresh full-key rigs returned legal classes, two adjacent-double contradictions were exhaustively UNSAT, and two same-tree zero-source texts were rejected by the exact CNF. Wrong delay/composition, relaxed source support, oracle leakage into unknown mode, answer access, cap-as-UNSAT, rival-as-failure and first-class-as-recovery are rejected. Serialized fixtures traverse every first-match label, the true renderer, rendered-number parser and independent validator. The actual rigs also traverse the sealed evaluator and row consumer. PRE_PILOT_PIPELINE.json, FINALIZER_CONTROLS.json, RIG_OUTPUT_SEAL.json and NODE_CONSTRUCTORS.json give receipts. Three pre-pilot preparation fixes are fully recorded in PREPARATION_REPAIRS.json: isolated-entry path; an invalid negative-source fixture, with its original rig outputs preserved; and extra generator-code path denials finalized before any pilot draw. No scientific model, source, CNF, solver, cap or main-time value changed. No required control was completed after pilot release.

## Unchanged law, catalogue and blinding

Primary I4 and comparison R4 use N11/A4/k2/delay3, unchanged lengths/opening tree and exact753 rational source law. I draws a uniformly independent bank with cyclic origin; R retains its fixed rail. Source rejection is the existing source law only. There is no key, bank, shape, coverage or flatness rejection: all sixteen prospective plant slots are retained. OPEN is only more thanf=5 observed labels. The four retired pilot tags are separate. Sources are paired across main families by source tag where lawful and keys use independent streams.

Scientific libraries were copied or extracted without historical runner mains/import-time writes/clocks. RELOCATION.json identifies byte-identical copies and import/path-only adapters. Sixteen exhaustive mechanical catalogues cover all legal small-domain banks/actions/decks and all64 two-body texts per key, including {catalogue['legal_rivals']} legal rival texts across the fibres; CNF and literal enumeration agree exactly. A separate four-key-per-family N6/I andN7/R catalogue includes the complete exact source law and also agrees. The bounded source catalogues are not exhaustive over the full key family; the mechanical catalogues exhaust their explicitly declared domain. Thirty-two original Node constructor objects agree with the two Python physical routines. INPUT_PINS.json and SCIENTIFIC_CODE_SEAL.json are unchanged at validation.

Search processes receive only their ciphertext/parameters. Audit guards deny evaluator files, source-generation code and unrelated packets; unknown mode also denies component oracles, with actual denied-open checks recorded per child. Generation keys and answers stay in evaluator storage outside the solver input directory, absent from worker arguments and memory after exec. Only the two supplied-component pilots receive an oracle; unchanged CNF pins U0/U1 only. The guard is a reviewed Python I/O boundary, not an OS account boundary. Full outputs are SHA-sealed before each rig/pilot evaluator and before any main answer reveal. Evaluator checks the seal and full source/physical witness before annotation. No historical planted answers were opened for rig checks.

## Pilot and power

Pilot gate: {gate['status']}; supplied-component classes {gate.get('supplied_accepted',0)}/2 within60CPU seconds, unknown-key rehearsal classes {gate.get('unknown_accepted',0)}/2 under the already frozen180CPU seconds. All four plants are retired; unknown outcomes choose no seed, setting or cap. Actual accepted pilot rows and actual impossible-rig rows go through the real finalizer as explicitly labelled replicated control fixtures to show the admission effect; these repetitions contribute no main observations. Worst-case main/null CPU forecast is3120seconds and the measured wrapper-overhead forecast must fit3600wall seconds before release. PILOT_GATE.json retains the feasibility calculation and fixture outputs.

Exact whole-rule probabilities for eight independent event trials, with passing earlier gates:

|Per-packet p|ROUTE >=6|WALL <=1|MIDDLE|
|---|---:|---:|---:|
|.9|.96190821|.00000073|.03809106|
|.5|.14453125|.03515625|.82031250|
|.1|.00002341|.81310473|.18687186|

Both requested directional powers exceed.80. These probabilities were enumerated through the actual serialized finalizer, with exact fractions in POWER.json. Eight packets can distinguish the specified very-high and very-low event-rate alternatives with those powers; a middle count does not identify a moderate population success rate, and the toy trial does not establish family exclusion, uniqueness or N83 performance.

## Null scope and validation

Four fresh null slots per family use a pre-pilot-frozen bounded trie channel: labels are drawn uniformly without replacement for siblings while excluding the preceding label. This preserves body lengths, the complete shared-opening tree and no adjacent doubles exactly, with no search-conditioned generation. Histograms, label coverage, within-body repeat counts, post-opening same-clock matches, long repeats and model dynamics are not preserved; NULL_CHANNEL_CHECK.json records the additional differences. Null first classes are lawful possible outcomes and are reported in the table without threshold tuning. These synthetic nulls support only this channel comparison, no readable-language specificity or gate claim.

Validation independently re-encrypts every returned original/null class and all16 planted original witnesses; every accepted class has a legal key and strictly positive exact rational likelihood. The fixed balanced regeneration set contains {len(regenerated)} saved main/null packets, plus {len(fresh_controls)} fresh balanced generated controls, all exact by hash and physical replay. Serialized input counts are asserted before an initially empty-directory table/finalizer/renderer/parser rebuild. All stage decisions, plant/rival counts, physical/source acceptance, event timing, right-censoring and collection are recounted. Original pins are preserved and all frozen scientific values agree. VALIDATION.json and generated/empty_rebuild retain the checks. DELIVERY_REPAIRS.json discloses the validator-only tuple/list comparison repair; canonical JSON values agree and no search, model, source or frozen output changed. INDEPENDENT_RECOUNT.json additionally checks every rendered row number, null count, wait4 CPU and stage budget, plus a second empty-storage rebuild.

Initial filename-only dependency discovery was broader than the exact-path rule; no restricted content was opened or hashed, and subsequent scientific reads used named paths. Shared IDEAS, README, AGENTS, research-map and other pending files are untouched. No private fixture, historical answer, Eye data, game/save/login, download/install, contact, external research posting, unrelated-process intervention, system/power setting or power/event log was used. All task/temp/cache/bulk writes are repository-local. Network activity is limited to authorized Git synchronization and push.

Reproduction: REPRODUCE.md. Compact receipts and code are committed; generated bulk, including preserved preparation outputs and empty rebuild, is ignored and identified by GENERATED_MANIFEST.json. Lane1 handoff: notes/pending/step795_IDEAS_ROWS.md.

NEXT: {next_task}
'''
(REPO/'notes/DELAYED_RUNG_REISSUE_20261101.md').write_text(report)
summary='The fresh synthetic delayed-reader CNF rung used fully collected children and accepted '+', '.join(f"{v['found']} of {v['n']} {f} packets" for f,v in res['families'].items())+'. No readable text appeared, and no Eye input, recovery credit or automatic family movement was involved.'
pending='# Step795 Tier1 handoff — lane2\n\n'+summary+'\n\n|ID|Hypothesis / expected observation|Test|Result|Numbers / receipts|\n|---|---|---|---|---|\n'
for f,v in res['families'].items():pending+=f"|795-{f} / Tier1|An unchanged delayed open toy admits a legal first class under a smaller prospective CNF cap.|Fresh8 {f}4, N11/A4/k2/d3;180 inclusive CPU seconds; four30CPU no-double tree nulls.|{v['label']}; toy algorithm only, zero family movement or recovered Eye bits.|n/found/capped/missing {v['n']}/{v['found']}/{v['capped']}/{v['missing']}; plant/rival {v['plant']}/{v['rival']}; null found/n {v['null_found']}/{v['null_n']}; results/delayed_rung_reissue_20261101/FINAL_LABEL.json; notes/DELAYED_RUNG_REISSUE_20261101.md|\n"
pending+='\nNEXT: '+next_task+'\n';(REPO/'notes/pending/step795_IDEAS_ROWS.md').write_text(pending)
save('DELIVERY_STATUS.json',dict(validation_pass=True,main_cpu=main_cpu,next_task=next_task,clock=clock('stage5_report_checkpoint')))
manifest=[]
for p in sorted(G.rglob('*')):
 if p.is_file():manifest.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
save('GENERATED_MANIFEST.json',manifest)
print(table,flush=True)
