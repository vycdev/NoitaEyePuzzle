#!/usr/bin/env python3
"""Informed post-seal replay of published indices; no RNG or new selection."""
import collections,datetime,gzip,hashlib,json,math,time
from fractions import Fraction as F
from engine import ROOT,COHORTS,MODES,FIELDS,STRUCT,Compiled,load,count_oracle,sorted_oracle
from fast_oracle import AuditCounts
from historical_compare import BASE,hashfile
mapping={'tc_late_onset|confirm|TB3|none':'121_TB3','tc_late_onset|confirm|TB6|none':'121_TB6','tc_be3_redteam|confirm|TB3|none':'141_TB3','marathon13|screen|Q4|original':'148_Q4','tb3_fresh_shape_marginals|fresh|TB3|none':'166_TB3','O3':'124_O3'}
alias={'early':'F_early','late':'F_late'};groups=load();models={c:Compiled(groups[c]) for c in COHORTS};auditors={c:AuditCounts(groups[c]) for c in COHORTS};counts=collections.Counter();identities=set();differences=ROOT/'generated/historical_replay_differences.jsonl.gz';digest=hashlib.sha256();start=time.monotonic()
def num_equal(a,b):
 if a is None or b is None:return a is b
 def isinf(x):return x in ('inf','Infinity') or isinstance(x,float) and math.isinf(x)
 if isinf(a) or isinf(b):return isinf(a) and isinf(b)
 if isinstance(a,float) or isinstance(b,float):return isinstance(a,float) and isinstance(b,float) and a.hex()==b.hex()
 return F(a)==F(b)
with (BASE/'generated/main.jsonl').open() as src,gzip.open(differences,'wt') as dst:
 def compare(key,field,a,b,number=False):
  equal=num_equal(a,b) if number else a==b
  if not equal:
   counts['differences']+=1;line=json.dumps({'identity':key,'field':field,'independent':a,'historical':b},separators=(',',':'),allow_nan=True)+'\n';dst.write(line);digest.update(line.encode())
  elif number and (type(a)!=type(b) or a!=b):counts['equivalent_representation_differences']+=1
 for line in src:
  y=json.loads(line)
  if 'footer' in y:continue
  mode=y['mode'];cohort=mapping[y['cohort']];rep=y['rep'];key=(mode,cohort,rep)
  if key in identities or mode not in MODES or not 0<=rep<4096:raise ValueError('historical identity')
  identities.add(key);idx=y['indices'];rows=groups[cohort]
  if len(idx)!=128 or any(type(i)!=int or not 0<=i<len(rows) for i in idx):raise ValueError('historical indices')
  if mode!='unstratified_bootstrap':
   if any(rows[i]['language']!='en' for i in idx[:64]) or any(rows[i]['language']!='fi' for i in idx[64:]):raise ValueError('historical stratification')
   if mode=='stratified_subset' and len(set(idx))!=128:raise ValueError('historical subset')
  if mode=='stratified_subset' and cohort=='148_Q4' and set(idx)!=set(range(128)):raise ValueError('historical Q4')
  a=models[cohort].score(idx);b=y['result'];independent=auditors[cohort].check(idx,a['endpoints'])
  if any(a[k]!=independent[k] for k in ('v3','v5')):raise ValueError('frozen count oracle')
  for k in ('v3','v5'):compare(key,k,a[k],b[k]);counts['verdicts_compared']+=1
  for k in ('literal_v3','literal_v5'):compare(key,k,a[k],y[k])
  for field in FIELDS:
   x=a['endpoints'][field];z=b['intervals'][alias.get(field,field)]
   for label,u,v in [('valid',x['valid'],z['n']),('missing',x['missing'],z['missing']),('infinity',x['infinity'],z['infinite']),('lo_rank',x['lo_rank'],z['ranks'][0] if z['ranks'] else 0),('hi_rank',x['hi_rank'],z['ranks'][1] if z['ranks'] else 0),('contains',x['contains'],z['contains'])]:compare(key,field+'.'+label,u,v)
   for i,label in enumerate(('low','high')):
    compare(key,field+'.'+label,x[label],z['endpoints'][i] if z['endpoints'] else None,True);counts['endpoints_compared']+=1
  for field in STRUCT:
   compare(key,'structure.'+field,a['structure_counts'][field],b['structure'][field]);compare(key,'structure_flag.'+field,a['structure_flags'][field],b['flags'][field])
  compare(key,'required',a['structure_floor'],b['required']);compare(key,'zero_doubles',a['doubles']==0,b['flags']['zero_doubles']);compare(key,'unknown_closures',sum(rows[i]['closure_status']=='UNKNOWN' for i in idx),b['unknown_closures']);compare(key,'historical_E8',a['literal']['E8'],b['E8_15_66']['contains']);compare(key,'onset',a['onset_counts'][2],b['onset'])
  if rep<32:
   oracle=sorted_oracle(rows,idx);slow=count_oracle(rows,idx)
   if any((a['endpoints'][k]['low'],a['endpoints'][k]['high'])!=oracle[k] for k in FIELDS) or any(slow[k]!=independent[k] for k in ('flags','valid','hits','doubles','v3','v5')):raise ValueError('historical independent oracle')
   counts['sorted_draws']+=1
  counts['records']+=1
if counts['records']!=73728 or counts['sorted_draws']!=576:raise ValueError('historical grid incomplete')
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'seconds':time.monotonic()-start,'counts':dict(counts),'historical_input_sha256':hashfile(BASE/'generated/main.jsonl'),'difference_stream_sha256_uncompressed':digest.hexdigest(),'scope':'Informed post-seal replay of each published index list through the frozen independent scorer and count oracle. No RNG was invoked and no seed was replaced. This does not repair the primary run index-contract deviation.'}
(ROOT/'HISTORICAL_REPLAY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
