import json,pathlib
from redteam660 import positions,fixed,vec
P=pathlib.Path(__file__).parent
c=[0]*36;c[fixed[0]]=18;c[fixed[1]]=11;c[1]=37;v=vec(c)
def fixed_correct(v):return (v[0][0]+v[34][0])/sum(x[0] for x in v)
def bad_denom(v):return (v[0][0]+v[34][0])/sum(x[1] for x in v)
def bad_selected(v):return sum(sorted((x[0] for x in v),reverse=True)[:2])/sum(x[0] for x in v)
def bad_roles(v):return (v[0][0]+v[33][0])/sum(x[0] for x in v)
a=[0,1,2]+list(range(3,37));b=[0,9,2]+list(range(103,137));b[33]=a[33];b[34]=a[34]
def bad_window(a,b):
 n=min(len(a),len(b));d=next(i for i in range(n) if a[i]!=b[i]);return sum(a[i]==b[i] for i in range(d,d+32))
def checker(expected,actual):return {'expected':expected,'actual':actual,'pass':actual==expected}
r={'correct':checker(29/66,fixed_correct(v)),'wrong_denominator':checker(29/66,bad_denom(v)),'selected_for_fixed':checker(29/66,bad_selected(v)),'wrong_role':checker(29/66,bad_roles(v)),'shifted_window':checker(positions(a,b)[0],bad_window(a,b))};assert r['correct']['pass'] and all(not r[k]['pass'] for k in r if k!='correct');(P/'MUTANTS.json').write_text(json.dumps(r,indent=2)+'\n')
