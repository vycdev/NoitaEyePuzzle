"""Supplemental, post-freeze export/report/reload checks on development inputs."""
from study import *
stamp('post-freeze route controls start')
p=packet(4,4,331000000,'LF4');prefix=json.loads((R/'FINAL_GATE.json').read_text())['empty_prefix'];empty=[list(x) for x in p['words']];empty[0][:4]=prefix
records=[]
for label,ref in [('positive',p['words']),('empty',empty)]:
 q={**p,'words':ref};out=phys(q);ss,st,_=sat(4,q['cipher'],q['mode'],'C2',ref);expected=out['sets']['C2'];assert st=='EXHAUSTED' and sortedsets(ss)==expected
 source=G/(f'route_{label}.json');dump(source,{'packet':q,'classes':expected});loaded=json.loads(source.read_text());rows=loaded['classes']; assert len(rows)==len({tuple(x) for x in rows}) and all(semantic(loaded['packet'],'C2',x) for x in rows)
 report={'count':len(rows),'sha256':sha(source),'semantic_pass':True};dump(G/(f'route_{label}_report.json'),report)
 regenerated=phys(q);assert regenerated['sets']['C2']==rows;records.append({'case':label,'count':len(rows),'semantic_pass':True,'regenerated':True})
dump(R/'POSTFREEZE_ROUTE_CONTROL.json',{'note':'Additional route rehearsal performed after study freeze and historical comparison; not part of the pre-freeze gate.','rows':records});stamp('post-freeze route controls checkpoint')
