print('776_POWER_CHECK_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
from scipy.stats import beta
z=load(P/'POWER.json')['machines'];q={}
for mask in ['MASK1','MASK2']:
 n=z['R_6_3'][mask]['heldout_trials'];h=math.floor(z['R_6_3'][mask]['expected_hits']);num=float(beta.ppf(.025,h,n-h+1))if h else 0.;den=[]
 for m in ['K0','K0_LOW']:
  nn=z[m][mask]['heldout_trials'];hh=math.ceil(z[m][mask]['expected_hits']);den.append(float(beta.ppf(.975,hh+1,nn-hh)))
 q[mask]=dict(projected_R63_hits=h,nominal_R63_lower=num,nominal_K0_or_LOW_upper=max(den),nominal_LR_lower=num/max(den))
joint=math.prod(x['nominal_LR_lower']for x in q.values());possible=joint>=100 and min(x['nominal_LR_lower']for x in q.values())>=3
save('POWER_GATE_ANALYSIS.json',dict(status='LATE_DESCRIPTIVE_ARITHMETIC_ON_PREMAIN_SEAL',source='POWER.json; no main count is read',pairs=q,nominal_joint_lower=joint,planned_threshold_reachable=possible,caveat='Conservative expected-count CP arithmetic is a feasibility check, not a cluster power estimate. Pilot is only40 keys, so power remains uncertain. This arithmetic changes no frozen draw count, source, selector or label threshold.'))
print(canon(dict(nominal_joint_lower=joint,planned_threshold_reachable=possible)),flush=True)
