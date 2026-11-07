"""Frozen ciphertext-only beam development power, seal before grade."""
from cb1183_filter import *
def run_beam(packet,tag,cap=1200,maxout=1024):
 ip=G/f'inputs/{tag}.beam.json';op=G/f'outputs/{tag}.beam.json'
 if not op.exists():
  write(ip,dict(ct=packet['ct'],seed=packet['seed'],maxout=maxout))
  mon=child(['scripts/cb1183_beam.py',ip,op],cap,tag+'_beam');assert mon['reason']=='EXIT',(tag,mon)
 return read(op)
def pipeline(ct,entries,tag,boundary,limit=256):
 entries=entries[:limit];fs=toff_filter(ct,[dict(id=e['id'],crib=crib(e,12))for e in entries],tag)
 rows=[];first=None
 for i,(e,f)in enumerate(zip(entries,fs)):
  r=dict(rank=i+1,id=e['id'],filter=f)
  if f['status']=='UNSAT':r.update(status='UNSAT',source='PREFILTER1172')
  elif remaining(boundary)<610:r.update(status='UNRUN',source='TIME_LIMIT_BEFORE_FULL600')
  else:
   out=call('TOFFOLI19',ct,crib(e,12),f'{tag}_{i:04d}',600)
   r.update(status=out['status'],source='C12',output=pin(G/f'outputs/{tag}_{i:04d}.json'))
   if out['status']=='SAT' and first is None:first=dict(rank=i+1,output=pin(G/f'outputs/{tag}_{i:04d}.json'))
  rows.append(r)
  write(G/f'outputs/{tag}.rows.json',rows)
  if first:break
 return dict(rows=rows,counts=dict(collections.Counter(r['status']for r in rows)),first=first,requested=limit,unprocessed_after_first=limit-len(rows)if first else 0)
def grade(seed,beam,run):
 a=read(G/f'answers/plant_{seed}.json');true=[''.join(ABC[x]for x in row[:12])for row in a['plaintext']]
 raw=beam['raw_beam'];rank=next((i+1 for i,e in enumerate(raw)if e['prefixes']==true),None)
 accuracy=[]
 for x in beam['trace']:
  n=x['cell']+1;accuracy.append(dict(cells=n,correct=sum(u==v for t,s in zip(x['top1']or[],true)for u,v in zip(t,s[:n])),total=9*n))
 result=dict(seed=seed,true_beam_rank=rank,rank_bound=None if rank else f'NOT_IN_FINAL_{len(raw)}',per_cell_top1=accuracy,top1_correct12=accuracy[-1]['correct']if accuracy else 0,total12=108,beam_seal=pin(G/f'outputs/dev_{seed}.beam.json'),pipeline=run,success=False)
 if run['first']:
  out=read(ROOT/run['first']['output']['path']);correct=sum(x==y for p,q in zip(out['plaintext'],a['plaintext'])for x,y in zip(p,q));N=sum(map(len,a['plaintext']))
  assert out['independent_reencryption'];result.update(correct=correct,total=N,success=correct>=math.ceil(.98*N),exact_reencryption=True,residual_equivalence='all residuals jointly certified by legal returned key and exact full re-encryption')
 return result

def main():
 clock('stage2_before')
 mon=child(['scripts/cb1183_beam.py','train'],120,'train');assert mon['reason']=='EXIT'
 from cb1183_beam import authored_bank
 write(G/'menu/authored.json',authored_bank())
 write(R/'BEAM_FREEZE1183.json',dict(model=pin(R/'MODEL1183.json'),code=[pin(ROOT/f'scripts/cb1183_{x}.py')for x in ('beam','sources','plants','stage2')],width=4096,K=256,dev_seeds=[1183100000,1183100001],null_seeds=[1183150000,1183150001],power_rule='At least1of2 fresh dev plants >=98% correct, residual equivalent and exact re-encryption; both matched null pipelines UNSAT. No truth insertion. First ranked SAT is selected. Any CAPPED or UNRUN blocks required null UNSAT.',caps=dict(beam_child=1200,toff_inner=590,toff_outer=600),stage2_boundary_seconds=6600,gate_rule='Only POWERED allows stage3. No gate credit from dev plants.',source_law=pin(ROOT/'scripts/cb1183_sources.py')))
 checkpoint('stage2 beam model and development protocol frozen before fresh plants')
 generated=[]
 for i,seed in enumerate([1183100000,1183100001]):
  ns=1183150000+i;mon=child(['scripts/cb1183_plants.py',seed,ns],120,f'plant_{seed}');assert mon['reason']=='EXIT';generated.append((seed,ns))
 runs=[]
 # Ciphertext-only solver inputs; answer files are not read until all outputs sealed.
 for seed,ns in generated:
  x=read(G/f'inputs/plant_{seed}.json');beam=run_beam(x,f'dev_{seed}')
  run=pipeline(x['ct'],beam['entries'],f'dev_{seed}',6600)
  nu=read(G/f'inputs/null_{ns}.json');nb=run_beam(nu,f'devnull_{ns}')
  nr=pipeline(nu['ct'],nb['entries'],f'devnull_{ns}',6600)
  runs.append(dict(seed=seed,null_seed=ns,beam=pin(G/f'outputs/dev_{seed}.beam.json'),plant=run,null=nr))
 write(R/'DEV_SEALS1183.json',dict(rows=runs,utc=dt.datetime.now(dt.timezone.utc).isoformat(),answers_revealed=False))
 checkpoint('stage2 development beam and consumer outputs sealed before grading')
 graded=[]
 for row in runs:
  seed=row['seed'];g=grade(seed,read(ROOT/row['beam']['path']),row['plant']);g['null_counts']=row['null']['counts'];g['null_all_unsat']=len(row['null']['rows'])==256 and all(x['status']=='UNSAT'for x in row['null']['rows']);graded.append(g)
 powered=sum(g['success']for g in graded)>=1 and all(g['null_all_unsat']for g in graded)
 write(R/'POWER1183.json',dict(status='POWERED'if powered else'BEAM_UNPOWERED',rows=graded,planted_successes=sum(g['success']for g in graded),gate='ELIGIBLE'if powered else'SKIPPED_BEAM_UNPOWERED',no_new_gate_credit=True))
 clock('stage2_complete');checkpoint('stage2 fresh beam ranks and decoder power graded')
if __name__=='__main__':main()
