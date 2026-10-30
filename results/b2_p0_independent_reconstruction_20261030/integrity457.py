"""Post-pilot supplemental adversarial sealing and deterministic prose controls."""
import copy,json
from pathlib import Path
from pipeline457 import calculate,sha,check_cases
rows=[{'candidate':[0],'a_weight':'2','class_mass':'2','log_likelihood':-3.321928094887362}, {'candidate':[1],'a_weight':'1','class_mass':'1','log_likelihood':-0.15200309344505}]
result=calculate(rows)
text='The informative prior selects class 1 and gives it posterior 9/11; A selected class 0 with class 1 posterior 1/3.'
base={'rows':rows,'model':{'tag':'tiny'},'result':result,'report':text};pin=sha(base)
for kind in ['candidate','mass','model','rank','report']:
 v=copy.deepcopy(base)
 if kind=='candidate':v['rows'][0]['candidate']=[2]
 elif kind=='mass':v['rows'][0]['class_mass']='3'
 elif kind=='model':v['model']['tag']='altered'
 elif kind=='rank':v['result']['rows'][0]['B_rank']=99
 else:v['report']='altered'
 # A new self-consistent digest must still disagree with the external pinned digest.
 new=sha(v); assert new != pin
for bad in ([{'tag':1}],[{'tag':1},{'tag':1}]):
 try:check_cases(bad,[1,2]);raise AssertionError
 except ValueError:pass
p=Path(__file__).parent/'generated/integrity.json';p.write_text(json.dumps({'status':'PASS','mutated_rehashed':['candidate','mass','model','rank','report'],'missing_duplicate':'PASS','scope':'post-pilot supplemental controls','expected_digest':pin},indent=2)+'\n')
print(p.read_text())
