import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,pathlib,collections,statistics,random,hashlib
from run593 import G,D,clock,generate,process,rank,save,finalizer

def ci(values):
 values=sorted(values);return [values[int(.025*(len(values)-1))],values[int(.975*(len(values)-1))]]
def stats(x):return {'n':len(x),'min':min(x),'median':statistics.median(x),'mean':statistics.mean(x),'max':max(x),'values':x}
def bootstrap(pairs,fn):
 rng=random.Random(59320261030);z=[]
 for _ in range(10000):
  sample=[pairs[rng.randrange(len(pairs))] for _ in pairs];x=fn(sample)
  if x is not None:z.append(x)
 return ci(z) if z else None
def ratio(rows,arm,metric,pooled):
 selected=[p[arm] for p in rows];good=[(r['F'][metric],r['A'][metric]) for r in selected if r['A'][metric]]
 if not good:return None
 return sum(a for a,b in good)/sum(b for a,b in good) if pooled else statistics.mean(a/b for a,b in good)
def replay():
 clock('rebuild_before');original=[json.loads(x) for x in (G/'main'/'packets.jsonl').read_text().splitlines()];seen=set(); trials=[]
 for q in original[::2]:
  book=(q['book']['language'],q['book']['id'])
  if book not in seen:seen.add(book);trials.append(q['trial'])
 assert len(seen)==9
 dest=G/'rebuild';generate('main',593100000,len(trials),dest,trials);rows,chars=process(dest);new=[json.loads(x) for x in (dest/'packets.jsonl').read_text().splitlines()];lookup={(q['id'],q['trial']):q for q in original}
 oldrows=json.loads((G/'main'/'rows.json').read_text());oldprov=json.loads((G/'main'/'provenance.json').read_text());newprov=json.loads((dest/'provenance.json').read_text());ix={(q['id'],q['trial']):i for i,q in enumerate(original)}
 for q,r,p in zip(new,rows,newprov):
  k=(q['id'],q['trial']);assert q==lookup[k] and r==oldrows[ix[k]] and p==oldprov[ix[k]]
 save('REPLAY.json',{'status':'PASS','pairs':len(trials),'books':sorted([list(x) for x in seen]),'languages':['en','fi'],'characters':chars,'packet_edges_classifications_measurements':'canonical JSON equal','oracle':'all regenerated carriers'});clock('rebuild_checkpoint')
def summarize():
 clock('summary_before');rows=json.loads((D/'MAIN_ROWS.json').read_text());pairs=list(zip(rows[::2],rows[1::2]));assert all(a['trial']==b['trial'] and a['language']==b['language'] and a['book']==b['book'] for a,b in pairs)
 result={'verdict':finalizer(True,True,rows),'cohorts':{},'retention':{},'paired':{}}
 for lang in ('all','en','fi'):
  ps=[p for p in pairs if lang=='all' or p[0]['language']==lang];delta=[b['F']['component']-a['F']['component'] for a,b in ps]; result['paired'][lang]={'differences':stats(delta),'exact_rank':rank(delta),'mean_difference_bootstrap_95':bootstrap(ps,lambda s:statistics.mean(b['F']['component']-a['F']['component'] for a,b in s))}
  for i,arm in enumerate(('DICE24','K0')):
   result['cohorts'][lang+'_'+arm]={k:stats([p[i][k]['component'] for p in ps]) for k in ('A','B','F')}
 for arm,name,metrics in [(0,'DICE24',['cross','guaranteed','local_equal']),(1,'K0',['guaranteed','local_equal'])]:
  for metric in metrics:
   entry={'A':sum(p[arm]['A'][metric] for p in pairs),'B':sum(p[arm]['B'][metric] for p in pairs),'F':sum(p[arm]['F'][metric] for p in pairs),'empty_denominators':sum(p[arm]['A'][metric]==0 for p in pairs)}
   for pooled in (True,False):
    key='pooled_ratio' if pooled else 'mean_group_ratio';entry[key]=ratio(pairs,arm,metric,pooled);entry[key+'_bootstrap_95']=bootstrap(pairs,lambda ps:ratio(ps,arm,metric,pooled))
   result['retention'][name+'_'+metric]=entry
 result['paired_guarantee_retention_difference']={'mean':statistics.mean(b['F']['guaranteed']/b['A']['guaranteed']-a['F']['guaranteed']/a['A']['guaranteed'] for a,b in pairs if a['A']['guaranteed'] and b['A']['guaranteed']),'bootstrap_95':bootstrap(pairs,lambda ps:statistics.mean(b['F']['guaranteed']/b['A']['guaranteed']-a['F']['guaranteed']/a['A']['guaranteed'] for a,b in ps if a['A']['guaranteed'] and b['A']['guaranteed']) if any(a['A']['guaranteed'] and b['A']['guaranteed'] for a,b in ps) else None)}
 save('SUMMARY.json',result);clock('summary_checkpoint')
if __name__=='__main__':replay();summarize()
