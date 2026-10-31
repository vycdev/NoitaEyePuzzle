"""Report-only projections; no label consumes this late descriptive table."""
import json,math,statistics
from pathlib import Path
from runtime749 import *
from consumers753 import *
def bounded_median(rows,field,bound):
 lo=[];hi=[]
 for r in rows:
  if r.get(field) is not None:lo.append(r[field]);hi.append(r[field])
  elif r['status'] not in ['NOT_RUN','NOT_BUILT'] and r.get(bound) is not None:lo.append(r[bound]);hi.append(math.inf)
  else:lo.append(0);hi.append(math.inf)
 if not rows:return dict(lo=None,hi=None,kind='unmeasured')
 l=statistics.median(lo);h=statistics.median(hi);return dict(lo=l,hi=h if math.isfinite(h) else None,kind='exact' if l==h else 'bounded')

def data():
 s1=read('STAGE1_ROWS.json');cells=[]
 for row in table(s1):
  rs=[r for r in s1 if r['cell']==row['cell']];row.update(first_conflicts_bound=bounded_median(rs,'first_conflicts','conflicts'),first_cpu_bound=bounded_median(rs,'first_class_cpu','cpu'));cells.append(row)
 ratios=[]
 for N in [7,9]:
  for A in [3,4]:
   b=next(x for x in cells if x['cell']==f'N{N}A{A}');q=next(x for x in cells if x['cell']==f'N{N}A{A+1}')
   intervals={}
   for resource in ['first_conflicts_bound','first_cpu_bound']:
    x,y=b[resource],q[resource];low=y['lo']/x['hi'] if x['hi'] and y['lo'] is not None else 0;high=y['hi']/x['lo'] if y['hi'] is not None and x['lo'] else None;intervals[resource]=dict(lo=low,hi=high)
   ratios.append(dict(N=N,from_A=A,to_A=A+1,**intervals))
 oracle=read('ORACLE_ROWS.json');methods=read('METHODS.json');screen=read('SCREEN_ROWS.json');fresh=read('FRESH_ROWS.json');formal=[json.loads(s) for s in (ROOT/'STARTUP_STALLS.jsonl').read_text().splitlines()] if (ROOT/'STARTUP_STALLS.jsonl').exists() else []
 def compact(r):return {k:r.get(k) for k in ['tag','method','dose','unit_count','status','classes','wall','cpu','first_class','first_class_cpu','first_conflicts','conflicts','grade','plant_in_catalogue','complete','blocker'] if k in r}
 audit=[];B=ROOT.parents[1]/'results/first_class_ladder_20261030'
 for cell,stem in [('D1','D1_0'),('D1','D1_1'),('EYE','EYE_0')]:
  x=json.loads((B/f'generated/solver/{stem}.output.json').read_text());audit.append(dict(stem=stem,exhaustion_cpu=x['cpu'] if x['complete'] else None,first_cpu=x['classes'][0]['found_cpu'] if x['classes'] else None,conflicts=x['stats']['conflicts'],variables=x['sat_variables'],clauses=x['clauses'],calls=x['calls'],refinements=len(x['refinements'])))
 stalled=[]
 for cell,i in [('D1',2),('D2',2),('A4S4',0),('A4S4',1),('N13',3),('N13',5)]:
  r=json.loads((B/f'{cell}_ROWS.json').read_text())[i];stalled.append(dict(cell=cell,index=i,wall=r['wall'],cpu=r['cpu']))
 h=dict(rows=audit,historical_low_cpu_rows=stalled,wall_sum=sum(x['wall'] for x in stalled),cpu_sum=sum(x['cpu'] for x in stalled),flat_table_entries_copied=121640965056,flat_table_list_objects=167544,disjoint16_log2=math.lgamma(84)/math.log(2)-math.lgamma(52)/math.log(2)-16-math.lgamma(17)/math.log(2))
 calibrations=[r[k] for r in s1+screen+fresh for k in ['calibration_before','calibration_after'] if k in r];cal={}
 for name in ['python','native']:
  cal[name]={metric:dict(min=min(x[name][metric] for x in calibrations),median=statistics.median(x[name][metric] for x in calibrations),max=max(x[name][metric] for x in calibrations)) for metric in ['wall','cpu']} if calibrations else {}
 return dict(stage1=cells,multipliers=ratios,unicity=unicity(s1),oracle=[compact(r) for r in oracle],methods=methods,screen=[compact(r) for r in screen],fresh=[compact(r) for r in fresh],label=read('FINAL_LABEL.json'),bench=read('BENCH.json'),stalls=formal,stall_count=len(formal),historical_audit=h,calibration=cal,M3=read('M3_COUNTS.json') if (ROOT/'M3_COUNTS.json').exists() else read('M3_COUNT_RUN.json'),M5=read('M5_LANDSCAPE.json'),M4=read('M4_FORECAST.json'),selection=read('METHOD_SELECTION.json'),repairs=read('REPAIR_LOG.json'),validation=read('VALIDATION.json'),power=dict(at_least5_p09=6*.9**5*.1+.9**6,at_least2_p05=1-.5**6-6*.5**6,at_least2_p01=1-.9**6-6*.1*.9**5),checkpoint=read('STAGE5.json')['checkpoint'])

