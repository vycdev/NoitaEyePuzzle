print('STEP873 PILOT ANALYSIS',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
from study873 import ownrows,historical
from stats873 import *
from controls873 import check_pins,final_path
def run():
 clock('pilot_analysis_before');assert read(D/'CONTROLS.json')['passed'];assert not check_pins()
 rr=ownrows('rebuild');held=ownrows('pilot');ref=Reference(rr,'I_ARC');calibration={};power={}
 pp=np.array([[ref.place(r['gaps'],rowid(r))[s] for s in ['T_max','T_maha']] for r in held])
 for j,s in enumerate(['T_max','T_maha']):
  ks=stats.kstest(pp[:,j],'uniform');calibration[s]=dict(n=len(pp),KS_D=float(ks.statistic),KS_p=float(ks.pvalue),fraction_below05=float(np.mean(pp[:,j]<.05)))
 planted=[]
 for r in held:
  rng=np.random.Generator(np.random.PCG64(seed('power',rowid(r))));x=r['gaps'][:];x[0]=int(rng.binomial(x[0],5/18.8));x[2]=int(np.floor(x[2]*26/13.4+rng.random()))
  planted.append([ref.place(x,'planted:'+rowid(r))[s] for s in ['T_max','T_maha']])
 for j,s in enumerate(['T_max','T_maha']):power[s]=float(np.mean(np.array(planted)[:,j]<.05))
 effects={}
 for fam,rows in historical().items():
  if fam not in ['868A/QUARANTINE','866/K0P_F1L','866/K0P_FSL']:continue
  z=np.array([[ref.place(r['gaps'],rowid(r))[s] for s in ['T_max','T_maha']] for r in rows]);effects[fam]=dict(n=len(rows),T_max_power=float(np.mean(z[:,0]<.05)),T_maha_power=float(np.mean(z[:,1]<.05)))
 calibrated=all(z['KS_p']>=.002 for z in calibration.values());ok=calibrated and read(D/'CONTROLS.json')['passed'];label=final_label(ok,False,power,False,bool(read(D/'REBUILD_COMPARISON.json')['disagreements']),None)
 out=dict(calibration=calibration,calibrated=calibrated,planted_one_observation_power=power,other_family_one_observation_rejection=effects,label_before_main=label,proceed_to_main=ok and max(power.values())>=.80,eye_placement='NOT_COMPUTED',forecast_main_seconds=2*max(read(D/f'PILOT_PART{p}.json')['seconds'] for p in range(2))*4,main_n=4096,protocol_sha=sha(D/'PROTOCOL.json'))
 write(D/'PILOT_POWER.json',out);clock('pilot_analysis_complete',**out)
if __name__=='__main__':run()
