"""Delivery from sealed serialized results. No solver calls or target inputs."""
import hashlib,math,shutil,statistics,sys
from adapter749 import make_case
from consumers749 import *

def independent_replay(k,text):
 # Separately implemented site->card scatter. Each old site moves to U^-1(site).
 n=k['n'];result=[]
 for body in text:
  cards=dict(enumerate(k['deck']));emitted=[]
  for letter in body:
   emitted.append(cards[k['read'][letter]])
   action=k['actions'][letter];cards={new:cards[old] for new,old in enumerate(action)}
  result.append(emitted)
 return result

def validation(rows):
 witnesses=0
 for r in rows:
  if not r.get('output'):continue
  assert digest(ROOT/r['output'])==r['output_sha256']
  p=read(f'generated/solver/packet{r["tag"]}.input.json');out=read(r['output'])
  for v in out['classes']:
   assert legal_key(v['key'],p['params']);assert independent_replay(v['key'],split(v['plaintext'],p['params']['lengths']))==p['ciphertext'];witnesses+=1
 regen=[]
 # Eight distinct production packets, including EYE and the ladder.
 selected=rows[:6]+[next(r for r in rows if r['cell']=='D1'),next(r for r in rows if r['cell']=='N13')]
 for r in selected:
  p,ans,counts=make_case(r['N'],r['A'],r['m'],r['scale'],r['tag'])
  ip=ROOT/f'generated/solver/packet{r["tag"]}.input.json';ap=ROOT/f'generated/evaluator/packet{r["tag"]}.answer.json'
  assert (json.dumps(p,sort_keys=True,indent=2)+'\n').encode()==ip.read_bytes();assert (json.dumps(ans,sort_keys=True,indent=2)+'\n').encode()==ap.read_bytes();regen.append(dict(tag=r['tag'],input_sha256=digest(ip),answer_sha256=digest(ap),identical=True))
 save('VALIDATION.json',dict(status='PASS',physical_witnesses=witnesses,seed_replays=regen,checkpoint=clock('validation_checkpoint')))

def reference744():
 b=ROOT.parents[1]/'results/discovery_runtime_cost_20261030';timing=json.loads((b/'N11_ROWS.json').read_text());out=[]
 for r in timing:
  tag=r['tag'];p=json.loads((b/f'generated/solver/packet{tag}.input.json').read_text());a=json.loads((b/f'generated/evaluator/packet{tag}.answer.json').read_text());o=json.loads((b/f'generated/solver/main_N11_{tag}.output.json').read_text());truth=canon(x for body in a['plaintext'] for x in body);g=grade_text(truth,o['classes'][0]['plaintext'],3,p['params']['lengths'])
  out.append(dict(tag=tag,cell='REF744',first_class=r['first_class'],first_class_cpu=r['first_class_cpu'],L=sum(p['params']['lengths']),classes=r['classes'],grade=g,complete=r['complete']))
 save('REFERENCE744.json',out);return out

def descriptive_tables(rows):
 out=table(rows)
 for t in out:
  rs=[r for r in rows if r['cell']==t['cell'] and r['status'] not in ['NOT_RUN','NOT_BUILT']]
  def bounds(key):
   xs=[r[key] for r in rs if r.get(key) is not None];return [min(xs),max(xs)] if xs else [None,None]
  t.update(first_cpu_range=bounds('first_class_cpu'),whole_case_cpu_range=bounds('cpu'),whole_case_wall_range=bounds('wall'))
 return out

