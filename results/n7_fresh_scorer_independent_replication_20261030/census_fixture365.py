import json,sys,subprocess,time
from pathlib import Path
from fractions import Fraction as Q
from common import ROOT,history,save,clock,digest,canon
from aggregate365 import split,census,wire
clock('fixture_census_before')
o=history();p,ct,answer=o.make_case(7,4,365000000)
q=split(canon(x for row in ct for x in row),p['lengths']);base=ROOT/'generated/posterior/fixture365'
base.with_suffix('.input').write_text('7\n'+'\n'.join(' '.join(map(str,[len(row),*row])) for row in q)+'\n')
start=time.monotonic();r=subprocess.run([str(ROOT/'generated/posterior_enumerator'),str(base.with_suffix('.input')),str(base.with_suffix('.tsv'))],capture_output=True,text=True,timeout=180,check=True);stats=json.loads(r.stderr)
own=census(base.with_suffix('.tsv'),p,ct,stats['complete_keys'])
save('generated/posterior/fixture365.own.json',wire(own))
seal=digest(ROOT/'generated/posterior/fixture365.own.json')
old=o.posterior(p,ct,'fixture_compare365',180)
oldw={tuple(r['plaintext']):Q(r['posterior']) for r in old['normalized_weights']}
checks={'posterior':own['posterior']==oldw,'class_count':len(own['masses'])==old['complete_plaintext_classes'],'complete_keys':own['counts']==old['physical_census']['complete_keys'],'z':own['z']==Q(old['marginal_named_q_probability']),'map':own['map_mass']==Q(old['Bayes_class_exact']),'center':own['center']==tuple(old['selected_center']),'ball':own['ball']==Q(old['ball_lower_exact']),'upper':own['upper']==Q(old['ball_upper_exact'])}
assert all(checks.values()),checks
# JSON replay is evaluated at the serialized boundary.
serialized=json.loads(json.dumps({'params':p,'ciphertext':ct,'answer':answer}))
p2,ct2,a2=o.make_case(7,4,365000000)
assert serialized==json.loads(json.dumps({'params':p2,'ciphertext':ct2,'answer':a2}))
save('CENSUS_FIXTURE.json',{'checks':checks,'independent_seal':seal,'counts':stats,'positive_classes':len(own['posterior']),'elapsed':time.monotonic()-start,'seed_replay_json':True,'checkpoint':clock('fixture_census_complete')})
print(json.dumps({'checks':checks,'elapsed':time.monotonic()-start,'classes':len(own['masses'])}))
