from kb1185_model import *
from concurrent.futures import ThreadPoolExecutor,as_completed

def thin(o):return {k:v for k,v in o.items() if k not in ('witnesses','trace')}
def run_one(row,rung,width,mode=0,prefix='pilot'):
 a=read(ROOT/row['answer']['path']);m=a['model'];ct=a['ciphertext'];fixed=a['h'] if rung=='H' else None;crib={'C24':24,'C12':12}.get(rung,0)
 tag=f'{prefix}_{row["host"]}_{row["seed"]}_{rung}_{width}'
 o=call_engine(m,ct,tag,cap=60,width=width,truth=a['plaintext'],crib=crib,fixed_h=fixed,mode=mode)
 return dict(host=row['host'],seed=row['seed'],rung=rung,mode=mode,**thin(o))
def main():
 clock('stage1_pilot_before');assert read(R/'CONTROLS1185.json')['status']=='PASS';dev=read(R/'DEV_INPUT_SEAL1185.json')['rows'];a=read(ROOT/dev[0]['answer']['path'])
 full=call_engine(a['model'],a['ciphertext'],'supplied_key',cap=60,width=1000,truth=a['plaintext'],fixed_h=a['h'],naming=a['naming']);assert full['correct']==1027
 h=a['h'].copy();h[a['plaintext'][0][0]]=(h[a['plaintext'][0][0]]+1)%3
 mutant=call_engine(a['model'],a['ciphertext'],'h_fixed_mutant',cap=60,width=1000,truth=a['plaintext'],fixed_h=h,naming=a['naming'])
 uniform=call_engine(a['model'],a['ciphertext'],'uniform_mutant',cap=60,width=1000,truth=a['plaintext'],uniform=True)
 write(R/'FULL_CONTROLS1185.json',dict(supplied_key=thin(full),h_fixed_mutant=thin(mutant),uniform_mutant=thin(uniform),mutation='Change action class of first used letter while supplying original naming; illegal full output must never certify.',source='Exposed dev0; no owner-gate credit'))
 write(R/'PILOT_FREEZE1185.json',dict(exposed=True,models=[recipe(x,3) for x in ('TOPDECK','BANK1')],dev=pin(R/'DEV_INPUT_SEAL1185.json'),lm=pin(R/'LM_FREEZE1185.json'),engine=pin(ROOT/'scripts/kb1185_engine.cpp'),adapter=pin(ROOT/'scripts/kb1185_model.py'),widths=[1000,10000,100000],rungs=['H','C24','C12','R'],cap_seconds=60,workers=2,bisection='After all full calls, depth bisection at width1000 for every host/plant/rung. Same60s cap; beam exhaustion is only beam death. If full call capped, use completed layer as an observed lower search depth, never as infeasibility.',powered='At least1/2 exposed plants with >=1007/1027 correct and independently certified full key at C24,C12 or R; exact outputs imply certified ciphertext equivalence.'))
 checkpoint('stage1 engine controls and exposed pilot freeze')
 rows=[];jobs=[(r,l,w) for w in (1000,10000,100000) for l in ('H','C24','C12','R') for r in dev]
 with ThreadPoolExecutor(max_workers=2) as pool:
  fs=[pool.submit(run_one,*job) for job in jobs]
  for f in as_completed(fs):
   row=f.result();rows.append(row);write(R/'PILOT1185.json',dict(rows=rows,complete=len(rows)==len(jobs)));print('PILOT_RESULT',json.dumps({k:row[k] for k in ('host','seed','rung','width','status','correct','ranks','events_reached')}),flush=True)
 # Find exact beam-death boundary. This does not prove model infeasibility.
 bis=[]
 def bisect(r,l):
  aa=read(ROOT/r['answer']['path']);lo=0;hi=max(L)+1;calls=[]
  for it in range(8):
   if hi-lo<=1:break
   mid=(lo+hi)//2;tag=f'bisect_{r["host"]}_{r["seed"]}_{l}_{mid}'
   o=call_engine(aa['model'],aa['ciphertext'],tag,cap=60,width=1000,truth=aa['plaintext'],crib={'C24':24,'C12':12}.get(l,0),fixed_h=aa['h'] if l=='H' else None,horizon=mid)
   calls.append(thin(o))
   if o['status']=='SAT':lo=mid
   elif o['status']=='BEAM_EXHAUSTED':hi=mid
   else:break
  return dict(host=r['host'],seed=r['seed'],rung=l,beam_survival_lower=lo,beam_death_upper=hi if hi<=max(L) else None,calls=calls)
 with ThreadPoolExecutor(max_workers=2) as pool:
  fs=[pool.submit(bisect,r,l) for r in dev for l in ('H','C24','C12','R')]
  for f in as_completed(fs):bis.append(f.result());write(R/'PILOT_BISECTION1185.json',dict(rows=bis,scope='Beam survival only, not legal-class first death.'))
 verdict=[]
 for host in ('TOPDECK','BANK1'):
  rr=[r for r in rows if r['host']==host];wins={l:len({r['seed'] for r in rr if r['rung']==l and r.get('correct',0) is not None and r['correct']>=1007 and r['exact_reencryption']}) for l in ('H','C24','C12','R')};verdict.append(dict(host=host,rung_successes=wins,powered=any(wins[l]>=1 for l in ('C24','C12','R'))))
 write(R/'POWER1185.json',dict(rows=verdict,powered=any(r['powered'] for r in verdict),uniform_comparison='Compare full selected text only if present; otherwise use prefix survival, with no claim about recovery quality.'))
 clock('stage1_complete');checkpoint('stage1 full pilot and beam depth bisection verdicts')
if __name__=='__main__':main()
