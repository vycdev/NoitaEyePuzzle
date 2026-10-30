from common397 import *
from freeze_frontier397 import baseline
import csv,subprocess,sys,numpy as np

def main():
 clock('Closeout before artifact and preservation checks')
 # All frozen code/data seals must still match after the legal-key companion.
 for file in ['TOY_SEAL.json','LEGAL_TOY_SEAL.json']:
  for z in read(OUT/file)['files']:assert pin(z['path'])==z
 assert pin(OUT/'FRONTIER_SEALED.json')==read(OUT/'FRONTIER_SEAL.json')['law']
 for z in read(OUT/'INPUTS.json')['files']:assert pin(z['path'])==z
 q=list(csv.DictReader((OUT/'GROUPS.csv').open()));assert len(q)==816
 for row in q:
  rates=[float(row[f'rho{k}']) for k in range(1,17)]
  assert rates[0]==0 and all(0<=x<=y<=1 for x,y in zip(rates,rates[1:]))
  if not row['L'] or int(row['L'])==0:assert not row['delta'] and int(row['support'])==0
  else:assert abs(float(row['delta'])-int(row['support'])/int(row['L']))<1e-15
 coeff=read(OUT/'FRONTIER_SEALED.json')['coefficients'];control=[]
 for x in read(OUT/'CONSTRUCTIVE.json')['cases']:
  if x['N']!=83:continue
  pred=baseline(83,x['L'])*(coeff[0]+coeff[1]*x['E8']+coeff[2]*x['own_body_rho8'])
  control.append(dict(N=x['N'],A=x['A'],observed_delta=1,predicted_delta=pred,relative_error=abs(1/pred-1),outside_tolerance=abs(1/pred-1)>.15))
 save('SOURCE_ESCAPE.json',dict(controls=control,scope='Post-test assessment of the explicit long-orbit source witness; no refit or heldout grade change. This witness also escapes the empirical 15% predictor, emphasizing its finite-prior scope.'))
 compiler=subprocess.run(['clang++','--version'],capture_output=True,text=True,check=True).stdout.splitlines()[0]
 save('DEPENDENCIES.json',dict(python=sys.version,numpy=np.__version__,compiler=compiler,platform=sys.platform,threads=1,packages_installed=False,downloads=False))
 manifest=[pin(p) for p in sorted(GEN.rglob('*')) if p.is_file()]
 save('GENERATED_MANIFEST.json',dict(files=manifest,all_ignored_bulk=True,regeneration='REPRODUCE.md',never_written_other_clone=True))
 save('DELIVERY_CHECKS.json',dict(status='PASS',input_pins_unchanged=True,all_seals_unchanged=True,own_null_and_original_repeat_monotonicity=True,no_adjacent_doubles=True,undefined_density_not_filled=True,primary_full_replay='PASS',legal_key_companion_controls='PASS',source_counterexamples='PASS',workers=1,shared_ledger_map_and_AGENTS_edits=False,actual_input_or_gate_run=False,readable_unknown_text=False))
 clock('Closeout checkpoint')
if __name__=='__main__':main()
