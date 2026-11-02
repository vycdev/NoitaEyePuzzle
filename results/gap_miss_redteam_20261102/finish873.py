print('STEP873 FINAL TABLE REBUILD',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
from study873 import ownrows,historical
from stats873 import *
from controls873 import check_pins
def tables():
 power=read(D/'PILOT_POWER.json');rebuild=read(D/'REBUILD_COMPARISON.json');issues=check_pins();controls=not issues and read(D/'CONTROLS.json')['passed'] and power['calibrated']
 bound=read(D/'BOUND_EXHAUSTIVE.json');broken=bool(bound['violations']);families={}
 if power['proceed_to_main']:
  rr=ownrows('main');assert len(rr)==read(D/'MAIN_ALLOCATION.json')['n'];assert all(r['family']=='I_ARC' for r in rr)
  eye=read(ROOT/'results/coded_reader_cover_20261030/EYE_GAPS.json')['pooled'];eye=[eye[str(g)] for g in range(2,13)]
  families['rebuilt_I_ARC']=summarize_family(rr,eye)
  for fam,rows in historical().items():
   if rows:families[fam]=summarize_family(rows,eye)
  placements=families['rebuilt_I_ARC']['pooled'];incomplete=any('T_max' not in placements[c] for c in ['unconditional','LATE5'])
  label=final_label(controls,incomplete,power['planted_one_observation_power'],broken,bool(rebuild['disagreements']),placements)
 else:
  label=final_label(controls,False,power['planted_one_observation_power'],broken,bool(rebuild['disagreements']),None)
  families={fam:dict(status='NOT_RUN_BY_PREDECLARED_'+label) for fam in ['rebuilt_I_ARC',*historical()]}
 return dict(label=label,controls=controls,issues=issues,bound_broken=broken,rebuild_disagrees=bool(rebuild['disagreements']),one_observation_power=power['planted_one_observation_power'],main_run=power['proceed_to_main'],families=families,eye_placements_computed=power['proceed_to_main'],posthoc=True,conditional_on_map_sites=True,readable_unknown_text=False)
def main():
 clock('verdict_tables_before');a=tables();write(D/'VERDICT.json',a);b=tables();assert canon(a)==canon(b);write(D/'EMPTY_REBUILD.json',dict(equal=True,verdict_sha256=sha(D/'VERDICT.json'),rows_reloaded=True));clock('verdict_tables_complete',label=a['label'])
if __name__=='__main__':main()
