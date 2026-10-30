"""Hand-enumerated synthetic pair: only post-fork lag 33 matches."""
import json,pathlib
x=[i%2 for i in range(67)]
y=[0]+[2+(i%2) for i in range(1,67)]
y[34]=x[34]
assert all(a!=b for seq in (x,y) for a,b in zip(seq,seq[1:]))
fork=next(i for i,(a,b) in enumerate(zip(x,y)) if a!=b)
hits=[int(x[fork+k]==y[fork+k]) for k in range(1,65)]
assert fork==1 and sum(hits[:32])==0 and sum(hits)==1 and hits[32]==1
result={'pair':'x[i]=i mod 2; y[0]=0; y[i]=2+(i mod 2) for i>0 except y[34]=x[34]','fork_index':fork,'matching_lags':[i+1 for i,v in enumerate(hits) if v],'step701_S2_lags_1_to_32':sum(hits[:32]),'requested_S2_lags_1_to_64':sum(hits),'step701_corner_uses_S2':True,'status':'EXPECTED_VALUE_DISCREPANCY'}
pathlib.Path('results/content_clock_dose_20261030/S2_BOUNDARY.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
