"""Last ordered leftover: six prospective proposals through measured admission."""
from m103_1187_round2 import *
def main():
 clock('leftover_c_before');freeze();co=G/'outputs/round2controls.json';cr=child('scripts/m103_1187_round2_worker.py',['controls',co],60,'round2controls');assert cr['reason']=='EXIT';write(R/'ROUND2_CONTROLS1187.json',read(co));rows=[]
 for j,name in enumerate(ROUND):
  if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<500:break
  out=G/f'outputs/round2admission_{name}.json';cr=child('scripts/m103_1187_round2_worker.py',['admission',name,out],110,'round2admission_'+name);assert out.exists(),cr;r=read(out);cases=[]
  # Run A3 for every second-round proposal as a finite price/power diagnostic,
  # including column failures, so no unresolved model is hidden by screening.
  for i in range(8):
   for c in (False,True):
    if (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<240:break
    seed=1187670000+1000*j+100*int(c)+i;p=G/f'outputs/round2flex_{name}_{int(c)}_{i}.json';cc=child('scripts/m103_1187_round2_worker.py',['flex',name,str(seed),str(int(c)),p],60,'round2flex_'+name+f'_{int(c)}_{i}');assert p.exists(),cc;x=read(p);cases.append(dict(seed=seed,conditioned=c,status=x['status'],first_death=x['first_death_cell'],seconds=x['seconds'],output=pin(p),independent_replay=x['all_returned_keys_independent_replay']))
  iid=sorted(x['first_death'] for x in cases if not x['conditioned'] and x['status']=='UNSAT');median=(iid[3]+iid[4])/2 if len(iid)==8 else None;r['A3']=dict(cases=cases,iid_median=median,verdict='RIGID' if median is not None and median<255 else 'FLEXIBLE' if median is not None else 'UNMEASURABLE' if sum(x['status']=='CAPPED' for x in cases)>len(cases)/2 else 'UNRUN_TIME_LIMIT',scope='All6806affinenamingscomplete;exactboundaryd-1SATanddUNSAT. Affinerestrictionpaid,notS83flexibilityclaim.');rows.append(r);write(R/'ROUND2_1187.json',dict(rows=rows,complete=len(rows)==6))
 clock('leftover_c_complete',proposals=len(rows));checkpoint('leftover six new finite mechanical proposals exact legality and measured rigidity')
 from m103_1187_round2_nullscreens import main as matched_nulls
 matched_nulls()
if __name__=='__main__':main()
