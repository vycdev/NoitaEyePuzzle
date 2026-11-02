"""Fresh whole-phrase nulls replace invalid letter-shuffled filler nulls."""
from common871 import *
from law871 import SETTINGS,structural_null
from decision871 import summarize,paired,choose
from census_run871 import copy_compact,ANCHORS
import census871 as CS
import shutil
def run():
 start=time.monotonic();clock('null_value_repair_before');folder=G/'census';invalid=G/'invalid_letter_null_epoch1';invalid.mkdir(exist_ok=False)
 for name in ['CENSUS.json','SELECTION.json','CENSUS_COUNTS.json','CONTROLS.json','PROTOCOL.json']:shutil.copy2(D/name,invalid/name)
 p=read(D/'PROTOCOL.json');p['structural_null']='Same complete shared-phrase occurrences and same private word-run atom multiset, nine lengths and exact openings. Random subset-sum repacking of indivisible atoms across bodies; no map/score-dependent rejection. Private atoms split only at original public spaces; final framed fragment is its own atom.';p['repair']='Before main: whole-phrase null fresh seed namespace v2 replaces wrongly letter-shuffled private filler; source values and selection rule unchanged.';write(D/'PROTOCOL.json',p)
 allrows=[];counts=read(D/'CENSUS_COUNTS.json');previous=read(D/'SELECTION.json');specs=[dict(id=a,law=a)for a in ANCHORS]+SETTINGS['C1']+SETTINGS['G3L'];atomchecks=0
 for spec in specs:
  ident=spec['id'];path=folder/(ident+'.jsonl');shutil.move(path,invalid/path.name)
  parents={r['index']:r for r in map(json.loads,(invalid/path.name).open())if not r['setting'].endswith('_STRUCTURAL_NULL')}
  with path.open('x')as rf:
   for line in(folder/(ident+'.sources.jsonl')).open():
    s=json.loads(line);r=parents[s['index']]
    if spec['law']in SETTINGS:
     null=structural_null(s,s['trial']);nr=CS.measure(null['pt']);nr.update(setting=ident+'_STRUCTURAL_NULL',law=spec['law'],index=r['index'],trial=r['trial'],half=r['half'],language=r['language'],book=r['book'],atom_multiset_hash=null['atom_multiset_hash'],packing_attempts=null['attempts']);r['null_MAPX']=nr['MAPX'];rf.write(canon(nr)+'\n');allrows.append(nr);atomchecks+=1
    rf.write(canon(r)+'\n');allrows.append(r)
  print(canon(dict(repaired_setting=ident,seconds=time.monotonic()-start)),flush=True)
 result={}
 for spec in specs:
  ident=spec['id'];rr=[r for r in allrows if r['setting']==ident];z=dict(**counts[ident],selection=summarize([r for r in rr if r['half']=='selection']),confirmation=summarize([r for r in rr if r['half']=='confirmation']),all=summarize(rr),splits={lang:summarize([r for r in rr if r['language']==lang])for lang in ['en','fi']})
  if spec['law']in SETTINGS:
   aa=sorted([r for r in rr if r['half']=='confirmation'],key=lambda r:r['index']);nn=sorted([r for r in allrows if r['setting']==ident+'_STRUCTURAL_NULL'and r['half']=='confirmation'],key=lambda r:r['index']);pp=sorted([r for r in allrows if r['setting']=='PROSE'and r['half']=='confirmation'],key=lambda r:r['index']);z['structural_null']=summarize(nn);z['vs_null']=paired(aa,nn,'MAPX');z['vs_prose']=paired(aa,pp,'MAPX');z['map_part']=not z['NO_TEXT']and z['confirmation']['events']['MAPX']['rate']>=.1 and z['vs_null']['p']<.002 and z['vs_prose']['p']<.002
  result[ident]=z
 selected={law:choose([r for r in allrows if r['law']==law and r['half']=='selection'and not r['setting'].endswith('_STRUCTURAL_NULL')])for law in SETTINGS};assert selected==previous,'null-only repair changed source selection'
 write(G/'CENSUS_TABLES_FULL.json',result);write(D/'CENSUS.json',copy_compact(result));write(D/'SELECTION.json',selected)
 write(D/'NULL_REPAIR.json',dict(status='DONE',fresh_nulls=atomchecks,source_values_changed=0,selection_changed=False,seed='structural-null-whole-phrases-v2',fault='Private filler previously shuffled as letters, so full phrase multiset was not matched.',fix='Exact indivisible private word-run plus shared phrase occurrence packing, all9 capacities fixed.',old_rows_retained=str(invalid.relative_to(ROOT)),seconds=time.monotonic()-start))
 checkpoint('null_value_repair_complete',fresh_nulls=atomchecks,seconds=time.monotonic()-start)
if __name__=='__main__':run()
