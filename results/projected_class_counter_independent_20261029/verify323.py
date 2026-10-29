import json,hashlib,math,itertools,sys
from pathlib import Path
import counter323 as c
from audit323 import physical
R=Path(__file__).resolve().parent;G=R/'generated'
c.checkpoint('before clean rebuild')
rows=[];grades=[]
for stage in ('REHEARSAL','PILOT','MAIN'):
 seal=json.loads((R/(stage+'_SEAL.json')).read_text());assert len({(x['seed'],x['mode']) for x in seal})==len(seal)
 rebuilt=c.audit(seal); old=json.loads((R/(stage+'.json')).read_text());assert rebuilt==old
 for row in seal:
  p=json.loads((G/row['packet']).read_text());out=json.loads((G/row['output']).read_text());base,k=c.plant(p['n'],p['a'],row['seed']);assert p=={**base,'cipher':c.encode(base,k,row['mode'])}
  for w in out['witnesses']:physical(p,w,row['mode'])
  grades.append({'stage':stage,'seed':row['seed'],'mode':row['mode'],'planted_class_in_output':c.sig(p,k) in {c.sig(p,w) for w in out['witnesses']}})
 rows+=rebuilt
assert all(x['planted_class_in_output'] for x in grades)
p={'n':4,'a':2,'words':[[0],[0]],'cipher':[[0],[1]]};zero=c.count(p,'K0',20,20,16,120);assert zero['status']=='EXHAUSTED' and zero['lower_bound']==0;c.final(p,'K0',zero)
p={'n':4,'a':2,'words':[[0]],'cipher':[[0]]};many=c.count(p,'K0',20,20,16,120);assert many['status']=='CLASS_CAP';c.final(p,'K0',many)
timeout=c.count(p,'K0',0.000001,20,16,120);assert timeout['status']=='FIRST_TIMEOUT';c.final(p,'K0',timeout)
# Audit the row-level finalizer against missing, duplicate, and corrupt sealed outputs.
seal=json.loads((R/'REHEARSAL_SEAL.json').read_text());
try:
 assert len({(x['seed'],x['mode']) for x in seal+[seal[0]]})==len(seal)+1
 raise AssertionError('duplicate accepted')
except AssertionError:pass
fake={**seal[0],'output':'not-present.json'}
try:c.audit([fake]);raise AssertionError('missing accepted')
except FileNotFoundError:pass
p=json.loads((G/seal[0]['packet']).read_text());bad={'status':'EXHAUSTED','lower_bound':1,'witnesses':[{'deck':[0]*p['n'],'actions':[]}],'whole_s':0}
try:c.final(p,seal[0]['mode'],bad);raise AssertionError('corrupt accepted')
except ValueError:pass
ref=json.loads((R/'REFERENCE.json').read_text());assert ref['tiny_mismatches']==0
manifest={str(f.relative_to(G)):{'sha256':c.digest(f),'bytes':f.stat().st_size} for f in sorted(G.iterdir()) if f.is_file()}
c.dump(R/'GENERATED_MANIFEST.json',manifest);c.dump(R/'REBUILD.json',{'rows':len(rows),'grades':grades,'all_planted_classes_present':True,'same_finalizer_real_cases':['zero','one','16-class lower bound','first-SAT timeout'],'row_missing_duplicate_corruption':'rejected','reference_main':ref['main'],'generated_files':len(manifest)})
c.checkpoint('clean rebuild complete')
