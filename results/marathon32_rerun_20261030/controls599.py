from common599 import *
import itertools,copy
from second599 import codec,verify
import study599 as T

def exhaustive():
 clock('stage2_before');start=time.monotonic();node('control599.cjs',timeout=clock('stage2_exhaustive_before'))
 specs=json.loads((G/'tiny_specs.json').read_text());first=json.loads((G/'tiny_first.json').read_text());second=[]
 for k in specs:
  h=hashlib.sha256();cases=characters=doubles=0
  for queue in itertools.product((-1,0,1),repeat=k['d']):
   start_state=dict(D=list(range(len(k['deck']))),q=list(queue),h=[],last=-1)
   for depth in range(10):
    for w in itertools.product(range(2),repeat=depth):
     z=codec(k,w,start=start_state);assert codec(k,z['out'],True,start=start_state)['out']==list(w)
     dbl=sum(x==y for x,y in zip(z['out'],z['out'][1:]));assert dbl==0
     h.update((json.dumps([z['out'],z['guards'],z['selected_guards']],separators=(',',':'))+'\n').encode());cases+=1;characters+=depth;doubles+=dbl
  row=dict(id=k['id'],N=len(k['deck']),cases=cases,characters=characters,doubles=doubles,sha256=h.hexdigest());second.append(row);assert row==first[len(second)-1]
  clock('stage2_toy_'+k['id']+'_N'+str(len(k['deck'])))
 save('ENCODER_CONTROLS.json',dict(status='PASS',rows=second,elapsed_seconds=time.monotonic()-start,scope='All binary words length0..9 and all queues over{blank,0,1} for each declared seeded toy key at N7,N8,N9; not enumeration of all possible keys. Output-label equivariance extends to every N! initial deck labelling.',zero_double_check_every_word=True))
 # Independently verify every counted covariance tick using inverse-location outputs.
 total=dict(paths=0,ticks=0,violations=0)
 for k in specs:
  n=len(k['deck']);prefixes=[w for l in range(3) for w in itertools.product(range(2),repeat=l)]
  for left in prefixes:
   for right in prefixes:
    for w in itertools.product(range(2),repeat=k['d']+3):
     a=codec(k,left+w)['out'];b=codec(k,right+w)['out'];xs=a[len(left)+k['d']:];ys=b[len(right)+k['d']:];f={};rev={}
     for x,y in zip(xs,ys):
      if (x in f and f[x]!=y) or (y in rev and rev[y]!=x):total['violations']+=1
      f[x]=y;rev[y]=x;total['ticks']+=1
     total['paths']+=1
  clock('stage2_covariance_'+k['id']+'_N'+str(n))
 js=json.loads((D/'TOY_FIRST.json').read_text());assert total['violations']==0 and js['relabelling_violations']==0 and js['deck_map_changes']==0 and total['paths']==js['paths'] and total['ticks']==js['postsettle_ticks']
 save('ISOMORPH_CONTROLS.json',dict(status='PASS',independent_partial_bijection_census=total,physical_full_deck_map_census=js,findings='0 relabelling violations; no repair or excluded word.'))
 clock('stage2_exhaustive_checkpoint')
def physical():
 clock('stage2_physical_before');g=G/'physical';g.mkdir(exist_ok=False);jobs=[dict(id=c,trial=611000000,stage='control') for c in T.REFS+T.CELLS+[T.NG]];save('generated/physical/jobs.json',jobs)
 node('worker599.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE,timeout=clock('stage2_physical_generate'))
 qs=T.rows(g/'packets.jsonl');by={(q['trial'],q['id']):q for q in qs};sc=[];chars=0
 for q in qs:
  if q['control']:T.S.null_verify(q,by[q['trial'],q['parent_id']])
  else:
   chars+=verify(q)
   if q['key']['kind']=='RAIL':
    k=q['key'];R=set(k['rail']);assert all(R.isdisjoint(U[p] for p in R) for U in [k['S'],*k['actions']]);assert q['guards']==0
  sc.append(T.score(q))
 assert all(r['doubles']==0 for r in sc if r['id']!=T.NG)
 ng=next(r for r in sc if r['id']==T.NG);assert ng['doubles']>0
 save('GUARD_MEASURABLE.json',dict(status='PASS',both_detectors_accept_doubles=True,doubles=ng['doubles']))
 save('PHYSICAL_CONTROLS.json',dict(status='PASS',originals=len(jobs),nulls=len(jobs)-1,independent_roundtrip_characters=chars,per_group=[dict(id=r['id'],guards=r['guards'],joint=r['joint'],six_joint=r['six_joint'],floor_hits=r['hits']) for r in sc],files=[pin(g/x) for x in ('jobs.json','packets.jsonl','packets.jsonl.IO.json')]))
 fixture=[]
 for r in sc:
  a=copy.deepcopy(r);a['language']='en';b=copy.deepcopy(r);b['language']='fi';b['trial']+=1;fixture.extend((a,b))
 z=T.aggregate(fixture,2);save('CONTROL_AGGREGATES.json',z);(D/'CONTROL_TABLE.md').write_text(T.table(z));clock('stage2_physical_checkpoint')
if __name__=='__main__':
 exhaustive();physical();save('CONTROLS.json',dict(status='ENCODER_AND_PHYSICAL_PASS',scientific_mismatches=0));clock('stage2_encoder_physical_checkpoint')
