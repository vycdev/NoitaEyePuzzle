import runner484 as R
from inherited474 import *
B=R.B;M=R.M
B.clock('historical physical rehearsal before')
p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/key_source_two_lever_corner_20261030/generated/pilot_raw.jsonl')
raw=B.rows(p);t=raw[0]['trial'];raw=[q for q in raw if q['trial']==t and q['id'] in ['NAT','NAT_NULL']];assert len(raw)==2
M.CTX.update(phase='pilot',matched=[],controls=True,stop=None)
z,ss=B.export_finalize(raw,['NAT'],[t],GEN/'historical_fixture');R.A.physical(raw,ss)
faults=[]
for kind in ['symbol','count','denominator','threshold','table','prose']:
 qs=copy.deepcopy(raw);scores=copy.deepcopy(ss);table=copy.deepcopy(z);prose=M.render(z)
 if kind=='symbol':qs[0]['S'][0][0]=(qs[0]['S'][0][0]+1)%83
 if kind=='count':scores[0]['lag_counts'][0]+=1
 if kind=='denominator':scores[0]['opportunities'][0]+=1
 if kind=='threshold':scores[0]['hits']['passages']=not scores[0]['hits']['passages']
 if kind=='table':table['cells']['NAT']['joint']+=1
 if kind=='prose':prose+='altered\n'
 hashlib.sha256(json.dumps([qs,scores,table,prose],sort_keys=True).encode()).hexdigest()
 try:

  if kind=='symbol':scores=[M.score(q) for q in qs]
  B.validate(qs,scores,['NAT'],[t]);assert table==M.finalizer(scores,['NAT']);assert prose==M.render(table)
 except (AssertionError,KeyError,ValueError,IndexError):faults.append(kind)
assert len(faults)==6
B.save(R.TOP/'PHYSICAL_REHEARSAL.json',{'status':'PASS','fixture':'one historical 474 pilot NAT original and own null; no new draw','faults_rejected_after_rehash':faults,'independent_hazard_match':True});B.clock('historical physical rehearsal checkpoint')
