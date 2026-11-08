"""Exposed no-hint pilot: plants, matched nulls and iid controls."""
from ct1195_common import *
from ct1195_tree import run_tree

def main():
 clock('stage2_start');settings=dict(caps={str(k):5 if k<=6 else 30 for k in range(1,25)},step=1,engine='A',F_MAX=None,depth_target=12,plant_budget=600,control_budget=180,stage_budget=2100)
 write(R/'PILOT_FREEZE1195.json',settings|dict(before_pilot=True,order=pin(R/'LETTER_ORDER1195.json'),selection='After all six first-depth profiles, choose the largest width up to27 fitting a pessimistic measured width forecast in600s. If no positive width fits, use width1 and explicitly record the minimum forecast exceeds the budget. Per-case600s hard cap makes an8-case fresh gate at most80minutes. Drop by language order only; a drop never supplies UNSAT.'))
 pp=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets'];cases=[]
 for i,p in enumerate(pp[:2]):
  a=read(ROOT/p['packet']['answer']['path']);cases.append(dict(tag=f'pilot_plant{i}',kind='plant',case=i,ct=a['ciphertext'],true=a['plaintext'][0][:24],budget=600))
  cases.append(dict(tag=f'pilot_null{i}',kind='null',case=i,ct=read(ROOT/p['null']['path'])['ciphertext'],true=None,budget=180))
  rng=random.Random(1195600000+i);cases.append(dict(tag=f'pilot_iid{i}',kind='iid',case=i,ct=[[rng.randrange(83) for _ in range(n)] for n in L],true=None,budget=180))
 rows=[]
 for c in cases:
  tick=time.monotonic();s=run_tree(c['ct'],c['tag'],settings,c['budget'],c['true'],max_depth=1);rows.append(c|dict(state=s,spent=max(time.monotonic()-tick,sum(l['max_seconds']*0+sum(v['seconds']+.1 for v in l['rows']) for l in s['levels']))))
 mean=max(statistics.mean([v['seconds'] for v in q['state']['levels'][0]['rows']]) for q in rows if q['kind']=='plant');perwidth=27*(5*mean+6*30);width=max(1,min(27,int((600-27*mean)/perwidth)))
 settings['F_MAX']=width;write(R/'BEAM_DECISION1195.json',dict(F_MAX=width,first_depth_mean_seconds=mean,pessimistic_additional_seconds_per_width=perwidth,minimum_width_forecast=27*mean+perwidth,minimum_forecast_exceeds_budget=27*mean+perwidth>600,budget=600,meaning='A labelled language-ordered beam, not an exhaustive decoder, once nonrefuted frontier exceeds F_MAX.'))
 for q in rows:
  c=q;st=q['state'];survivors=st['frontier'];kept=sorted(survivors,key=lambda p:(-__import__('ct1195_tree').order_score(p),p))[:width]
  if len(survivors)>width:
   st['beam']=True;st['discarded']+=len(survivors)-len(kept);st['frontier']=kept;st['levels'][0]['beam_dropped']=len(survivors)-len(kept);st['levels'][0]['retained_frontier']=len(kept)
   if c['true'] is not None:st['levels'][0]['true_retained']=c['true'][:1] in kept
  remaining=c['budget']-c['spent'];q['state']=run_tree(c['ct'],c['tag'],settings,max(0,remaining),c['true'],state=st);write(R/'PILOT_PROGRESS1195.json',dict(settings=settings,rows=[{k:v for k,v in q.items() if k not in ('ct','true')} for q in rows]))
 wins=sum(bool(q['state']['full_SATs']) and q['state']['depth']>=12 and all(l['true_retained'] for l in q['state']['levels']) for q in rows if q['kind']=='plant')
 out=dict(status='POWERED' if wins>=1 else 'TREE_UNPOWERED',plant_full_SATs=wins,required=1,plants=2,settings=settings,rows=[{k:v for k,v in q.items() if k not in ('ct','true')} for q in rows],stage3_authorized=wins>=1,route='FRESH_GATE' if wins>=1 else 'EXACT_CENSUS_AND_LITERAL_MENU',no_Eye_bytes=True)
 write(R/'PILOT1195.json',out);write(R/'OWNER_GATE1195.json',dict(status='NOT_RUN_UNPOWERED' if not wins else 'PENDING',plants=0,nulls=0,reason='No fresh gate is allowed until the no-hint pilot reaches depth12 with retained true prefix and full SAT on at least1/2plants.'))
 clock('stage2_complete',status=out['status']);checkpoint('stage2 exposed survival profile and no-hint power decision')
if __name__=='__main__':main()
