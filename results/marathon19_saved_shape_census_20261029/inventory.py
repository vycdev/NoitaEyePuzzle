#!/usr/bin/env python3
import collections,datetime,hashlib,json,pathlib,subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]; OUT=pathlib.Path(__file__).resolve().parent; OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/marathon19_covariant_forgetting_20261029'); STAGES=('confound','screen','calibration','pilot')
def digest(b):return hashlib.sha256(b).hexdigest()
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':digest(b)}
def main():
 clock=datetime.datetime.now(datetime.timezone.utc).isoformat();meta={}
 for n in ['INPUTS.json','GENERATED_MANIFEST.json']+[s.upper()+'_CLOSED_SEAL.json' for s in STAGES]:
  p=OLD/n;b=p.read_bytes();expected=subprocess.check_output(['git','show','7af831e9:results/marathon19_covariant_forgetting_20261029/'+n],cwd=ROOT);assert b==expected,n;meta[n]=pin(p)
 man=json.loads((OLD/'GENERATED_MANIFEST.json').read_text()); pins={pathlib.Path(x['path']).name:x for x in man['files']}; data={}; groups={};ids={}
 for s in STAGES:
  for suffix in ['_jobs.json','_packets.jsonl','_packets.jsonl.IO.json']:
   name=s+suffix;p=OLD/'generated'/name;v=pin(p);assert all(v[k]==pins[name][k] for k in v);data[name]=v
  seal=json.loads((OLD/(s.upper()+'_CLOSED_SEAL.json')).read_text()); packet=next(x for x in seal['files'] if pathlib.Path(x['path']).name==s+'_packets.jsonl');assert all(data[s+'_packets.jsonl'][k]==packet[k] for k in ('bytes','sha256')) and seal['closed_before_aggregation']
  jobs=json.loads((OLD/'generated'/(s+'_jobs.json')).read_text());expected={(x['id'],x['trial'],False) for x in jobs}; assert len(expected)==len(jobs)
  expected|={(x['id']+'_NULL',x['trial'],True) for x in jobs if x.get('make_null')}; observed=set();counts=collections.Counter(); group={}
  with (OLD/'generated'/(s+'_packets.jsonl')).open() as f:
   for line in f:
    x=json.loads(line); key=(x['id'],x['trial'],x['control']);assert key not in observed and x['stage']==s;observed.add(key);counts[(x['id'],x['language'],x['control'])]+=1
    if not x['control']:
     assert x['language']==('en' if x['trial']%9<3 else 'fi'); h=(x['source_hash'],x['base_key_hash']);group.setdefault(x['trial'],h);assert group[x['trial']]==h
  assert observed==expected,(s,len(observed),len(expected));groups[s]=[{'arm':a,'language':l,'control':c,'n':n} for (a,l,c),n in sorted(counts.items())];ids[s]=[list(x) for x in sorted(observed)]
 assert [sum(x['n'] for x in groups[s] if not x['control']) for s in STAGES]==[64,224,128,128]
 obj={'utc':clock,'commit':'7af831e985530325cc1ded6df8e49b833866c684','metadata_git_exact':meta,'input_files':data,'inventory':groups,'identities':ids,'scope':'Identity and metadata only; packet values and H suppressed; key H is machine configuration. Hashes authenticate against versioned manifest and stage seals, not an external signature.'}
 (OUT/'INVENTORY.json').write_text(json.dumps(obj,indent=2)+'\n')
 print('PASS',sum(len(v) for v in ids.values()),'total identities',sum(x['n'] for g in groups.values() for x in g if not x['control']),'originals')
if __name__=='__main__':main()
