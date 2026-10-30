import json,datetime
from coordinates696 import dense,sparse,rank2,rho
S=[[0,1,2,3,4,5],[0,1,2,3,4,5]]
H=[dict(i=0,j=1,start=1,end=3,other_start=2,other_end=4),dict(i=0,j=1,start=2,end=4,other_start=3,other_end=5)]
a=dense(S,H,(1,1));b=sparse(S,H,(1,1));assert a==b
assert a['ew'][0][:6]==[0,0,0,0,1,1] and a['ew'][1][:6]==[0,1,0,0,0,1]
assert a['C6_num']==780 and a['C6_den']==10
assert rank2([0]*82+[1])==[81]*82+[164]
assert rho([0]*83,[1]*83) is None
assert rho(list(range(83)),list(range(83)))==1.0
assert rho(list(range(83)),list(range(82,-1,-1)))==-1.0
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PARTIAL','overlapping_half_open':True,'all_83_labels':True,'tie_ranks':True,'undefined_constant':True,'C6_exact_numerator':780,'C6_denominator':10,'raw_vs_masked_fixture':a['ew'],'remaining':'floor/lag/corner and end-to-end mutated reducer, weight, quantile, identity and Markdown harness controls'}
open('results/r63_english_outlier_leverage_redteam_20261030/COORDINATE_CONTROLS.json','w').write(json.dumps(out,indent=2)+'\n')
print('PASS partial coordinates')
