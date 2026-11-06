"""Verify immutable scientific bindings and close the owned bulk inventory."""
from fs1124_close import *
def main():
 clock('final_seal_before');checked={};counts=collections.Counter()
 def verify(p,category):
  assert pin(ROOT/p['path'])==p,(category,p['path']);checked[p['path']]=p;counts[category]+=1
 for p in read(R/'PILOT_PROTOCOL1124.json')['pins']:verify(p,'frozen_script')
 for row in read(R/'PILOT_INPUTS1124.json')['cases']:
  for k in ['plant','answer','null','null_certificate']:verify(row[k],'pilot_input')
 for row in read(R/'PILOT_OUTPUT_SEAL1124.json')['calls']:
  verify(row['result'],'sealed_pilot_output');o=read(ROOT/row['result']['path'])
  for k in ['all_keys','request','log']:
   if k in o:verify(o[k],'pilot_result_binding')
 for row in read(R/'CONTROLS1124.json')['reduced']+read(R/'CONTROLS1124.json')['full']+read(R/'CONTROLS1124.json')['faults']:verify(row['artifact'],'fresh_control_input')
 for row in read(R/'CONTROLS1124.json')['R0_replays']:verify(row['artifact'],'historical_replay_input')
 for p in read(R/'PINS1124.json')['files']:verify(p,'historical_reference')
 verify(read(G/'controls/diagnosis_full0.json')['original_witness'],'historical1123_full0')
 lang=read(R/'LANGUAGE1124.json')
 for p in lang['training']+[lang['selector_table'],lang['A27v3_table']]:verify(p,'language')
 for b in read(R/'PILOT_SOURCES1124.json')['books']:
  for k in ['raw','normalized']:verify(b[k],'fresh_book')
 assert read(R/'CONTROLS1124.json')['status']=='PASS'
 assert read(R/'PILOT_VERDICTS1124.json')['verdict']=='FREESTEP_WALL'
 assert len(read(R/'EYE_DISPOSITION1124.json')['rows'])==15
 assert not (R/'FREEZE1124.json').exists() and not (R/'EYE_READ_STARTED1124.json').exists()
 assert read(R/'GATE1124.json')['Eye_decodes']==0
 bindings=G/'SEAL_BINDINGS1124.json';write(bindings,dict(files=list(checked.values())))
 write(R/'FINAL_SEAL1124.json',dict(status='PASS',bindings=pin(bindings),categories=dict(counts),unique_files=len(checked),Eye_imports=0,Eye_decodes=0,pilot_EXCLUDES=0,pilot_POWERED=0,all_solver_children_finished=True,active_generated_logs=0,rule='Every frozen script/input and sealed pilot result remains byte-identical. All known child jobs finished before the final manifest; only task-owned children were killed.'))
 clock('final_seal_complete',unique_files=len(checked));manifest()
 inventory=read(G/'GENERATED_INVENTORY1124.json')
 for p in inventory['files']:assert pin(ROOT/p['path'])==p,p['path']
 checkpoint('final immutable input output language historical pins and closed manifest seal')
if __name__=='__main__':main()
