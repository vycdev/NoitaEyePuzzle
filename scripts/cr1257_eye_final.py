"""Public Eye edit prices after the pilot threshold file is sealed."""
from cr1257_sat import *
from cr1257_pairs import pair_prepass
def run():
 clock('stage3_before');power=read(R/'PILOT_POWER.json');ws,contract=geometry();ct=eye();up=read(ROOT/'results/overlap_1251_20261110/PINS.json')['pins'][0];input_pin=pin(ROOT/'data/derived/messages.json');assert input_pin['sha256']==up['sha256'];rows=[];drop_results={};prepasses={}
 # Drops first; their certified lower bounds also lower-bound split-only cost.
 for drops,tag in itertools.product((True,False),('S3','U')):
  clock('stage3_instance_before',tag=tag,drops=drops);q=contract[tag];ww=ws[:18 if tag=='S3'else 29];inst=Instance(ct,ww,q['background']);close=read(G/f'eye_final_{tag}_close_{drops}.json');assert close['status']=='EXACT';initial=close['cut_supports'];minimum=close['lower']
  if tag not in prepasses:
   prepasses[tag]=pair_prepass(inst,1257990000+(tag=='U'),cap=10);dump('EYE_PAIR_PREPASS',dict(rows=[dict(tag=t,**v)for t,v in prepasses.items()]))
  minimum=max(minimum,prepasses[tag]['lower'])
  if not drops:
   initial=initial+drop_results[tag]['cut_supports'];minimum=max(minimum,drop_results[tag]['lower'])
  remaining=10800-(dt.datetime.now(dt.timezone.utc)-START).total_seconds();cap=min(900,max(30,(remaining-2400)/(4-len(rows))))
  out=inst.solve('comm',drops,cap=cap,extension_cap=10,initial=initial,minimum=minimum,window_conflicts=[v['not_all']for v in q['copy_flag_clauses']]+prepasses[tag]['window_conflicts'],verbose=True)
  write(G/f'eye_final_{tag}_comm_{drops}.json',out)
  if drops:drop_results[tag]=out
  row=dict(tag=tag,drops_allowed=drops,c_close=close['lower'],c_comm=compact(out),delta_infinite=out.get('infinite',False),delta_lower=out['lower']-close['lower'],delta_upper=out['upper']-close['lower']if out['upper']is not None else None,edit_cells=[inst.atoms[a]for a in out.get('edits',[])],kept_whole_flags=([w['id']for w in ww if w['id']not in out.get('drops',[])and not any(inst.atoms[a]['window']==w['id']for a in out.get('edits',[]))]if not out.get('infinite')else None),retained_runs=inst.runs(out['removed'])if 'removed'in out else None)
  rows.append(row);dump('EYE_FINAL',dict(input_pin=input_pin,rows=rows,pilot_threshold_pin=pin(R/'PILOT_POWER.json'),prior_exposure='All nine public messages previously exposed; no held-out prediction, Eye decoder or full puzzle-key fit.'))
  print(tag,drops,'close',close['lower'],'comm',out['status'],out['lower'],out['upper'],'delta',row['delta_lower'],row['delta_upper'],'b/c',row['c_comm'].get('extensions'),flush=True);clock('stage3_instance_complete',tag=tag,drops=drops,status=out['status'])
 clock('stage3_complete')
if __name__=='__main__':run()
