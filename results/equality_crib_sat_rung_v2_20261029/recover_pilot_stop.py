"""Checkpoint-only delivery adapter if the binding Stage2 deadline interrupts a cohort."""
from experiment import *
from stages import compact,MENU

def recover():
 current=json.loads((H/'PILOT.json').read_text()) if (H/'PILOT.json').exists() else {}
 if current.get('complete'):return current
 err=json.loads((H/'STAGE_ERROR.json').read_text())
 if err['stage']!='pilot' or 'TimeoutError' not in err['error']:raise ValueError('not a binding stage2-time interruption')
 curve=json.loads((H/'CURVE.json').read_text());latest={(r['seed'],r['mode']):r for r in curve['rows']};completed=[]
 for p in sorted(G.glob('extend*_grade.json'))+sorted(G.glob('fourth*_grade.json')):
  rr=json.loads(p.read_text());completed.append({'label':p.stem,'grade':digest(p),'rows':len(rr)})
  for r in rr:latest[r['seed'],r['mode']]=r
 trials=[];selected=None;larger_ruled_out=True
 for length in reversed(MENU):
  rr=[r for r in latest.values() if 3*r['l']==length];wins={m:sum(r['count_exact'] and r['classes_found']>0 and r['whole_s']<=300 for r in rr if r['mode']==m) for m in MODES};fourth=any(r['seed']%100==3 for r in rr)
  eligible=fourth and all(len({r['seed'] for r in rr if r['mode']==m})==4 and wins[m]>=3 for m in MODES)
  irrecoverable=any(sum(r['status']=='COUNT_CAPPED' or (r['status']=='TIME_CAPPED' and r['whole_s']>=299.99) for r in rr if r['mode']==m)>=2 for m in MODES)
  if eligible and larger_ruled_out and selected is None:selected={'n':8,'A':3,'l':length//3,'total_length':length}
  trials.append({'n':8,'length':length,'complete_in_300':wins,'eligible':eligible,'reason':'Recovered only from complete sealed grades; optional later C0 diagnostic may be time-limited.','fourth_pair_present':fourth,'rows':compact(rr)})
  larger_ruled_out=larger_ruled_out and irrecoverable
 start=next(json.loads(line)['utc'] for line in (H/'CLOCK.jsonl').read_text().splitlines() if json.loads(line).get('stage')=='stage2 curve and pilot before');error_time=datetime.datetime.fromisoformat(err['utc']);elapsed=(error_time-datetime.datetime.fromisoformat(start)).total_seconds()
 p={'complete':True,'status':'PASS' if selected else 'STAGE2_TIME_LIMIT','selected':selected,'N8_uncapped_everywhere':False,'curve':digest(H/'CURVE.json'),'trials':trials,'C0_diagnostic':[],'stage2_s':elapsed,'max_s':3600,'interrupted_controller_error':err,'completed_extension_receipts':completed,'checkpoint_adapter':'No draws/solves/partial-output grading. A size is recovered only from four actual fully graded cases/reader, >=3 complete within300s, with larger menu sizes irrecoverably ruled out. Optional interrupted C0 diagnostic remains ungraded.','C0_diagnostic_time_limited':bool(selected)};dump(H/'PILOT.json',p);clock('stage2 time-limit adapter checkpoint');return p

if __name__=='__main__':recover()
