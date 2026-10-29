"""Honest unavailable-stage receipts, ledger/map closeout and task-only manifests."""
import os,sys,json,csv,math,hashlib,datetime as dt
from pathlib import Path
sys.dont_write_bytecode=True
from fingerprint_catalogue_20261029 import ROOT,DATA,OUT,GEN,read,put,pin,clock,Region,quant
NEXT='Build a bounded compiled timed-closure counter and verify exact agreement with the frozen counter on synthetic packets before a new catalogue pilot.'
def partial():
 P=read(OUT/'PROTOCOL.json');features=P['primary']['features'];rows={};counts={}
 for c in P['pilot']['cells']:
  p=GEN/f'pilot_{c}.jsonl';a=[json.loads(s) for s in p.read_text().splitlines()] if p.exists() else []
  counts[c]=len(a)
  if len(a)==96:rows[c]=a
 models={c:Region([[x['v'][k] for k in features] for x in a[:32]],[[x['v'][k] for k in features] for x in a[32:64]]) for c,a in rows.items()}
 own=[];matrix=[]
 for c,a in rows.items():
  tests=[[x['v'][k] for k in features] for x in a[64:]]
  own.append(dict(cell=c,covered=sum(models[c].p(x)>=.05 for x in tests),N=32))
  for target in rows:
   ps=[models[target].p(x) for x in tests];fp=[models[target].feature_ps(x) for x in tests]
   matrix.append(dict(generating_cell=c,region=target,N=32,excluded=sum(x<.05 for x in ps),per_feature_excluded={k:sum(z[i]<.05 for z in fp) for i,k in enumerate(features)}))
 N=32*len(own);covered=sum(x['covered'] for x in own)
 best=max((r for r in matrix if r['generating_cell']!=r['region']),key=lambda r:(r['excluded'],r['generating_cell'],r['region']),default=None)
 summary=[]
 for c,a in rows.items():
  numeric={k:quant([int(x['v'][k]) for x in a]) for k in ['F1','F2','F3','F4','F5','F6','F8']}
  for k,length in [('F7',83),('F10',6)]:
   coordinates=[quant([(x['v'][k]+[0]*length)[i] for x in a]) for i in range(length)]
   numeric[k]={q:[z[q] for z in coordinates] for q in ['q025','median','q975']}
  numeric['F9']=None
  summary.append(dict(cell=c,draws=96,summary=numeric,F9_status='DEFERRED_BY_PROTOCOL; pilot failed before secondary pass',reaches_18_passages=sum(x['v']['F1']>=18 for x in a),reaches_4_offsets=sum(x['v']['F3']>=4 for x in a),reaches_30_closures=sum(x['v']['F4']>=30 for x in a)))
 return dict(status='PARTIAL_ONLY_NOT_THE_EIGHT_CELL_GATE',completed_cells=len(rows),planned_cells=8,completed_fingerprints=sum(counts.values()),per_cell_completed=counts,heldout_N=N,covered=covered,coverage=covered/N if N else None,best_separation=best,separation_matrix=matrix,own_cells=own,per_cell=summary,missing_cells=[c for c in P['pilot']['cells'] if c not in rows],incomplete_cells_never_imputed=True)

