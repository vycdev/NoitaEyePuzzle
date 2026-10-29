import json
from pathlib import Path
import pipeline as P
P.clock('saved-only full rehearsal before analysis')
q=P.rows(P.G/'saved_replay_v4.jsonl');s=[P.A.score(x) for x in q]
summary=P.summary(s);checks=P.validate(q,s)
assert all(P.A.independent.lcp(q['S'][i],q['S'][j])>0 for q in q for i in range(9) for j in range(i+1,9))
P.save('REHEARSAL.json',{'status':'PASS','records':len(q),'analysis':summary,'independent_checks':checks,'all_branches_tested':False,'caveat':'Generation and saved score/validation/bootstrap exercised; final freeze and stage receipt orchestration still under development.'})
P.clock('saved-only rehearsal checkpoint')
import finalize
receipt=finalize.manifest([P.G/'saved_replay_v4.jsonl',P.G/'saved_jobs.json'])
assert len(receipt['files'])==2
P.save('REHEARSAL_RECEIPT.json',receipt)
P.clock('saved-only receipt/finalizer checkpoint')
