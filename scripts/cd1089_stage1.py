"""Freeze and time wrong opening guesses on fresh puzzle plants and strict nulls."""
from cd1089_sources import *
from cd1089_solver import solve

def prepare():
 clock('stage1_prepare_before');assert read(R/'CONTROLS1089.json')['status']=='PASS'
 books=sources(0,'development');build_detectors();cases=[]
 for ri,name in enumerate(ADMITTED):
  for i in range(2):
   seed=1089010000+ri*100+i;p=G/f'development/{name}{i}.json'
   try:
    x=plant(name,seed,books[i],p);null,cert=make_null(x['recipe'],x['ciphertext'],seed+1000,truth=None)
    np_=G/f'development/{name}{i}_null.json';cp=R/f'DEVELOPMENT_NULLCERT_{name}{i}_1089.json';write(np_,dict(ciphertext=null));write(cp,cert)
    wrong=[wrong_crib(x['plaintext'],SHAPES[0],1089015000+ri*10000+100*i+j)for j in range(20)]
    wp=G/f'development/{name}{i}_wrong.json';write(wp,wrong)
    cases.append(dict(recipe=name,i=i,plant=pin(p),null=pin(np_),certificate=pin(cp),wrong=pin(wp)))
   except RuntimeError as e:cases.append(dict(recipe=name,i=i,error=str(e)))
 write(R/'REFUTATION_FREEZE1089.json',dict(before_calls=True,cases=cases,crib_shape=SHAPES[0],wrong_per_parent=20,parents=2,nulls=2,cap_seconds=3,recipe_share_seconds=270,workers=2,threads_per_worker=1,order=ADMITTED,unknown_caps='Timed calls are unresolved, never EMPTY. A recipe not finishing all80calls within270seconds is dropped before ladder. No runtime tuning.'))
 checkpoint('stage1 controls passed and freeze wrong crib timing pilot')

def run_recipe(name):
 clock('stage1_refutation_before',recipe=name);f=read(R/'REFUTATION_FREEZE1089.json');tick=time.monotonic();rows=[];error=None
 for c in [r for r in f['cases']if r['recipe']==name]:
  if 'error'in c:error=c['error'];break
  x=read(ROOT/c['plant']['path']);m=x['recipe'];wrong=read(ROOT/c['wrong']['path'])
  for kind in ['plant','null']:
   ct=x['ciphertext']if kind=='plant'else read(ROOT/c['null']['path'])['ciphertext']
   for j,crib in enumerate(wrong):
    if time.monotonic()-tick>=f['recipe_share_seconds']:error='270second frozen per-recipe refutation share reached';break
    o,call=solve(m,ct,f'refute_{name}_{c["i"]}_{kind}_{j}',cap=f['cap_seconds'],crib=crib)
    rows.append(dict(parent=c['i'],kind=kind,j=j,call=call))
   if error:break
  if error:break
 elapsed=time.monotonic()-tick;seconds=[r['call']['seconds']for r in rows]
 write(R/f'REFUTATION_{name}1089.json',dict(recipe=name,calls=len(rows),expected=80,complete_pilot=len(rows)==80,drop_reason=error,seconds=elapsed,median_seconds=sorted(seconds)[len(seconds)//2]if seconds else None,p95_seconds=sorted(seconds)[math.ceil(.95*len(seconds))-1]if seconds else None,empty=sum(r['call']['status']=='COMPLETE'and r['call']['classes']==0 for r in rows),capped=sum(r['call']['status']=='UNRESOLVED_TIME'for r in rows),legal=sum(r['call']['classes']for r in rows),rows=rows))
 clock('stage1_refutation_complete',recipe=name,calls=len(rows),seconds=elapsed)

def main():
 if sys.argv[1]=='prepare':prepare()
 elif sys.argv[1]=='recipe':run_recipe(sys.argv[2])
 elif sys.argv[1]=='finish':
  rows=[read(R/f'REFUTATION_{n}1089.json')for n in ADMITTED];write(R/'REFUTATION1089.json',dict(rows=[{k:v for k,v in r.items()if k!='rows'}for r in rows],kept=[r['recipe']for r in rows if r['complete_pilot']],calls=sum(r['calls']for r in rows)))
  clock('stage1_complete',calls=sum(r['calls']for r in rows));checkpoint('stage1 complete wrong crib times and strict null controls')
if __name__=='__main__':main()
