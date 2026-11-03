#!/usr/bin/env python3
"""Independent947 collector and sealed-search audit; never reruns a search."""
from a27_eye952_common import *
setup()
from a27_eye947_recount import gate_audit,search_audit

def recount(rule):
 checkpoint('recount_'+rule+'_before');t=time.monotonic();gate=gate_audit(rule);base=G/f'eye_{rule}';rows={}
 if(base/'RESULT.json').exists():
  result=read(base/'RESULT.json')
  for name in ['NULL0','NULL1','NULL2','NULL3','PARENT']:
   p=base/f'{name}_SEARCH'
   if(p/'OUTPUT.json').exists():rows[name]=search_audit(p,rule)
  if result['label']=='EYE_EMPTY':assert len(rows)==5 and all(s['complete']and s['accepted_keys']==0 for s in rows.values())
  save(R/f'EYE_RESULT_{rule}.json',result)
  if(base/'NULL_CERTIFICATES.json').exists():save(R/f'EYE_NULL_CERTIFICATES_{rule}.json',read(base/'NULL_CERTIFICATES.json'))
  for n in ['ALERT_CANDIDATE.json']:
   if(base/n).exists():save(R/f'{rule}_{n}',read(base/n))
  if result['label']=='INCOMPLETE':save(R/f'REQUEST_DRAFT_{rule}.json',dict(label='REQUEST_DRAFT_ONLY',submitted=False,rule=rule,result=result,base=str(base.relative_to(ROOT)),reason='one-shot900s cap or total task budget; capped output is not rejection; no rerun or submission'))
 else:result=dict(label='NOT_RUN')
 validation=None
 if(R/f'RUNNER_VALIDATION_{rule}.json').exists():
  v=read(R/f'RUNNER_VALIDATION_{rule}.json');validation=[]
  for row in v['rows']:
   scans={};b=G/f'standin_{rule}_{row["index"]}'
   for name in ['NULL0','NULL1','NULL2','NULL3','PARENT']:
    if(b/f'{name}_SEARCH/OUTPUT.json').exists():scans[name]=search_audit(b/f'{name}_SEARCH',rule)
   assert scans==row['searches'];assert sha(b/'NULL_CERTIFICATES.json')==row['null_certificate_sha256']
   validation.append(dict(index=row['index'],scans=scans))
 depths={n:dict(maximum_aggregate_matched_counter=max(map(int,s['depths']),default=0),histogram=s['depths'])for n,s in rows.items()}
 save(R/f'LEGALITY_DEPTHS_{rule}.json',dict(searches=depths,per_body='UNAVAILABLE_FROM_FROZEN_COUNTERS',scope='partial942 aggregates across potentially skipped bodies; unchanged instrumentation'))
 out=dict(rule=rule,gate=gate,eye=dict(result=result,searches=rows),runner_validation_recount=validation,independent_physical=True)
 save(R/f'RECOUNT_{rule}.json',out);charge('recount_'+rule,time.monotonic()-t);checkpoint('recount_'+rule+'_after',eye_label=result['label']);return out
if __name__=='__main__':recount(sys.argv[1])
