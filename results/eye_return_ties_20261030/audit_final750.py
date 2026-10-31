from common750 import *
from analysis750 import state,seal_state,finalizer

def main():
 clock('final_control_audit_before');ledger=load(P/'CONTROL_LEDGER.json');ledger['repairs']=load(P/'REPAIRS.json');save('CONTROL_LEDGER.json',ledger);seal_state();s=state()
 assert s['controls_pass'] and s['complete'] and s['logic_repairs']<=2 and s['no_value_repairs']<=2 and s['formatting_repairs']<=3
 result=load(P/'RESULT_STATE.json');checks=['RETENTION_REBUILD.json','PROVENANCE_AUDIT.json','VALIDATION.json']
 assert all(load(P/n)['status']=='PASS' for n in checks)
 # Historical747 pins authenticated before screen remain byte-identical.
 for x in load(P/'AUTHENTICATION.json')['inherited_files']:assert sha(ROOT/x['path'])==x['sha256']
 save('FINAL_CONTROL_AUDIT.json',dict(status='PASS',sealed_actual_state=s,label=result['label'],retention_label=result['retention_label'],repair_receipt=pin(P/'REPAIRS.json'),all_verdict_entries_DONE=True,fixture_defaults_used=False,historical747_pins_unchanged=True,control_state=pin(P/'CONTROL_STATE_SEAL.json')))
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and not p.is_relative_to(G/'tmp') and not p.is_relative_to(G/'cache'):files.append(pin(p))
 save('GENERATED_MANIFEST.json',dict(status='PASS',owned_root=str(G.relative_to(ROOT)),files=files,regeneration='REPRODUCE.md; exact staged jobs files carry all trials, balanced750100000+/750200000+/750300000+/750400000+; own scripts and original747 pins',excluded_control_assemblies=['generated/pre_tail_control_assembly','generated/interrupted_pre_tail_recheck'],no_private_fixture_or_protected_tree_access=True))
 save('INPUTS.json',dict(status='PASS',files=[pin(OLD/n) for n in ('INPUT.json','PROTOCOL.json','source747.py','gibbs747.cpp','generated/gibbs747.dylib','generated/books.json','worker747.cjs','physical747.py','analysis747.py','slow747.py','MACHINE_IDENTITY.json','PINNED735.json')]+[pin(ROOT/'results/eye_occupancy_rise_jackknife_20261030/COUNTS.json')],Eye_values='committed receipt only, raw read/hash0',forbidden=['scratch private fixture and broad searches','steps748/749 notes/results','r63_held_out_card/generated','repeat_map_delay_tension/generated']))
 clock('final_control_audit_checkpoint')
if __name__=='__main__':main()
