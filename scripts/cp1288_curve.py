"""Four graded W(6) development cases, supplied support plus growing uncertainty."""
from cp1288_puzzle import *
from cp1288_jobs import batch
def main():
 assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_begin');started=time.monotonic();deadline=started+2700
 dev=dev_cases();allrows=[];largest=None
 dump('CURVE_PROTOCOL',dict(utc=utc(),before_calls=True,cases=[tag for tag,p,a in dev],wrong_rows=[16,32,64,'full'],cap=600,stage_cap=2700,workers=2,order='ascending uncertainty, four cases per wave; stage deadline overrides per-case cap',wrong_selection='Nested deterministic shuffle of complement, seed1288000010000+case index; no action images supplied',control='Whole supplied text shuffled, copies removed, one case at largest width with any certificate',skip_growth='Full pools certify at least3/4',code=[pin(ROOT/f'scripts/cp1288_{v}.py')for v in ('exact','common','puzzle','jobs','curve')]))
 for w in (16,32,64,'full'):
  clock('stage1_pool_'+str(w));cases=[]
  for i,(tag,p,a)in enumerate(dev):
   pools={};rng=random.Random(1288000010000+i)
   for j in range(1,27):
    true={r for r,v in enumerate(a['T'][j])if r!=v};wrong=[r for r in range(83)if r not in true];rng.shuffle(wrong)
    pools[str(j)]=list(range(83))if w=='full'else sorted(true|set(wrong[:w]))
   cases.append((f'curve_{tag}_{w}',dict(p,candidate_supports=pools,cap=600)))
  # Keep time for the required matched shuffled-text control.
  rows=batch(cases,deadline=deadline-610)
  for row in rows:
   row['wrong_rows']=w
   if row.get('output'):
    p=read(ROOT/row['input']['path']);out=read(ROOT/row['output']['path'])
    for k in out['keys']:verify(p,k)
  allrows+=rows
  if any(row['certified']for row in rows):largest=w
  dump('CURVE',dict(utc=utc(),rows=allrows,largest_certifying_wrong_rows=largest,stage_seconds=time.monotonic()-started))
 if largest is not None:
  original=next(row for row in allrows if row['wrong_rows']==largest and row['certified']);p=read(ROOT/original['input']['path']);rng=random.Random(1288000020000)
  text=[row[:]for row in p['crib']]
  for row in text:rng.shuffle(row)
  control=batch([('curve_shuffle_'+str(largest),dict(p,crib=text,copies=[]))],deadline=deadline)[0]
  assert control['status']in ('UNSAT','CAPPED')and not control['certified'],control
 else:control=None
 full=[row for row in allrows if row['wrong_rows']=='full'];skip=sum(row['certified']for row in full)>=3
 dump('CURVE',dict(utc=utc(),rows=allrows,largest_certifying_wrong_rows=largest,control=control,full_certified=sum(row['certified']for row in full),skip_growth=skip,stage_seconds=time.monotonic()-started,elapsed=clock('stage1_complete')))
 checkpoint('Stage1 pool-size curve and matched shuffled-text control complete')
 print('CURVE_COMPLETE',skip,flush=True)
if __name__=='__main__':main()
