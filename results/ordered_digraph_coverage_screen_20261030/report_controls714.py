#!/Users/vycdev/eyeloop/venv/bin/python
import json,copy
from report714 import validate,placement,markdown,ROLES
from instrument714 import dense

def fixture():
 rows=[]
 for cohort,n in [('644',4096),('662',1024)]:
  for block in range(n):
   lang=('en','fi')[block%2];book=(block%9)+1
   for j,role in enumerate(ROLES[cohort]):
    rows.append(dict(cohort=cohort,role=role,block=block,language=lang,book=book,parent=ROLES[cohort][0] if j==1 else None,corner=(block%7==j),D=j,C=2*j))
 return rows

def independent(rows,target):
 result={}
 for c,roles in ROLES.items():
  for role in roles:
   for lang in ('all','en','fi'):
    for subset in ('all','corner'):
     selected=[r for r in rows if r['cohort']==c and r['role']==role and (lang=='all' or lang==r['language']) and (subset=='all' or r['corner'])]
     item={'n':len(selected)}
     for stat in ('D','C'):
      seq=sorted(x[stat] for x in selected);n=len(seq); less=sum(x<target[stat] for x in seq);equal=seq.count(target[stat]);nearest=lambda p:seq[max(0,(n*p+999)//1000-1)] if n else None
      item[stat]={'band':[nearest(25),nearest(975)],'below':less,'equal':equal,'above':n-less-equal,'midquantile':(less+equal/2)/n if n else None}
     result[f'{c}/{role}/{lang}/{subset}']=item
 return result

def run():
 rows=fixture();validate(rows,{'644':4096,'662':1024});target={'D':1,'C':2};out=placement(rows,target);assert out==independent(rows,target)
 assert out['644/R_6_3/all/all']['D']=={'band':[0,0],'below':4096,'equal':0,'above':0,'midquantile':1.0}
 assert out['644/R_6_3_NULL/all/all']['D']['midquantile']==.5
 assert out['662/K0/all/all']['C']['midquantile']==0
 reversed_rows=list(reversed(rows));assert placement(reversed_rows,target)==out
 switched=copy.deepcopy(rows)
 for r in switched:r['language']='fi' if r['language']=='en' else 'en'
 assert placement(switched,target)['644/K0/en/all']==out['644/K0/fi/all']
 empty=copy.deepcopy(rows)
 for r in empty:r['corner']=False
 assert placement(empty,target)['644/K0/all/corner']['D']['midquantile'] is None
 for broken in ('missing','swap','parent'):
  bad=copy.deepcopy(rows)
  if broken=='missing':bad.pop(1)
  elif broken=='swap':bad[0]['role']='DP24'
  else:bad[1]['parent']='K0'
  try:validate(bad,{'644':4096,'662':1024})
  except ValueError:pass
  else:raise AssertionError(broken)
 # Actual defective operations, checked against hand-count witnesses.
 bodies=[[0,1,0,1],[0,1]]; correct=dense(bodies)
 faults={'boundary':dense([sum(bodies,[])])['T']!=correct['T'],
 'undirected':len({tuple(sorted((a,b))) for body in bodies for a,b in zip(body,body[1:])})!=correct['D'],
 'sum_body_distinct':sum(p['D'] for p in correct['per'])!=correct['D'],
 'C_as_X':correct['X']!=correct['C'],
 'zero_imputation': (lambda v: (0 if v is None else v))(None)!=placement(empty,target)['644/K0/all/corner']['D']['midquantile'],
 'trial_only_join':len({r['block'] for r in rows})<len({(r['cohort'],r['block']) for r in rows})}
 assert all(faults.values()); text=markdown(out);assert '| 644/R_6_3/all/all | 4096 | [0, 0] | 4096/0/0 | 1.000000 | [0, 0] | 4096/0/0 | 1.000000 |' in text
 return {'status':'PARTIAL_PASS','rows':len(rows),'canonical_independent_placement_match':True,'markdown_expected_line':True,'faults_detected':faults,'limitations':['independent renderer not implemented','bootstrap consumer and full-sized shift sensitivity not exercised']}
if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
