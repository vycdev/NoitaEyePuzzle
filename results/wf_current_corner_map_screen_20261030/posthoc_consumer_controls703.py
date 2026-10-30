"""Supplemental actual-consumer mutations, performed after main; no regrading."""
import pathlib,json,copy,datetime
from report703 import validate,ratio
from counters703 import returns,qualify
D=pathlib.Path(__file__).resolve().parent;A=json.loads((D/'ALLOCATION.json').read_text());rows=[json.loads(x) for x in (D/'generated/pilot_rows.jsonl').read_text().splitlines()];packets=[json.loads(x) for x in (D/'generated/pilot_packets.jsonl').read_text().splitlines()]
# Expected: the real grouping consumer rejects within-trial swaps, missing and duplicate rows.
pilot={'main':A['pilot'],'null_subset':A['pilot']};validate(rows,pilot);caught=[]
for label,change in [('role_swap',lambda a:a.__setitem__(slice(0,2),a[1::-1])),('missing',lambda a:a.pop()),('duplicate',lambda a:a.__setitem__(1,a[0]))]:
 a=copy.deepcopy(rows);change(a)
 try:validate(a,pilot)
 except AssertionError:caught.append(label)
assert len(caught)==3
# Actual faulty lag/opening consumers, applied to a real legal pilot packet.
S=packets[0]['S'];correct=returns(S)
def faulty(S,offset):
 hit=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];m=min(len(a),len(b));d=next((t for t in range(m) if a[t]!=b[t]),m)
   if not 0<d<m:continue
   for k in range(64):
    t=d+k+offset
    if t<m:hit[k]+=a[t]==b[t]
 return hit
assert faulty(S,0)!=correct['hits'] and faulty(S,2)!=correct['hits']
# The wrong fixed denominator changes a real packet with a shortened window.
a=[[0,1,2,3],[0,9,2,4]];r=returns(a);assert sum(r['hits'][:4])/sum(r['opportunities'][:4])!=sum(r['hits'][:4])/4
assert ratio(0,0) is None and ratio(1,0)=='INF'
out={'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'timing':'supplemental, after main generation and scoring; does not retroactively meet pre-main timing','legal_trial_mutations_caught':caught,'legal_packet_wrong_lag_and_fork':'caught','wrong_denominator_and_tie_null':'caught','pre_main_controls':'mathematical allocation, role/order swaps, graph, return, mask and boundary fixtures; see INSTRUMENTS and controls703'}
(D/'POSTHOC_CONSUMER_CONTROLS.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
