import json,copy,sys
from pathlib import Path
import census as c
P=c.GEN/'pilot_packets.jsonl';qs=[json.loads(s) for s in P.read_text().splitlines()];ids=c.select(285010000,8)
def rejected(label,v,expected):
 try:c.validate(v,ids,'audit_'+label)
 except (AssertionError,ValueError,IndexError):return True
 return False
missing=qs[:-1];duplicate=qs[:-1]+[qs[0]];truncated=copy.deepcopy(qs);truncated[0]['S'][0].pop()
corrupt=copy.deepcopy(qs);corrupt[0]['S'][0][30]=(corrupt[0]['S'][0][30]+1)%83
checks={'missing':rejected('missing',missing,True),'duplicate':rejected('duplicate',duplicate,True),'truncated':rejected('truncated',truncated,True),'scientific_corruption_in_memory':rejected('corrupt',corrupt,True)}
assert all(checks.values())
noncommuting=0
for q in qs:
 actions=q['key']['actions'];a,b=actions[0],actions[1]
 noncommuting+=any(a[b[i]]!=b[a[i]] for i in range(83))
guards=sum(x['guards'] for q in qs for x in q['trace'])
assert noncommuting and guards
c.save('PREPARATION_AUDIT.json',{'failure_injection':checks,'noncommuting_action_packets':noncommuting,'guard_activations':guards,'limitations':'Failure injection exercises validator only; altered ciphertext plants were not exercised through full producer/exporter/finalizer/report. No pre-main credit.'})
