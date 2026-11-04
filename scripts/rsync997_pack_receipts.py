"""Compact exact output traces and deterministic input recipes, no new searches."""
from rsync997_common import *

def main():
 cases={};groups=[('main','SCREEN997.json','MEMBERS997.json',997100000),('fallback','SCREEN_FB997.json','FALLBACK_FREEZE997.json',997100000),('lower','SCREEN_LOWER997.json','LOWER_FREEZE997.json',997600000)]
 def add(name,group,j,bid,seed,key,nullseed=None):
  inp=G/'inputs'/f'{name}.json';ans=G/'answers'/f'{name}.json';data=read(inp)
  cases[name]=dict(name=name,group=group,proposal=j,book=bid,source_seed=seed,key=key,null_seed=nullseed,input_fields={k:v for k,v in data.items()if k!='ciphertext'},input_sha256=sha(inp),answer_sha256=sha(ans))
 for group,file,freeze,base in groups:
  books=read(R/freeze)['books']
  for row in read(R/file)['rows']:
   j=row['index'];alpha='A'+str((27 if j%2==0 else 30));globalj=32+j if group=='fallback'else j
   for i,p in enumerate(row['plants']):
    name=f'screen_{j:02d}_{i}'if group=='main'else f'fb_screen_{j:02d}_{i}'if group=='fallback'else f'lower_screen_{j:02d}_{i}'
    add(name,group,j,books[alpha][i],base+10*globalj+i,p['key'])
 gen=[('main','PILOT_GENERATED997.json',997200000),('main','GATE_GENERATED997.json',997300000),('fallback','PILOT_FB_GENERATED997.json',997400000),('fallback','GATE_FB_GENERATED997.json',997500000),('lower','PILOT_LOWER_GENERATED997.json',997700000),('lower','GATE_LOWER_B_GENERATED997.json',997830000)]
 for group,file,base in gen:
  d=read(R/file);props={p['name']:p['proposal']for p in d['plan']if p['kind']=='plant'}
  for p in d['plants']:
   name=p['name'];j=props[name];i=int(name.rsplit('_',1)[1]);key=random.Random(base+10000+10*j+i).randrange(564898 if group=='fallback'else 279046)
   add(name,group,j,p['source_book'],base+10*j+i,key,base+20000+10*j+i)
 for row in read(R/'LOWER_ABORTED_GENERATION997.json')['files']:
  if'/answers/'not in row['path']:continue
  name=Path(row['path']).stem;_,_,jj,ii=name.split('_');j,i=int(jj),int(ii);alpha='A'+str(27 if j%2==0 else 30);bid=read(R/'GATE_LOWER_SOURCES997.json')['chosen'][alpha][i];add(name,'lower',j,bid,997800000+10*j+i,random.Random(997810000+10*j+i).randrange(279046),997820000+10*j+i)
 books=read(ROOT/'results/marathon71_996_20261104/SCREEN_SOURCES996.json')['rows']
 for f in['GATE_SOURCES997.json','GATE_FB_SOURCES997.json','GATE_LOWER_SOURCES997.json']:
  d=read(R/f);selected={b for bs in d['chosen'].values()for b in bs};books.extend(row for row in d['rows']if row['book']in selected and'normalized_sha256'in row)
 specs=[];packet=read(G/'EYE_INPUT.json')
 for group,prefixes in[('main',['PILOT','GATE','EYE']),('fallback',['PILOT_FB','GATE_FB','EYE_FB']),('lower',['PILOT_LOWER','GATE_LOWER_B','EYE_LOWER_B'])]:
  records=[]
  for pre in prefixes:
   for call in read(R/f'{pre}_CALLS997.json')['calls']:
    name=call['name'];z=read(G/'outputs'/f'{name}.json');row=dict(name=name,kind=call['kind'],proposal=call['proposal'],output_sha256=sha(G/'outputs'/f'{name}.json'),output=z)
    if z.get('selected_plaintext')is not None:row['selected_plaintext_sha256']=digest(z['selected_plaintext']);row['output']=dict(z);del row['output']['selected_plaintext']
    inp=G/'inputs'/f'{name}.json'
    if call['kind']in['null','eye_parent_null']and inp.exists():
     row['input_sha256']=sha(inp);row['input_fields']={k:v for k,v in read(inp).items()if k!='ciphertext'}
     if call['kind']=='null':row['parent']=name[:-5];row['null_seed']=cases[row['parent']]['null_seed']
     else:row['parent']='EYE_INPUT';row['null_seed']=call['seed']
    records.append(row)
  path=R/f'CENSUS_{group.upper()}997.json';write(path,dict(rows=records));specs.append(dict(path=str(path.relative_to(ROOT)),sha256=sha(path)))
 control=[]
 for row in read(R/'CONTROLS997.json')['rows']:
  name=row['name'];path=G/'outputs'/f'{name}.json'
  if path.exists():control.append(dict(name=name,input_sha256=sha(G/'inputs'/f'{name}.json'),output_sha256=sha(path),output=read(path)))
 write(R/'CENSUS_CONTROLS997.json',dict(rows=control));specs.append(dict(path=str((R/'CENSUS_CONTROLS997.json').relative_to(ROOT)),sha256=sha(R/'CENSUS_CONTROLS997.json')))
 write(R/'RESTORE_SPEC997.json',dict(cases=list(cases.values()),books=books,receipt_shards=specs,framed_packet_compact_json=canon(packet),framed_packet_sha256=PACKET_SHA,command='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/rsync997_restore_artifacts.py --destination results/resync_mask_997_20261104/generated/reconstructed997 --download-missing',meaning='Known-source encryption, deterministic null rebuild and byte restoration only. Never calls a whole-key solver, grades a gate, fits a key or re-applies an Eye law. Original input/output paths are never overwritten. Compiler/cache/log internals are ephemeral; original binary hashes remain in the generated manifest.'))
 print(canon(dict(source_cases=len(cases),census_rows=sum(len(read(ROOT/s['path'])['rows'])for s in specs),shards=[dict(path=s['path'],bytes=(ROOT/s['path']).stat().st_size)for s in specs])))
if __name__=='__main__':stage('stage5_pack_receipts',main)
