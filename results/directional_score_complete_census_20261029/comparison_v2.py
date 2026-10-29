#!/usr/bin/env python3
"""Frozen historical comparator; reference opening only in compare mode after seal."""
import bisect,collections,copy,hashlib,json,sys,datetime
from pathlib import Path
from redteam import write
P=Path(__file__).resolve().parent; B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/continuous_directional_score_capability_20261029')
def compare(new,ref,pilot,reh):
 errors=[];missing=[];maxerr=0.;n=0
 def err(s):errors.append(s)
 for arm,kind in [('tb3','pilot_TB3'),('shift','pilot_shift'),('q4','pilot_Q4'),('o3','pilot_O3')]:
  rows=new['arms'][arm]; h=ref.get(kind)
  if h is None:missing.append(kind);continue
  if len(rows)!=len(h):err(kind+':length');continue
  for x,y in zip(rows,h):
   n+=1
   for k,v in [('uid',x['id']),('values',x['raw']),('numerator',x['num']),('denominator',x['den'])]:
    if k not in y:missing.append(kind+':'+k)
    elif y[k]!=v:err(kind+':'+k)
   for k in ('score','independent_score'):
    if k not in y:missing.append(kind+':'+k);continue
    d=abs(x['score']-y[k]);maxerr=max(maxerr,d)
    if d>1e-12:err(kind+':'+k)
   if 'numerator' in y and 'denominator' in y and (y['numerator']/y['denominator']<=.01)!=x['detected']:err(kind+':decision')
   if 'independent_numerator' in y and y['independent_numerator']!=x['num']:err(kind+':independent_numerator')
 cal=ref.get('calibration')
 if cal is None:missing.append('calibration')
 elif len(cal)!=len(new['calibration_records']):err('calibration:length')
 else:
  for x,y in zip(new['calibration_records'],cal):
   for k,v in [('uid',x['id']),('values',x['raw'])]:
    if k not in y:missing.append('calibration:'+k)
    elif y[k]!=v:err('calibration:'+k)
   for k in ('score','independent_score'):
    if k not in y:missing.append('calibration:'+k);continue
    d=abs(x['score']-y[k]);maxerr=max(maxerr,d)
    if d>1e-12:err('calibration:'+k)
 for h,a in [('TB3','tb3'),('shift','shift'),('Q4','q4'),('O3','o3')]:
  if h not in pilot.get('counts',{}):missing.append('count:'+h)
  elif pilot['counts'][h]!=new['summary']['arms'][a]['pooled']['detected']:err('count:'+h)
 for x,y in [('independent_arithmetic_floor','arithmetic_floor'),('independent_attainable_floor','endpoint_floor')]:
  if x not in reh:missing.append(x)
  elif reh[x]!=new['summary'][y]:err(x)
 if 'sd' not in pilot:missing.append('sd')
 elif pilot['sd']!=new['training']['sample_sd']:err('sd')
 for key,arm in [('TB3','tb3'),('Q4','q4'),('O3','o3')]:
  if key not in pilot.get('selected',{}):missing.append('selected:'+key)
  elif pilot['selected'][key]!=[r['id'] for r in new['arms'][arm]]:err('selected:'+key)
 return {'status':'DISAGREEMENT' if errors else 'UNVERIFIABLE' if missing else 'MATCH','errors':errors,'missing':sorted(set(missing)),'pilot_rows_compared':n,'max_score_error':maxerr}
def selftest():
 # Exactly the production comparison function, including mock reference files and every row field.
 row={'id':'x','raw':[1,2,3,4],'score':2.,'num':1,'den':100,'detected':True}; cr={'id':'c','raw':[0,1,2,3],'score':1.}
 arms={a:[copy.deepcopy(row)] for a in ('tb3','shift','q4','o3')};summ={'arms':{a:{'pooled':{'detected':1}} for a in arms},'arithmetic_floor':.01,'endpoint_floor':.01}
 new={'arms':arms,'calibration_records':[cr],'summary':summ,'training':{'sample_sd':[1,2,3,4]}}
 h={'uid':'x','values':[1,2,3,4],'score':2.,'independent_score':2.,'numerator':1,'independent_numerator':1,'denominator':100}
 ref={k:[copy.deepcopy(h)] for k in ('pilot_TB3','pilot_shift','pilot_Q4','pilot_O3')};ref['calibration']=[{'uid':'c','values':[0,1,2,3],'score':1.,'independent_score':1.}]
 pilot={'counts':{k:1 for k in ('TB3','shift','Q4','O3')},'selected':{k:['x'] for k in ('TB3','Q4','O3')},'sd':[1,2,3,4]};reh={'independent_arithmetic_floor':.01,'independent_attainable_floor':.01}
 root=P/'generated/mock_comparison';root.mkdir(parents=True,exist_ok=True)
 for name,obj in [('new',new),('ref',ref),('pilot',pilot),('reh',reh)]:write(root/(name+'.json'),obj)
 def invoke():return compare(*(json.loads((root/(x+'.json')).read_text()) for x in ('new','ref','pilot','reh')))['status']
 tests={'match':invoke()=='MATCH'}
 for field,value in [('uid','wrong'),('values',[9]),('numerator',2),('denominator',101),('score',9.),('independent_score',9.),('independent_numerator',2)]:
  bad=copy.deepcopy(ref);bad['pilot_Q4'][0][field]=value;write(root/'ref.json',bad);tests['wrong_'+field]=invoke()=='DISAGREEMENT'
 bad=copy.deepcopy(ref);del bad['pilot_Q4'][0]['score'];write(root/'ref.json',bad);tests['absent_field']=invoke()=='UNVERIFIABLE'
 write(root/'ref.json',ref);bad=copy.deepcopy(pilot);bad['counts']['Q4']=0;write(root/'pilot.json',bad);tests['wrong_count']=invoke()=='DISAGREEMENT'
 write(root/'pilot.json',pilot);bad=copy.deepcopy(reh);bad['independent_attainable_floor']=.1;write(root/'reh.json',bad);tests['wrong_floor']=invoke()=='DISAGREEMENT'
 write(P/'COMPLETE_COMPARISON_REHEARSAL.json',{'checks':tests,'all_pass':all(tests.values())});assert all(tests.values());print('Production comparison mock tests:',len(tests),'passed')
