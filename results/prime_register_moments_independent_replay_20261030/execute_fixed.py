#!/usr/bin/env python3
import sys,time,json,hashlib,subprocess,copy
from pathlib import Path
from replay import HERE,CELLS,BOOKS,KFILE,clock,save,normalize,bound
from pipeline_fixed import CEL,BOOK,keyfile,uniform,aggregate,maxima,reports

def compare(a,b,path='$'):
 if type(a)!=type(b):return f'{path}: type'
 if isinstance(a,dict):
  if set(a)!=set(b):return f'{path}: keys'
  for k in sorted(a):
   x=compare(a[k],b[k],path+'.'+str(k))
   if x:return x
 elif isinstance(a,list):
  if len(a)!=len(b):return f'{path}: length'
  for i,(x,y) in enumerate(zip(a,b)):
   z=compare(x,y,path+f'[{i}]')
   if z:return z
 elif a!=b:return f'{path}: {a!r} != {b!r}'
 return None

def rehearsal():
 # Rehash each deliberately altered serialized object, then compare its decoded contents.
 good={'census':{'natural':[0,1], 'histogram':[0,1,2]},'aggregate':{'weight':'1/4','value':'2/3'},'maxima':{'winner':['C83_two']},'report':'S2 = 24.000000\n'}
 faults={'orientation':('census','natural',[1,1]),'K_boundary':('census','histogram',[0,0,3]),'weight':('aggregate','weight','1/3'),'rational':('aggregate','value','3/4'),'maximum_cell':('maxima','winner',['C83_eight']),'prose':(None,'report','S2 = 25.000000\n')};found={}
 for name,(section,key,val) in faults.items():
  bad=copy.deepcopy(good)
  if section is None:bad[key]=val
  else:bad[section][key]=val
  serial=json.dumps(bad,sort_keys=True).encode();h=hashlib.sha256(serial).hexdigest();rebuilt=json.loads(serial);found[name]={'hash':h,'detected':compare(good,rebuilt)};assert found[name]['detected']
 return found

def census(directory):
 directory.mkdir(exist_ok=False); tables={}; source={}
 for b in BOOK:
  now=time.monotonic(); data=normalize(b);bp=directory/f"book{b['book']}.bin";bp.write_bytes(data);A=b['A'];cells=[c for c in CEL if c['A']==A];keyfile(cells,directory/'keys.txt');out=directory/f"{b['book']}.json"
  subprocess.run([str(HERE/'generated/census_fixed'),str(bp),str(directory/'keys.txt'),str(out)],check=True)
  z=json.loads(out.read_text());assert z['pairs']==b['eligible_fork_pairs'] and z['histogram']==b['histogram'],b['book'];table={}
  for c,counts in zip(cells,z['keys']):table[c['id']]={**counts,'uniform':[str(v) for v in uniform(c,b['histogram'])]}
  tables[str(b['book'])]=table;source[str(b['book'])]={'pairs':z['pairs'],'histogram':z['histogram'],'normalized_sha256':hashlib.sha256(data).hexdigest()};print('book',b['book'],'seconds',round(time.monotonic()-now,2),flush=True);clock('book_'+str(b['book'])+'_'+directory.name)
 agg=aggregate(BOOK,tables);menu=maxima(agg);result={'source':source,'tables':tables,'aggregate':agg,'maxima':menu,'report':reports(agg,menu),'bound':bound(BOOK)};save(directory/'result.json',result);return result
if __name__=='__main__':
 if sys.argv[1]=='rehearsal':save(HERE/'FAULT_COMPARISON.json',rehearsal());print('fault comparison PASS');sys.exit()
 if sys.argv[1]=='run':
  clock('census_start');r=census(HERE/'generated/corrected_first');clock('census_checkpoint');p=HERE/'generated/corrected_first/result.json';save(HERE/'SEAL_CORRECTED.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'producer_detail_opened':False});clock('seal_checkpoint')
 elif sys.argv[1]=='rebuild':
  clock('rebuild_start');r=census(HERE/'generated/corrected_rebuild');old=json.loads((HERE/'generated/corrected_first/result.json').read_text());m=compare(old,r);save(HERE/'REBUILD_CORRECTED.json',{'result':'PASS' if not m else 'MISMATCH','first_witness':m,'first_sha256':hashlib.sha256((HERE/'generated/corrected_first/result.json').read_bytes()).hexdigest(),'rebuild_sha256':hashlib.sha256((HERE/'generated/corrected_rebuild/result.json').read_bytes()).hexdigest()});clock('rebuild_checkpoint');print('rebuild',m or 'PASS',flush=True)
