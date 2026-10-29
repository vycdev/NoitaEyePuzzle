import copy,json
from pathlib import Path
from finalizer import export,finalize,digest
P=Path(__file__).parent/'generated/precheck_packets.jsonl'
rows=[json.loads(s) for s in P.read_text().splitlines()];carriers=json.loads(json.dumps(export(rows)))
trials=sorted({q['trial'] for q in rows});arms=['K0','K0-independent','FA16']
assert finalize(rows,carriers,trials,arms)==6162
cases=[]
def reject(rr,cc,ts=trials):
 try:finalize(rr,cc,ts,arms)
 except (AssertionError,KeyError,ValueError,IndexError):return True
 return False
cases.append(reject(rows[:-1],carriers[:-1]));cases.append(reject(rows+[rows[0]],carriers+[carriers[0]]))
c=copy.deepcopy(carriers);c[0]['vector']['S.context3_consistency']+=.1;cases.append(reject(rows,c))
r=copy.deepcopy(rows);r[0]['key']['trial']+=1;c=copy.deepcopy(carriers);c[0]['packet_hash']=digest(r[0]);cases.append(reject(r,c))
r=copy.deepcopy(rows);r[0]['S'][0]=[82-x for x in r[0]['S'][0]];c=copy.deepcopy(carriers);c[0]['packet_hash']=digest(r[0]);cases.append(reject(r,c))
assert all(cases)
print(json.dumps({'roundtrip':True,'physical_chars':6162,'malformed_cases_rejected':len(cases)}))
