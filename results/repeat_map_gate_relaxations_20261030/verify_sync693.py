import json,datetime
import numpy as np
from census693 import D
from bootstrap693 import sample_matrices
from paired_q693 import calc
G=D/'generated';rows=[json.loads(x) for x in open(G/'census_rows.jsonl')]
main=sample_matrices(rows);q=calc(rows)[1]
for scope in ('all','en','fi'):
 for j in range(4):assert np.array_equal(q[scope][:,j*4+1]+q[scope][:,j*4+3],main[scope][:,(j+1)*22+2])
 assert np.array_equal(q[scope][:,2]+q[scope][:,3],main[scope][:,2])
result={'status':'PASS','resamples':2000,'scopes':['all','en','fi'],'check':'Q paired-event marginals match the main bootstrap on every source-block resample; full K0 checked through R_6_3 and each smaller arm on its allocated subset','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(D/'RESAMPLE_SYNC.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
