print('780_PROJECTION_ERRORS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from runtime780 import *
clock('late_projection_errors_before');z=read(D/'MAIN_TABLES.json');p=read(D/'PROJECTIONS_FROZEN.json');out={}
for a in ['TWS_SB3L','TW_SB3L','R63_SB3L']:
 g=z['groups'][a+'/all'];actual=[v['mean']for v in g['raw_bins']];forecasts={'kernel':p['kernel']['R_6_3_W2'if a=='R63_SB3L'else'TWIN_ARC20']}
 if a!='R63_SB3L':forecasts['lead']=dict(mean_bins=p['lead_arithmetic']['bins'],mean_S2=p['lead_arithmetic']['S2'])
 out[a]=dict(actual_mean_bins=actual,actual_mean_S2=g['scalar']['S2']['mean'],scores={})
 for name,f in forecasts.items():
  predicted=f['mean_bins'];error=[x-y for x,y in zip(actual,predicted)];out[a]['scores'][name]=dict(predicted_bins=predicted,predicted_S2=f['mean_S2'],signed_bin_errors_actual_minus_prediction=error,bin_MAE=sum(map(abs,error))/5,bin_RMSE=math.sqrt(sum(x*x for x in error)/5),S2_error=g['scalar']['S2']['mean']-f['mean_S2'])
save('PROJECTION_ERRORS.json',dict(role='LATE_DESCRIPTIVE',zero_weight=True,projection_hash=sha(D/'PROJECTIONS_FROZEN.json'),scored_against_means=True,cells=out));print(canon(out),flush=True);checkpoint('late_projection_errors',passed=True)
