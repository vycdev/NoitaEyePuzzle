"""Second report reconstruction, including resampling and Markdown, from rows."""
import json,pathlib,math,collections,statistics
import numpy as np
from independent731 import rebuild
from common701 import *
from runner731 import ARMS

# Written separately from the reporting bootstrap; identical seeded block draws.
def reconstruct_bootstrap(rows,allocation):
 ids=sorted(allocation);b={(r['trial'],r['id']):r for r in rows};strata=collections.defaultdict(list)
 for i,t in enumerate(ids):strata[(allocation[t]['language'],allocation[t]['book'])].append(i)
 rng=np.random.default_rng(731731);draw=np.concatenate([rng.choice(ix,(2000,len(ix)),replace=True) for ix in strata.values()],axis=1)
 out={};events=['joint','corner','Q','E','run13','full_run13'];floors=['passages','extras','closures','noncommuting','triangle_agreements']
 for name in ARMS+[a+'_NULL' for a in ARMS]:
  def vec(func,role=name):return np.asarray([func(b[t,role]) if (t,role) in b else np.nan for t in ids],float)
  data={k:vec(lambda r,k=k:r[k]) for k in ['S2','R','J','M']}
  data.update({k:vec(lambda r,k=k:np.nan if r['cap'] and k in ['joint','corner','E'] else int(r[k])) for k in events})
  data.update({'floor_'+k:vec(lambda r,k=k:np.nan if r['cap'] and k=='closures' else int(r['hits'][k])) for k in floors})
  data.update({'occ_'+str(k):vec(lambda r,k=k:r['occupancy'][k]) for k in range(5)})
  baseline=vec(lambda r:r['J'],'K0_NULL' if name.endswith('_NULL') else 'K0')
  if not name.endswith('_NULL'):
   nj=vec(lambda r:r['J'],name+'_NULL');nr=vec(lambda r:int(r['run13']),name+'_NULL')
  for scope in ('all','en','fi'):
   which=np.asarray([scope=='all' or allocation[t]['language']==scope for t in ids]);indices=draw[:,which[draw[0]]];expected=[t for t in ids if (scope=='all' or allocation[t]['language']==scope) and (not name.endswith('_NULL') or allocation[t]['null'])]
   missing=any((t,name) not in b for t in expected);cap=any(b[t,name]['cap'] for t in expected if (t,name) in b)
   def bounds(x):return [float(v) for v in np.quantile(x,[.025,.975])] if not np.isnan(x).any() else [None,None]
   result={}
   for k,v in data.items():
    z=v[indices];valid=(~np.isnan(z)).sum(axis=1)
    if not np.all(valid>0):result[k]=[None,None];continue
    with np.errstate(all='ignore'):
     result[k]=bounds(np.nanmedian(z,axis=1) if k in ['S2','R','J','M'] else np.nansum(z,axis=1)/valid)
   def pair(x,y,median):
    z=(x-y)[indices]
    if not np.all((~np.isnan(z)).sum(axis=1)>0):return [None,None]
    with np.errstate(all='ignore'):return bounds(np.nanmedian(z,axis=1) if median else np.nanmean(z,axis=1))
   result['paired_delta_J']=pair(data['J'],baseline,True)
   if not name.endswith('_NULL'):result['J_vs_own_null']=pair(data['J'],nj,True);result['run_vs_own_null']=pair(data['run13'],nr,False)
   if not name.endswith('_NULL') and any((t,name+'_NULL') not in b for t in expected if allocation[t]['null']):result['J_vs_own_null']=[None,None];result['run_vs_own_null']=[None,None]
   if missing:result={k:[None,None] for k in result}
   elif cap:
    for k in ['joint','corner','E','floor_closures']:result[k]=[None,None]
   out.setdefault(scope,{})[name]=result
 return {'seed':731731,'resamples':2000,'method':'language/book-stratified whole blocks; same sampled IDs across all arms and null roles; equal-weight block occupancies','intervals':out}

def md(z):
 lines=['|Scope|Arm|Complete / allocated|Median S2|Median J|Paired ΔJ|Difference of medians|Compatible|Joint|Corner|Q|E|Run13|Full run13|','|---|---|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|']
 for scope,arms in z.items():
  for arm,r in arms.items():
   cols=[scope,arm,str(r['completed'])+'/'+str(r['allocated']),r['median_S2'],r['median_J'],r['paired_delta_J'],r['difference_of_medians_J'],r['compatible']]+[r[f]['count'] for f in ('joint','corner','Q','E','run13','full_run13')]
   lines.append('|'+ '|'.join(str(v) for v in cols)+'|')
 return '\n'.join(lines)+'\n'

def run(stage):
 clock(stage+'_independent_report_before');g=G/stage;alloc={int(k):v for k,v in load(g/'allocation.json').items()};rs=list(rows(g/'rows.jsonl'))
 # Book IDs are verified against every actual packet's declared public book.
 expected_books={0:'1400',1:'1342',2:'5186',3:'11940',4:'13691',5:'13920',6:'36190',7:'7000',8:'45046'}
 seen={}
 for r in rs:
  t=r['trial'];assert str(r['book']['id'])==expected_books[t%9];assert r['language']==alloc[t]['language'] and r['book_id']==t%9
  seen.setdefault(t,r['source_hash']);assert seen[t]==r['source_hash']
 z=rebuild(rs,alloc,ARMS);saved=load(D/(stage.upper()+'_SUMMARY.json'));assert z==saved
 # JSON sort order differs from the renderer's declared order; reconstruct with explicit scope/arm order.
 assert md(z)==(D/(stage.upper()+'_TABLE.md')).read_text()
 boot=reconstruct_bootstrap(rs,alloc);assert boot==load(D/(stage.upper()+'_BOOTSTRAP.json'))
 # Before/after cap repair: all original values are byte-for-byte equal, modulo newly recorded bounds.
 old=load(G/'pre_cap_repair'/(stage.upper()+'_SUMMARY.json'))
 for scope in z:
  for arm,r in z[scope].items():
   x=dict(r);x.pop('floor_bounds');x.pop('own_null_allocated');x.pop('own_null_missing');x.pop('own_null_event_difference_bounds')
   for e in ['joint','corner','Q','E','run13','full_run13']:x[e]=dict(x[e]);x[e].pop('unknown')
   assert x==old[scope][arm]
 assert boot==load(G/'pre_cap_repair'/(stage.upper()+'_BOOTSTRAP.json'))
 clock(stage+'_independent_report_checkpoint');return dict(scope=stage,rows=len(rs),book_mapping='all rows verified',numerical_json='exact',markdown='exact bytes',bootstrap='exact all fields, 2000 resamples',pre_repair_equivalent=True)
if __name__=='__main__':save('REPORT_AUDIT.json',dict(status='PASS',reports=[run('pilot'),run('main')]))
