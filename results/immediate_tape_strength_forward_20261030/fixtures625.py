import json,pathlib
from analysis625 import read,score_packets,writers,score
from reducers625 import lag
D=pathlib.Path(__file__).resolve().parent;G=D/'generated'
rows=score_packets(G/'control_packets.jsonl');writers(rows,G/'fixture_tables');assert len(rows)==3
# Full nine-body 1027-character, 83-label, no-double packets, one eligible fork.
lengths=[98,102,117,101,136,123,118,119,113]
a=[[j+1]+[20+(t+j)%2 for t in range(1,n)] for j,n in enumerate(lengths)];a[0][0]=a[1][0]=0;a[1][1:]=[22+t%2 for t in range(1,lengths[1])]
b=[x[:] for x in a]
for t in range(17,25):b[1][1+t]=b[0][1+t]
assert sum(map(len,a))==1027 and all(x!=y for s in a+b for x,y in zip(s,s[1:]))
def late(s):
 r=lag(s);return sum(r['lag_counts'][8:])/sum(r['opportunities'][8:])
assert late(b)>late(a) and late(a)-late(b)<0 and late(b)-late(a)>0
print(json.dumps({'full_size_roundtrips':len(rows),'sensitivity_fixture_late_difference':late(a)-late(b),'reversed_arm_difference':late(b)-late(a),'table_writers':'PASS'}))

# Send both full packets through the actual score and comparison/report path.
from analysis625 import score,comparisons
base={'trial':1,'language':'en','book':'fixture','guards':0,'selected_guards':0,'H':[]}
ra=score(dict(base,id='core8',S=a));rb=score(dict(base,id='TC4',S=b));rc=score(dict(base,id='TC6',S=b))
fwd=comparisons([ra,rb,rc])['core8_minus_TC4_late']['mean']
ra['id']='TC4';rb['id']='core8'
rev=comparisons([ra,rb,rc])['core8_minus_TC4_late']['mean']
assert abs(fwd+rev)<1e-14 and fwd<0<rev
assert not (rev<0)
print(json.dumps({'actual_report_forward':fwd,'actual_report_reverse':rev,'reversed_not_promoted':True}))