def closeout():
 pilot=read(OUT/'PILOT.json');assert not pilot['passed'],'Passing pilot requires completing the study, not this blocked closeout.'
 for filename in ['ENCODER_CONTROLS.json','INDEPENDENT_ENCODER_AUDIT.json','INDEPENDENT_AUDIT_FINAL.json','SCORE_AUDIT.json','LABEL_INVARIANCE.json']:assert read(OUT/filename)['status']=='PASS'
 clock('closeout before partial power table and unavailable stages')
 part=partial();put(OUT/'PILOT_PARTIAL_POWER.json',part)
 P=read(OUT/'PROTOCOL.json')
 for name,extra in [('CATALOGUE',dict(planned_cells=51,planned_plants_per_cell=1024,main_plants_generated=0)),('NULL_REFERENCE',dict(new_null_cohort_drawn=False,new_certification_required=False)),('VALIDATION',dict(plants_generated=0,coverage=None,false_exclusion_rate=None)),('EYE_LOOKUP',dict(lookups=0,surviving_cells=None,bits_removed=None,weighted_bits_removed=None,nearest_cell=None,observed_fingerprint=None))]:
  put(OUT/f'{name}.json',dict(status='NOT_RUN_FROZEN_PILOT_GATE_FAILED',reason='Pilot incomplete or failed; no full catalogue/null/validation/Eye lookup permitted.',**extra,clock=clock('checkpoint '+name+' unavailable')))
 with (OUT/'PER_CELL_TABLE.csv').open('x',newline='') as f:
  w=csv.writer(f,lineterminator="\n");w.writerow(['cell','dose','pilot_fingerprints_completed','main_fingerprints_generated','main_median_F1','main_median_F2','main_median_F3','main_median_F4','main_median_F5','main_status'])
  for c in P['cells']:w.writerow([c['id'],c['dose'],part['per_cell_completed'].get(c['id'],0),0,'','','','','','NOT_RUN_PILOT_GATE_FAILED'])
 freeze=read(OUT/'FREEZE.json');cov=f"{part['covered']}/{part['heldout_N']} ({100*part['coverage']:.3f}%)" if part['coverage'] is not None else 'unavailable'
 best=part['best_separation'];sep=f"{best['excluded']}/32 ({100*best['excluded']/32:.3f}%)" if best else 'unavailable'
 medrows=[]
 for r in part['per_cell']:
  s=r['summary'];medrows.append('| '+r['cell']+' | '+' | '.join(str(s[k]['median']) for k in ['F1','F2','F3','F4','F5'])+' |')
 diagnosis=read(OUT/'RUNTIME_DIAGNOSTIC.json') if (OUT/'RUNTIME_DIAGNOSTIC.json').exists() else None
 dtext='\n'.join(f"- Same attempted trial 0 `{r['cell']}`: {r['F1']}passages, {r['F2']}extras, {r['F3']}offsets, {r['F5']}noncommuting failures; detector {r['detector_seconds']:.4f}s, rapid endpoints {r['rapid_seconds']:.4f}s. Full closures and off-overlap remain unknown." for r in diagnosis['rows']) if diagnosis else 'No runtime endpoint diagnostic was completed.'
 note=f'''# Fingerprint catalogue — October 29, 2026

**No readable Eye text appeared. The power pilot did not pass because the frozen fingerprint computation could not complete the declared grid. No full catalogue or Eye lookup ran.** Partial completed-cell held-out coverage is **{cov}**; the largest measured separation is **{sep}**. These partial figures do not pass the frozen eight-cell gate. Surviving cells, nearest cell, and both bits-removed values are **unavailable**, not zero.

## Protocol and measured time

Owner/orchestrator Tier 1; conservative start **2026-10-28T23:14:20Z**, four-hour measured awake cap including publication. Python monotonic_ns plus the conservatively charged initial UTC interval supplies all checkpoints. The final freeze was **{freeze['utc']}**, {freeze['clock']['elapsed_awake_s']:.3f}awake seconds after start, before catalogue generation. Protocol SHA-256: `{freeze['protocol']['sha256']}`. [Protocol](../results/fingerprint_catalogue_20261029/PROTOCOL.json), [freeze](../results/fingerprint_catalogue_20261029/FREEZE.json), [clock](../results/fingerprint_catalogue_20261029/CLOCK.jsonl).

All nine exact pinned books were present. Excerpts are sampled with replacement, shared across dose/mechanism cells; no disjoint-book or independent-book claim. The grid has **51 cells = (11 step-60 laws + 6 context parameter settings) × 3 repetition doses**. U1 register lengths1/2, U2 periods3×5/5×7, and U4 packet lengths24/36 each use three base charts and a complete injective decoder. A common label permutation and previous-output exclusion give universal no-adjacent doubles and the exact nine-body opening tree. [Exact encoders](../results/fingerprint_catalogue_20261029/ENCODERS.md).

The initial 8192/cell capacity target failed a detector-only projection before a protocol or plant existed. The prospective 1024/cell plan projects about{read(OUT/'CAPACITY.json')['projected_detector_worker_s']/2:.1f}s on2workers for detection alone. This check was **insufficient**: it did not bound dense-graph closure enumeration. A static F8 correction restricted the selected pair to at least two distinct offsets; it also preceded every plant, and the earlier task-only freeze is preserved. [Capacity](../results/fingerprint_catalogue_20261029/CAPACITY.json), [pre-plant correction](../results/fingerprint_catalogue_20261029/PRE_PLANT_CORRECTION.json).

The frozen primary rule uses F1 passages, F2 extras, F3 maximum offsets, F4 timed closures and F5 noncommuting relations. Inclusive two-sided reference ranks enter a rank product, then independent calibration supplies joint predictive p-values; a cell contains a test packet iff p≥.05. The full split is 256 reference / 768 calibration, so the joint five-feature resolution is 1/769=0.0013004. The optional 51-cell Bonferroni floor is 51/769=0.0663199: it cannot support individual grid-wide corrected rejection claims. The survival set instead inverts per-cell 95% predictive tests; composite-union rejection uses max(cell p). Neither weighting nor confidence-set inversion supplies recovered-key entropy. The frozen weighting counts declared mechanical table entries, not equiprobable legal keys.

F6 off-overlap, F7 all-83-label component sizes, F8 common-power obstruction, F9 length ≤4 affine certificate-free maximum, and F10 fixed gap bins are secondary. F9 was prospectively deferred until a passing pilot and was never computed; unavailable is never treated as zero or compatible.

## Pilot and actual failure

Each of eight declared cells requests 96 plants: 32 reference, 32 calibration and **32 fresh held-out**. The pass rule requires ≥95% pooled true-cell containment, ≥80% exclusion by a different mechanism/dose, and completion of all declared cells. No source, model, feature, seed, threshold or measured output was changed after plant generation. At most two Node workers and an asynchronous waiting controller run; V8 concurrent work and GC are off, V8pool/UVpool/BLAS limits are1. All helpers are awaited or terminated only by their own common 2400-second deadline.

The frozen step-59 `groupoid` stores canonical elementary-relation strings in `cycleSeen`. The high-dose pure-rotation and anchor trial 0 packets each raise **RangeError: Set maximum size exceeded** at its `Set.add`. Dense cases also occupy the workers far longer than the detector-only projection. Other cells finish and every available result is retained. This is a **measurement/runtime failure**, not low family likelihood, an UNSAT result, or a population false-exclusion estimate. The full gate's coverage and separation are unavailable; the following partial table is descriptive. [Completion/errors](../results/fingerprint_catalogue_20261029/PILOT_COMPLETION.json), [gate](../results/fingerprint_catalogue_20261029/PILOT.json), [partial per-feature power and regions](../results/fingerprint_catalogue_20261029/PILOT_PARTIAL_POWER.json).

{part['completed_cells']}/8 cells complete all 96 fingerprints; {part['completed_fingerprints']}fingerprints finish in total, including incomplete-cell prefixes. Partial held-out coverage is{cov}; maximum measured separation is{sep}. Missing cells are not replaced or reweighted into a passed pilot. Completed-cell medians are:

| Completed pilot cell | Passages | Extras | Offsets | Closures | Relations |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(medrows)}

The Eye reference 18/13/4/69/119 was supplied in the task; it was **not looked up or scored here**. There is no authorized closest-cell selection. Repeated zero counts in the P2 cells limit discrimination, but increasing plant count alone cannot repair the high-dose counter failure. The next prerequisite is an exact bounded counter implementation that agrees with the frozen definition on synthetic packets, including dense cases, before freezing a new pilot.

## Same-attempt runtime diagnosis and correctness

After the failed pilot, the exact two already-attempted trial-0 high-dose packets are deterministically regenerated and fast frozen endpoints extracted. No new plant, full groupoid rerun, cell replacement, region or Eye test is introduced. These are incomplete diagnostic vectors, never full fingerprints:

{dtext}

[Runtime diagnosis](../results/fingerprint_catalogue_20261029/RUNTIME_DIAGNOSTIC.json). The independent card-to-slot implementation replays all available pilot audit packets; a separate explicit context interpreter verifies each of the six parameterized encoders. Source plaintext is deliberately known in these correctness checks. They supply no power or recovery-gate credit. [Pilot physical audit](../results/fingerprint_catalogue_20261029/INDEPENDENT_AUDIT_FINAL.json), [encoder controls](../results/fingerprint_catalogue_20261029/ENCODER_CONTROLS.json), [independent context audit](../results/fingerprint_catalogue_20261029/INDEPENDENT_ENCODER_AUDIT.json).

The independent NumPy sorted-rank calculation matches every completed-cell cross-score exactly. Common random relabellings reproduce all selected windows and conjugated arrows, with identical fast features; the groupoid and affine invariance proofs avoid repeating the dense enumeration. [Score audit](../results/fingerprint_catalogue_20261029/SCORE_AUDIT.json), [label invariance](../results/fingerprint_catalogue_20261029/LABEL_INVARIANCE.json).

## Unavailable study and preservation

Stage 2 main plants: **0 generated**, no per-cell main regions or new null cohort. Stage 3 validation: **0 generated**, coverage and false-exclusion rate unavailable. Stage 4 Eye lookups: **0**; survivors, nearest cell and bits removed are JSON null. This is not evidence that no mechanism fits. The planned formulas remain log2(51/survivor count) and log2(total mechanical weight/surviving weight); with zero actual comparisons neither has a measured value. [All 51 cell statuses](../results/fingerprint_catalogue_20261029/PER_CELL_TABLE.csv), [catalogue](../results/fingerprint_catalogue_20261029/CATALOGUE.json), [validation](../results/fingerprint_catalogue_20261029/VALIDATION.json), [lookup](../results/fingerprint_catalogue_20261029/EYE_LOOKUP.json).

The active 98% plus proven-equivalence owner gate is unchanged and receives zero credit. No Eye key/plaintext/LM fit, raw Eye read/hash/redetection, cipher SIGNAL or Tier 2 promotion. All historical code/pins/receipts and AGENTS.md remain unchanged; no Completed section is added. No private fixture/historical answer or broad scratch/raw/results/truth search, download/install, game/saves/login/contact/external research post, unrelated-process action, settings/power/event-log change. One read-only query for only our worker PIDs was unavailable in this sandbox and obtained no process list. An own-child nice request was denied; workers inherit the owner-declared background environment. No subagents.

The isolated checkout, exact owned/input paths, prospective corrections, environment limits and no-input fallback are recorded in SCOPE.json. Pending idea rows are folded and removed if present. The ledger receives Tier 1rows and a five-sentence non-specialist summary; the research map and current README brief are updated. [Reproduction](../results/fingerprint_catalogue_20261029/REPRODUCE.md), [generated manifest](../results/fingerprint_catalogue_20261029/GENERATED_MANIFEST.json), [checks](../results/fingerprint_catalogue_20261029/CHECKS.json). All delivery stays inside the same four-hour cap.

NEXT: {NEXT}
'''
 (ROOT/'notes/FINGERPRINT_CATALOGUE_20261029.md').write_text(note)
 lines=[
  'On October 29, 2026, we prepared a catalogue of seventeen cipher settings at three levels of repeated source text.',
  'The first test stopped because the existing program could not count all the relationships in the most repetitive artificial messages.',
  f"Among the completed settings, it kept the correct setting for {part['covered']} of {part['heldout_N']} test messages, but the missing settings prevent a successful overall test.",
  'The complete catalogue and Eye comparison were therefore not run, and no readable Eye text appeared.',
  'The next task is to make the relationship counter handle dense artificial messages while preserving its exact answers.'
 ]
 ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();first=old.find('\n## ');assert first>=0
 pending=[]
 for directory in dict.fromkeys([ROOT/'notes/pending',DATA/'notes/pending']):
  if directory.exists():
   for p in sorted(directory.glob('*_IDEAS_ROWS.md')):pending.append((p,p.read_text()))
 section=f'''\n\n## Rejewski-style fingerprint catalogue — October 29, 2026

Owner/orchestrator Tier 1; frozen51 cells,1024 main plants/cell planned; eight-cell power prerequisite incomplete. No Eye lookup, fit, readable text, recovery-gate credit or Tier 2 promotion. [Report](FINGERPRINT_CATALOGUE_20261029.md).

| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |
| --- | --- | --- | --- | --- |
| 2026-10-29 / Tier 1 / FPC-freeze | A relabelling-invariant fingerprint can support mechanism×parameter×dose selection. | Nine exact book pins; unchanged detector/groupoid; 17 mechanical settings × 3 doses, joint five-feature ranks. | UNCLEAR: source/detector capacity passes at1024/cell; frozen joint resolution1/769, optional51-way floor.0663; dense closure cost was not bounded. | Prospective8192→1024 reduction and static F8fix precede every plant; no retrospective source/metric tuning. |
| 2026-10-29 / Tier 1 / FPC-pilot | Own-cell coverage≥95%and cross-cell separation≥80%. | 32 reference + 32 calibration + 32 held-out per 8 cells; 2400s total. | UNCLEAR / INCOMPLETE: {part['completed_cells']}/8complete,{part['completed_fingerprints']}fingerprints; partial coverage{cov},max separation{sep}; high-dose anchor Set limit. | Missing cells stay missing; partial rates cannot pass full gate or reject a family; per-feature table retained. |
| 2026-10-29 / Tier 1 / FPC-context | Complete U1/U2/U4 encoders preserve resets and avoid doubles. | Three base charts,2 parameter settings each; injective previous-label exclusion; independent physical interpreter. | UNCLEAR for Eye mechanism: encoder correctness controls pass; six parameterized mechanisms built, no fitted recovery. | Correctness is not empirical family discrimination; source repetition/no-double rules are explicit. |
| 2026-10-29 / Tier 1 / FPC-lookup | A calibrated catalogue removes mechanical choices. | Frozen gate before main/null/validation/single saved Eye lookup. | UNCLEAR / NOT_RUN: 0 main plants, 0 validation, 0 Eye lookups; survivors/nearest/bits null. | Not 0 survivors or 0 bits; no unknown-mechanism evidence or recovery authorization. |

NEXT: {NEXT}
'''
 ledger.write_text('\n'.join(lines)+section+old[first:]+''.join('\n\n'+text for _,text in pending))
 for p,_ in pending:p.unlink()
 put(OUT/'HOUSEKEEPING.json',dict(pending_folded=[str(p) for p,_ in pending],daily_summary_sentences=5,AGENTS_completed_sections_added=0))
 mapfile=ROOT/'data/research-map.json';data=read(mapfile)
 node=dict(id='fingerprint-catalogue',parent='isomorph-selection-matched',kind='test',status='inconclusive',title='Fingerprint catalogue stops at dense-graph power pilot',description='Complete context-chart encoders and a frozen repetition-dose grid expose a runtime prerequisite in the existing timed-closure counter.',entryCondition='Only public synthetic packets until a completed95%coverage/80%separation pilot; a single saved Eye lookup follows full catalogue validation.',rule='51 cells, three doses, frozen detector and F1-F5joint calibrated rank-product regions; all eight power cells must complete before main simulation or Eye scoring.',observed=f"{part['completed_cells']}/8pilot cells complete,{part['completed_fingerprints']}fingerprints. Partial coverage{cov},best separation{sep}. Dense anchor relations exceed Set limit; main/validation/Eye lookup not run.",limits='Partial rates cannot pass the gate. No survivors, nearest cell, bits, key/plaintext fit, readable Eye output or recovery credit. Detector-only capacity check missed groupoid enumeration cost.',next=NEXT,revisitWhen='A bounded exact counter agrees with the frozen statistic on synthetic controls including dense repeats, and a newly frozen pilot completes and meets both power thresholds.',related=[dict(id='idea-marathon-five-passage-groupoid',label='Original passage endpoints and timed relation definition')],evidence=[dict(path='notes/FINGERPRINT_CATALOGUE_20261029.md',label='Report, failure, partial power and scope'),dict(path='results/fingerprint_catalogue_20261029/PROTOCOL.json',label='Pre-plant51-cell grid, regions and stop rule'),dict(path='results/fingerprint_catalogue_20261029/PILOT.json',label='Frozen pilot gate result')])
 assert not any(x['id']==node['id'] for x in data['nodes']);data['nodes'].append(node);mapfile.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 p=ROOT/'README.md';s=p.read_text();a=s.index('\n\n')+2;b=s.index('\n\n',a)
 brief='**Unsolved; no readable Eye text or key recovered.** The [fingerprint catalogue](notes/FINGERPRINT_CATALOGUE_20261029.md) freezes51mechanism/parameter/repetition cells and complete context encoders, but its power pilot stops because dense artificial messages exceed the existing relationship counter. Partial completed-cell results are reported; the full catalogue and Eye lookup remain unavailable. Next: verify a bounded exact timed-closure counter on synthetic packets before another catalogue pilot.'
 p.write_text(s[:a]+brief+s[b:])
 clock('closeout report ledger map and unavailable receipts checkpoint')
 print(json.dumps(dict(completed_cells=part['completed_cells'],fingerprints=part['completed_fingerprints'],coverage=cov,separation=sep)))

def manifest():
 rows=[]
 for directory,dirs,files in os.walk(GEN):
  dirs[:]=sorted(d for d in dirs if d!='checkout')
  for name in sorted(files):
   p=Path(directory)/name
   if name!='FILE_MANIFEST.jsonl':rows.append(pin(p))
 full=GEN/'FILE_MANIFEST.jsonl';full.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows))
 put(OUT/'GENERATED_MANIFEST.json',dict(files=len(rows),total_bytes=sum(x['bytes'] for x in rows),full_manifest=pin(full),scope='Only task-owned generated outputs; never traverse an enclosing isolated checkout or other historical generated data. The checkout directory is explicitly pruned.',reproduction='REPRODUCE.md; exact code and source pins in FREEZE.json/PROTOCOL.json',clock=clock('closeout generated manifest checkpoint')))

if __name__=='__main__':{'closeout':closeout,'manifest':manifest}[sys.argv[1]]()