def f(x):return '—' if x is None else f'{x:.3f}' if isinstance(x,float) else str(x)
def iv(x):return f"[{f(x['lo'])}, {'∞' if x['hi'] is None else f(x['hi'])}]"

def markdown(d):
 s='# Low-density discovery — step753, lane2\n\nNo readable text appeared. All text is anonymous synthetic symbols. **'+d['label']['method_label']+'**, weight zero. No Eye file was read, hashed or fitted; no key bits, recovery-gate credit or actual-input authorization follows. The owner’s98% plus proven-equivalence rule is unchanged.\n\n'
 s+='Start2026-10-31T00:48:21Z; four-hour monotonic awake cap, one serial computational worker, all native/numerical pools1, absolute venv Python. Twenty-five minutes reserved for delivery. CLOCK.jsonl records checks before stages and checkpoints after them. No power/event logs or other processes were inspected. Shared ledger/map/AGENTS/README and running steps751/752 were untouched.\n\n'
 s+='## Pins, figures and startup controls\n\nThe pinned adapter, direct encoder, physical replay and grader are unedited (COPY_PINS). Both D1 replays exhaust with exactly90,246 and105,387 conflicts and2 classes. Both empty controls finish UNSAT; saved744400002 is a catalogue member; forced cap is UNKNOWN. The lead’s27/42CPU seconds were **first-class** times; historical exhaustion was32.698/45.476CPU seconds.\n\n'
 s+='The saved EYE_0 has57,850 variables,1,129,966 clauses,675,791 conflicts and zero refinements; D1 has43,417/43,032 variables and748,905/741,615 clauses. All scale1 bodies are inside the23-read horizon. Native calls are1,000-conflict slices of one SAT instance. All six N13 jobs had no native search; four were encoding caps and two had startup-like low CPU. The repeated list conversion copies121,640,965,056 **references**, creating167,544 full list objects, rather than121billion list objects. The six historical low-CPU rows consumed'+f(d['historical_audit']['wall_sum']/60)+' wall minutes; their cause remains unknown.\n\n'
 s+='Formal STARTUP_STALL attempts: **'+str(d['stall_count'])+'**. Each is excluded from packet caps and labels, with at most two relaunches. The two earlier tool-session controller/probe starts produced no marker but lacked a live CPU observation; they remain explicitly unclassified preproduction no-value events.\n\n'
 s+='|Own attempt|CPU s|Wall s|Traceback line|\n|---|---:|---:|---|\n'
 for r in d['stalls']:s+=f"|{r['stem']}:{r['attempt']}|{f(r['cpu'])}|{f(r['wall'])}|{r['traceback_line']}|\n"
 s+='\nCONTROL_CHECKLIST names every verdict timer/reducer/seal/grader/cap/label/finalizer/renderer/validator. Serialized fixtures exercise every frozen label through the real functions; mutation consumers cover all requested faults. The finalizer reads actual control and repair counts from the sealed disk ledger. Later oracle/method/landscape/count detail builders are LATE_DESCRIPTIVE, explicitly corrected beside the preserved preproduction checklist, and no label reads them.\n\n'
 s+='## Stage1: letter cost and toy catalogues\n\n|Cell|Ran / scheduled|Complete|L|Median complete classes|Observed median first conflicts (events)|All-packet median first conflict interval|\n|---|---:|---:|---|---:|---:|---|\n'
 for r in d['stage1']:s+=f"|{r['cell']}|{r['ran']}/{r['scheduled']}|{r['complete']}|{r['L']}|{f(r['median_classes'])}|{f(r['median_first_conflicts'])} ({r['first_events']})|{iv(r['first_conflicts_bound'])}|\n"
 s+='\n|N|Added letter|Median conflict multiplier interval|Median CPU multiplier interval|\n|---|---|---|---|\n'
 for r in d['multipliers']:s+=f"|{r['N']}|{r['from_A']}→{r['to_A']}|{iv(r['first_conflicts_bound'])}|{iv(r['first_cpu_bound'])}|\n"
 s+='\nCensoring is retained as a bound, never a zero or an exact paired ratio. Not-run packets are unmeasured intervals, not observed zeroes. Per-packet first/exhaustion CPU/conflicts, G/G_r, plant membership and rival shape are in the cell rows and sealed grader files. N7 realizesL117,16.714/site; N9’s realized lengths are in the table. F=max(A,N//2): N7’s added-letter comparisons also changeF; N9 A3→A4 keepsF4. This prevents attributing every difference solely to alphabet size.\n\n'
 s+='Unicity: **'+d['unicity']+'**. BENCH has'+str(d['bench']['count'])+' complete catalogues, '+str(d['bench']['A_ge4'])+' withA≥4: **'+d['bench']['label']+'**. This is a toy with a strong source law and says nothing about Eye unicity. A fourth letter enlarges action/reader uncertainty, text domains and path-index domains; one-hot index exclusion clauses grow quadratically inNA. Capped discovery alone cannot decide whether hidden class ambiguity or search is dominant.\n\n'
 s+='## Stage2: oracle doses, report only\n\n|Packet|Dose|Units|First conflicts|First CPU s|Status|Plant class|\n|---|---|---:|---:|---:|---|---|\n'
 for r in d['oracle']:s+=f"|{r['tag']}|{r['dose']}|{r['unit_count']}|{f(r.get('first_conflicts'))}|{f(r.get('first_class_cpu'))}|{r['status']}|{r.get('grade',{}).get('plant','—')}|\n"
 s+='\nThe all-actions/readers cells are detection controls. Oracle mapping occurs in a separate evaluator process. Production entrypoints cannot read mapped oracle assumptions; cube values use full input-only domains. The chosen dial type and rule are in CUBE_DIAL.json. No grade or method label reads these oracle rows.\n\n'
 s+='## Stage3 and4: methods, benches and paired screens\n\nBENCH checks SAT feasibility of every known physical witness with unit assumptions, then unrestricted UNSAT after blocking all known classes. This is full catalogue identity by inclusion plus complement exhaustion; no production output receives benchmark values. An incomplete complement search is an incomplete bench. A method that excludes a legal class is killed.\n\n|Method|Bench|EYE first-class packets|EYE classes observed|N9 first-class packets|\n|---|---|---:|---:|---:|\n'
 for m in d['methods']:
  rs=[r for r in d['screen'] if r['method']==m['name']];e=[r for r in rs if r.get('tag') in [749200000,749200001]];n=[r for r in rs if r.get('tag') not in [749200000,749200001]]
  s+=f"|{m['name']}|{m['bench']}|{sum(r.get('first_class') is not None for r in e)}/{len(e)}|{sum(r.get('classes') or 0 for r in e)}|{sum(r.get('first_class') is not None for r in n)}/{len(n)}|\n"
 s+='\nPaired conflict and CPU ratios, including upper/lower/unlocated censored intervals, are in SCREEN_PAIRS. The749 EYE baseline is censored after about340solve seconds, not a measured first-class endpoint. Backend conflict counters differ in implementation; they are descriptive native effort units. Selection, frozen before fresh generation: **'+str(d['selection']['selected'])+'**.\n\n'
 s+='M5 landscape: **'+d['M5']['label']+'**; means'+str(d['M5']['means'])+'. Each dose has1,000 draws per saved key. Raw perturbations of effective actions are report-only and may be off-law (legality counts retained); annealing mutations enforce the original law. M5 claims no exclusion.\n\n'
 s+='M2 adds proved≤4m inter-action support bounds and deterministic equal-prefix implications. Existing inverse-card paths already represent repeated-label trajectories; no unsupported extra rule is added. M3 uses explicit swap layers and orders only commuting adjacent swaps. THEORY gives soundness. Hoisting is independently benched and report-only; N13_HOIST records CNF construction without search.\n\n'
 s+='### Compact build counts\n\n|N|A|m|L|SAT variables|Clauses|How measured|\n|---|---:|---:|---:|---:|---:|---|\n'
 for r in sorted(d['M3'].get('rows',[]),key=lambda r:r['N']):
  a=r.get('emitted') or r.get('arithmetic',{});s+=f"|{r['N']}|{r['A']}|{r['m']}|{r['L']}|{a.get('sat_variables','—')}|{a.get('clauses','—')}|{'counted emitter' if r.get('emitted') else 'arithmetic'}|\n"
 s+='\nN83/A27/m16/L1027 is arithmetic on a fresh synthetic frame, without solving or enumerating actions. The existing emitter refuses its2,241-value path-index domain (limit999). Even after lifting that guard the one-hot path-index clause cost is enormous; compact actions alone do not supply a practical full-size encoder. Sixteen disjoint swaps alone give2^133.768597 permutations per letter, confirming the lead’s2^133.8 lower menu count.\n\n'
 s+='M4 sample/forecast: '+str({k:v for k,v in d['M4'].items() if k not in ['sample','checkpoint']})+'. It is a planning envelope for truncated sample work, not an uncensored full-run result. Persistent learning limits a population-runtime interpretation.\n\n'
 s+='## Stage5: six fresh synthetic EYE-framed packets\n\n|Packet|Status|Wall s|CPU s|Conflicts|Classes seen|G|G_r|Changed|\n|---|---|---:|---:|---:|---:|---|---|---:|\n'
 for r in d['fresh']:
  g=r.get('grade',{});s+=f"|{r['tag']}|{r['status']}|{f(r.get('wall'))}|{f(r.get('cpu'))}|{f(r.get('conflicts'))}|{f(r.get('classes'))}|{g.get('G','—')}|{g.get('G_r','—')}|{g.get('changed','—')}|\n"
 s+='\nAll six outputs are sealed before any planted grading. Only the first accepted class is selected; continuation is report-only within240seconds. G uses allA letters in one global alignment. G_r removes the nine root cells once, then globally aligns allA letters; exact boundary50correct_r≥49(L−9). These are solver-audit metrics, not the owner gate.\n\n'
 s+='Method label: **'+d['label']['method_label']+'**. Exact powers: ≥5/6 atp.9='+f(d['power']['at_least5_p09'])+'; ≥2/6 atp.5='+f(d['power']['at_least2_p05'])+'; ≥2/6 atp.1='+f(d['power']['at_least2_p01'])+'. Six packets cannot separate middle rates. Sample size is fixed by compute; no rare-count or evidence-weight gate is used.\n\n'
 s+='## Validation, calibration, repairs and delivery\n\nVALIDATION and PHYSICAL_REPLAY recheck every retained accepted class through two independently written physical routines. Eight packets regenerate from seed with exact input hashes and answer equality. Tables and the finalizer are rebuilt from serialized rows into an empty directory with canonical JSON and Markdown equality. CNF_BYTE_IDENTITY compares shared-input initial clause streams across M1 backends.\n\n'
 s+='Calibration workload is the pinned800,000-step integer LCG and8SHA256 passes over32MiB, run before/after each packet; CPU/wall summaries: '+str(d['calibration'])+'. Other-lane process state and core residency are not inferred.\n\n'
 s+='Repairs and bookkeeping events (full details in REPAIR_LOG):\n\n'
 for r in d['repairs']:s+='- '+r['phase']+' '+r['kind']+(' (counted)' if r.get('counted') else ' (uncounted)')+': '+r['event']+'\n'
 s+='\nPost hoc choices include the lead’s method/cell list after749, our method implementations, the benchmark feasibility/complement protocol fixed before any method bench, and the generalized source support used only for compact build counts beyond the imported fixed-fork domain. No new source, scorer, class prior, larger discovery cap or WF was used. No installation, external research post, login, game/save access, contact, other-process intervention or settings/power change occurred. All new task/temp/cache data are repository-local. Bulk is ignored and hash-manifested.\n\n'
 s+='At least three unbuilt mechanisms, ranked by cheapness times plausibility:\n\n1. Replace the path-index one-hot relation with a binary mux and prove clause-level identity on the fixed BENCH. Cheapest direct attack on the measured representation growth.\n2. Add assumption-core-guided reader/action-prefix cube scheduling, with exhaustive coverage certificates. Moderate cost; targets the oracle dial without using its values.\n3. Develop reversible bidirectional card-trajectory joins with exact boundary-state matching. Most costly; may address search rather than only representation.\n\n'
 label=d['label']['method_label']
 if label in ['NO_METHOD_GAIN','NOT_BUILT']:
  s+='No solver route toward the eyes’ size exists at present. Discovery rests for at least5Sol steps; the three mechanisms above remain unbuilt proposals, not immediate authorization to restart discovery.\n\nNEXT: During the five-step discovery rest, independently audit the path-index clause-count formula and binary-mux equivalence on tiny synthetic finite relations, without running discovery.\n'
 elif label=='METHOD_EYE_USEFUL':s+='NEXT: Apply the same frozen method atN13/A4/m3/scale1, thenN17/A6/m3, before considering a gate design.\n'
 elif label=='METHOD_EYE_AMBIGUOUS':s+='NEXT: Count and classify the toy ciphertext-equivalence classes under the existing source law before another speed study.\n'
 elif label=='GAIN_ONLY':s+='NEXT: Test binary path-index muxing as one further method step, with exact BENCH identity before production.\n'
 else:s+='No ladder rung is authorized until a cell reaches≥5/6.\n\nNEXT: Independently audit the sealed method and oracle tables to choose one mechanism; do not advance a ladder rung.\n'
 return s

