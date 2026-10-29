#!/usr/bin/env python3
"""Run fixed, fresh, clean-rebuild and pre-comparison seal stages serially."""
import json,re,hashlib,sys
import runner340 as R, summarize340 as S
ORIGINAL=R.ROOT.parent/'NoitaEyePuzzle-lane4/results/class_gated_dose_20261029/generated/screen_packets.jsonl'
FIXED=json.loads((R.P/'PLAN.json').read_text())['fixed'];FRESH=json.loads((R.P/'PLAN.json').read_text())['fresh']
def extraction(dest):
 assert ORIGINAL.stat().st_size==9162732
 with ORIGINAL.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='fcba66d35d963803d4031a27f23f2ba893507bc622a2482c0462ab71c6e0795e'
 dest.mkdir(parents=True,exist_ok=True);out=dest/'packets.jsonl';names={a+x for a in R.ARMS for x in ('','_NULL')};counts={}
 with ORIGINAL.open('rb') as src,out.open('xb') as dst:
  for line in src:
   m=re.match(rb'\{"id":"([A-Z0-9_]+)","trial":([0-9]+)',line[:100])
   if not m:raise ValueError('unrecognized record metadata')
   name=m.group(1).decode();trial=int(m.group(2));counts[name]=counts.get(name,0)+1
   if name in names:
    if trial not in FIXED:raise ValueError('unexpected trial')
    dst.write(line)
 assert all(counts.get(n)==16 for n in names)
 return out

def run(dest,ids,method,stage=None):
 R.clock('start '+dest.name);p=extraction(dest) if method=='extract' else R.export(dest,ids,stage)
 R.clock('export '+dest.name);R.process(p,ids,dest);S.summarize(dest,ids);R.clock('checkpoint '+dest.name)

def clean():
 for name,ids,method,stage in [('fixed_auth',FIXED,'extract',None),('fixed_regen',FIXED,'export','screen'),('fresh',FRESH,'export','fresh340')]:
  old=R.G/name;new=R.G/'clean_rebuild'/name;run(new,ids,method,stage)
  for n in ('packets.jsonl','scores.jsonl','states.json','report.json','summary.json'):
   if (old/n).read_bytes()!=(new/n).read_bytes():raise ValueError('clean rebuild mismatch '+name+'/'+n)
 R.write(R.P/'REBUILD.json',{'status':'PASS','cohorts':['fixed_auth','fixed_regen','fresh'],'compared':['packets.jsonl','scores.jsonl','states.json','report.json','summary.json'],'byte_identical':True})

def seal():
 R.clock('pre-comparison seal');files=[]
 for name in ('fixed_auth','fixed_regen','fresh'):
  for n in ('packets.jsonl','scores.jsonl','states.json','report.json','summary.json'):files.append(R.digest(R.G/name/n))
 R.write(R.P/'RESULT_SEAL.json',{'before_328_comparison':True,'utc':__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),'files':files})
if __name__=='__main__':
 m=sys.argv[1]
 if m=='fixedauth':run(R.G/'fixed_auth',FIXED,'extract')
 elif m=='fixedregen':run(R.G/'fixed_regen',FIXED,'export','screen')
 elif m=='fresh':run(R.G/'fresh',FRESH,'export','fresh340')
 elif m=='clean':clean()
 elif m=='seal':seal()
 else:raise ValueError(m)
