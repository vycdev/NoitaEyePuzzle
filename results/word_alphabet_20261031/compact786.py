print('786_COMPACT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from v3context786 import *
import reduce786 as V

def compact():
 clock('delivery_compaction_before',delivery=True);data_hashes={name:digest(V.load_tables(name)) for name in ['MAIN_TABLES','PILOT_TABLES','REPORT_TABLES']};changes=[]
 def rewrite(p):
  before=p.read_bytes();value=json.loads(before);after=(canon(value)+'\n').encode()
  if after!=before:p.write_bytes(after);changes.append(dict(file=p.name,before=len(before),after=len(after),canonical_hash=digest(value)))
 for name in ['MAIN_TABLES','PILOT_TABLES','REPORT_TABLES']:
  index=read(D/(name+'.json'))
  for part in index['parts']:
   p=D/part['file'];rewrite(p);part['sha256']=sha(p)
  rewrite(D/index['core']);(D/(name+'.json')).write_text(canon(index)+'\n')
 for name in ['MEAN_COUNT_INTERVALS.json','EYE_COUNTER_PLACEMENTS.json','TIED_RETURN_UNITS.json','LARGEST_775_CONVENTION.json','REPORT_ONLY_PAIRED_LANGUAGE.json']:
  rewrite(D/name)
 assert data_hashes=={name:digest(V.load_tables(name)) for name in data_hashes}
 if changes:
  repairs=read(D/'REPAIRS.json');repairs.append(dict(type='FORMATTING_ONLY_COMPACTION',values_identical=True,changed_receipts=len(changes),reason='Compact disjoint result tables for the repository artifact budget. Part-byte hashes in index wrappers are refreshed; canonical numerical tables are identical.'));save('REPAIRS.json',repairs)
  s=state();s['repairs']['format']+=1;assert s['repairs']['format']<=3;seal(s)
  final=read(D/'FINAL_LABEL.json');assert V.finalize(V.primitive(V.load_tables('MAIN_TABLES')))==final['label'];final['state_hash']=sha(D/'CONTROL_LEDGER.json');save('FINAL_LABEL.json',final)
  validation=read(D/'VALIDATION.json');validation['repairs']=repairs;validation['delivery_state_hash']=sha(D/'CONTROL_LEDGER.json');save('VALIDATION.json',validation)
 save('ARTIFACT_COMPACTION.json',dict(passed=True,canonical_tables_before_after=data_hashes,changes=changes,net_bytes_saved=sum(c['before']-c['after'] for c in changes),index_updates='Only byte-hash metadata; no scientific value changed.',clock=clock('delivery_compaction_after',delivery=True)))
 return changes
if __name__=='__main__':compact()
