from common882 import *
def run():
 checkpoint('provenance_before');paths=['notes/NAMING_WINDOW_20261102.md','notes/ARC_GAP_KERNEL_20261102.md','results/marathon51_20261102/EYE_COMPARATOR.json','notes/HOMOPHONES.md','notes/IDEAS.md','data/research-map.json']
 paths += ['results/naming_window_20261102/'+n for n in ['THEORY.md','keys879.cjs','native879.cpp','decoder879.py','source879.py','pipeline879.py','observe879.py','study879.py','power879.py','SOURCE_CONFIG.json','SOURCE_PINS.json']]
 paths += ['results/arc_gap_kernel_20261102/'+n for n in ['kernel869.py','native869.cpp','EXACT_BOUNDS.json']]
 pins={p:dict(sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size)for p in paths};base=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip();write(D/'INPUTS.json',dict(code_base_commit=base,read_only_pins=pins,owner_files_unchanged=True,raw_eye_reads=0,raw_eye_hashes=0,excluded_task_inputs=['results/solver_learning_20261102/','results/k0_redteam_dose_20261102/'],kernel_data_inputs=['KERNEL_GRID.json'],kernel_scope='Key-only native generator and exact unredirected finite-reset expectation; GUARD raw mass is not physical guarded-output mass.',source_scope='879 historical public-source chain and already-used committed metadata; prefix geometry from one historical synthetic packet, not raw Eye data. Other-clone generated public/model/library dependencies are read-only. Existing K0 implementation, not881 rebuild.',python=sys.version,source_configuration=read(ROOT/'results/naming_window_20261102/SOURCE_CONFIG.json')))
 r=read(G/'full_theory.json');gg={}
 for A in [27,30]:
  for d,w in [(0,3),(1,3),(2,3),(1,1),(2,2)]:
   vv=[q for q in r if q['A']==A and q['route']=='K'and(q['d'],q['w'])==(d,w)];slack=[3*q['selected_guards']+2*q['observed_mean'][0]+q['observed_mean'][1]-q['rhs']for q in vv];gg[f'A{A}_G{d}{w}']=dict(keys=len(vv),minimum_observed_slack=min(slack),mean_observed_slack=sum(slack)/len(slack),scope='64 iid physical-guard packets per key; Monte Carlo check, not exact physical-guard kernel.')
 write(D/'PHYSICAL_GUARD_CHECK.json',gg);checkpoint('provenance_complete',pins=len(pins))
if __name__=='__main__':run()