def validate(o):
 errors=[];cs=sorted(o['calibration']);den=len(cs)+1
 for r in o['calibration_records']:
  n=1+len(cs)-bisect.bisect_left(cs,r['score']);ties=bisect.bisect_right(cs,r['score'])-bisisect_left(cs,r['score'])
  if (r['numerator_inclusive_self'],r['denominator'],r['ties'],r['decision_descriptive'])!=(n,den,ties,n/den<=.01):errors.append('calibration rank')
 for arm,rows in o['arms'].items():
  for r in rows:
   n=1+len(cs)-bisect.bisect_left(cs,r['score']);ties=bisect.bisect_right(cs,r['score'])-bisect.bisect_left(cs,r['score'])
   if (r['num'],r['den'],r['ties'],r['detected'])!=(n,den,ties,n/den<=.01):errors.append(arm+' rank')
  for lang in ('pooled','en','fi'):
   q=[x for x in rows if lang=='pooled' or x['language']==lang];s=o['summary']['arms'][arm][lang]
   if (len(q),sum(x['detected'] for x in q),sum(x['score'] is None for x in q))!=(s['n'],s['detected'],s['missing']):errors.append(arm+' '+lang)
 summary=o['summary'];e=1+len(cs)-bisect.bisect_left(cs,summary['endpoint_score']);counts={k:v['pooled']['detected'] for k,v in summary['arms'].items()};g={'arithmetic_floor':1/den<.01,'endpoint_floor':e/den<.01,'tb3':counts['tb3']==0,'shift':counts['shift']>=52,'q4':counts['q4']>=52}
 if summary['arithmetic_floor']!=1/den or summary['endpoint_numerator']!=e or summary['endpoint_floor']!=e/den or g!=summary['gates'] or summary['status']!=('PASS' if all(g.values()) else 'CAPABILITY_STOP'):errors.append('floor/gate')
 return errors
# Keep all decisions based on exact sorted ranks.
bisisect_left=bisect.bisect_left
def historical(out):
 seal=json.loads((P/'COMPLETE_SEAL.json').read_text())
 for f in seal['files']:
  b=(P/f['path']).read_bytes();assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256']
 o=json.loads((P/'generated/complete_run1/complete_census.json').read_text());manifest=json.loads((B/'GENERATED_MANIFEST.json').read_text());item=next(x for x in manifest['files'] if x['path'].endswith('/generated/scored.jsonl'));data=(B/'generated/scored.jsonl').read_bytes();assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
 ref=collections.defaultdict(list)
 for line in data.splitlines():
  x=json.loads(line);ref[x['kind']].append(x)
 pilot=json.loads((B/'PILOT.json').read_text());reh=json.loads((B/'CONTINUATION_REHEARSAL.json').read_text());post=json.loads((B/'POSTHOC_VERIFICATION.json').read_text());c=compare(o,ref,pilot,reh);c['sorted_validation_errors']=validate(o);c['scientific_reproduction_equal']=o==json.loads((P/'generated/complete_run2/complete_census.json').read_text());c['historical_absent_fields']=['explicit pilot decisions, language, tie multiplicities','fitted tables not named in source manifest'];c['posthoc_numerator_discrepancies']=post['numerator_discrepancies'];c['utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();write(out,c);print(json.dumps(c,indent=2))
if __name__=='__main__':
 if sys.argv[1]=='selftest':selftest()
 elif sys.argv[1]=='validate':
  o=json.loads(Path(sys.argv[2]).read_text());errors=validate(o);print('Sorted validation errors:',errors);assert not errors
 elif sys.argv[1]=='compare':historical(P/'COMPLETE_COMPARISON.json')
