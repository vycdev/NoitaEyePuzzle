#!/usr/bin/env python3
"""Frozen exhaustive keyed historical comparison, performed only after two seals."""
import collections,gzip,hashlib,json,os,sqlite3
from pathlib import Path
from engine import ROOT
BASE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/cohort_v5_stability_20261029')
WRAPPERS={'result','results','aggregate','score','summary'}
ALIASES={'rep':'replicate','iteration':'replicate','sample':'indices','selected_indices':'indices','idx':'indices'}
def flatten(obj,path=()):
 out={}
 if isinstance(obj,dict):
  for key,v in obj.items():
   key=ALIASES.get(key,key)
   if key in WRAPPERS and isinstance(v,dict):out.update(flatten(v,path))
   else:out.update(flatten(v,path+(str(key),)))
 elif isinstance(obj,list):
  for i,v in enumerate(obj):out.update(flatten(v,path+(str(i),)))
  if not obj:out[path]=[]
 else:out[path]=obj
 return out
def locate(obj,names):
 if not isinstance(obj,dict):return None
 for name in names:
  if name in obj:return obj[name]
 for v in obj.values():
  if isinstance(v,dict):
   found=locate(v,names)
   if found is not None:return found
 return None
def normalize_cohort(x):
 text=str(x).lower();compact=''.join(c for c in text if c.isalnum())
 for prefix,arm in [('121','tb3'),('121','tb6'),('141','tb3'),('148','q4'),('166','tb3'),('124','o3')]:
  if prefix in compact and arm in compact:return prefix+'_'+arm.upper()
 if 'tclateonset' in compact and 'tb3' in compact:return '121_TB3'
 if 'tclateonset' in compact and 'tb6' in compact:return '121_TB6'
 if 'tcbe3redteam' in compact and 'tb3' in compact:return '141_TB3'
 if 'tb3freshshapemarginals' in compact:return '166_TB3'
 if 'marathon13' in compact and 'q4' in compact:return '148_Q4'
 return str(x)
def key_of(x):
 mode=locate(x,['mode']);cohort=locate(x,['cohort']);rep=locate(x,['replicate','rep','iteration'])
 if mode is None or cohort is None or rep is None:return None
 return str(mode),normalize_cohort(cohort),int(rep)
def hashfile(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def compare(ours=ROOT/'generated/main.jsonl',old=BASE/'generated/main.jsonl'):
 if not (ROOT/'OUTPUT_SEAL.json').exists() or not (ROOT/'VALIDATION_SEAL.json').exists():raise ValueError('independent output and validation seals required')
 dbpath=ROOT/'generated/historical_index.sqlite';dbpath.unlink(missing_ok=True);db=sqlite3.connect(dbpath);db.execute('create table records (mode text, cohort text, rep integer, data text, primary key(mode,cohort,rep)) without rowid');counts=collections.Counter()
 with old.open() as f:
  for line in f:
   obj=json.loads(line)
   if 'footer' in obj:continue
   key=key_of(obj)
   if key is None:counts['historical_unindexed']+=1;continue
   try:db.execute('insert into records values (?,?,?,?)',(*key,line))
   except sqlite3.IntegrityError:counts['historical_duplicate']+=1
 db.commit();diffpath=ROOT/'generated/historical_differences.jsonl.gz';digest=hashlib.sha256()
 def emit(dst,row):
  line=json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n';dst.write(line);digest.update(line.encode())
 with ours.open() as f,gzip.open(diffpath,'wt',encoding='utf8') as dst:
  for line in f:
   x=json.loads(line)
   if 'footer' in x:continue
   key=key_of(x);counts['independent_records']+=1
   yrow=db.execute('select data from records where mode=? and cohort=? and rep=?',key).fetchone()
   if yrow is None:counts['missing_historical_record']+=1;emit(dst,{'identity':key,'kind':'missing_historical_record'});continue
   counts['paired_records']+=1;y=json.loads(yrow[0]);u=flatten(x);v=flatten(y)
   for semantic,aliases in [('indices',['indices','selected_indices','idx','sample']),('v3',['v3']),('v5',['v5'])]:
    a=locate(x,aliases);b=locate(y,aliases)
    if a is None or b is None:counts[semantic+'_unavailable']+=1
    elif a==b:counts[semantic+'_equal']+=1
    else:counts[semantic+'_different']+=1
   for path in sorted(u.keys()|v.keys()):
    if path not in u:kind='historical_only';a=None;b=v[path]
    elif path not in v:kind='independent_only';a=u[path];b=None
    elif u[path]!=v[path] or type(u[path]) is not type(v[path]):kind='different';a=u[path];b=v[path]
    else:continue
    counts[kind]+=1;emit(dst,{'identity':key,'path':'/'.join(path),'kind':kind,'ours':a,'historical':b})
 db.close()
 result={'counts':dict(counts),'historical_main_sha256':hashfile(old),'difference_stream_sha256_uncompressed':digest.hexdigest(),'difference_file':str(diffpath),'difference_file_sha256':hashfile(diffpath),'note':'Exact keyed comparison; all missing paths and representation differences are recorded. Schema mismatches remain unverified, not silently treated as equal.'}
 (ROOT/'HISTORICAL_COMPARISON.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':compare()
