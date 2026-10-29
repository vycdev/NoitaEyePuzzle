import json,collections,sys,time,math
from fractions import Fraction as F
from pathlib import Path
root=Path('results/cohort_v5_stability_20261029');G=root/'generated'
target={'flatness':F(159644,1027),'b':F(8096,73),'bc':F('92.26900584795321'),'T_b':F('7116.508650519031'),'T_bc':F('6863.093117408906'),'EW_b':.08782557042401293,'S2':F(66),'E8':F('.227'),'F_early':F('.06060606060606061'),'F_late':F('.5151515151515151'),'slope':.010473108393564188,'ratio':F('.4958886780518659')}
floors=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements')
cohorts=collections.defaultdict(list)
for r in map(json.loads,(G/'rows.jsonl').open()):cohorts[r['cohort']].append(r)
for name,rs in cohorts.items():
 rs.sort(key=lambda r:r['trial'])
 for r in rs:
  vals={}
  for k in target:
   if k=='S2':v=F(r[k])
   elif k=='slope':v=r['marginals'][2]
   elif k=='EW_b':v=r[k]
   else:
    v=r['rational'][k];v=math.inf if v=='inf' else None if v is None else F(*v)
   vals[k]=v
  r['_v']=vals
n=aud=0;t=time.monotonic();pairs={}
with (G/(sys.argv[1]+'.jsonl')).open() as f:
 for line in f:
  q=json.loads(line);rs=cohorts[q['cohort']];ix=q['indices'];assert len(ix)==128 and all(type(i)==int and 0<=i<len(rs) for i in ix)
  sample=[rs[i] for i in ix];p={}
  for k,ref in target.items():
   v=[r['_v'][k] for r in sample if r['_v'][k] is not None];N=len(v);lo=(N+39)//40;hi=(39*N+39)//40
   p[k]=bool(N and sum(x<ref for x in v)<hi and sum(x>ref for x in v)<=N-lo)
   if q['rep']<32:
    v.sort();rec=q['result']['intervals'][k];assert rec['n']==N and rec['missing']==128-N and rec['contains']==p[k]
    enc=lambda x:str(x) if isinstance(x,F) else x
    assert rec['endpoints']==([enc(v[lo-1]),enc(v[hi-1])] if N else None)
  for k in floors:p[k]=sum(r['hits'][k] is True and not(k=='closures' and r['closure_status']=='UNKNOWN') for r in sample)>=13
  p['zero_doubles']=all(r['doubles']==0 for r in sample)
  assert p==q['result']['flags']
  v3=all(p[k] for k in ('flatness','b','bc','T_b','T_bc','EW_b','S2','E8',*floors,'zero_doubles'));v5=v3 and all(p[k] for k in ('F_early','F_late','slope','ratio'))
  assert (v3,v5)==(q['result']['v3'],q['result']['v5'])
  if q['mode'].startswith('stratified'):assert collections.Counter(r['language'] for r in sample)=={'en':64,'fi':64}
  if q['mode']=='stratified_subset':assert len(set(ix))==128
  if q['cohort'].startswith('tc_late_onset|confirm|TB'):
   key=(q['mode'],q['rep']);sig=[rs[i]['trial'] for i in ix]
   if key in pairs:assert pairs.pop(key)==sig
   else:pairs[key]=sig
  n+=1;aud+=q['rep']<32
assert not pairs
print(json.dumps({'rows':n,'endpoint_recounts':aud,'seconds':time.monotonic()-t,'paired_mapping':'PASS','verdicts':'PASS'},indent=2))
