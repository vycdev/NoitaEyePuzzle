#!/usr/bin/env python3
"""Post-seal schema reconciliation only; never generates or changes indices or verdicts."""
import collections,datetime,gzip,hashlib,json,math,sqlite3
from fractions import Fraction as F
from pathlib import Path
from engine import ROOT,FIELDS,STRUCT,load
from historical_compare import key_of
oldkey={'124_O3':'O3'};alias={'early':'F_early','late':'F_late'};groups=load();db=sqlite3.connect(ROOT/'generated/historical_index.sqlite');counts=collections.Counter();bycell=collections.defaultdict(collections.Counter);h=hashlib.sha256();out=ROOT/'generated/semantic_differences.jsonl.gz'
def encode(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=True)
def note(f,key,field,a,b):
 counts['scientific_differences']+=1;bycell[key[:2]]['scientific_differences']+=1
 line=encode({'identity':key,'field':field,'independent':a,'historical':b})+'\n';f.write(line);h.update(line.encode())
def same_number(a,b):
 if a is None or b is None:return a is b
 if a in ('inf','Infinity') or b in ('inf','Infinity') or (isinstance(a,float) and math.isinf(a)) or (isinstance(b,float) and math.isinf(b)):
  return (a in ('inf','Infinity') or (isinstance(a,float) and math.isinf(a))) and (b in ('inf','Infinity') or (isinstance(b,float) and math.isinf(b)))
 if isinstance(a,float) or isinstance(b,float):return isinstance(a,float) and isinstance(b,float) and a.hex()==b.hex()
 return F(a)==F(b)
with (ROOT/'generated/main.jsonl').open() as src,gzip.open(out,'wt') as dst:
 for line in src:
  x=json.loads(line)
  if 'footer' in x:continue
  mode,cohort,rep=key_of(x);key=(mode,cohort,rep);cell=bycell[mode,cohort];counts['records']+=1;cell['records']+=1
  q=db.execute('select data from records where mode=? and cohort=? and rep=?',(mode,oldkey.get(cohort,cohort),rep)).fetchone()
  if q is None:counts['unpaired']+=1;cell['unpaired']+=1;continue
  y=json.loads(q[0]);counts['paired']+=1;cell['paired']+=1
  if x['indices']!=y['indices']:
   counts['indices_different']+=1;cell['indices_different']+=1
   for k in ('v3','v5'):
    if x['result'][k]!=y['result'][k]:cell[k+'_different_on_different_sample']+=1
   if sorted(x['indices'])!=sorted(y['indices']):continue
   counts['same_multiset_different_order']+=1;cell['same_multiset_different_order']+=1
  else:
   counts['indices_equal']+=1;cell['indices_equal']+=1
  a=x['result'];b=y['result'];rows=groups[cohort]
  for k in ('v3','v5'):
   if a[k]!=b[k]:note(dst,key,k,a[k],b[k])
  for k in ('literal_v3','literal_v5'):
   if a[k]!=y[k]:note(dst,key,k,a[k],y[k])
  for field in FIELDS:
   af=a['endpoints'][field];bf=b['intervals'][alias.get(field,field)];counts['endpoint_fields_compared']+=1
   pairs=[('valid',af['valid'],bf['n']),('missing',af['missing'],bf['missing']),('infinity',af['infinity'],bf['infinite']),('lo_rank',af['lo_rank'],bf['ranks'][0] if bf['ranks'] else 0),('hi_rank',af['hi_rank'],bf['ranks'][1] if bf['ranks'] else 0),('contains',af['contains'],bf['contains'])]
   for part,u,v in pairs:
    if u!=v:note(dst,key,field+'.'+part,u,v)
   for j,label in enumerate(('low','high')):
    u=af[label];v=bf['endpoints'][j] if bf['endpoints'] else None;counts['endpoints_compared']+=1
    if not same_number(u,v):note(dst,key,field+'.'+label,u,v)
    elif type(u)!=type(v) or u!=v:counts['equivalent_representation_differences']+=1
  for k in STRUCT:
   if a['structure_counts'][k]!=b['structure'][k]:note(dst,key,'structure.'+k,a['structure_counts'][k],b['structure'][k])
   if a['structure_flags'][k]!=b['flags'][k]:note(dst,key,'structure_flag.'+k,a['structure_flags'][k],b['flags'][k])
  if a['structure_floor']!=b['required']:note(dst,key,'structure_floor',a['structure_floor'],b['required'])
  unknown=sum(rows[i]['closure_status']=='UNKNOWN' for i in x['indices'])
  if unknown!=b['unknown_closures']:note(dst,key,'unknown_closures',unknown,b['unknown_closures'])
  if (a['doubles']==0)!=b['flags']['zero_doubles']:note(dst,key,'zero_doubles',a['doubles']==0,b['flags']['zero_doubles'])
  if a['literal']['E8']!=b['E8_15_66']['contains']:note(dst,key,'E8_15_66',a['literal']['E8'],b['E8_15_66']['contains'])
  if a['onset_counts'][2]!=b['onset']:note(dst,key,'onset',a['onset_counts'][2],b['onset'])
db.close();result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'counts':dict(counts),'by_cell':{m+'|'+c:dict(v) for (m,c),v in sorted(bycell.items())},'difference_stream_sha256_uncompressed':h.hexdigest(),'note':'Post-seal schema mapping of existing sealed outputs only; no seed, sample, scorer, or verdict changed. Fields compared only when the selected index multisets match; differing order remains explicitly counted.'};(ROOT/'SEMANTIC_RECONCILIATION.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result['counts']))
