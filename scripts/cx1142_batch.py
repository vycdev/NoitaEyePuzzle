from cx1142_engine import *
def settings(ds):return [dict(design=d,mechanical=k) for d in ds for k in d['settings']]
def run_batch(ss,ct,menu,label,seconds=1800):
 p=G/f'batch/{label}.txt';p.parent.mkdir(parents=True,exist_ok=True);out=p.with_suffix('.jsonl');entries=[e['crib'] for kind in ['real','decoy'] for e in menu[kind]]
 with p.open('w') as f:
  f.write('BATCH\n'+rows_text(ct)+str(len(entries))+'\n');f.write(''.join(rows_text(r) for r in entries));f.write(f'{len(ss)} {seconds}\n')
  for s in ss:f.write(config(Machine(s['design'],s['mechanical'])))
 start=time.perf_counter();last=start
 with p.open() as inp,out.open('w') as op:
  child=subprocess.Popen([str(G/'native')],stdin=inp,stdout=subprocess.PIPE,text=True)
  try:
   for line in child.stdout:
    op.write(line);op.flush();row=json.loads(line)
    if (row['index']+1)%128==0:print('BATCH_PROGRESS',label,row['index']+1,round(time.perf_counter()-start,3),flush=True)
    if time.perf_counter()-last>=900:
     write(R/'BATCH_CHECKPOINT1142.json',dict(label=label,finished_settings=row['index']+1,planned_settings=len(ss),elapsed=time.perf_counter()-start));clock('batch_15min_checkpoint');checkpoint('Stage4 resumable frozen batch progress');last=time.perf_counter()
   assert child.wait()==0
  finally:
   if child.poll() is None:child.terminate();child.wait()
 result=[json.loads(line) for line in out.read_text().splitlines()]
 return result,dict(input=pin(p),output=pin(out),seconds=time.perf_counter()-start,finished_settings=len(result),planned_settings=len(ss))
def qualify():
 clock('batch_controls_before');build();ds=read(R/'DETERMINISM1142.json')['designs'];reps={}
 for d in ds:reps.setdefault('DECK1140' if d['group']=='DECK1140' else d['model'],d)
 ss=[dict(design=d,mechanical=0) for d in reps.values()];rng=random.Random(1142040000);menu={kind:[dict(crib=[[rng.randrange(27) for _ in range(h)] for h in SHAPES[151]]) for _ in range(12)] for kind in ['real','decoy']};m=Machine(ss[0]['design']);ct=m.encode(menu['real'][0]['crib'],list(range(83)))
 batch,rec=run_batch(ss,ct,menu,'qualification',30);checks=[]
 for s,row in zip(ss,batch):
  mach=Machine(s['design']);flat=[e['crib'] for kind in ['real','decoy'] for e in menu[kind]];expected=[i for i,c in enumerate(flat) if partial(mach.origins(c),ct) is not None];assert [i for i,d in row['legal']]==expected
  checks.append(dict(model=s['design']['id'],entries=24,agreement=True))
 assert len(batch)==len(ss);write(R/'BATCH_CONTROLS1142.json',dict(status='PASS',checks=checks,receipt=rec,unchanged_path_and_solver='Only the batch orchestration was added after372reduced solver controls. Each model is checked against separate literal Python origins and injection.'));clock('batch_controls_complete')
def price():
 clock('stage4_price_before');qualify();ds=read(R/'DETERMINISM1142.json')['designs'];menu={kind:read(G/f'menus/{kind}.json') for kind in ['real','decoy']};ss=settings(ds);rng=random.Random(1142050000)
 chosen=[]
 for group in ['M93','DECK1135','DECK1140','M95_SURVIVORS','M95_CONTRACT','M94']:
  pool=[s for s in ss if s['design']['group']==group];chosen.extend(rng.sample(pool,min(8,len(pool))))
 inp=read(G/'inputs/power_0.json');rows,rec=run_batch(chosen,inp['ciphertext'],menu,'synthetic_price',180)
 assert len(rows)==len(chosen);groups={}
 for group in sorted({s['design']['group'] for s in ss}):
  times=[r['seconds'] for s,r in zip(chosen,rows) if s['design']['group']==group];total=sum(s['design']['group']==group for s in ss);groups[group]=dict(sample_settings=len(times),all_settings=total,mean_seconds=sum(times)/len(times),max_seconds=max(times),forecast_seconds=2*total*max(times))
 estimate=sum(r['forecast_seconds'] for r in groups.values());write(R/'PRICE1142.json',dict(status='PRICED',groups=groups,forecast_seconds=estimate,full_within30minutes=estimate<=1800,receipt=rec,qualification='Full9360real+9360decoy menu on synthetic parent; factor2times maximum observed per family. Four parentnull crib projections are exact aliases of the parent and are checked cell-for-cell before deterministic reuse.'))
 clock('stage4_priced',forecast=estimate);checkpoint('stage4 qualified batch and priced whole frozen union menu')
if __name__=='__main__':dict(qualify=qualify,price=price)[sys.argv[1]]()
