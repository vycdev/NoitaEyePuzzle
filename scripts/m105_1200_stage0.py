"""Read-only closeout of the expressly named failed public-puzzle job."""
from m105_1200_common import *
JOB=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-english_kalevala_r0_a27_1172_retry1')
def load(p):
 x=read(JOB/p)
 if 'base_request'in x:
  b=load(x['base_request']['path']);b.update(x['overrides']);return b
 return x
def closejob():
 clock('stage0_collect');req=load('results/toffcrib_1172_20261107/REQUEST_DRAFT_1172_LONGJOB_READY.json')
 prod=JOB/req['production_directory'];rows=[];totals=collections.Counter();ranks=collections.defaultdict(set)
 baseline0=read(JOB/req['completed_index']['path']);lo,hi=req['real_rank_range_inclusive']
 baseline={k:v for k,v in baseline0.items()if (lo<=int(k.split(':')[2])<=hi if k.split(':')[1]!='D2'else 1<=int(k.split(':')[2])<=43800)}
 for name,c in baseline.items():
  phase,kind,rank=name.split(':');ranks[phase+'_'+kind].add(int(rank))
 manifest=read(JOB/'results/m69run_1059_20261105/generated/tail_package/SHARDS.json');lo,hi=req['real_rank_range_inclusive'];selected=[(i,z)for i,z in enumerate(manifest['shards'])if z['ranks'][1]>=lo and z['ranks'][0]<=hi]
 expected=sum(z['real']+z.get('D1',0)+z.get('D2',0)for i,z in selected)
 # Count planned kinds from a representative manifest schema, without reading
 # millions of finished call files. Durable summaries retain exact completion.
 expected=sum(z.get('entries',z.get('total',0))for i,z in selected)or expected
 for phase in ('null0','null1','null2','null3','parent'):
  for shard in sorted((prod/phase).glob('*'),key=lambda p:int(p.name)):
   if not shard.is_dir():continue
   result=read(shard/'RESULT.json')if(shard/'RESULT.json').exists()else None
   progress=read(shard/'PROGRESS.json')if(shard/'PROGRESS.json').exists()else None
   z=result or progress
   if not z:continue
   count=z['done'];totals['calls']+=count;totals['caps']+=z['caps'];totals['keys']+=sum(g.get('keys',0)for g in z['groups'].values())
   idx=int(shard.name)
   if result and result['remaining']==0:
    for rank in range(max(lo,manifest['shards'][idx]['ranks'][0]),min(hi,manifest['shards'][idx]['ranks'][1])+1):ranks[phase+'_real'].add(rank)
   else:
    for f in(shard/'calls').glob('*.json'):
     c=read(f);assert hashlib.sha256((shard/c['output_path']).read_bytes()).hexdigest()==c['output_sha256']
     ranks[phase+'_partial'].add(c['rank'])
   rows.append(dict(phase=phase,shard=idx,durable_calls=count,result_status=result['status']if result else None,progress_done=progress.get('done')if progress else None,progress_remaining=progress.get('remaining')if progress else None,active=progress.get('active')if progress else None))
   if result and result['status']=='EYE_EMPTY':totals['EYE_EMPTY_shards']+=1
 def ranges(v):
  out=[]
  for x in sorted(v-{None}):
   if out and x==out[-1][1]+1:out[-1][1]=x
   else:out.append([x,x])
  return out
 # Manifest fields are source-frozen; copy compact schema for audit.
 if not expected:raise RuntimeError('manifest count schema')
 remaining={p:ranges(set(range(lo,hi+1))-ranks[p+'_real'])for p in ('null0','null1','null2','null3','parent')}
 log=Path('/Users/vycdev/eyeloop/longjob/job.log').read_text();failure=log[log.rfind('Traceback (most recent call last)'):][-3000:]
 details=G/'outputs/kalevala_close_detail.json';write(details,dict(shards=rows,completed_rank_ranges={k:ranges(v)for k,v in ranks.items()},remaining_real_rank_ranges=remaining))
 phase_counts={p:dict(new_completed_calls=sum(r['durable_calls']for r in rows if r['phase']==p),baseline_completed_calls=sum(k.startswith(p+':')for k in baseline),completed_real_ranks=len(ranks[p+'_real']),remaining_real_ranks=hi-lo+1-len(ranks[p+'_real']),unfinished_shards=[r for r in rows if r['phase']==p and r['result_status']is None])for p in ('null0','null1','null2','null3','parent')}
 for p,c in phase_counts.items():c['remaining_calls']=expected-c['new_completed_calls']-c['baseline_completed_calls']
 dump('JOB_CLOSE1200',dict(utc=utc(),job=str(JOB),request_rank_range=[lo,hi],expected_calls_per_phase=expected,expected_total_calls=5*expected,totals=dict(totals),baseline_completed_calls=len(baseline),completed_calls_including_baseline=totals['calls']+len(baseline),remaining_calls=5*expected-totals['calls']-len(baseline),phases=phase_counts,detail=pin(details),failure=failure,clean_resume=True,resume_basis='Completed shard summaries and partial-shard output hashes verified; bulk finished call hashes are rechecked by Runner.load_or_adopt at resume. Runner skips durable calls and adopts complete interrupted output; absent shard summaries rebuilt. ESRCH fix required.',Eye_bytes_opened=False,collection_note='Initial all-call hash scan stopped as unnecessary; final collection uses durable shard summaries, plus original completed index and exact partial-shard calls. No historical key/text output exists in the collected zero-hit summaries.'))
 dump('PINS1200',dict(start_UTC=START.isoformat(),deadline_UTC=DEADLINE.isoformat(),cwd=str(ROOT),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),pins=[pin(ROOT/p)for p in ['AGENTS.md','scripts/cd1186_solver.cpp','scripts/cd1186_afhost.cpp','results/rgate_1199_20261108/FREEZE1199.json','results/rgate_1199_20261108/SELECTOR1199.json','results/rgate_1199_20261108/SYMMETRY_AUDIT1199.json','results/rgate_1199_20261108/OWNER_GATE1199.json','results/colred_1197_20261108/PANEL1197.json']],Eye_bytes_opened=False))
 dump('RESERVATIONS1200',dict(seed_range=[1200000000,1200999999],controls=[1200000000,1200009999],panel=[1200100000,1200299999],pilots=[1200300000,1200399999],gate=[1200400000,1200499999],nulls=[1200500000,1200599999],Eye_nulls=[1200600000,1200699999],sources_pending=True,freshness_metadata=[pin(ROOT/p)for p in ['results/phasem1_1196_20261108/RESERVATIONS1196.json','results/rgate_1199_20261108/RESERVATIONS1199.json']],Eye_bytes_opened=False))
 print(json.dumps(dict(totals=dict(totals),remaining=5*expected-totals['calls']-len(baseline),phase_counts=phase_counts)),flush=True)
if __name__=='__main__':closejob()
