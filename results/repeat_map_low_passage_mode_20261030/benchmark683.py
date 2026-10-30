import runpy,time,json,pathlib
from scan683 import clock
from consumer683 import consume,markdown
D=pathlib.Path(__file__).parent
clock('full_shape_before'); t=time.monotonic();v=runpy.run_path(str(D/'controls683.py'));rows=v['rows'];o=consume(rows,2000);seconds=time.monotonic()-t
assert o['strata']['K0/all']['L']==4096 and o['strata']['K0/all']['Z']==4096
assert o['strata']['R_6_3/all']['L']==8192 and o['strata']['R_6_3/all']['Z']==4096
for arm in ('R_8_0','R_6_2','R_4_3'):assert o['strata'][arm+'/all']['L']==2048 and o['strata'][arm+'/all']['Z']==1024
assert o['strata']['K0/all']['J_quantiles']['0.5']==90 and o['strata']['R_6_3/all']['J_quantiles']['0.5']==30
assert o['paired']['R_6_3']['J_mean_loss']==15
assert '|R_6_3|' in markdown(o)
(D/'FULL_SHAPE.json').write_text(json.dumps({'status':'PASS','allocation':45056,'fixed_control_plus_full_consumer_bootstrap_seconds':seconds,'replicates':2000,'known_L_counts':{'K0':4096,'R_6_3':8192,'small_arms_each':2048},'known_Z_counts':{'K0':4096,'R_6_3':4096,'small_arms_each':1024},'known_K0_R63_J_medians':[90,30],'known_paired_mean_J_loss':15},indent=2)+'\n');clock('full_shape_checkpoint')
