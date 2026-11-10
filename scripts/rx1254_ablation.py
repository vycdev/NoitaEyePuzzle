"""Conditional1249NEXT: paired space-versus-next-order supplied move ablation."""
from rx1254_run import *
from concurrent.futures import ThreadPoolExecutor

def main():
 clock('ablation_begin');assert read(R/'SIGNAL1254.json')['stop_rule_fires'];cases=[];inputs=[];base=1254000005000
 # First17 minus one supplied move leaves exactly16 unknown moves in both arms.
 assert ORDER[16]==11 and 26 in ORDER[:17]
 for i,lang in enumerate(('EN','FI')):
  p,a=plant(lang,base+i,17,300);ap=G/'answers'/('ablation_'+lang+'.json');assert not ap.exists();write(ap,a)
  for arm,supply in [('space',26),('next_order_l',ORDER[16])]:
   fixed=dict(p['fixed_actions']);fixed[str(supply)]=a['T'][supply];packet=dict(p,fixed_actions=fixed);hidden=sorted(set(range(27))-set(map(int,fixed)));assert len(hidden)==16;tag='ablation_'+arm+'_'+lang;ip=G/'inputs'/(tag+'.json');write(ip,packet);inputs.append(dict(tag=tag,language=lang,arm=arm,supplied=supply,unknown=hidden,input=pin(ip),seed=base+i,answer=pin(ap),type='plant'))
 dump('INPUTS_ABLATION1254',dict(utc=utc(),cap=300,solver='Frozen1245 folded matrix SAT; no new relaxation/assumptions.',fair_conditioning='Exactly16 unknowns each; same paired plants: first17 minus space versus first17 minus l(index11), the original first16 baseline.',cases=inputs,controller=pin(Path(__file__)),workers=2));checkpoint('Freeze paired space ablation inputs before solver calls')
 rows=[]
 # Two single-thread solver children at once; controller threads only wait.
 def one(c):
  out,r=launch(c['tag'],read(ROOT/c['input']['path']),'base');return dict(r,arm=c['arm'],language=c['language'])
 with ThreadPoolExecutor(max_workers=2) as pool:
  futures=[pool.submit(one,c) for c in inputs]
  rows=[f.result() for f in futures]
 seal('ABLATION1254',rows);g=grade('ABLATION1254',inputs,rows);by=[]
 for arm in ('space','next_order_l'):
  ids={c['tag'] for c in inputs if c['arm']==arm};rr=[x for x in g['rows'] if x['tag'] in ids];by.append(dict(arm=arm,owner=sum(x['owner'] for x in rr),strict=sum(x['strict'] for x in rr),plants=len(rr),seconds=[x['seconds'] for x in rows if x['tag'] in ids]))
 dump('ABLATION1254',dict(utc=utc(),rows=by,scope='Two paired development plants per arm at300s; not a full4+2cohort, no gate credit. CAPPED is UNKNOWN for family exclusion.'));clock('ablation_complete');checkpoint('Conditional space-move ablation finished');print(by,flush=True)
if __name__=='__main__':main()
