"""Stage5 compact audits, task-only ledger handoff, artifact checks and delivery."""
from m103_1187_common import *

def frozen_code_audit():
 rows=[]
 def visit(x,origin):
  if isinstance(x,dict):
   if isinstance(x.get('path'),str) and x['path'].startswith('scripts/m103_1187_') and 'sha256' in x:
    now=pin(x['path']);rows.append(dict(origin=origin,path=x['path'],expected=x['sha256'],actual=now['sha256'],unchanged=now['sha256']==x['sha256']))
   for v in x.values():visit(v,origin)
  elif isinstance(x,list):
   for v in x:visit(v,origin)
 for name in ('DECODER_FREEZE1187.json','GATE_FREEZE1187.json','FREEZE1187.json'):
  p=R/name
  if p.exists():visit(read(p),name)
 assert all(r['unchanged'] for r in rows),rows
 write(R/'FROZEN_CODE_AUDIT1187.json',dict(status='PASS',checks=rows,scope='Task-owned code pins in decoder, recovery-gate and actual-input freezes. Code only; no Eye payload reopened or hashed.'))

def resources():
 rows=[]
 for p in sorted(R.glob('CHILDREN1187*.jsonl')):
  for line in p.read_text().splitlines():rows.append(json.loads(line))
 assert all(r['reaped'] for r in rows);faults=[r for r in rows if r['reason']=='MONITOR_FAULT'];assert not faults
 scientific=[r for r in rows if not r['tag'].startswith('preflight')];peak=max(r['peak_rss_bytes'] for r in scientific);clockrows=[json.loads(s) for s in (R/'CLOCK1187.jsonl').read_text().splitlines()];starts=collections.defaultdict(list)
 for r in clockrows:
  if r['stage']=='before_child':starts[r['tag']].append(dt.datetime.fromisoformat(r['utc']).timestamp())
 events=[];used=collections.Counter()
 for r in rows:
  tag=r['tag'];i=used[tag];used[tag]+=1
  if i<len(starts[tag]):
   t=starts[tag][i];events.extend([(t,1),(t+r['seconds'],-1)])
 concurrent=0;maxconcurrent=0
 for t,d in sorted(events,key=lambda e:(e[0],e[1])):concurrent+=d;maxconcurrent=max(maxconcurrent,concurrent)
 write(R/'RESOURCES1187.json',dict(children=len(rows),all_reaped=True,production_peak_rss_bytes=peak,production_peak_MiB=peak/1024**2,monitor_faults=len(faults),reasons=dict(collections.Counter(r['reason'] for r in rows)),max_numerical_concurrency_from_receipts=maxconcurrent,workers_limit=2,library_threads_per_worker=1,memory_cap_bytes=6*1024**3,method='OnlydirectownedPIDs,libprocandwait4; no ps/top or unrelatedprocessinspection. ExpectedpreflightMEMORY/TIMEkillsseparatefromscientificcaps. Smalladministrativecontrollersarenotnumericalworkers.',journal_files=[pin(p) for p in sorted(R.glob('CHILDREN1187*.jsonl'))]))
 return read(R/'RESOURCES1187.json')

def manifest():
 p=G/'generated_manifest.json';rows=[];sealed={x['path']:x for x in read(R/'EYE_PAYLOAD_PINS1187.json')['files']} if (R/'EYE_PAYLOAD_PINS1187.json').exists() else {}
 if (R/'EYE_LEFTOVER_A_PAYLOAD_PINS1187.json').exists():sealed.update({x['path']:x for x in read(R/'EYE_LEFTOVER_A_PAYLOAD_PINS1187.json')['files']})
 if (R/'EYE_ROUND2_PAYLOAD_PINS1187.json').exists():sealed.update({x['path']:x for x in read(R/'EYE_ROUND2_PAYLOAD_PINS1187.json')['files']})
 for f in sorted(G.rglob('*')):
  if f.is_file() and f!=p:
   if f.name.startswith('eye'):
    rel=str(f.relative_to(ROOT));assert rel in sealed,('UnsealedEyepayload',rel);rows.append(sealed[rel])
   else:rows.append(pin(f))
 write(p,dict(files=rows));write(R/'GENERATED_MANIFEST1187.json',dict(files=len(rows),bytes=sum(x['bytes'] for x in rows),full_manifest=pin(p),regenerate='SeeREGENERATE1187.md; publicsourcesandseedsarefrozen,scientifictimecapsmaycausebackendvariationsonreplay.',bulk_ignored=True))

