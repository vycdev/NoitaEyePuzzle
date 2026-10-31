print('780_INSPECT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from runtime780 import *
z=read(D/'SAVED_KERNEL.json');c=read(D/'SAVED_CENSUS.json');n=read(D/'NULL_BIN5_ANATOMY.json')
for a in ['TWIN_ARC20','R_6_3_W2','K0_W1','TWIN_ARC20_NULL']:
 print('KERNEL',a,{k:v for k,v in z['cells'][a].items()if k.startswith(('4/13+','4/5-12','3/5-12'))},flush=True)
for a in ['TWIN_ARC20','R_6_3_W2','K0_W1']:
 print('CV',a,{k:v['log_loss']for k,v in z['cross_validation'][a]['late17_32'].items()},flush=True)
 print('CENSUS',a,{k:v for k,v in c['cells'][a].items()if k not in ['endpoints','CMm5_Omega']},flush=True)
print('NULL',n['raw_bin5_mean'],n['protection'],{g:n['by_lag'][g]for g in ['51','52','53','54']},flush=True)
for kind in ['SB3L','W1L','F1L','BX']:
 p=plan780(kind,3 if kind in ['SB3L','BX']else 0);print('PLAN',kind,dict(wanted=p['wanted'],realized=p['realized'],loss=dict(collections.Counter(x['reason']for x in p['loss'])),bins=F.bins_from_ids(p['ids'])),flush=True)
print('PROJECTION',canon(read(D/'PROJECTIONS_FROZEN.json')),flush=True)
