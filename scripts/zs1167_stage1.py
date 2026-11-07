"""Finish synthetic implementation checks and the prior known-naming benchmark."""
from zs1167_run import *
def main():
 clock('stage1_final_before');old=R/'CONTROLS1167.json'
 if old.exists() and not (R/'CONTROLS_INITIAL1167.json').exists():write(R/'CONTROLS_INITIAL1167.json',read(old))
 if (R/'K1164_COMPARISON1167.json').exists() and not (R/'K1164_INITIAL1167.json').exists():write(R/'K1164_INITIAL1167.json',read(R/'K1164_COMPARISON1167.json'))
 for script,args,cap,tag in [('scripts/zs1167_compile.py',[],120,'compile_final2'),('scripts/zs1167_inputs.py',['build'],120,'build_null_detector')]:
  row=child(script,args,cap,tag);assert row['reason']=='EXIT'
 # A separate interpreter rechecks complete key sets after propagation changes.
 env=dict(os.environ,ZS1167_CALL_PREFIX='arc_')
 subprocess.run([PY,'scripts/zs1167_controls.py','--skip-old'],env=env,check=True)
 truth=read(ROOT/'generated/cm1164/answers/ladder0.json');ct=read(ROOT/'generated/cm1164/inputs/ladder0.json')['ciphertext']
 o,s,raw=call(dict(ciphertext=ct,model='M1',supplied_naming=truth['key']['reset']),600,'old1164_K_arc');correct=sum(a==b for a,b in zip(sum(truth['plaintext'],[]),sum(o.get('plaintext',[]),[]))) if o['status']=='SAT' else None
 write(R/'K1164_COMPARISON1167.json',dict(seed=1164100000,ZSUCC=compact(o),correct=correct,CP_SAT1164=dict(status='CAPPED',cap_seconds=600),initial_encoding=pin(R/'K1164_INITIAL1167.json'),speedup_lower_bound=600/o['seconds'] if o['status']=='SAT' else None,not_fresh_gate_credit=True,seal=pin(G/'outputs/old1164_K_arc.seal.json')))
 # Authenticate the exact compiled solver and scorer before any fresh plant.
 pins=read(R/'PINS1167.json');assert all(pin(ROOT/p['path'])==p for p in pins['files'])
 write(R/'STAGE1_VALIDATION1167.json',dict(status='PASS',controls=pin(R/'CONTROLS1167.json'),K_benchmark=pin(R/'K1164_COMPARISON1167.json'),count=pin(R/'COUNTGATE1167.json'),selector=pin(R/'ORIENTATION_SELECTOR1167.json'),solver_source=pin(ROOT/'scripts/zs1167_native.cpp'),executable=pin(G/'zsucc'),historical_pins_preserved=len(pins['files']),notes='An initial frontier-only encoding is retained; the final arc/linear-unit propagator is checked again against complete key sets before fresh plants. Source fetches originally used8second socketcaps in theforeground, and the first compile preceded the supervisor wrapper; final compilation and numerical work are supervised. Finite scorer setup overlapped the first benchmark for about2seconds; subsequent numerical calls are strictly sequential. This setup deviation earns no gate credit.'))
 with (ROOT/'notes/ZSUCC_20261107.md').open('a') as f:f.write('\nStage 1: six1164completekeysets, twoextraM2oracles, twoindependentlyprovedfaults, mechanism-offaccept/reject andfourfull-sizekeycontrols pass after finalpropagation. HistoricalKplant '+str(compact(o))+', correct='+str(correct)+'. M1/M2 both clear iid/opening COUNTGATE. A27v3orientationselector frozen before freshgrades.\n')
 clock('stage1_complete',old_K=o['status'],old_K_seconds=o.get('seconds'));checkpoint('stage1 exact successor solver controls paid counts and old K benchmark')
if __name__=='__main__':main()