def main():
 d=data();save('REPORT_DATA.json',d);md=markdown(d);report=ROOT.parents[1]/'notes/LOW_DENSITY_DISCOVERY_20261031.md';report.write_text(md)
 dest=ROOT/'generated'/f'report_rebuild_{time.monotonic_ns()}';dest.mkdir();assert not list(dest.iterdir());again=data();rebuilt=markdown(again);assert d==again and md==rebuilt;(dest/'REPORT_DATA.json').write_text(json.dumps(again,sort_keys=True,indent=2,allow_nan=False)+'\n');(dest/'REPORT.md').write_text(rebuilt)
 save('REPORT_REBUILD.json',dict(status='PASS',empty_directory=str(dest.relative_to(ROOT)),canonical_json=True,markdown_sha256=hashlib.sha256(md.encode()).hexdigest()))
 pending=ROOT.parents[1]/'notes/pending/step753_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
 summary=f"Step753 tested why a fourth anonymous letter blocks low-density synthetic discovery and screened sound solver changes. Result {d['label']['method_label']}; no readable text, Eye data, evidence weight, owner-gate credit or actual-input authorization."
 pending.write_text('# Step753 pending Tier1 rows — lane2\n\n'+summary+'\n\n|Idea|Tier|Result|Scope|Receipts|\n|---|---|---|---|---|\n|Low-density letter cost|1|'+d['unicity']+'|Synthetic-only; capped catalogues remain UNKNOWN|[report](../LOW_DENSITY_DISCOVERY_20261031.md)|\n|Sound discovery method screen|1|'+d['label']['method_label']+'|Weight0; no Eye run/gate credit|results/low_density_discovery_20261031/|\n\n'+md[md.rfind('NEXT:'):])
 print(d['label'],flush=True)
if __name__=='__main__':main()
