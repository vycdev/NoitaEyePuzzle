"""Fresh paired high-budget continuation curves; never changes the pilot/job."""
from aj1241_pilot import *
from aj1241_runtime import batch as pilot_batch
from aj1241_tailfast_runtime import batch as fast_batch

def main():
 clock('tail_start');pushed('TAILFAST_CONTROLS1241');readability_prepare();cutoff=END-dt.timedelta(minutes=25);roundno=0;workers=1 if(R/'JOB_SUBMITTED1241.json').exists()else 2
 while (cutoff-dt.datetime.now(dt.timezone.utc)).total_seconds()>180:
  roundno+=1;remaining=(cutoff-dt.datetime.now(dt.timezone.utc)).total_seconds();budget=min(3600,int(((remaining-90)/(2 if workers==1 else 1))//60)*60)
  if budget<120:break
  prior=read(R/'PILOT1241.json');plants=[r for r in prior['rows']if r['kind']=='plant'];rung=max(('OT12','R'),key=lambda k:(sum(r['owner_success']for r in plants if r['rung']==k),max([r['max_depth']for r in plants if r['rung']==k]or[0])))
  engine='pilot'if roundno==1 else'amortized_matching';binary='solver'if roundno==1 else'fast_solver'
  change='None; exactly the frozen pilot engine, with fresh source/opening/key draws.'if roundno==1 else'Single tail-only change: amortize full Regin filtering to every64 expandedstates; all legal acceptance, model and language tables unchanged. Later rounds retain this same variant.'
  spec=dict(utc=utc(),round=roundno,rung=rung,budget=budget,seeds=[1241002000000+roundno*10,1241002000001+roundno*10],languages=['EN','FI'],book_index=1,engine=engine,change=change,controls=pin(R/('CONTROLS1241.json'if roundno==1 else'TAILFAST_CONTROLS1241.json')),solver=pin(G/binary),code=[pin(ROOT/'scripts'/p)for p in('aj1241_tail.py','aj1241_tailfast_runtime.py','aj1241_tailfast_solver.cpp','aj1241_pilot.py')],eligibility='Diagnostic only; no pilot/gate credit and no job alteration. All outputs sealed before evaluator answers.');dump(f'TAIL_FREEZE_{roundno}_1241',spec);checkpoint(f'stage3 freeze fresh{rung}round{roundno}at{budget}s before plants')
  cases=[make_case(f'tail{roundno}{lang}',seed,lang,book_index=1)for seed,lang in zip(spec['seeds'],spec['languages'])];write(G/f'tail{roundno}_cases.json',cases);entries=[]
  for c in cases:
   x=read(ROOT/c['input']['path']);entries.append(dict(ct=x['ct'],language=c['language'],prefix=x['OT12']if rung=='OT12'else None,label=f'tail{roundno}_{c["language"]}_{rung}_{budget}'))
  rr=[]
  for j in range(0,len(entries),workers):rr+=(pilot_batch if roundno==1 else fast_batch)(entries[j:j+workers],budget)
  outputs=[]
  for c,r in zip(cases,rr):
   p=G/'outputs'/f'tail{roundno}_{c["language"]}_{rung}_{budget}.json';write(p,r);outputs.append(dict(c,rung=rung,budget=budget,output=pin(p)))
  dump(f'TAIL_SEAL_{roundno}_1241',dict(utc=utc(),outputs=outputs,answer_reveal_after_push=True));checkpoint(f'stage3 seal round{roundno}outputs before grading');rows=[dict(grade(c),engine=engine)for c in outputs];dump(f'TAIL_ROUND_{roundno}_1241',dict(utc=utc(),rows=rows,elapsed=clock(f'tail_round{roundno}_complete'),gate_credit=0));checkpoint(f'stage3 grade round{roundno}fresh scaling');print('TAIL_ROUND',roundno,[(r['case'],r['correct'],r['max_depth'],r['status'])for r in rows],flush=True)
 dump('TAIL1241',dict(utc=utc(),rounds=roundno,elapsed=clock('tail_complete')));checkpoint('stage3 tail checkpoint')
if __name__=='__main__':main()
