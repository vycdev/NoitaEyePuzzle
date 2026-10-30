import json,pathlib,subprocess
from check import count
p=pathlib.Path(__file__).parent
lines=subprocess.check_output([str(p/'generated/historical_fixture')],text=True).splitlines();rows=[]
for i,line in enumerate(lines):
 x=list(map(int,line.split()));lf=x[0];c=[x[1:9],x[9:17]];v=count(5,2,lf,c,[(0,2,1,2,5)]);expected=([(480,480),(480,0),(160,120),(120,0)])[i];rows.append({'reader':['TC1','LF4'][lf],'kind':['plant','null'][i%2],'cipher':c,'edges':[[0,2,1,2,5]],'counts':v,'expected_C0_CE':expected,'verdict':'MATCH' if tuple(v[1:3])==expected else 'MISMATCH'})
print(json.dumps(rows,indent=2))
