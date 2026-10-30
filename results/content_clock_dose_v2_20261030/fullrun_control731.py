import pathlib,json
from runner731 import fullrun
import analysis701 as a
x=[i%2 for i in range(100)];y=[0]+[2+i%2 for i in range(1,100)]
for k in range(53,66):y[1+k]=x[1+k]
S=[x,y]+[[4+j]*100 for j in range(7)]
assert fullrun(S) and not a.mask_routes(S)['run13']
(pathlib.Path(__file__).parent/'FULLRUN_CONTROL.json').write_text(json.dumps({'status':'PASS','planted_pair_lags':'53..65','post_fork_1_64':False,'full_body':True},indent=2)+'\n')
