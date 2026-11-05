"""Seal genuinely time-limited cohorts without opening their answer files."""
from fs1076_common import *
def main():
 clock('time_limited_cohort_close_before');bases=[R/'numeric'];p=R/'finnish/cohorts'
 if p.exists():bases+=sorted(q for q in p.iterdir()if q.is_dir())
 rows=[]
 for base in bases:
  for phase in ['PILOT','GATE']:
   ip=base/f'{phase}_INPUT1076.json';op=base/f'{phase}_OUTPUT1076.json';gp=base/f'{phase}1076.json'
   if not ip.exists()or gp.exists():continue
   es=read(ip)['entries'];out=read(op)if op.exists()else dict(outputs=[],complete_cohort=False);available={(z['model'],z['case'],z['kind']):z for z in out['outputs']}
   for model in sorted({e['model']for e in es}):
    own=[e for e in es if e['model']==model];calls=[]
    for e in own:
     for kind in ['null','input']:
      z=available.get((model,e['case'],kind));calls.append(dict(model=model,case=e['case'],kind=kind,status=z['call']['status']if z else'NOT_RUN_TASK_TIME_LIMIT',classes=z['call']['classes']if z else None,selection=z['selection']if z else None,call=z['call']if z else None))
    record=dict(model=model,phase=phase,status='INCOMPLETE_TASK_TIME_LIMIT',owner_gate_credit=False,answers_opened=False,reason='Original3.5-hour task cap,with the predeclared full-call plus20-minute recount/delivery reserve. Available completed outputs are sealed;unattempted calls are not fabricated as empty sets.',calls=calls,input_seal=pin(ip),output_seal=pin(op)if op.exists()else None)
    write(base/f'TIME_LIMIT1076_{phase}_{model}.json',record);rows.append(record)
   if op.exists():out['time_limited']=True;out['answers_read_for_grading']=False;write(op,out)
 write(R/'TIME_LIMIT1076.json',dict(status='TIME_LIMIT_DISPOSITIONS_SEALED',rows=rows,no_answers_opened_for_incomplete_cohorts=True,utc=dt.datetime.now(dt.timezone.utc).isoformat()));checkpoint('seal time-limited cohort dispositions before final replay/recount')
if __name__=='__main__':main()
