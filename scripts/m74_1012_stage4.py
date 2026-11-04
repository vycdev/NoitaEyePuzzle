"""Conditional prices and zero-call Eye disposition; never opens the packet."""
from m74_1012_common import *

def quantile(v,p):
 v=sorted(v);return v[min(len(v)-1,math.ceil(p*len(v))-1)]
def main():
 clock('stage4_eye_admission_before')
 gate=read(R/'GATE_PRECONDITION1012.json');assert gate['owner_gates_attempted']==0 and gate['gate_plants_generated']==0
 calls=[json.loads(s)for s in(G/'CALLS1012.jsonl').read_text().splitlines()];arms=[]
 for A in [27,30]:
  negatives=[c for c in calls if c['A']==A and c['hits']==0 and c['exhaustive']]
  prices=[c['wall_seconds']for c in negatives];p95=quantile(prices,.95)
  domains=[dict(kind=k,start_inclusive=0,end_exclusive=n)for k,n in [('real',192),('D1',192),('D2',24)]]
  arms.append(dict(A=A,status='NOT_AUTHORIZED_NO_GATE',menu=dict(real=192,D1=192,D2=24,total=408),eye_calls=0,eye_keys=0,eye_caps=0,nulls_generated=0,null_calls=0,null_keys=0,null_caps=0,price=dict(measured_negative_calls=len(prices),median_seconds=quantile(prices,.5),p95_seconds=p95,maximum_seconds=max(prices),mean_seconds=sum(prices)/len(prices),planned_full_null_plus_parent_calls=2040,estimate_seconds=2*p95*2040+660+120,formula='2×pilot negative wall p95×2040 +660one-call-ladder reserve +120null/certificate/replay reserve',limit_seconds=2400,price_is_forecast_not_bound=True),unrun_parent_domains=domains,unrun_null_domains=[dict(seed=1012900000+4*(0 if A==27 else 1)+i,domains=domains)for i in range(4)]))
 write(R/'REQUEST_DRAFT_1012.json',dict(submitted=False,status='BLOCKED_GATE_SOURCE_FRESHNESS',gate_precondition_sha256=sha(R/'GATE_PRECONDITION1012.json'),arms=arms,no_queue_or_external_action=True,reason='The owner gate cannot be admitted under the simultaneous reservation-check and forbidden-path rules. Every range is untested, not empty.'))
 write(R/'EYE_DISPOSITION1012.json',dict(arms=[{k:v for k,v in a.items()if k not in['price','unrun_parent_domains','unrun_null_domains']}for a in arms],owner_gates=0,actual_packet_parsed=False,actual_packet_fitted=False,raw_value_access='none; Stage0 hash-only pin, Stage5 hash-only preservation audit',readable_eye_text=False))
 clock('stage4_eye_not_authorized',eye_calls=0,null_calls=0)
if __name__=='__main__':main()