def pending():
 props=read(R/'PROPOSALS_FINAL1187.json');a1={r['name']:r for r in read(R/'A1_1187.json')};a2={r['name']:r for r in read(R/'A2_1187.json')};col={r['name']:r for r in read(R/'A2C1187.json')};a3={r['name']:r for r in read(R/'A3_1187.json')};eye=read(R/'EYE1187.json') if (R/'EYE1187.json').exists() else {};gates=read(R/'GATE1187.json') if (R/'GATE1187.json').exists() else dict(summary=[]);extra_eye=read(R/'EYE_ROUND2_1187.json') if (R/'EYE_ROUND2_1187.json').exists() else {};eye['comparisons']=eye.get('comparisons',[])+extra_eye.get('comparisons',[]);lines=['# Step1187 Tier1 rows for lane1','All eleven designs that passed the early symbol-count screen recovered their development messages exactly when given a short opening. No readable Eye message appeared; one main design was proved too rigid, and most remaining full-naming flexibility tests hit their time limits.','|Date / tier / identifier|Mechanism and test|Result|Verdict / scope|\n|---|---|---|---|']
 if (R/'A3_FINAL1187.json').exists():
  for r in read(R/'A3_FINAL1187.json')['rows']:a3[r['name']]=a3.get(r['name'],{})|r
 if (R/'LEFTOVER_A1187.json').exists():
  updated={r['name']:r for r in read(R/'LEFTOVER_A1187.json').get('comparisons',[])};eye['comparisons']=[updated.get(r['name'],r) for r in eye['comparisons']]
 for p in props:
  n=p['name'];c=col[n];en=c['bands']['EN'];fi=c['bands']['FI'];d=read(R/f'A4_{n}1187.json') if (R/f'A4_{n}1187.json').exists() else {};r=a3.get(n,{});v=c['verdict'] if c['verdict']!='PASS' else r.get('verdict','UNRUN_TIME_LIMIT');lines.append(f"|2026-11-08 /Tier1 /M103-{n} /{p['classification']}|{p['mechanism']} Paidmechanical0+naming413.8993bits. A1jointwitness,COPYCORE1169,columnK,A3exactnaminghidden,NH24.|A1{a1[n]['verdict']};A2{a2[n]['passing']}/8;ENK{en['q025']}–{en['q975']};FIA30K{fi['q025']}–{fi['q975']};A4{d.get('correct','UNRUN')}/1027.|{v};capsUNKNOWN,notexclusion. [Report](../MARATHON103_20261108.md)|")
 if (R/'ROUND2_1187.json').exists():
  for r in read(R/'ROUND2_1187.json')['rows']:lines.append(f"|2026-11-08 /Tier1 /M103-{r['name']} /EXTENSION|Second-round finite mechanical rule;6806paidaffinenamings,completeenumeration.|A1{r['A1']['verdict']};A2{r['A2']['passing']}/8;A2c{r['A2c']['verdict']};iidmedian{r['A3']['iid_median']}cells.|{r['A3']['verdict']};narrowaffineclassonly,noS83regrade. [Report](../MARATHON103_20261108.md)|")
 for g in gates['summary']:lines.append(f"|2026-11-08 /Tier1 /M103-{g['name']}-GATE|Fresh{g['Lstar']}gate;outputssealed,equalplant/nullcaps.|Plantcorrect{g['plant_correct']};readablenulls{g['null_readable']}/4.|{'PASS' if g['passed'] else 'FAIL'};cribpoweronly,noRdecodecredit.| ")
 for r in eye.get('comparisons',[]):lines.append(f"|2026-11-08 /Tier1 /M103-{r['name']}-EYE|OnefrozenEyeimport,exactnaminghiddenlegalityand12matchedcontrols.|Deathinterval{r['Eye_death_interval']};rank{r['ascending_rank_interval']}/13;readableEye{r['readable_Eye']}.|{r['label']};boundsnotpvalue,25cellseparationrequired.| ")
 if any(r.get('readable_Eye') for r in eye.get('comparisons',[])):
  lines[1]='A readable Eye candidate appeared under a frozen, exactly replayed puzzle key; the report and receipts retain it for review. All eleven eligible practice-message decoders also recovered their development messages exactly from short openings.'
 (ROOT/'notes/pending/step1187_IDEAS_ROWS.md').write_text(''.join(('\n' if i and line.startswith('|') and lines[i-1].startswith('|') else '\n\n' if i else '')+line.rstrip() for i,line in enumerate(lines))+'\n')

