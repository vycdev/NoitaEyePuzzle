print('bootstrap_vector_audit_started',flush=True)
from common750 import *
import numpy as np
import analysis750 as A

def main():
 clock('bootstrap_vector_audit_before');dest=G/'bootstrap_vector_empty_rebuild';dest.mkdir(exist_ok=False)
 save('BOOTSTRAP_VECTOR_EXPECTED.json',dict(status='EXPECTED_FIRST',fixture_values=[0,1],fixed_plan=[[0,0],[1,1],[0,1]],medians=[0,1,.5],means=[0,1,.5],draws_per_call=2000,seed=750090000))
 arr=np.array([0.,1.]);ix=np.array([[0,0],[1,1],[0,1]]);assert np.median(arr[ix],axis=1).tolist()==[0.,1.,.5] and np.mean(arr[ix],axis=1).tolist()==[0.,1.,.5]
 left=(dest/'original_vectors.jsonl').open('w');right=(dest/'rebuilt_vectors.jsonl').open('w');calls=0;scopes={};scope=''
 def draws(values,tags,median):
  a=np.array(values,float);rng=np.random.default_rng(750090000);strata={}
  for i,t in enumerate(tags):strata.setdefault(tuple(t),[]).append(i)
  plan=np.concatenate([rng.choice(g,(2000,len(g)),replace=True) for g in strata.values()],axis=1)
  vector=np.nanmedian(a[plan],axis=1) if median else np.nanmean(a[plan],axis=1)
  return a,plan,vector
 def traced(values,tags,median=True):
  nonlocal calls
  a,pa,ya=draws(values,tags,median)
  # Rebuild from a serialized block vector and fresh RNG in empty storage.
  aa=np.frombuffer(a.tobytes(),dtype=np.float64).copy();tt=json.loads(json.dumps(tags));b,pb,yb=draws(aa,tt,median)
  assert np.array_equal(pa,pb) and np.array_equal(ya,yb,equal_nan=True)
  def digest(z):return hashlib.sha256(np.ascontiguousarray(z).tobytes()).hexdigest()
  qa=dict(median=float(np.nanmedian(a)),whole_block95=[float(x) for x in np.quantile(ya,[.025,.975])]);qb=dict(median=float(np.nanmedian(b)),whole_block95=[float(x) for x in np.quantile(yb,[.025,.975])]);assert qa==qb
  for f,p,v,out in ((left,pa,ya,qa),(right,pb,yb,qb)):
   f.write(json.dumps(dict(call=calls,scope=scope,n_blocks=len(a),draws=2000,reducer='median' if median else 'mean',input_sha256=digest(a),tags_sha256=objsha(tags),plan_sha256=digest(p),draw_vector_sha256=digest(v),statistics=out),sort_keys=True,separators=(',',':'))+'\n')
  calls+=1;scopes[scope]=scopes.get(scope,0)+1
  return qa
 A.boot=traced
 for stage,name in [('screen','SCREEN_TABLES'),('pilot','PILOT_TABLES'),('main','MAIN_TABLES'),('frame_report','FRAME_REPORT_TABLES')]:
  scope=stage;clock(stage+'_bootstrap_vectors_before');table=load(P/(name+'.json'));rows=[]
  for r in stream(G/stage/'rows.jsonl'):
   rows.append({k:v for k,v in r.items() if k not in ('sites','producer_hash','plan_hash')})
  groups=A.summary(rows);excess=A.transfer_excess(rows)
  for group in groups.values():group.get('intervals',{}).pop('runs13',None)
  assert json.loads(json.dumps(groups))==table['groups'];assert json.loads(json.dumps(excess))==table['transfer_excess_vs_R0']
  # All language-specific paired excesses, including late descriptive tables.
  published=load(P/'TRANSFER_EXCESS_BY_LANGUAGE.json')['stages'][stage]
  for lang in ('all','en','fi'):
   z=excess if lang=='all' else A.transfer_excess([r for r in rows if r['language']==lang]);assert json.loads(json.dumps(z))==published[lang]
  clock(stage+'_bootstrap_vectors_checkpoint')
 # Stage0/position statistical tables use the same block-vector reducer.
 for filename,rowfile in [('RETENTION.json','retention_rows.jsonl'),('RETENTION_POSITIONS.json','retention_position_rows.jsonl')]:
  scope=filename;tab=load(P/filename);rows=list(stream(G/rowfile));by={m:sorted([r for r in rows if r['machine']==m],key=lambda r:r['trial']) for m in MACHINES}
  for m,v in by.items():
   tags=[(r['language'],r['book']) for r in v]
   for field,expected in tab['groups'][m].items():
    if field=='paired_strict_vs_K0':vals=[r['strict']-k['strict'] for r,k in zip(v,by['K0'])]
    elif field=='paired_J_vs_K0':vals=[r['J']-k['J'] for r,k in zip(v,by['K0'])]
    else:vals=[r[field] for r in v]
    assert traced(vals,tags)==expected
 left.close();right.close();assert sha(dest/'original_vectors.jsonl')==sha(dest/'rebuilt_vectors.jsonl')
 save('BOOTSTRAP_VECTOR_AUDIT.json',dict(status='PASS',calls=calls,draws_per_call=2000,all_individual_resample_statistics_bit_equal=True,all_sampling_plans_equal=True,all_published_statistics_equal=True,canonical_JSONL_trace_equal=True,original=pin(dest/'original_vectors.jsonl'),rebuilt=pin(dest/'rebuilt_vectors.jsonl'),scopes=scopes,seed=750090000,unit='whole block within language/book strata',empty_directory=str(dest.relative_to(ROOT))))
 clock('bootstrap_vector_audit_checkpoint')
if __name__=='__main__':main()
