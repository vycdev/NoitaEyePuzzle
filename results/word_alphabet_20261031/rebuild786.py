print('786_REBUILD_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
import reduce786 as V

def run():
 clock('validation_rebuild_before',delivery=True);empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);checks=[];label=read(D/'FINAL_LABEL.json')['label']
 for stage in ['pilot','main']:
  rs=list(rows(G/stage/'rows.jsonl'));expected=read(D/(stage.upper()+'_COUNTS.json'))['expected'];assert dict(collections.Counter(r['id'] for r in rs))==expected
  z=V.tables(rs,stage,expected);original=V.load_tables(stage.upper()+'_TABLES');assert canon(z)==canon(original);V.export_tables(z,stage.upper()+'_TABLES',empty);p=V.primitive(z)
  if stage=='main':assert V.finalize(p)==label
  rendering=V.renderer(z,label if stage=='main' else 'WORD_NONE');assert rendering==(D/(stage.upper()+'_TABLES.md')).read_text();checks.append(dict(stage=stage,rows=len(rs),counts=expected,table_hash=digest(z),renderer_hash=digest(rendering)))
 # Every reachable branch traverses the same serialized measurement adapter.
 fixtures=[]
 for f in read(D/'FINALIZER_REHEARSAL.json')['cases']:
  folder=G/'fixtures'/f['label'];rs=list(rows(folder/'rows.jsonl'));assert sha(folder/'rows.jsonl')==f['row_hash'];z=V.tables(rs,'fixture',dict(collections.Counter(r['id'] for r in rs)));assert digest(z)==f['table_hash'];p=read(folder/'primitive.json') if f['label']=='WORD_MIXED' else V.primitive(z);assert digest(p)==f['primitive_hash'];result=V.finalize(p,folder);assert result==f['actual'];assert V.renderer(z,result)==(folder/'render.md').read_text();fixtures.append(dict(label=f['label'],actual=result,table_hash=digest(z)))
 # Source A counts and all scalar summaries are reconstructed from retained rows.
 cs=read(D/'SOURCE_CENSUS_FINAL.json');source_rows=list(rows(G/'source_census_rows.jsonl'));assert len(source_rows)==6*2048
 for cell,langs in cs['cells'].items():
  for lang,original in langs.items():
   vv=[r for r in source_rows if r['cell']==cell and(lang=='all' or r['language']==lang)];assert len(vv)==original['n']
   for s,shift in [(0,(20,5)),(3,(22,7))]:
    pp=[r['s'+str(s)] for r in vv];a=sum(p['M']>=12 and p['largest']<=5 and 327<=p['R']+shift[0]<=399 and 100<=p['J']+shift[1]<=122 for p in pp);assert canon(V.ev(a,len(pp)))==canon(original['s'+str(s)]['A'])
    for k in ['M','largest','R','J']:assert canon(V.desc([p[k] for p in pp]))==canon(original['s'+str(s)]['scalar'][k])
 inst=read(D/'INSTRUMENT.json');rr=list(rows(G/'instrument_rows.jsonl'));a=[r for r in rr if r['id']=='K0_W1'];b=[r for r in rr if r['id']=='R63_W2'];assert canon(V.pair(a,b,'RUN5'))==canon(inst['RUN5']);assert canon(V.pair(b,a,'bin1pass'))==canon(inst['bin1'])
 # Deterministic whole-rule simulations are rerun through the actual finalizer.
 import power786 as P
 P.save=lambda n,x:save(n,x,empty);P.clock=lambda *a,**k:dict(rebuild=True);P.checkpoint=lambda *a,**k:None;P.run();assert canon(read(empty/'POWER.json'))==canon(read(D/'POWER.json'))
 pins=read(D/'PINS.json');assert all(sha(ROOT/p['path'])==p['sha256'] for p in pins['files']);freeze=read(D/'PRE_PILOT_FREEZE.json');changes={name:sha(D/name) for name,h in freeze['science_code'].items() if sha(D/name)!=h};assert not changes,changes
 save('EMPTY_REBUILD.json',dict(passed=True,tables=checks,fixtures=fixtures,source_A_and_scalars=True,instrument=True,power=True,counts_asserted_first=True,empty_directory=str(empty.relative_to(ROOT))))
 save('FROZEN_CODE_AUDIT.json',dict(passed=True,changes=changes,pinned_historical_files_unchanged=True));save('VALIDATION.json',dict(passed=True,physical='PHYSICAL_AND_SOURCE_VALIDATION.json',objects='OBJECT_REPLAY.json',rebuild='EMPTY_REBUILD.json',repairs=read(D/'REPAIRS.json'),STARTUP_STALLS=list(rows(D/'STARTUP_STALLS.jsonl')) if (D/'STARTUP_STALLS.jsonl').exists() else [],clock=clock('validation_complete',delivery=True)));checkpoint('validation',status='PASS')
if __name__=='__main__':run()
