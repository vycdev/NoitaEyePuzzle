"""Final deadline-bounded continuation of the controlled fold proof oracle."""
from m92_1120_core_fold import *

def prepare():
 clock('stage5_deadline_continuation_prepare')
 write(R/'CORE_DEADLINE_PROTOCOL1120.json',dict(status='PROOF_QUERY_ORDER_ONLY',source=pin('scripts/m92_1120_core_deadline.py'),oracle=pin('scripts/m92_1120_core_fold.py'),controlled_by=pin(R/'CORE_FOLD_CONTROLS1120.json'),priority='Untested facts incident to certified critical-edge endpoints, then high-degree facts. The constraint model and validated oracle are unchanged.',caps=[45,90],external_stage5_deadline=11100,close_reserve_seconds=60,Eye_censuses=0,Eye_decodes=0))
 checkpoint('stage5 reserve final proof budget for critical-edge constraints')
def run():
 clock('stage5_deadline_continuation_before');from m92_1120_solver import pushed
 pushed(R/'CORE_DEADLINE_PROTOCOL1120.json');(G/'core_deadline.pid').write_text(str(os.getpid()));c=read(R/'EYE_CENSUS1120.json');row=next(r for r in c['rows'] if r['model']=='SYMMETRIC_RANK');initial=read(ROOT/row['core']['receipt']['path']);progress=read(G/'core_fold_progress.json');fs=progress['facts'];nec={int(k):v for k,v in progress['necessary'].items()};assert nec
 for f in fs:
  if f['id'] in nec:assert literal_witness('SYMMETRIC_RANK',[g for g in fs if g['id']!=f['id']],nec[f['id']])
 oracle=Oracle('SYMMETRIC_RANK',fs);hint=next(iter(nec.values()));calls=[];oldtested={x['deleted_id'] for x in progress['calls'] if 'deleted_id' in x};started=time.monotonic()
 for cap in [45,90]:
  endpoints={g for f in fs if f['id'] in nec for g in f['edge'][:2]};degree=collections.Counter(g for f in fs for g in f['edge'][:2]);order=sorted(fs,key=lambda f:(not any(g in endpoints for g in f['edge'][:2]),f['id'] in oldtested,-sum(degree[g] for g in f['edge'][:2]),f['id']))
  for f in order:
   if f['id'] in nec or f['id'] not in {g['id'] for g in fs}:continue
   if (G/'STOP_CORE_DEADLINE').exists():raise RuntimeError('Owned helper stop requested')
   left=11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-60
   if left<=0:break
   sub=[g for g in fs if g['id']!=f['id']];o=oracle.solve(sub,min(cap,left),hint=hint)
   if o['status']=='UNSAT':
    ids=set(o.get('sufficient_ids',[]));smaller=[g for g in sub if g['id'] in ids];fs=smaller if smaller else sub
   elif o['status']=='SAT':nec[f['id']]=o['assignment'];hint=o['assignment']
   calls.append(dict(deleted_id=f['id'],facts=len(sub),**{k:v for k,v in o.items() if k!='assignment'}));write(G/'core_deadline_progress.json',dict(facts=fs,necessary=nec,calls=calls));print('DEADLINE',f['id'],len(fs),sum(g['id'] in nec for g in fs),o['status'],round(o['seconds'],3),flush=True)
   if len(nec)>1 and o['status']=='SAT':
    known=[g for g in fs if g['id'] in nec];left=11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-60
    if left>5:
     k=oracle.solve(known,5);calls.append(dict(kind='known_critical_subset',facts=len(known),status=k['status'],seconds=k['seconds']))
     if k['status']=='UNSAT':fs=known;break
  if all(f['id'] in nec for f in fs):break
 if {f['id'] for f in fs}=={f['id'] for f in initial['facts']}:ind=dict(initial['independent_literal'],reused_unchanged_factset=True)
 else:
  left=max(1,11100-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-35);ind=check('SYMMETRIC_RANK',fs,'literal',cap=min(300,left))
 necessity=[dict(deleted_id=f['id'],assignment=nec[f['id']]) for f in fs if f['id'] in nec];minimal=ind['status']=='UNSAT' and len(necessity)==len(fs)
 proof=dict(status='DELETION_MINIMAL_CERTIFIED' if minimal else 'UNSAT_CORE_PARTIAL_CERTIFICATION',facts=fs,original_facts=initial['original_facts'],necessity=necessity,independent_literal=ind,checks=calls,seconds=time.monotonic()-started,type=initial['type'],initial_receipt=row['core']['receipt'],scope='Same frozen model/physical facts; final deadline-bounded deletion checks only, no additional Eye census or decode.')
 op=R/'CORE_FINAL_SYMMETRIC_RANK_DEADLINE_1120.json';write(op,proof)
 if ind['status']=='UNSAT':row['initial_core']=row['core'];row['core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),type=proof['type'],independent=ind['status'])
 else:row['candidate_core']=dict(receipt=pin(op),status=proof['status'],facts=len(fs),necessity=len(necessity),independent=ind['status'])
 write(R/'EYE_CENSUS1120.json',c);write(R/'CORE_DEADLINE_COMPLETION1120.json',dict(status=proof['status'],facts=len(fs),necessary=len(necessity),external_stage5_budget=11100,completion_awake=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),time_limit_blocker=None if minimal else 'Externally imposed Stage5deadline; no further complete proof call fits while reserving closure and checkpoint. All capped trials remain UNKNOWN.'))
 clock('stage5_deadline_continuation_complete',status=proof['status'],facts=len(fs),necessary=len(necessity));checkpoint('stage5 final deadline-bounded core proof disposition')
if __name__=='__main__':globals()[sys.argv[1]]()
