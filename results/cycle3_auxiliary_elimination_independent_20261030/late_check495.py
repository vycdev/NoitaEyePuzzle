# Diagnostic only, after invalid freeze; no retroactive preflight credit.
import json,time
from routes495 import *
from finite495 import run as finite
from verify495 import validate,summarize
f=G/'late_diagnostic';seal=generate(495000030,20,6,f)
for arm in ('baseline','variant'):run(f/'packet.json',arm,f/(arm+'.json'),f/'answer.json')
rows=[json.loads((f/(a+'.json')).read_text()) for a in ('baseline','variant')]; numerical=report([(495000030,*rows)])
assert len(numerical)==1 and all(x['status']=='SAT' for x in rows)
rebuild(f,G/'late_rebuild',495000030,20,6,True)
old=json.loads((G/'finite.json').read_text());new=[finite(4,[[0,1],[1,0]]),finite(4,[[0],[0]],False,(0,0))];assert new==old
# Note the generic verifier is free-only, so supplied-key CNFs cannot pass it.
dump(R/'LATE_DIAGNOSTIC.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'numerical_report_rows':len(numerical),'supplied_key_pair':['SAT','SAT'],'finite_rebuilt':True,'supplied_rebuild':True,'credit':'none: checks occurred after invalid freeze','limitation':'generic serialized validator rebuilds free CNFs and cannot validate supplied-key CNFs'})
print('late diagnostic complete')
