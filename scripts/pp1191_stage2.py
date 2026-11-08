"""Unchanged 1188 packets; fixed pilot choice and four equal-cap exposures."""
from pp1191_common import *
from pp1191_controls import spec_for,grade

def admit(rows,cap,label,reserve=0,minutes=120):
 now=dt.datetime.now(dt.timezone.utc);remaining=(START+dt.timedelta(minutes=minutes)-now).total_seconds()
 row=dict(utc=now.isoformat(),block=label,rows=rows,cap=cap,worst_case_seconds=rows*cap,reserve_seconds=reserve,remaining_stage_seconds=remaining,admitted=remaining>=rows*cap+reserve+10)
 with (R/'BUDGET1191.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 return row['admitted']

def main():
 clock('stage2_start');assert read(R/'CONTROLS1191.json')['A']=='PASS';engines=read(R/'CONTROLS1191.json')['passing_engines'];pp=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets']
 write(R/'PILOT_FREEZE1191.json',dict(before_exposure=True,engines=engines,dropped_engines={'B':'DROPPED_FAILED_CONTROL'},rungs=['C12','R'],plant=0,cap=60,rows=2*len(engines),worst_case_seconds=120*len(engines),selected_ladder_rows=4,ladder_cap=600,ladder_worst_case_seconds=2400,other_R_if_wall_cap=600,other_R_rows=int(len(engines)>1),all_worst_case_seconds=120*len(engines)+2400+600*int(len(engines)>1),rule='An encoding with a SAT solve is selected first. Otherwise select the maximum singleton_cells across its two capped pilot outputs; ties A. If both solve, use singleton count then A.',singletons='A: last completed consistent all-cell scan on a visited branch. B: returned tightened pair domains (presolve/root at cap). These are solver-state diagnostics, not recovered characters or a comparable completeness measure; the specified choice uses each exposed value without answer tuning.',binary=pin(active_binary()),code=[pin(p) for p in sorted((ROOT/'scripts').glob('pp1191_*'))],no_language_score=True))
 assert admit(2*len(engines),60,'pilot_block',2400)
 a=read(ROOT/pp[0]['packet']['answer']['path']);pilot=[]
 for engine in engines:
  for rung in ('C12','R'):
   r=call(spec_for(a,rung,engine),60,f'pilot_{engine}_{rung}');r['grade']=grade(r,a);pilot.append(dict(engine=engine,rung=rung,case=0,result=r));write(R/'PILOT1191.json',dict(rows=pilot))
 scores={e:(any(v['result']['status']=='SAT' for v in pilot if v['engine']==e),max(v['result'].get('singleton_cells',0) for v in pilot if v['engine']==e),e=='A') for e in engines};pick=max(scores,key=lambda e:scores[e]);write(R/'PICK_FREEZE1191.json',dict(before600s=True,engine=pick,scores=scores,rule=read(R/'PILOT_FREEZE1191.json')['rule']))
 rows=[];powered=False;assert admit(4,600,'selected_C12_R_block')
 for rung in ('C12','R'):
  for p in pp:
   a=read(ROOT/p['packet']['answer']['path']);r=call(spec_for(a,rung,pick),600,f'dev_{pick}_{rung}_{p["case"]}');r['grade']=grade(r,a);powered|=r['grade']['success'];old=next(v for v in read(ROOT/'results/lpfront_1188_20261108/DEV_LADDER1188.json')['rows'] if v['case']==p['case'] and v['rung']==rung)
   rows.append(dict(engine=pick,case=p['case'],rung=rung,result=r,LPFRONT1188=old['result']));write(R/'DEVELOPMENT1191.json',dict(rows=rows,powered=powered,pick=pick))
 other='B' if pick=='A' else 'A';fallback=None
 if not powered and other in engines:
  if admit(1,600,'other_R_plant0'):
   a=read(ROOT/pp[0]['packet']['answer']['path']);r=call(spec_for(a,'R',other),600,f'other_{other}_R_0');r['grade']=grade(r,a);fallback=dict(engine=other,case=0,rung='R',result=r);powered|=r['grade']['success']
  else:fallback=dict(engine=other,case=0,rung='R',result=dict(status='NOT_RUN_TIME_LIMIT',reason='Full 600s other-encoding call does not fit the Stage2 120min boundary.'))
 if not powered and other not in engines:fallback=dict(engine=other,case=0,rung='R',result=dict(status='DROPPED_FAILED_CONTROL',reason='CP-SAT aborted during a reduced prefix control; the task requires dropping a failed encoding.'))
 eligible=rows+([fallback] if fallback else []);wins=[v for v in eligible if v['result'].get('grade',{}).get('success')];strongest=next((v['engine'] for v in wins if v['rung']=='R'),wins[0]['engine'] if wins else pick);rung='R' if any(v['rung']=='R' for v in wins) else 'C12' if wins else None
 write(R/'DEVELOPMENT1191.json',dict(rows=rows,powered=powered,verdict='POWERED' if powered else 'WALL',line='ACTIVE' if powered else 'RESTS',pick=pick,other_R=fallback,strongest_engine=strongest,hardest_powered_rung=rung))
 clock('stage2_complete',powered=powered,pick=pick,strongest=strongest);checkpoint('stage2 exposed C12 R same-packet comparison and frozen pilot pick')
if __name__=='__main__':main()