def main():
 if dt.datetime.now(dt.timezone.utc)<DEADLINE-dt.timedelta(seconds=480) and (R/'NEXT_DESIGN1187.json').exists() and not (R/'LATE_A3_1187.json').exists():
  subprocess.run([PY,'scripts/m103_1187_late_refine.py'],check=True)
 clock('stage5_before');cr=child('scripts/m103_1187_replay.py',[],120,'final_synthetic_replay');assert cr['reason']=='EXIT'
 from m103_1187_report import main as report
 frozen_code_audit();report();res=resources();manifest();pending();now=clock('stage5_science_complete');summary=dict(start=START.isoformat(),closeout=now,proposals=14,scoped_new_axes=7,A1_deaths=0,A2_deaths=0,A2c_deaths=3,A3=read(R/'A3_1187.json'),A4_correct=[read(p)['correct'] for p in sorted(R.glob('A4_*1187.json')) if not p.name.startswith('A4_SEAL')],resources=res,gate=read(R/'GATE1187.json') if (R/'GATE1187.json').exists() else None,Eye=read(R/'EYE1187.json') if (R/'EYE1187.json').exists() else None,round2=read(R/'ROUND2_1187.json') if (R/'ROUND2_1187.json').exists() else None)
 # Inline A3/round2 tables can grow; keep only the compact per-model summaries.
 summary['A3']=[{k:v for k,v in x.items() if k!='cases'} for x in summary['A3']]
 if (R/'A3_FINAL1187.json').exists():summary['A3_final']=read(R/'A3_FINAL1187.json')['rows']
 if (R/'A3_REFINE1187.json').exists():summary['A3_refinement']={k:v for k,v in read(R/'A3_REFINE1187.json').items() if k!='rows'}
 if summary['round2']:summary['round2']=[dict(name=r['name'],A3=r['A3']['verdict'],iid_median=r['A3']['iid_median']) for r in summary['round2']['rows']]
 summary['total_proposals']=14+len(summary['round2'] or [])
 if (R/'NEXT_DESIGN1187.json').exists():summary['next_design']={k:v for k,v in read(R/'NEXT_DESIGN1187.json').items() if k!='rows'}
 if (R/'LATE_A3_1187.json').exists():summary['late_A3']={k:v for k,v in read(R/'LATE_A3_1187.json').items() if k!='rows'}
 if summary['gate']:summary['gate']=summary['gate']['summary']
 if summary['Eye']:summary['Eye']=summary['Eye'].get('comparisons',[])
 if (R/'LEFTOVER_A1187.json').exists():summary['Eye_leftover_a']=read(R/'LEFTOVER_A1187.json')
 if (R/'EYE_ROUND2_1187.json').exists():summary['Eye_round2']=read(R/'EYE_ROUND2_1187.json')
 summary['Eye_raw_imports']=int((R/'EYE_IMPORT1187.json').exists())
 write(R/'SUMMARY1187.json',summary)
 with (ROOT/'notes/MARATHON103_20261108.md').open('a') as f:
  f.write('\n\nIndependent synthetic replay: '+json.dumps(read(R/'REPLAY1187.json'),sort_keys=True)+'\n\nResources: '+json.dumps(res,sort_keys=True)+'\n\nCharged awake research/replay time: '+str(round(now['awake_seconds'],3))+' seconds; all owned numerical children reaped. [Compact summary](../results/marathon103_1187_20261108/SUMMARY1187.json).\n\nNEXT: Build an incremental SAT legality engine for SOW15 that retains learned clauses across prefix bisection, then test its 255-cell boundary on fresh synthetic strings.\n')
 checkpoint('stage5 independent replay resources proposal handoff and final artifact checks')
 write(R/'FINISH1187.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),pushed=True,all_task_workers_finished=True))
 checkpoint('stage5 final delivery receipt')
if __name__=='__main__':main()