def fmt(x):return 'unmeasured' if x is None else f'{x:.3f}'
def document(rows,ledger,tables,ref):
 lab=labels(rows,ledger);eye=[r for r in rows if r['cell']=='EYE'];n13=[r for r in rows if r['cell']=='N13'];nt=next(t for t in tables if t['cell']=='N13');med=nt['first_cpu'];forecast=med is not None and 388.17973718352914<=med<=776.8776080644648
 s=f'''# First-class ladder and density — step749, lane2

No readable text appeared. The source consists of anonymous synthetic symbols.
Shape label **{lab['shape']}**; ladder label **{lab['ladder']}**. Evidence weight is
zero: no Eye file was read, hashed or fitted, no real-target key bits are removed,
no owner-gate credit or actual-input authorization follows. The owner's 98% plus
proven-equivalence rule remains unchanged; G_r is solely this study's toy audit.

Conservative start 2026-10-30T21:55:58Z, four-hour monotonic awake cap with
1,500 seconds reserved for delivery. One serial computational solver child,
one native thread; all numerical pools 1. No priority/affinity/power settings
were changed. Exact stage and per-case clocks are in CLOCK.jsonl. The absolute
venv interpreter was used. Running steps747/748 were not read. All writes are
owned task paths; lane1's shared ledgers/maps/AGENTS/README remain untouched.

## Construction, controls and metric

All seven scheduled cells build without changing the geometry; no NOT_BUILT.
CONSTRUCTOR_AUDIT gives fork arity3≤A, F=max(A,N//2), per-action and source
attempt counts (rejections=attempts−1, also explicit in CONSTRUCTOR_REJECTIONS), realized body lengths, motif size/offset and tight legal start
ranges. EYE is N11/A4/m2/F5/L137 with lengths13/14/16/13/18/16/16/16/15;
N13 is A3/m3/F6/L640. The imported engine's nine-body, opening1–5,
block-length1 and partition-size domains are checked before solver runs.
At law values, parameters agree exactly at N11,N13,N83; all eight saved744
N11 inputs are reproduced byte for byte at (11,3,2,4), including their RNG draws.
This is a parameter adapter, not a new source or encoder.

The pinned direct encoder is unchanged. THEORY proves that the first accepted
legal, independently replayed, source-positive canonical text belongs to the
complete catalogue. The solver never reads an evaluator. Two specified744
saved controls return catalogue members; both specified463 empty controls reach
complete UNSAT; the forced cap is UNKNOWN. No exhaustion precondition applies
to discovery. Every accepted class is physically replayed before its timestamp.
Complete catalogue means native incremental UNSAT, without an independent proof
certificate. First times include imports/build/solve/replay from interpreter
entry; whole wall includes launch/teardown and is the inclusive cap clock.

732's exact definition: “All 108 rivals change 9 characters, touching all 9
bodies at clock 0 only; none touches an unshared cell.” Saved examples reproduce
G=116/125 and G_r=1. G optimizes one global alignment over all A letters; G_r
optimizes the same after removing the nine clock0 cells once. Usefulness is
50*correct_r≥49*(L−9), with exact integers. At L137 a root-only nine-character
change costs6.5693%; at1027 it costs.87634%. Neither removal nor alignment
uses the planted root-tie diagnosis to select the output.

CONTROL_CHECKLIST is sealed DONE before the first production pilot. Serialized
fixtures exercise every real finalizer/renderer/validator branch in one frozen
row order. The finalizer reads the sealed ledger from disk, including a separate
FAILED_CONTROL ledger, with no fixture-default control state. Real wrong
consumers cover plant-aware selection, pre-replay timestamps, cap-as-empty,
three-letter alignment at A4, duplicate root removal, nominal instead of realized
length, premature grading, and duplicate layer time. POWER checks
P(X≥5|n6,p.9)=.885735, equal to P(X≤1|p.1); at.5 each tail is.109375.
Six packets cannot reliably separate intermediate rates or prove a population
claim. Fixed n is a compute choice, never a stopping justification.

## Frozen cells and observed results

'''+render(rows,ledger)
 s+='\nFirst-class wall/CPU ranges, whole-case wall/CPU ranges and layer CPU medians are in TABLES.json. Medians are over observed first-class events; caps are censored, never zero or empty. Complete median classes excludes capped catalogues; their observed counts are lower bounds.\n\n'
 s+='744 reference: 8/8 legal and useful first classes, L548, median first wall '+fmt(median([r['first_class'] for r in ref]))+'s, CPU '+fmt(median([r['first_class_cpu'] for r in ref]))+'s, median complete classes '+fmt(median([r['classes'] for r in ref]))+'. These eight timings are reused, not rerun; only the two required controls were rerun.\n\n'
 s+='|EYE packet|Status|First wall / CPU s|G|G_r|Changed|Period-two shape|\n|---|---|---:|---|---|---:|---|\n'
 for r in eye:
  g=r.get('grade',{});s+=f"|{r['tag']}|{r['status']}|{fmt(r.get('first_class'))} / {fmt(r.get('first_class_cpu'))}|{g.get('G','—')}|{g.get('G_r','—')}|{g.get('changed','—')}|{g.get('period_two_pairs','—')}|\n"
 s+='\n|N13 packet|Status|First wall / CPU s|G|G_r|Classes observed|\n|---|---|---:|---|---|---:|\n'
 for r in n13:
  g=r.get('grade',{});s+=f"|{r['tag']}|{r['status']}|{fmt(r.get('first_class'))} / {fmt(r.get('first_class_cpu'))}|{g.get('G','—')}|{g.get('G_r','—')}|{r.get('classes','—')}|\n"
 def cpu_lower(r):
  if r.get('first_class_cpu') is not None:return r['first_class_cpu']
  p=ROOT/f"generated/solver/{r.get('stem','missing')}.progress.json"
  return json.loads(p.read_text()).get('cpu',0) if p.exists() else 0
 bounds_low=[cpu_lower(r) for r in n13 if r['status']!='NOT_RUN']
 bounds_high=[r.get('first_class_cpu') if r.get('first_class_cpu') is not None else float('inf') for r in n13 if r['status']!='NOT_RUN']
 lo=statistics.median(bounds_low) if bounds_low else None;hi=statistics.median(bounds_high) if bounds_high else None
 comparison='unlocated because of censoring'
 if lo is not None and hi is not None and math.isfinite(hi):comparison='inside' if 388.17973718352914<=lo<=776.8776080644648 and 388.17973718352914<=hi<=776.8776080644648 else 'outside or interval-overlapping'
 s+=f'\n744 first-class N13 forecast:541.492 CPU s, whole-case bootstrap interval[388.180,776.878]. Observed-event median:{fmt(med)} CPU s. Six-packet CPU-median interval:[{fmt(lo)}, {fmt(hi)}]; comparison:{comparison}. A median over found events alone is not the six-packet median when capped packets remain.\n'
 s+='\n## One-axis comparisons, limits and unicity\n\n'
 by={r['cell']:r for r in tables}
 for axis,cells in [('L at A3/m2/N11',['D1','D2','D3']),('A at scale1/m2/N11',['D1','EYE']),('A at scale4/m2/N11',['REF744','A4S4']),('m at A3/scale4/N11',['REF744','M3S4']),('N at A3/m3/scale4 (realized L also differs)',['M3S4','N13'])]:
  s+=axis+': '+', '.join(c+':'+(fmt(median([r['first_class_cpu'] for r in ref])) if c=='REF744' else fmt(by[c]['first_cpu']))+' CPU s' for c in cells)+'.\n\n'
 s+='The reference provides scale4 on the L axis; that point is historical and shares machine-load uncertainty. The744 N11→N13 comparison changes m2→m3. M3S4→N13 fixes A,m,scale but L and geometry still change, so neither isolates N alone. Full per-packet CPU and wall ranges, plus calibration workloads before/after every run, are retained rather than assigning current other-lane load or core residency. Calibration is the fixed800,000-iteration integer LCG and8 SHA256 passes over32MiB. No other process is inspected.\n\n'
 a4=by['A4S4'];d1=by['D1'];refcpu=median([r['first_class_cpu'] for r in ref])
 s+=f"A4S4 is the stated425 cell (old0/8), whereas744 usedA3. Here it reaches {a4['legal']}/{a4['packets']} legal first classes, {a4['useful']} useful. "
 if a4['legal']:
  s+='The direct encoder therefore reaches at least some A4 cases at this density; A3 is not necessary for every observed discovery. '
 else:
  s+='The faster encoder has not rescued A4 in these fixed draws; the A3 restriction remains a plausible explanation of744’s success. '
 s+='Different packets and censored catalogues prevent a clean causal estimate. '
 if d1['first_cpu'] is not None:
  s+=f"At fixed N11/A3/m2, the low-density observed median {fmt(d1['first_cpu'])} CPU s versus the saved scale4 median {fmt(refcpu)} gives ratio {d1['first_cpu']/refcpu:.3f}; length is therefore measured separately rather than attributed to N. "
 s+='The N-only fit in744 co-varied L,m and sometimes A; these contrasts do not establish an N83 scaling law or a general monotone benefit of more text.\n\n'
 curve=[]
 for c in ['D1','D2','D3','REF744']:
  if c=='REF744':curve.append('L548: median'+fmt(median([r['classes'] for r in ref]))+' classes,0/8 capped (saved744)')
  else:
   t=by[c];curve.append(f"L{t['L'][0] if t['L'] else '?'}: median {fmt(t['classes'])} complete classes,{t['capped']}/{t['packets']} capped")
 s+='Small-N N11/A3/m2 unicity curve: '+'; '.join(curve)+'. Incomplete catalogues cannot establish uniqueness or absence. This is a finite-cell curve, not Eye unicity.\n\n'
 s+='N83/A27/m16/L1027 lies70 sites beyond N13; the observed alphabets are3/4 and swap multiplicities2/3. Its density12.37/site is approximated only at N11/L137, whereas N13/L640 has49.23/site. No N83 runtime and no Eye unicity are findings. No real-target ≤2^40 cheap-check search is obtained: partition choices alone choose(56,14)=5,804,731,963,800=2^42.4004 before shuffle, readers and actions; this is an enumeration menu, not a complexity lower bound.\n\n'
 s+='## Validation, repairs and next ideas\n\nEvery accepted production/pilot/control witness physically re-encrypts through separate code. VALIDATION records eight production input/answer hash regenerations. TABLE_REBUILD reconstructs all reported tables from serialized rows in an initially empty directory, comparing canonical JSON and Markdown bytes. GENERATED_MANIFEST pins ignored inputs, answers, catalogues, copied dependencies and logs. REPAIR_LOG lists every repair; all were made before production unless explicitly marked otherwise. No legal key was excluded.\n\n'
 s+='Post hoc choices: the lead selected the cell list after reading744; the adapter and control implementation were constructed here. No cell, scorer, success boundary, solver heuristic or source was tuned after fresh production grades. Descriptive interpretations, report wording and the ranked ideas below are post hoc. Pilots stop no later cell; each whole cell ends and all outputs are hash-sealed before any planted grading. No technical OS isolation is claimed for evaluator files.\n\n'
 s+='Unbuilt ideas, ranked by cheapness times plausibility: (1) count complete low-density A4 classes on smaller N with the same legal geometry, to distinguish first-class failure from class multiplicity; (2) encode action recipes by compact swap-factor constraints instead of explicit full permutation tables, preserving legal support; (3) add sound implied inverse-card constraints from repeated observed labels, validated on complete tiny catalogues before any larger run. No new source/scorer, class prior, WF, item795 or Eye access was used.\n'
 return s

