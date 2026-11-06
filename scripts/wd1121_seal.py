"""Close all journals, verify frozen bindings, then write the final bulk manifest."""
from wd1121_finish import *
def main():
 clock('delivery_seal_before');bindings={};categories=collections.Counter()
 def verify(p,kind):
  path=ROOT/p['path'];actual=pin(path);assert actual==p,(kind,p['path']);bindings[p['path']]=actual;categories[kind]+=1
 for p in read(R/'PINS1121.json')['files']:verify(p,'historical_reference')
 fr=read(R/'FREEZE1121.json');assert fr['workers']==2 and fr['cap_seconds']==30 and fr['Eye_null_seeds']==list(range(1121300000,1121300004))
 for p in fr['pins']+fr['binaries']:verify(p,'Eye_freeze')
 for p in read(R/'LANGUAGE1121.json')['training']:verify(p,'language_training')
 for k in ['selector_table','A27v3_table']:verify(read(R/'LANGUAGE1121.json')[k],'language_table')
 for b in read(R/'PILOT_SOURCES1121.json')['books']:
  for k in ['raw','normalized']:verify(b[k],'public_source')
 cases=0
 for j in range(5):
  p=R/f'PILOT_ROUND{j}_1121.json'
  if not p.exists():continue
  for row in read(p)['cases']:
   cases+=1
   for k in ['plant','answer','null','null_certificate']:verify(row[k],'frozen_pilot_input')
 native=0;wide=0
 for p in sorted((G/'outputs').glob('*.wide.json')):
  obj=read(p);wide+=1;verify(obj['all_keys'],'wide_key_stream')
  for c in obj['calls']:
   native+=1
   for k in ['input','output','all_keys']:verify(c[k],'native_input_output_key')
 receipt=read(R/'EYE_INPUT_RECEIPT1121.json');assert receipt['source_reads']==1;verify(receipt['packet'],'cached_Eye_packet')
 for r in read(R/'EYE_NULL_INPUTS1121.json')['nulls']:
  for k in ['input','certificate']:verify(r[k],'frozen_Eye_null')
 gate=read(R/'GATE1121.json');assert gate['Eye_decodes']==0 and gate['gate_passes']==0
 for row in read(R/'EYE_CENSUS1121.json')['rows']:verify(row['core']['receipt'],'final_core')
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==read(R/'PINS1121.json')['owner_rule_sha256']
 inventory=G/'SEAL_BINDINGS1121.json';write(inventory,dict(files=list(bindings.values())))
 write(R/'FINAL_SEAL1121.json',dict(status='PASS',native_calls=native,wide_calls=wide,pilot_cases=cases,checks=dict(categories),unique_files=len(bindings),bindings=pin(inventory),Eye_source_imports=1,source_reimports=0,Eye_decodes=0,gate_passes=0,owner_rule_unchanged=True,all_freeze_files_and_binaries_unchanged=True,journal_rule='All numerical jobs and redirectedjournalsclosed before finalinventoryhashes; no active log is hashed while it is still growing.'))
 clock('delivery_seal_complete',native_calls=native,wide_calls=wide,pilot_cases=cases,unique_files=len(bindings));manifest();report();checkpoint('final frozen-file seal and closed-journal generated manifest')
if __name__=='__main__':main()
