#!/usr/bin/env python3
"""Streaming export, complete integrity/count verification, seal, and renderer."""
import collections,datetime,hashlib,json,math,os,sys,time
from pathlib import Path
from engine import *
from oracle_rng import stream as independent_stream
from fast_oracle import AuditCounts

def canonical(o):return json.dumps(o,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n'
def write_export(path,groups,n,edit=None):
 digest=hashlib.sha256();count=0
 with path.open('w') as f:
  for mode in MODES:
   for cohort in COHORTS:
    rows=groups[cohort];compiled=Compiled(rows)
    for rep,idx in enumerate(selections(rows,mode,cohort,n)):
     result=compiled.score(idx);rec={'mode':mode,'cohort':cohort,'replicate':rep,'indices':idx,'result':result}
     if edit:rec=edit(rec)
     if rec is None:continue
     line=canonical(rec);f.write(line);digest.update(line.encode());count+=1
  f.write(canonical({'footer':{'records':count,'sha256':digest.hexdigest(),'replicates_per_cell':n}}))
 return count

def audit(path,groups,n,full_order_check=True):
 expected={(m,c):iter(independent_stream(groups[c],m,c,n)) for m in MODES for c in COHORTS};prepared={c:AuditCounts(groups[c]) for c in COHORTS};seen=set();digest=hashlib.sha256();footer=None;counts=collections.Counter();audits=0;results=collections.defaultdict(collections.Counter);paired={(m,c):hashlib.sha256() for m in MODES for c in ('121_TB3','121_TB6')}
 with path.open() as f:
  for line in f:
   rec=json.loads(line)
   if 'footer' in rec:
    if footer is not None:raise ValueError('duplicate footer')
    footer=rec['footer'];continue
   if footer is not None:raise ValueError('record after footer')
   digest.update(line.encode());mode=rec['mode'];cohort=rec['cohort'];rep=rec['replicate'];key=(mode,cohort,rep)
   if mode not in MODES or cohort not in COHORTS or not isinstance(rep,int) or not 0<=rep<n or key in seen:raise ValueError('unexpected or duplicate identity')
   seen.add(key);idx=rec['indices'];rows=groups[cohort]
   if len(idx)!=128 or any(type(i)!=int or i<0 or i>=len(rows) for i in idx):raise ValueError('invalid indices')
   wanted=next(expected[mode,cohort]);
   if idx!=wanted:raise ValueError('index contract or ordering')
   if cohort in ('121_TB3','121_TB6'):paired[mode,cohort].update(canonical(idx).encode())
   if mode=='stratified_subset' and cohort=='148_Q4' and set(idx)!=set(range(128)):raise ValueError('Q4 subset')
   actual=rec['result'];ends=actual['endpoints'];check=prepared[cohort].check(idx,ends)
   if actual['structure_counts']!=check['hits'] or actual['doubles']!=check['doubles'] or actual['structure_floor']!=13:raise ValueError('structure or doubles')
   if actual['structure_flags']!={k:v>=13 for k,v in check['hits'].items()}:raise ValueError('structure flags')
   if actual['v3']!=check['v3'] or actual['v5']!=check['v5']:raise ValueError('v3/v5')
   if actual['literal']!=check['literal']:raise ValueError('literal')
   litv3=all(check['flags'][k] for k in FIELDS[2:8]) and actual['literal']['flatness'] and actual['literal']['b'] and all(x>=13 for x in check['hits'].values()) and check['doubles']==0
   histv3=all(check['flags'][k] for k in FIELDS[:7]) and actual['literal']['E8'] and all(x>=13 for x in check['hits'].values()) and check['doubles']==0
   margs=all(check['flags'][k] for k in FIELDS[8:])
   if (actual['literal_v3'],actual['literal_v5'],actual['historical_v3'],actual['historical_v5'])!=(litv3,litv3 and margs,histv3,histv3 and margs):raise ValueError('literal/historical verdict')
   counts_=check['onset']
   if actual['onset_counts']!=counts_:raise ValueError('onset')
   if rep<32:
    oracle=sorted_oracle(rows,idx)
    if any((ends[k]['low'],ends[k]['high'])!=oracle[k] for k in FIELDS):raise ValueError('sorted endpoint')
    slow=count_oracle(rows,idx);rev=count_oracle(rows,idx[::-1]);
    if any(slow[k]!=check[k] for k in ('flags','valid','hits','doubles','v3','v5')) or rev!=slow:raise ValueError('independent count or reversal')
    audits+=1
   cell=results[mode,cohort];cell['n']+=1;cell['v3']+=check['v3'];cell['v5']+=check['v5'];cell['discordant']+=check['v3']!=check['v5']
   for k in FIELDS:cell['fail_'+k]+=not check['flags'][k]
   for k in STRUCT:cell['fail_'+k]+=check['hits'][k]<13
   cell['fail_zero_doubles']+=check['doubles']!=0
   for k in LITERAL:cell['literal_contains_'+k]+=actual['literal'][k]
   for k in ('literal_v3','literal_v5','historical_v3','historical_v5'):cell[k]+=actual[k]
   for j,k in enumerate(('corner','triple','onset')):cell[k+'_distribution_'+str(counts_[j])]+=1
 if footer is None or footer['records']!=18*n or len(seen)!=18*n or footer['replicates_per_cell']!=n or digest.hexdigest()!=footer['sha256']:raise ValueError('missing rows or invalid footer')
 if audits!=18*min(32,n):raise ValueError('incomplete sorted audit')
 for mode in MODES:
  if paired[mode,'121_TB3'].digest()!=paired[mode,'121_TB6'].digest():raise ValueError('121 paired index streams disagree')
 return {'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'records':len(seen),'sorted_endpoint_draws':audits,'paired_streams_match':True,'q4_subset_deterministic':True,'footer_sha256':digest.hexdigest(),'cells':{m+'|'+c:dict(v) for (m,c),v in results.items()}}

def render(validation,path):
 lines=['# Independent saved-population results','', '| Mode | Cohort | n | v3 | v5 | v5-v3 | paired MC SE |','|---|---|---:|---:|---:|---:|---:|']
 for key,c in sorted(validation['cells'].items()):
  m,k=key.split('|');n=c['n'];delta=(c['v5']-c['v3'])/n;se=math.sqrt(max(0,c['discordant']/n-delta*delta)/n)
  lines.append(f"| {m} | {k} | {n} | {c['v3']/n:.6f} | {c['v5']/n:.6f} | {delta:.6f} | {se:.6f} |")
 lines+=['','## Component failures and literal sensitivities','','Counts are out of the cell sample size.']
 for key,c in sorted(validation['cells'].items()):
  failures=', '.join(k[5:]+'='+str(v) for k,v in sorted(c.items()) if k.startswith('fail_'))
  literals=', '.join(k.removeprefix('literal_contains_')+'='+str(v) for k,v in sorted(c.items()) if k.startswith('literal_contains_'))
  lines.append('- '+key+': '+failures+'; sensitivities '+literals)
 lines+=['','## Onset-count distribution','']
 for key,c in sorted(validation['cells'].items()):
  dist=', '.join(k+'='+str(v) for k,v in sorted(c.items()) if '_distribution_' in k)
  lines.append('- '+key+': '+dist)
 path.write_text('\n'.join(lines)+'\n')

def compare_historical(ours,historical,path):
 # Generic field comparator frozen before numerical exposure: no tolerance; report all unequal shared fields and missing paths.
 def flatten(x,p=''):
  if isinstance(x,dict):
   result={}
   for k,v in x.items():result.update(flatten(v,p+'/'+str(k)))
   return result
  if isinstance(x,list):
   result={}
   for i,v in enumerate(x):result.update(flatten(v,p+'/'+str(i)))
   return result
  return {p:x}
 a=flatten(ours);b=flatten(historical);common=a.keys()&b.keys();diff=[{'path':k,'ours':a[k],'historical':b[k]} for k in sorted(common) if a[k]!=b[k]]
 path.write_text(json.dumps({'shared':len(common),'differences':diff,'ours_only':sorted(a.keys()-b.keys()),'historical_only':sorted(b.keys()-a.keys())},indent=2)+'\n')

if __name__=='__main__':
 cmd=sys.argv[1];n=int(sys.argv[2]);groups=load();path=ROOT/'generated'/('pilot.jsonl' if cmd in ('pilot','audit-pilot') else 'main.jsonl')
 if cmd in ('pilot','main'):
  start=time.monotonic();records=write_export(path,groups,n);print(json.dumps({'records':records,'seconds':time.monotonic()-start}),flush=True)
 elif cmd in ('audit-pilot','audit-main'):
  start=time.monotonic();r=audit(path,groups,n);r['seconds']=time.monotonic()-start;(ROOT/('PILOT_VALIDATION.json' if cmd=='audit-pilot' else 'VALIDATION_SEAL.json')).write_text(json.dumps(r,indent=2)+'\n');render(r,ROOT/('PILOT_TABLE.md' if cmd=='audit-pilot' else 'TABLE.md'));print(json.dumps({'records':r['records'],'sorted':r['sorted_endpoint_draws'],'seconds':r['seconds']}),flush=True)
 else:raise ValueError(cmd)