def main():
 clock('stage4_before');rows=read('ROWS.json');ledger=read('CONTROL_CHECKLIST.json');pilots=read('PILOT_ROWS.json')
 pins=read('PROTOCOL.json')['code_sha256'];pinrows=[]
 for name,h in pins.items():
  same=digest(ROOT/name)==h
  assert same or name=='finish749.py',('frozen verdict code changed',name)
  pinrows.append(dict(name=name,identical=same,role='LATE_DESCRIPTIVE' if name=='finish749.py' else 'FROZEN'))
 save('FROZEN_CODE_AUDIT.json',dict(status='PASS',rows=pinrows))
 validation(rows)
 # Pilot and required control witnesses independently checked as well.
 extra=0
 for r in pilots+[v['observed'] for v in read('SOLVER_CONTROLS.json')['rows']]:
  p=read(f'generated/solver/packet{r["tag"]}.input.json')
  for v in read(r['output'])['classes']:
   assert independent_replay(v['key'],split(v['plaintext'],p['params']['lengths']))==p['ciphertext'];extra+=1
 ref=reference744();tables=descriptive_tables(rows);lab=labels(rows,ledger);save('TABLES.json',tables);save('FINAL_LABELS.json',lab);(ROOT/'TABLES.md').write_text(render(rows,ledger))
 report=document(rows,ledger,tables,ref);note=ROOT.parents[1]/'notes/FIRST_CLASS_LADDER_20261030.md';note.write_text(report)
 rebuild=ROOT/'generated/table_rebuild';assert not rebuild.exists();rebuild.mkdir()
 for name in ['ROWS.json','CONTROL_CHECKLIST.json']:shutil.copyfile(ROOT/name,rebuild/name)
 rr=json.loads((rebuild/'ROWS.json').read_text());ll=json.loads((rebuild/'CONTROL_CHECKLIST.json').read_text());tt=descriptive_tables(rr);ss=render(rr,ll);dd=document(rr,ll,tt,ref)
 (rebuild/'TABLES.json').write_text(json.dumps(tt,sort_keys=True,indent=2)+'\n');(rebuild/'TABLES.md').write_text(ss);(rebuild/'REPORT.md').write_text(dd)
 assert json.dumps(tt,sort_keys=True)==json.dumps(read('TABLES.json'),sort_keys=True);assert ss==(ROOT/'TABLES.md').read_text();assert dd==note.read_text();assert finalize(rebuild/'ROWS.json',rebuild/'CONTROL_CHECKLIST.json')==lab
 save('TABLE_REBUILD.json',dict(status='PASS',initially_empty=True,canonical_json=True,markdown_bytes=True,report_bytes=True,finalizer_same=True))
 calrows=[]
 for r in rows+pilots+[v['observed'] for v in read('SOLVER_CONTROLS.json')['rows']]:
  for when in ['calibration_before','calibration_after']:
   if when in r:calrows.append(r[when])
 summary={}
 for name in ['python','native']:
  summary[name]={}
  for unit in ['cpu','wall']:
   values=[r[name][unit] for r in calrows];summary[name][unit]=dict(median=statistics.median(values),range=[min(values),max(values)],n=len(values))
 save('CALIBRATION_SUMMARY.json',dict(workloads=dict(python='800000 LCG iterations; seed744000000, arithmetic unchanged',native='8 SHA256 passes on32MiB'),summary=summary))
 save('DELIVERY_CHECKS.json',dict(physical_extra_witnesses=extra,labels=lab,real_target_partition_checks=math.comb(56,14),real_target_partition_log2=math.log2(math.comb(56,14)),checkpoint=clock('stage4_checkpoint')))
 # This report renderer is descriptive; it cannot change labels.
 ledger['entries'].append(dict(name='full_report_document_renderer',role='DESCRIPTIVE',status='LATE_DESCRIPTIVE',receipt='TABLE_REBUILD.json',sha256=digest(ROOT/'TABLE_REBUILD.json')));save('CONTROL_CHECKLIST.json',ledger)
 # Record amendment after validating unchanged verdict state; rebuild remains the exact prior sealed-ledger copy.
 pending=ROOT.parents[1]/'notes/pending/step749_IDEAS_ROWS.md'
 pending.write_text(f'''No readable text appeared. The synthetic first-class audit returned {lab['shape']} for N11 at scaled Eye density and {lab['ladder']} at N13; no Eye input or recovery gate was used.\n\nAll seven constructor cells build legally; the complete table and censoring limits are in [the report](../FIRST_CLASS_LADDER_20261030.md).\n\n|Tier|Hypothesis|Expected observation / test|Result|Numerical receipt|\n|---|---|---|---|---|\n|1, weight0|Direct first-class discovery survives N11/A4/m2/L137|Six fixed fresh packets; first G_r≥98% with physical replay|UNCLEAR: {lab['shape']}|{by_summary(tables,'EYE')}|\n|1, weight0|First-class ladder reaches N13/A3/m3/L640|Six packets,720s inclusive caps|UNCLEAR: {lab['ladder']}|{by_summary(tables,'N13')}|\n|1, weight0|Density/alphabet/multiplicity explain744 N fit|Fixed one-axis N11 cells plus saved744 reference|UNCLEAR, descriptive|See TABLES.json; capped catalogues UNKNOWN|\n''')
 manifest=[]
 for p in sorted((ROOT/'generated').rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:manifest.append(dict(path=str(p.relative_to(ROOT)),sha256=digest(p),bytes=p.stat().st_size))
 save('GENERATED_MANIFEST.json',dict(files=manifest,regeneration='REPRODUCE.md; setup749.py, controls749.py, run749.py 2, run749.py 3, finish749.py'))
 print(json.dumps(dict(labels=lab,tables=tables)),flush=True)

def by_summary(tables,cell):
 r=next(r for r in tables if r['cell']==cell);return f"{r['packets']} ran;{r['legal']} legal;{r['useful']} useful; median first CPU {fmt(r['first_cpu'])}s;{r['capped']} capped"
if __name__=='__main__':main()
